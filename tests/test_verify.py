import json
import os
import socket
import tempfile
import unittest
from unittest import mock

import common  # noqa: F401
from crawlerlog.aggregate import Aggregator
from crawlerlog.bots import BotMatcher
from crawlerlog.verify import (RangeStore, Verifier, dns_confirm, parse_ranges,
                               SPOOFED, UNVERIFIABLE, UNVERIFIED, VERIFIED)

LIST = json.dumps({"creationTime": "2026-01-01T00:00:00", "prefixes": [
    {"ipv4Prefix": "198.51.100.0/28"}, {"ipv6Prefix": "2001:db8:a::/48"}, {"ipv4Prefix": "bogus"}, "junk", {"x": 1}]})
M = BotMatcher()
GPT = M.by_name["GPTBot"]
CC = M.by_name["CCBot"]


def store_with(raw=LIST, fail=False, **kw):
    def fetch(url):
        if fail:
            raise OSError("offline")
        return raw
    return RangeStore(cache_dir=tempfile.mkdtemp(), fetch=fetch, warn=lambda m: None, **kw)


class VerifyTests(unittest.TestCase):
    def test_parse_ranges_ignores_bad_prefixes_and_validates_shape(self):
        rl = parse_ranges(LIST)
        self.assertEqual(len(rl), 2)
        for bad in ("[]", "{}", '{"prefixes": "x"}', '{"prefixes": [{"ipv4Prefix": "zzz"}]}', "nope"):
            with self.assertRaises(ValueError):
                parse_ranges(bad)

    def test_ranges_v4_v6_in_and_out(self):
        v = Verifier(enabled=True, store=store_with())
        res = v.verify_pairs([(GPT, "198.51.100.5"), (GPT, "198.51.100.99"), (GPT, "2001:db8:a::7"), (GPT, "2001:db8:b::7")])
        self.assertEqual(res[("GPTBot", "198.51.100.5")], VERIFIED)
        self.assertEqual(res[("GPTBot", "198.51.100.99")], SPOOFED)
        self.assertEqual(res[("GPTBot", "2001:db8:a::7")], VERIFIED)
        self.assertEqual(res[("GPTBot", "2001:db8:b::7")], SPOOFED)

    def test_no_network_without_verify(self):
        with mock.patch("urllib.request.urlopen", side_effect=AssertionError("network used")):
            v = Verifier(enabled=False)
            res = v.verify_pairs([(GPT, "198.51.100.5"), (M.by_name["Bytespider"], "192.0.2.1")])
        self.assertEqual(res[("GPTBot", "198.51.100.5")], UNVERIFIED)
        self.assertEqual(res[("Bytespider", "192.0.2.1")], UNVERIFIABLE)

    def test_no_network_end_to_end_analysis_without_verify(self):
        agg = Aggregator(M)
        agg.add_line('198.51.100.5 - - [20/Dec/2026:01:02:03 +0000] "GET / HTTP/1.1" 200 5 "-" "GPTBot/1.4"')
        with mock.patch("urllib.request.urlopen", side_effect=AssertionError("network used")), \
                mock.patch("socket.gethostbyaddr", side_effect=AssertionError("dns used")):
            r = agg.summarize(Verifier(enabled=False))
        self.assertEqual(r["bots"][0]["unverified_hits"], 1)

    def test_meta_unverifiable_even_with_verify(self):
        v = Verifier(enabled=True, store=store_with())
        res = v.verify_pairs([(M.by_name["Meta-ExternalAgent"], "192.0.2.1")])
        self.assertEqual(res[("Meta-ExternalAgent", "192.0.2.1")], UNVERIFIABLE)

    def test_robots_token_always_spoofed(self):
        res = Verifier(enabled=False).verify_pairs([(M.by_name["Google-Extended"], "192.0.2.1")])
        self.assertEqual(res[("Google-Extended", "192.0.2.1")], SPOOFED)

    def test_list_unavailable_means_unverified(self):
        v = Verifier(enabled=True, store=store_with(fail=True), warn=lambda m: None)
        self.assertEqual(v.verify_pairs([(GPT, "198.51.100.5")])[("GPTBot", "198.51.100.5")], UNVERIFIED)

    def test_cache_ttl_and_stale_fallback(self):
        cache = tempfile.mkdtemp()
        calls = []
        warnings = []

        def good(url):
            calls.append(url)
            return LIST

        def bad(url):
            raise OSError("down")
        t = [1000000.0]
        s1 = RangeStore(cache_dir=cache, fetch=good, now=lambda: t[0], warn=warnings.append)
        self.assertIsNotNone(s1.get("https://x.test/a.json"))
        self.assertEqual(s1.sources[0]["origin"], "download")
        # fresh cache: no new fetch
        s2 = RangeStore(cache_dir=cache, fetch=good, now=lambda: os.path.getmtime(s1._cache_path("https://x.test/a.json")) + 60, warn=warnings.append)
        s2.get("https://x.test/a.json")
        self.assertEqual(len(calls), 1)
        self.assertEqual(s2.sources[0]["origin"], "cache")
        # expired + download fails: stale fallback with warning
        s3 = RangeStore(cache_dir=cache, fetch=bad, now=lambda: os.path.getmtime(s1._cache_path("https://x.test/a.json")) + 90000, warn=warnings.append)
        self.assertIsNotNone(s3.get("https://x.test/a.json"))
        self.assertEqual(s3.sources[0]["origin"], "stale cache")
        self.assertTrue(any("stale" in w for w in warnings))

    def test_oversize_download_rejected(self):
        from crawlerlog import verify

        class Resp(object):
            def read(self, n):
                return b"x" * n

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False
        with mock.patch("urllib.request.urlopen", return_value=Resp()):
            with self.assertRaises(ValueError):
                verify.http_fetch("https://example.test/x.json")

    def test_local_ranges_dir_never_touches_network(self):
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "a.json"), "w") as f:
            f.write(LIST)
        with open(os.path.join(d, "manifest.json"), "w") as f:
            json.dump({"https://x.test/a.json": "a.json", "https://x.test/evil.json": "../a.json"}, f)
        s = RangeStore(ranges_dir=d, warn=lambda m: None)
        with mock.patch("urllib.request.urlopen", side_effect=AssertionError("network used")):
            self.assertIsNotNone(s.get("https://x.test/a.json"))
            self.assertIsNone(s.get("https://x.test/evil.json"))
            self.assertIsNone(s.get("https://x.test/missing.json"))

    def dns_verifier(self, ptr, fwd):
        return Verifier(enabled=True, dns=True, store=store_with(fail=True), ptr=ptr, fwd=fwd, warn=lambda m: None)

    def test_dns_forward_confirm_success(self):
        ptr = lambda ip: ("crawl-1.crawl.commoncrawl.org", [], [ip])
        fwd = lambda host, port: [(socket.AF_INET, 0, 0, "", ("192.0.2.77", 0))]
        res = self.dns_verifier(ptr, fwd).verify_pairs([(CC, "192.0.2.77")])
        self.assertEqual(res[("CCBot", "192.0.2.77")], VERIFIED)

    def test_dns_forward_mismatch_and_wrong_suffix(self):
        fwd_other = lambda host, port: [(socket.AF_INET, 0, 0, "", ("192.0.2.1", 0))]
        ptr_ok = lambda ip: ("a.crawl.commoncrawl.org", [], [ip])
        self.assertFalse(dns_confirm("192.0.2.77", CC.rdns_suffixes, ptr_ok, fwd_other))
        ptr_bad = lambda ip: ("evil.example.net", [], [ip])
        self.assertFalse(dns_confirm("192.0.2.77", CC.rdns_suffixes, ptr_bad, fwd_other))
        res = self.dns_verifier(ptr_bad, fwd_other).verify_pairs([(CC, "192.0.2.77")])
        # CCBot list unavailable, DNS definitively negative -> spoofed
        self.assertEqual(res[("CCBot", "192.0.2.77")], SPOOFED)

    def test_dns_failure_is_inconclusive(self):
        def ptr(ip):
            raise OSError("timeout")
        res = self.dns_verifier(ptr, None).verify_pairs([(CC, "192.0.2.77")])
        self.assertEqual(res[("CCBot", "192.0.2.77")], UNVERIFIED)

    def test_dns_only_used_when_not_in_ranges(self):
        calls = []

        def ptr(ip):
            calls.append(ip)
            raise socket.herror()
        s = store_with()
        v = Verifier(enabled=True, dns=True, store=s, ptr=ptr, fwd=None, warn=lambda m: None)
        res = v.verify_pairs([(CC, "198.51.100.3"), (CC, "203.0.113.9")])
        self.assertEqual(res[("CCBot", "198.51.100.3")], VERIFIED)
        self.assertEqual(res[("CCBot", "203.0.113.9")], SPOOFED)
        self.assertEqual(calls, ["203.0.113.9"])

    def test_ssl_error_prints_actionable_hint_once(self):
        import ssl
        import urllib.error
        warnings = []
        err = urllib.error.URLError(ssl.SSLCertVerificationError("CERTIFICATE_VERIFY_FAILED"))
        with mock.patch("urllib.request.urlopen", side_effect=err):
            s = RangeStore(cache_dir=tempfile.mkdtemp(), warn=warnings.append)
            self.assertIsNone(s.get("https://a.test/1.json"))
            self.assertIsNone(s.get("https://a.test/2.json"))
        hints = [w for w in warnings if "Install Certificates.command" in w]
        self.assertEqual(len(hints), 1)
        self.assertIn("SSL_CERT_FILE", hints[0])
        self.assertIn("--ca-file", hints[0])

    def test_ca_file_builds_ssl_context(self):
        from crawlerlog import verify
        with mock.patch("ssl.create_default_context") as cdc, \
                mock.patch("urllib.request.urlopen", side_effect=OSError("stop")) as uo:
            with self.assertRaises(OSError):
                verify.http_fetch("https://a.test/x.json", ca_file="/some/ca.pem")
        cdc.assert_called_once_with(cafile="/some/ca.pem")
        self.assertIn("context", uo.call_args[1])

    def test_no_source_wording(self):
        from crawlerlog.report import headline
        b = {"name": "Bytespider", "vendor": "ByteDance", "robots_only": False, "hits": 5, "blocked_hits": 0,
             "blocked_pct": 0, "error_5xx_hits": 0, "error_5xx_pct": 0, "spoofed_hits": 0, "verified_hits": 0,
             "unverifiable_hits": 5, "source": None}
        self.assertIn("No official vendor documentation or IP list was found, so these visits cannot be checked",
                      headline(b, True))

    def test_dns_total_time_cap_keeps_unverified(self):
        import time
        def slow_ptr(ip):
            time.sleep(1.5)
            return ("a.crawl.commoncrawl.org", [], [ip])
        v = Verifier(enabled=True, dns=True, store=store_with(), ptr=slow_ptr, fwd=None,
                     dns_timeout=0.1, dns_total_timeout=0.3, max_workers=2, warn=lambda m: None)
        t0 = time.time()
        res = v.verify_pairs([(CC, "203.0.113.%d" % i) for i in range(1, 7)])
        self.assertLess(time.time() - t0, 1.2)
        # CCBot ranges ARE loaded and the IPs are outside them, but DNS timed out: must not be "spoofed"
        self.assertEqual(set(res.values()), {UNVERIFIED})


if __name__ == "__main__":
    unittest.main()
