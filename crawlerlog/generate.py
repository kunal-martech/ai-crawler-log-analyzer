"""Deterministic synthetic access-log generator (site example.com).

Every IP address comes from documentation ranges only:
192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24, 2001:db8::/32.
"""
from __future__ import annotations

import gzip
import json
import os
import random
import re
from bisect import bisect
from datetime import date, datetime, timedelta, timezone

from .bots import load_bots_data

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

_MOZ = "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; "
BOT_UAS = {
    "GPTBot": _MOZ + "GPTBot/1.4; +https://openai.com/gptbot",
    "OAI-SearchBot": _MOZ + "OAI-SearchBot/1.4; +https://openai.com/searchbot",
    "ChatGPT-User": _MOZ + "ChatGPT-User/1.0; +https://openai.com/bot",
    "OAI-AdsBot": _MOZ + "OAI-AdsBot/1.0; +https://openai.com/adsbot",
    "ClaudeBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; ClaudeBot/1.0; +claudebot@anthropic.com)",
    "Claude-SearchBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Claude-SearchBot/1.0; +searchbot@anthropic.com)",
    "Claude-User": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Claude-User/1.0; +Claude-User@anthropic.com)",
    "PerplexityBot": "Mozilla/5.0 (compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)",
    "Perplexity-User": "Mozilla/5.0 (compatible; Perplexity-User/1.0; +https://perplexity.ai/perplexity-user)",
    "CCBot": "CCBot/2.0 (https://commoncrawl.org/faq/)",
    "Meta-ExternalAgent": "meta-externalagent/1.1 (+https://developers.facebook.com/docs/sharing/webmasters/crawler)",
    "Meta-WebIndexer": "meta-webindexer/1.1 (+https://developers.facebook.com/docs/sharing/webmasters/crawler)",
    "Meta-ExternalFetcher": "meta-externalfetcher/1.1 (+https://developers.facebook.com/docs/sharing/webmasters/crawler)",
    "FacebookExternalHit": "facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)",
    "Meta-ExternalAds": "meta-externalads/1.1 (+https://developers.facebook.com/docs/sharing/webmasters/web-crawlers/)",
    "Bytespider": "Mozilla/5.0 (Linux; Android 5.0) AppleWebKit/537.36 (KHTML, like Gecko) Mobile Safari/537.36 (compatible; Bytespider; spider-feedback@bytedance.com)",
    "Googlebot": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
    "GoogleOther": "Mozilla/5.0 (Linux; Android 6.0.1; Nexus 5X Build/MMB29P) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Mobile Safari/537.36 (compatible; GoogleOther)",
    "Google-CloudVertexBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Google-CloudVertexBot) Chrome/126.0.0.0 Safari/537.36",
    "Applebot": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_5) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/13.1.1 Safari/605.1.15 (Applebot/0.1; +http://www.apple.com/go/applebot)",
}
FAKE_ROBOTS_UAS = {
    "Google-Extended": "Mozilla/5.0 (compatible; Google-Extended/1.0)",
    "Applebot-Extended": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_5) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/13.1.1 Safari/605.1.15 (Applebot-Extended/0.1)",
}
HUMAN_UAS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (X11; Linux x86_64; rv:127.0) Gecko/20100101 Firefox/127.0",
    "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Mobile Safari/537.36",
]

# Per-vendor "published" demo ranges. These are made up.
DEMO_V4 = {
    "OpenAI": "198.51.100.0/28",
    "Anthropic": "198.51.100.16/28",
    "Perplexity": "198.51.100.32/28",
    "Common Crawl": "198.51.100.48/28",
    "Google": "198.51.100.64/28",
    "Apple": "198.51.100.80/28",
}
DEMO_V6 = {"Google": "2001:db8:a::/48"}

# name -> (weight, fake_rate, p403, p429, p404, p5xx, p301, path mode)
PROFILE = {
    "GPTBot": (20, 0.12, 0.01, 0.00, 0.03, 0.002, 0.01, "crawl"),
    "OAI-SearchBot": (8, 0.02, 0.00, 0.00, 0.03, 0.001, 0.01, "crawl"),
    "ChatGPT-User": (6, 0.04, 0.00, 0.00, 0.04, 0.002, 0.01, "popular"),
    "OAI-AdsBot": (1, 0.00, 0.00, 0.00, 0.00, 0.000, 0.00, "popular"),
    "ClaudeBot": (18, 0.08, 0.08, 0.04, 0.03, 0.003, 0.01, "crawl"),
    "Claude-SearchBot": (2, 0.00, 0.00, 0.00, 0.02, 0.000, 0.01, "crawl"),
    "Claude-User": (2, 0.00, 0.00, 0.00, 0.03, 0.000, 0.01, "popular"),
    "PerplexityBot": (5, 0.15, 0.00, 0.02, 0.03, 0.002, 0.01, "crawl"),
    "Perplexity-User": (2, 0.05, 0.00, 0.00, 0.03, 0.000, 0.01, "popular"),
    "CCBot": (5, 0.03, 0.00, 0.00, 0.05, 0.002, 0.02, "crawl"),
    "Meta-ExternalAgent": (8, 0.00, 0.00, 0.00, 0.04, 0.002, 0.01, "crawl"),
    "Meta-WebIndexer": (1, 0.00, 0.00, 0.00, 0.03, 0.000, 0.01, "crawl"),
    "Meta-ExternalFetcher": (1, 0.00, 0.00, 0.00, 0.03, 0.000, 0.01, "popular"),
    "FacebookExternalHit": (3, 0.00, 0.00, 0.00, 0.02, 0.000, 0.01, "popular"),
    "Meta-ExternalAds": (1, 0.00, 0.00, 0.00, 0.02, 0.000, 0.00, "popular"),
    "Bytespider": (8, 0.00, 0.70, 0.15, 0.02, 0.000, 0.00, "crawl"),
    "Googlebot": (15, 0.06, 0.00, 0.00, 0.03, 0.002, 0.02, "crawl"),
    "GoogleOther": (2, 0.03, 0.00, 0.00, 0.03, 0.000, 0.01, "crawl"),
    "Google-CloudVertexBot": (1, 0.00, 0.00, 0.00, 0.02, 0.000, 0.00, "crawl"),
    "Applebot": (4, 0.02, 0.00, 0.00, 0.03, 0.001, 0.02, "crawl"),
}
HUMAN_WEIGHT = 400
FAKE_ROBOTS_WEIGHT = {"Google-Extended": 0.6, "Applebot-Extended": 0.2}

BLOG_SLUGS = [
    "how-ai-crawlers-work", "robots-txt-guide", "block-gptbot", "llms-txt-explained",
    "server-log-basics", "cdn-bot-rules", "crawl-budget", "rate-limiting-bots",
    "structured-data-intro", "content-freshness", "site-speed-tips", "sitemap-best-practices",
    "ai-search-visibility", "citation-tracking", "bot-traffic-costs", "log-analysis-101",
    "cloudflare-bot-settings", "nginx-log-formats", "apache-log-formats", "ip-verification",
    "reverse-dns-checks", "user-agent-spoofing", "waf-rules-for-bots", "monitoring-crawl-errors",
    "release-notes-q4", "case-study-saas", "customer-story-retail", "year-in-review",
    "api-changelog", "security-update",
]
DOC_TOPICS = [
    "getting-started", "installation", "configuration", "api-reference", "authentication",
    "webhooks", "errors", "rate-limits", "sdk-python", "sdk-javascript", "faq",
    "troubleshooting", "migration", "security", "billing", "glossary", "changelog",
    "integrations", "cli", "best-practices",
]
STATIC_ASSETS = [
    "/assets/site.css", "/assets/app.js", "/assets/logo.svg", "/images/hero.webp",
    "/images/team.jpg", "/favicon.ico", "/assets/fonts/inter.woff2",
]
CORE_PAGES = ["/", "/pricing", "/about", "/contact", "/features", "/docs/", "/blog/"]
POPULAR = ["/", "/pricing", "/blog/how-ai-crawlers-work", "/blog/robots-txt-guide", "/docs/getting-started",
           "/docs/api-reference", "/features"]
QUERIES = ["?utm_source=newsletter", "?utm_source=twitter&utm_medium=social", "?ref=footer", "?page=2", "?q=bots"]


class _Pools(object):
    def __init__(self):
        self.human = (
            ["192.0.2.%d" % i for i in range(1, 126)]
            + ["198.51.100.%d" % i for i in range(129, 255)]
            + ["2001:db8:100::%x" % i for i in range(1, 60)]
        )
        self.fake = ["203.0.113.%d" % i for i in range(1, 255)] + ["2001:db8:bad::%x" % i for i in range(1, 30)]
        self.no_list = ["192.0.2.%d" % i for i in range(130, 160)]  # Meta, ByteDance
        self.genuine = {}
        for vendor, cidr in DEMO_V4.items():
            base = cidr.split("/")[0].rsplit(".", 1)[0]
            start = int(cidr.split("/")[0].rsplit(".", 1)[1])
            self.genuine[vendor] = ["%s.%d" % (base, start + i) for i in range(1, 15)]
        self.genuine["Google"] += ["2001:db8:a::%x" % i for i in range(1, 4)]


def demo_ranges(bots_data=None):
    """Return ({filename: json_text}, manifest_dict) describing the made-up vendor IP lists."""
    data = bots_data or load_bots_data()
    files, manifest = {}, {}
    for b in data["bots"]:
        urls = (b.get("verify") or {}).get("ip_ranges") or []
        for url in urls:
            name = re.sub(r"[^a-z0-9]+", "-", re.sub(r"^https?://", "", url.lower())).strip("-") + ".json"
            prefixes = []
            v4 = DEMO_V4.get(b["vendor"])
            v6 = DEMO_V6.get(b["vendor"])
            if v4:
                prefixes.append({"ipv4Prefix": v4})
            if v6:
                prefixes.append({"ipv6Prefix": v6})
            if not prefixes:
                continue
            doc = {
                "demo_note": "MADE-UP DEMO DATA using documentation IP ranges. This is not the vendor's real list.",
                "creationTime": "2026-12-01T00:00:00.000000",
                "prefixes": prefixes,
            }
            files[name] = json.dumps(doc, indent=2) + "\n"
            manifest[url] = name
    return files, manifest


def write_demo_ranges(out_dir, bots_data=None):
    files, manifest = demo_ranges(bots_data)
    os.makedirs(out_dir, exist_ok=True)
    for name, text in files.items():
        with open(os.path.join(out_dir, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2, sort_keys=True)
        f.write("\n")
    return sorted(files) + ["manifest.json"]


def _status_bytes(rng, path, profile, is_robots):
    _, _, p403, p429, p404, p5xx, p301, _ = profile
    r = rng.random()
    if r < p403:
        return 403, rng.randint(180, 420)
    r -= p403
    if r < p429:
        return 429, rng.randint(150, 300)
    r -= p429
    if r < p404:
        return 404, rng.randint(400, 900)
    r -= p404
    if r < p5xx:
        return 500 + rng.choice((0, 2, 3)), rng.randint(200, 700)
    r -= p5xx
    if r < p301:
        return 301, rng.randint(150, 350)
    if is_robots:
        return 200, rng.randint(180, 420)
    if path.endswith((".css", ".js", ".svg", ".woff2")):
        return 200, rng.randint(3000, 90000)
    if path.endswith((".webp", ".jpg", ".ico")):
        return 200, rng.randint(2000, 250000)
    return 200, rng.randint(6000, 70000)


def _bot_path(rng, mode):
    r = rng.random()
    if mode == "popular":
        return rng.choice(POPULAR)
    if r < 0.035:
        return "/robots.txt"
    if r < 0.05:
        return "/sitemap.xml"
    if r < 0.09:
        return "/blog/old-post-%d" % rng.randint(1, 40)  # stale links: 404
    if r < 0.55:
        return "/blog/" + rng.choice(BLOG_SLUGS)
    if r < 0.8:
        return "/docs/" + rng.choice(DOC_TOPICS)
    return rng.choice(CORE_PAGES)


def _human_path(rng):
    r = rng.random()
    if r < 0.25:
        return rng.choice(STATIC_ASSETS)
    if r < 0.60:
        p = "/blog/" + rng.choice(BLOG_SLUGS)
    elif r < 0.75:
        p = "/docs/" + rng.choice(DOC_TOPICS)
    elif r < 0.78:
        p = "/wp-login.php" if rng.random() < 0.5 else "/blog/old-post-%d" % rng.randint(1, 40)
    else:
        p = rng.choice(CORE_PAGES)
    if rng.random() < 0.10 and not p.startswith("/wp"):
        p += rng.choice(QUERIES)
    return p


def _human_status(rng, path):
    r = rng.random()
    if path.startswith("/wp-login") or "old-post" in path:
        return 404, rng.randint(400, 900)
    if r < 0.03:
        return 304, 0
    if r < 0.04:
        return 301, rng.randint(150, 350)
    if r < 0.0435:
        return 500, rng.randint(200, 700)
    base = path.split("?")[0]
    if base.endswith((".css", ".js", ".svg", ".woff2")):
        return 200, rng.randint(3000, 90000)
    if base.endswith((".webp", ".jpg", ".ico")):
        return 200, rng.randint(2000, 250000)
    return 200, rng.randint(6000, 70000)


def _actors():
    actors = []
    for name, prof in PROFILE.items():
        actors.append(("bot", name, prof[0], prof))
    for name, w in FAKE_ROBOTS_WEIGHT.items():
        actors.append(("fakerobots", name, w, None))
    actors.append(("human", "human", HUMAN_WEIGHT, None))
    return actors


def _malformed(rng, fmt, good_line):
    if fmt == "json":
        choices = ['{"ClientIP": "192.0.2.9", "EdgeStartTimestamp":', "not json at all", "{}", '{"ClientIP": 5}']
    else:
        choices = [
            "-", "garbage line with no structure", good_line[:60],
            '192.0.2.9 - - [bad-date] "GET / HTTP/1.1" 200 5',
        ]
    return rng.choice(choices)


def generate_lines(lines=20000, days=14, seed=42, fmt="combined", end_date=None):
    """Yield log lines (str, no trailing newline) in time order. Deterministic for a given seed."""
    if fmt not in ("combined", "json"):
        raise ValueError("fmt must be combined or json")
    lines = max(1, int(lines))
    days = max(1, int(days))
    rng = random.Random(seed)
    pools = _Pools()
    data = load_bots_data()
    vendor_of = {b["name"]: b["vendor"] for b in data["bots"]}
    meta_like = {b["name"] for b in data["bots"] if not (b.get("verify") or {}).get("ip_ranges")}
    actors = _actors()
    cum, total = [], 0.0
    for a in actors:
        total += a[2]
        cum.append(total)
    end = end_date or datetime.now(timezone.utc).date()
    start = end - timedelta(days=days - 1)
    per_day = lines // days
    malformed_rate = 0.0003

    for di in range(days):
        d = start + timedelta(days=di)
        n = per_day + (lines - per_day * days if di == days - 1 else 0)
        stamp = "%02d/%s/%04d:" % (d.day, MONTHS[d.month - 1], d.year)
        midnight = datetime(d.year, d.month, d.day, tzinfo=timezone.utc)
        day_ts = int(midnight.timestamp())
        out = []
        for _ in range(n):
            sec = rng.randrange(86400)
            a = actors[min(bisect(cum, rng.random() * total), len(actors) - 1)]
            kind, name = a[0], a[1]
            referer = "-"
            if kind == "human":
                ip = rng.choice(pools.human)
                ua = rng.choice(HUMAN_UAS)
                path = _human_path(rng)
                status, size = _human_status(rng, path)
                if rng.random() < 0.3:
                    referer = "https://www.example.org/search?q=example"
                method = "GET" if rng.random() > 0.03 else "POST"
            elif kind == "fakerobots":
                ip = rng.choice(pools.fake)
                ua = FAKE_ROBOTS_UAS[name]
                path = _bot_path(rng, "crawl")
                status, size = 200, rng.randint(6000, 70000)
                method = "GET"
            else:
                prof = a[3]
                fake = rng.random() < prof[1]
                if fake:
                    ip = rng.choice(pools.fake)
                elif name in meta_like:
                    ip = rng.choice(pools.no_list)
                else:
                    ip = rng.choice(pools.genuine[vendor_of[name]])
                ua = BOT_UAS[name]
                path = _bot_path(rng, prof[7])
                status, size = _status_bytes(rng, path, prof, path == "/robots.txt")
                if status == 404 and path != "/robots.txt" and "old-post" not in path:
                    path = "/blog/old-post-%d" % rng.randint(1, 40)
                elif "old-post" in path and status < 400:
                    status, size = 404, rng.randint(400, 900)
                method = "HEAD" if (name == "Googlebot" and rng.random() < 0.05) else "GET"
            hh, rem = divmod(sec, 3600)
            mm, ss = divmod(rem, 60)
            if fmt == "json":
                base = path.split("?")[0]
                if rng.random() < 0.1:
                    ts = (day_ts + sec) * 1000000000
                else:
                    ts = "%04d-%02d-%02dT%02d:%02d:%02dZ" % (d.year, d.month, d.day, hh, mm, ss)
                line = json.dumps({
                    "ClientIP": ip, "ClientRequestHost": "example.com", "ClientRequestMethod": method,
                    "ClientRequestPath": base, "ClientRequestURI": path, "ClientRequestUserAgent": ua,
                    "EdgeResponseBytes": size, "EdgeResponseStatus": status, "EdgeStartTimestamp": ts,
                }, separators=(",", ":"))
            else:
                line = '%s - - [%s%02d:%02d:%02d +0000] "%s %s HTTP/1.1" %d %d "%s" "%s"' % (
                    ip, stamp, hh, mm, ss, method, path, status, size if status != 304 else 0, referer, ua)
            if rng.random() < malformed_rate:
                line = _malformed(rng, fmt, line)
            out.append((sec, line))
        out.sort()
        for _, line in out:
            yield line


def write_log(path, lines=20000, days=14, seed=42, fmt="combined", end_date=None, gzip_out=False):
    gz = gzip_out or path.endswith(".gz")
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    count = 0
    if gz:
        raw = open(path, "wb")
        f = gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0)
    else:
        raw = None
        f = open(path, "wb")
    try:
        buf = []
        for line in generate_lines(lines, days, seed, fmt, end_date):
            buf.append(line)
            count += 1
            if len(buf) >= 5000:
                f.write(("\n".join(buf) + "\n").encode("utf-8"))
                buf = []
        if buf:
            f.write(("\n".join(buf) + "\n").encode("utf-8"))
    finally:
        f.close()
        if raw is not None:
            raw.close()
    return count
