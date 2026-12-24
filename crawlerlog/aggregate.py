"""Streaming aggregation: constant memory with respect to the number of log lines."""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone

from .bots import PURPOSE_LABELS, PURPOSE_ORDER, ROBOTS_ONLY_REASON
from .cdn import cdn_warning
from .parsers import parse_line
from .verify import SPOOFED, UNVERIFIABLE, UNVERIFIED, VERIFIED

MAX_PATHS_PER_BOT = 50000
MAX_IPS_PER_BOT = 100000
OTHER_PATHS = "(other paths)"
MAX_SPOOF_ROWS = 10000


class IpStat(object):
    __slots__ = ("hits", "bytes", "codes", "first", "last")

    def __init__(self, ts):
        self.hits = 0
        self.bytes = 0
        self.codes = {}
        self.first = ts
        self.last = ts


class BotStat(object):
    def __init__(self, bot):
        self.bot = bot
        self.hits = 0
        self.bytes = 0
        self.by_day = Counter()
        self.by_day_bytes = Counter()
        self.by_path = Counter()
        self.other_paths = 0
        self.status = Counter()
        self.robots_hits = 0
        self.first = None
        self.last = None
        self.ips = {}
        self.ip_overflow_hits = 0
        self.ip_overflow_bytes = 0


def _iso(ts):
    if ts is None:
        return None
    return ts.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _pct(part, whole):
    return round(100.0 * part / whole, 1) if whole else 0.0


class Aggregator(object):
    def __init__(self, matcher, fmt="auto", keep_query=False,
                 max_paths=MAX_PATHS_PER_BOT, max_ips=MAX_IPS_PER_BOT):
        self.matcher = matcher
        self.fmt = fmt
        self.keep_query = keep_query
        self.max_paths = max_paths
        self.max_ips = max_ips
        self.lines = 0
        self.parsed = 0
        self.unparsed = 0
        self.bot_lines = 0
        self.other_lines = 0
        self.first = None
        self.last = None
        self.stats = {}
        self.warnings = []
        self._match = matcher.match

    def add_line(self, line):
        line = line.rstrip("\r\n")
        if not line:
            return
        self.lines += 1
        rec = parse_line(line, self.fmt, self.keep_query)
        if rec is None:
            self.unparsed += 1
            return
        self.parsed += 1
        ts = rec.ts
        if self.first is None or ts < self.first:
            self.first = ts
        if self.last is None or ts > self.last:
            self.last = ts
        bot = self._match(rec.ua)
        if bot is None:
            self.other_lines += 1
            return
        self.bot_lines += 1
        st = self.stats.get(bot.name)
        if st is None:
            st = self.stats[bot.name] = BotStat(bot)
        st.hits += 1
        st.bytes += rec.bytes
        off = ts.utcoffset()
        day = (ts - off).date() if off else ts.date()
        st.by_day[day] += 1
        st.by_day_bytes[day] += rec.bytes
        st.status[rec.status] += 1
        path = rec.path
        if path == "/robots.txt":
            st.robots_hits += 1
        bp = st.by_path
        if path in bp or len(bp) < self.max_paths:
            bp[path] += 1
        else:
            st.other_paths += 1
        if st.first is None or ts < st.first:
            st.first = ts
        if st.last is None or ts > st.last:
            st.last = ts
        ips = st.ips
        s = ips.get(rec.ip)
        if s is None:
            if len(ips) >= self.max_ips:
                st.ip_overflow_hits += 1
                st.ip_overflow_bytes += rec.bytes
                return
            s = ips[rec.ip] = IpStat(ts)
        s.hits += 1
        s.bytes += rec.bytes
        s.codes[rec.status] = s.codes.get(rec.status, 0) + 1
        if ts < s.first:
            s.first = ts
        if ts > s.last:
            s.last = ts

    def add_overlong(self):
        self.lines += 1
        self.unparsed += 1

    def consume(self, lines, progress=None, every=1000000):
        add = self.add_line
        n = 0
        for line in lines:
            if line is None:
                self.add_overlong()
            else:
                add(line)
            n += 1
            if progress is not None and n % every == 0:
                progress(self.lines)

    def pairs(self):
        for st in self.stats.values():
            for ip in st.ips:
                yield st.bot, ip

    def summarize(self, verifier, top=10, site="", files=None, demo=False, version="", input_warnings=None):
        statuses = verifier.verify_pairs(list(self.pairs()))
        cdn_spoof_ips = {}
        cdn_spoofed = cdn_verified = 0
        bots_out = []
        spoof_rows = []
        for st in self.stats.values():
            b = st.bot
            roll = {VERIFIED: 0, SPOOFED: 0, UNVERIFIED: 0, UNVERIFIABLE: 0}
            spoof_ips = []
            for ip, s in st.ips.items():
                status = statuses[(b.name, ip)]
                roll[status] += s.hits
                if not b.robots_only:
                    if status == SPOOFED:
                        cdn_spoofed += s.hits
                        cdn_spoof_ips[ip] = cdn_spoof_ips.get(ip, 0) + s.hits
                    elif status == VERIFIED:
                        cdn_verified += s.hits
                if status == SPOOFED:
                    blocked = s.codes.get(403, 0) + s.codes.get(429, 0)
                    spoof_ips.append({
                        "bot": b.name, "ip": ip, "hits": s.hits, "bytes": s.bytes,
                        "blocked_hits": blocked, "first_seen": _iso(s.first), "last_seen": _iso(s.last),
                    })
            if st.ip_overflow_hits:
                if b.robots_only:
                    okey = SPOOFED
                elif not b.has_verification_method:
                    okey = UNVERIFIABLE
                else:
                    okey = UNVERIFIED
                roll[okey] += st.ip_overflow_hits
            spoof_ips.sort(key=lambda r: (-r["hits"], r["ip"]))
            spoof_rows.extend(spoof_ips)
            blocked = st.status.get(403, 0) + st.status.get(429, 0)
            err5 = sum(c for code, c in st.status.items() if 500 <= code <= 599)
            pages = sorted(st.by_path.items(), key=lambda kv: (-kv[1], kv[0]))[:top]
            bots_out.append({
                "name": b.name, "vendor": b.vendor, "purpose": b.purpose,
                "purpose_label": PURPOSE_LABELS.get(b.purpose, b.purpose),
                "robots_only": b.robots_only, "source": b.source,
                "spoof_reason": ROBOTS_ONLY_REASON if b.robots_only else None,
                "hits": st.hits, "bytes": st.bytes,
                "unique_ips": len(st.ips),
                "ip_overflow_hits": st.ip_overflow_hits,
                "verified_hits": roll[VERIFIED], "spoofed_hits": roll[SPOOFED],
                "unverified_hits": roll[UNVERIFIED], "unverifiable_hits": roll[UNVERIFIABLE],
                "blocked_hits": blocked, "blocked_pct": _pct(blocked, st.hits),
                "error_5xx_hits": err5, "error_5xx_pct": _pct(err5, st.hits),
                "robots_txt_hits": st.robots_hits,
                "first_seen": _iso(st.first), "last_seen": _iso(st.last),
                "status": {str(k): v for k, v in sorted(st.status.items())},
                "by_day": {d.isoformat(): c for d, c in sorted(st.by_day.items())},
                "by_day_bytes": {d.isoformat(): c for d, c in sorted(st.by_day_bytes.items())},
                "top_pages": [[p, c] for p, c in pages],
                "distinct_paths": len(st.by_path),
                "other_paths_hits": st.other_paths,
                "spoofed_ips": len(spoof_ips),
                "top_spoofing_ips": [[r["ip"], r["hits"]] for r in spoof_ips[:5]],
            })
        bots_out.sort(key=lambda r: (PURPOSE_ORDER.index(r["purpose"]) if r["purpose"] in PURPOSE_ORDER else 99,
                                     -r["hits"], r["name"]))
        spoof_rows.sort(key=lambda r: (-r["hits"], r["bot"], r["ip"]))
        seen = set(self.stats)
        mode = "off"
        if verifier.enabled:
            mode = "published IP lists + reverse DNS" if verifier.dns else "published IP lists"
        return {
            "tool": "ai-crawler-log-analyzer", "version": version, "site": site,
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "files": list(files or []), "top": top,
            "parse": {
                "lines": self.lines, "parsed": self.parsed, "unparsed": self.unparsed,
                "bot_lines": self.bot_lines, "other_lines": self.other_lines,
                "first": _iso(self.first), "last": _iso(self.last),
            },
            "verification": {
                "enabled": verifier.enabled, "mode": mode, "demo": bool(demo),
                "sources": list(verifier.sources),
            },
            "input_warnings": list(input_warnings or []),
            "cdn_warning": cdn_warning(cdn_spoofed, cdn_verified, cdn_spoof_ips) if verifier.enabled and not demo else None,
            "purpose_labels": PURPOSE_LABELS,
            "purpose_order": PURPOSE_ORDER,
            "bots": bots_out,
            "spoofed_ips": spoof_rows[:MAX_SPOOF_ROWS],
            "spoofed_ips_total": len(spoof_rows),
            "unseen_bots": [b.name for b in self.matcher.bots if b.name not in seen],
            "robots_tokens": [
                {"name": t.name, "vendor": t.vendor, "note": t.note, "seen_hits": self.stats[t.name].hits if t.name in self.stats else 0}
                for t in self.matcher.robots_tokens
            ],
        }
