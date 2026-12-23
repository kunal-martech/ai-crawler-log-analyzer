"""Bot catalogue (from data/bots.json) and user-agent matching."""
from __future__ import annotations

import json
import os
import re
from functools import lru_cache

BOTS_PATH = os.path.join(os.path.dirname(__file__), "data", "bots.json")

PURPOSE_ORDER = ["training", "search", "user_fetch", "search_engine", "other"]
PURPOSE_LABELS = {
    "training": "Training",
    "search": "AI search",
    "user_fetch": "User-triggered fetchers",
    "search_engine": "Search engines",
    "other": "Other",
}

ROBOTS_ONLY_REASON = "robots.txt token only; vendor says it never sends this user agent"


class Bot(object):
    __slots__ = (
        "name", "vendor", "purpose", "token", "robots_only",
        "ip_ranges", "rdns_suffixes", "source", "note",
    )

    def __init__(self, d, robots_only=False):
        self.name = d["name"]
        self.vendor = d.get("vendor", "")
        self.purpose = d.get("purpose", "other")
        self.token = d.get("ua_token") or d["name"]
        self.robots_only = robots_only
        verify = d.get("verify") or {}
        self.ip_ranges = tuple(verify.get("ip_ranges") or ())
        self.rdns_suffixes = tuple(verify.get("rdns_suffixes") or ())
        self.source = d.get("source")
        self.note = d.get("note", "")

    @property
    def has_verification_method(self):
        return bool(self.ip_ranges or self.rdns_suffixes)

    def __repr__(self):
        return "Bot(%r)" % self.name


def load_bots_data(path=None):
    with open(path or BOTS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


class BotMatcher(object):
    def __init__(self, data=None):
        data = data or load_bots_data()
        self.data = data
        self.purposes = dict(data.get("purposes", {}))
        self.bots = [Bot(b) for b in data["bots"]]
        self.robots_tokens = [Bot(b, robots_only=True) for b in data.get("robots_tokens", [])]
        self.by_name = {b.name: b for b in self.bots + self.robots_tokens}
        by_token = {}
        for b in self.bots + self.robots_tokens:
            by_token[b.token.lower()] = b
        self._by_token = by_token
        tokens = sorted(by_token, key=len, reverse=True)
        alt = "|".join(re.escape(t) for t in tokens)
        self._rx = re.compile(r"(?<![A-Za-z0-9-])(" + alt + r")(?![A-Za-z0-9-])", re.I)
        self.match = lru_cache(maxsize=4096)(self._match)

    def _match(self, ua):
        if not ua:
            return None
        m = self._rx.search(ua)
        if m is None:
            return None
        return self._by_token[m.group(1).lower()]
