"""IP verification of claimed bots: published IP lists and optional reverse+forward DNS."""
from __future__ import annotations

import hashlib
import ipaddress
import json
import os
import socket
import ssl
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, wait as futures_wait
from datetime import datetime, timezone

from .bots import ROBOTS_ONLY_REASON  # noqa: F401  (re-exported for reports)

USER_AGENT = "ai-crawler-log-analyzer/0.1"
MAX_BYTES = 5 * 1024 * 1024
FETCH_TIMEOUT = 15
TTL_SECONDS = 24 * 3600
DEFAULT_CACHE_DIR = os.path.join("~", ".cache", "ai-crawler-log-analyzer")

VERIFIED = "verified"
SPOOFED = "spoofed"
UNVERIFIED = "unverified"
UNVERIFIABLE = "unverifiable"


def _iso(ts):
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _stderr_warn(msg):
    sys.stderr.write("warning: %s\n" % msg)


SSL_HINT = (
    "TLS certificate check failed. On the python.org macOS build run "
    "\"/Applications/Python 3.x/Install Certificates.command\", or set SSL_CERT_FILE to a CA bundle, "
    "or pass --ca-file PATH (for example /etc/ssl/cert.pem)."
)


def _is_cert_error(e):
    r = getattr(e, "reason", e)
    return isinstance(r, ssl.SSLCertVerificationError) or "CERTIFICATE_VERIFY_FAILED" in str(e)


def http_fetch(url, ca_file=None):
    """Download url (http/https only), capped at MAX_BYTES. Returns bytes."""
    if not url.lower().startswith(("https://", "http://")):
        raise ValueError("unsupported URL scheme")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    kw = {}
    if ca_file:
        kw["context"] = ssl.create_default_context(cafile=ca_file)
    with urllib.request.urlopen(req, timeout=FETCH_TIMEOUT, **kw) as resp:
        data = resp.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("response larger than %d bytes" % MAX_BYTES)
    return data


class RangeList(object):
    def __init__(self, networks, creation_time=None):
        self.v4 = [n for n in networks if n.version == 4]
        self.v6 = [n for n in networks if n.version == 6]
        self.creation_time = creation_time

    def __len__(self):
        return len(self.v4) + len(self.v6)

    def contains(self, ip):
        nets = self.v4 if ip.version == 4 else self.v6
        for n in nets:
            if ip in n:
                return True
        return False


def parse_ranges(raw):
    """Parse a vendor ip-ranges JSON document. Raises ValueError if the shape is wrong."""
    if isinstance(raw, (bytes, bytearray)):
        raw = raw.decode("utf-8", errors="replace")
    data = json.loads(raw)
    if not isinstance(data, dict) or not isinstance(data.get("prefixes"), list):
        raise ValueError("expected an object with a 'prefixes' list")
    nets = []
    for item in data["prefixes"]:
        if not isinstance(item, dict):
            continue
        p = item.get("ipv4Prefix") or item.get("ipv6Prefix")
        if not isinstance(p, str):
            continue
        try:
            nets.append(ipaddress.ip_network(p.strip(), strict=False))
        except ValueError:
            continue
    if not nets:
        raise ValueError("no valid prefixes")
    ct = data.get("creationTime")
    return RangeList(nets, ct if isinstance(ct, str) else None)


class RangeStore(object):
    """Loads vendor IP lists from network (with cache), or from a local --ranges-dir."""

    def __init__(self, cache_dir=None, ranges_dir=None, fetch=None, now=None, ttl=TTL_SECONDS, warn=None, ca_file=None):
        self.cache_dir = os.path.expanduser(cache_dir or DEFAULT_CACHE_DIR)
        self.ranges_dir = ranges_dir
        self.fetch = fetch or (lambda u: http_fetch(u, ca_file))
        self._hinted = False
        self.now = now or time.time
        self.ttl = ttl
        self.warn = warn or _stderr_warn
        self.sources = []
        self._loaded = {}
        self._manifest = None

    def _cache_path(self, url):
        return os.path.join(self.cache_dir, hashlib.sha256(url.encode("utf-8")).hexdigest()[:24] + ".json")

    def _record(self, url, rl, origin, fetched_at):
        self.sources.append({
            "url": url,
            "creationTime": rl.creation_time if rl else None,
            "fetched_at": _iso(fetched_at) if fetched_at else None,
            "origin": origin,
            "prefixes": len(rl) if rl else 0,
        })

    def get(self, url):
        if url in self._loaded:
            return self._loaded[url]
        rl = self._load(url)
        self._loaded[url] = rl
        return rl

    def _load_manifest(self):
        if self._manifest is None:
            with open(os.path.join(self.ranges_dir, "manifest.json"), "r", encoding="utf-8") as f:
                m = json.load(f)
            if isinstance(m, dict) and isinstance(m.get("files"), dict):
                m = m["files"]
            self._manifest = m if isinstance(m, dict) else {}
        return self._manifest

    def _load_local(self, url):
        try:
            name = self._load_manifest().get(url)
            if not name:
                raise ValueError("URL not listed in manifest.json")
            if os.path.basename(name) != name or name.startswith("."):
                raise ValueError("unsafe file name in manifest")
            path = os.path.join(self.ranges_dir, name)
            with open(path, "rb") as f:
                rl = parse_ranges(f.read())
            self._record(url, rl, "local file (demo)", os.path.getmtime(path))
            return rl
        except (OSError, ValueError) as e:
            self.warn("could not load local range file for %s: %s" % (url, e))
            self._record(url, None, "unavailable", None)
            return None

    def _read_cache(self, url):
        path = self._cache_path(url)
        try:
            mtime = os.path.getmtime(path)
            with open(path, "rb") as f:
                return parse_ranges(f.read()), mtime
        except (OSError, ValueError):
            return None, None

    def _load(self, url):
        if self.ranges_dir:
            return self._load_local(url)
        rl, mtime = self._read_cache(url)
        age = (self.now() - mtime) if rl is not None else None
        if rl is not None and 0 <= age < self.ttl:  # a modification time in the future counts as stale
            self._record(url, rl, "cache", mtime)
            return rl
        try:
            raw = self.fetch(url)
            if isinstance(raw, str):
                raw = raw.encode("utf-8")
            rl_new = parse_ranges(raw)
        except Exception as e:  # network, size, JSON shape: all handled the same way
            if _is_cert_error(e) and not self._hinted:
                self._hinted = True
                self.warn(SSL_HINT)
            if rl is not None:
                self.warn("download of %s failed (%s); using stale cache" % (url, e))
                self._record(url, rl, "stale cache", mtime)
                return rl
            self.warn("download of %s failed (%s); no cache available" % (url, e))
            self._record(url, None, "unavailable", None)
            return None
        fetched = self.now()
        try:
            os.makedirs(self.cache_dir, exist_ok=True)
            tmp = self._cache_path(url) + ".tmp%d" % os.getpid()
            with open(tmp, "wb") as f:
                f.write(raw)
            os.replace(tmp, self._cache_path(url))
        except OSError as e:
            self.warn("could not write cache: %s" % e)
        self._record(url, rl_new, "download", fetched)
        return rl_new


def _same_ip(a, b):
    try:
        return ipaddress.ip_address(a.split("%")[0]) == b
    except ValueError:
        return False


def dns_confirm(ip, suffixes, ptr=socket.gethostbyaddr, fwd=socket.getaddrinfo):
    """Reverse lookup, suffix check, forward-confirm. True / False / None (inconclusive)."""
    try:
        ipobj = ipaddress.ip_address(ip)
    except ValueError:
        return False
    try:
        host = ptr(ip)[0]
    except socket.herror:
        return False
    except Exception:
        return None
    host = (host or "").rstrip(".").lower()
    if not any(host.endswith(s.lower()) for s in suffixes):
        return False
    try:
        infos = fwd(host, None)
    except socket.gaierror as e:
        return False if e.errno == getattr(socket, "EAI_NONAME", -2) else None
    except Exception:
        return None
    return any(_same_ip(i[4][0], ipobj) for i in infos)


class Verifier(object):
    def __init__(self, enabled=False, store=None, dns=False, ptr=None, fwd=None,
                 dns_timeout=4.0, dns_total_timeout=60.0, max_workers=8, dns_max=5000, warn=None):
        self.enabled = bool(enabled or dns)
        self.dns = bool(dns)
        self.store = store
        self.ptr = ptr or socket.gethostbyaddr
        self.fwd = fwd or socket.getaddrinfo
        self.dns_timeout = dns_timeout
        self.dns_total_timeout = dns_total_timeout
        self.max_workers = max_workers
        self.dns_max = dns_max
        self.warn = warn or _stderr_warn
        self._dns_cache = {}

    @property
    def sources(self):
        return self.store.sources if self.store else []

    def ranges_for(self, bot):
        """Combined RangeList list for the bot's URLs (loaded ones only); None if none loaded."""
        if not self.store or not bot.ip_ranges:
            return None
        loaded = [rl for rl in (self.store.get(u) for u in bot.ip_ranges) if rl is not None]
        return loaded or None

    def _dns_many(self, todo):
        """todo: list of (suffixes tuple, ip). Fills self._dns_cache."""
        todo = [t for t in todo if t not in self._dns_cache]
        if len(todo) > self.dns_max:
            self.warn("DNS checks capped at %d addresses; the rest stay inconclusive" % self.dns_max)
            for t in todo[self.dns_max:]:
                self._dns_cache[t] = None
            todo = todo[:self.dns_max]
        if not todo:
            return
        pool = ThreadPoolExecutor(max_workers=self.max_workers)
        try:
            futs = [(t, pool.submit(dns_confirm, t[1], t[0], self.ptr, self.fwd)) for t in todo]
            rounds = -(-len(todo) // max(1, self.max_workers))
            budget = min(self.dns_total_timeout, self.dns_timeout * (rounds + 1))
            futures_wait([f for _, f in futs], timeout=budget)
            for t, fut in futs:
                if fut.done() and not fut.cancelled():
                    try:
                        self._dns_cache[t] = fut.result()
                    except Exception:
                        self._dns_cache[t] = None
                else:
                    fut.cancel()
                    self._dns_cache[t] = None  # timed out: inconclusive
        finally:
            pool.shutdown(wait=False, cancel_futures=True)

    def verify_pairs(self, pairs):
        """pairs: iterable of (Bot, ip). Returns {(bot_name, ip): status}."""
        pairs = list(pairs)
        out = {}
        pending = []  # (bot, ip, ipobj, ranges)
        for bot, ip in pairs:
            key = (bot.name, ip)
            if bot.robots_only:
                out[key] = SPOOFED
            elif not bot.has_verification_method:
                out[key] = UNVERIFIABLE
            elif not self.enabled:
                out[key] = UNVERIFIED
            else:
                pending.append((bot, ip))
        decided = []
        need_dns = []
        for bot, ip in pending:
            key = (bot.name, ip)
            ranges = self.ranges_for(bot)
            try:
                ipobj = ipaddress.ip_address(ip)
            except ValueError:
                ipobj = None
            if ranges and ipobj is not None and any(r.contains(ipobj) for r in ranges):
                out[key] = VERIFIED
                continue
            use_dns = self.dns and bot.rdns_suffixes and ipobj is not None
            if use_dns:
                need_dns.append((tuple(bot.rdns_suffixes), ip))
            decided.append((bot, ip, ranges, use_dns))
        if need_dns:
            self._dns_many(need_dns)
        for bot, ip, ranges, use_dns in decided:
            key = (bot.name, ip)
            d = self._dns_cache.get((tuple(bot.rdns_suffixes), ip)) if use_dns else None
            if d is True:
                out[key] = VERIFIED
            elif use_dns:
                # definite negative from DNS -> spoofed; timeout/error -> stays unverified
                out[key] = SPOOFED if d is False else UNVERIFIED
            elif ranges is not None:
                out[key] = SPOOFED
            else:
                out[key] = UNVERIFIED
        if self.enabled:
            for bot in {b.name: b for b, _ in pending}.values():
                if bot.ip_ranges and self.ranges_for(bot) is None:
                    self.warn("no IP list available for %s; its visits stay unverified" % bot.name)
        return out
