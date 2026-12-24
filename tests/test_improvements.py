import gzip
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

import common  # noqa: F401
from crawlerlog.aggregate import Aggregator
from crawlerlog.bots import BotMatcher
from crawlerlog.cdn import cdn_warning, is_cdn_ip
from crawlerlog.cli import main
from crawlerlog.generate import BOT_UAS, PROFILE
from crawlerlog.report import build_html, build_markdown
from crawlerlog.verify import RangeStore, Verifier

LIST = json.dumps({"creationTime": "2026-01-01T00:00:00", "prefixes": [{"ipv4Prefix": "198.51.100.0/28"}]})
M = BotMatcher()
GPT_UA = "Mozilla/5.0 (compatible; GPTBot/1.4; +https://openai.com/gptbot)"


def line(ip, ua=GPT_UA, day="20/Dec/2026"):
    return '%s - - [%s:10:00:00 +0000] "GET /a HTTP/1.1" 200 100 "-" "%s"' % (ip, day, ua)


def summarize(ips, fetch=None, cache_dir=None, now=None):
    agg = Aggregator(M)
    for ip in ips:
        agg.add_line(line(ip))
    store = RangeStore(cache_dir=cache_dir or tempfile.mkdtemp(), fetch=fetch or (lambda u: LIST),
                       warn=lambda m: None, now=now)
    return agg.summarize(Verifier(enabled=True, store=store), version="t")


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class CdnTests(unittest.TestCase):
    def test_cloudflare_ranges(self):
        self.assertTrue(is_cdn_ip("104.16.1.1"))
        self.assertTrue(is_cdn_ip("2606:4700::1"))
        self.assertFalse(is_cdn_ip("203.0.113.9"))
        self.assertFalse(is_cdn_ip("nonsense"))

    def test_banner_when_cdn_ips_fail_verification(self):
        ips = ["104.16.0.%d" % (i % 50 + 1) for i in range(60)]
        r = summarize(ips)
        self.assertIn("behind a CDN/proxy; configure real-IP logging", r["cdn_warning"])
        self.assertIn("Cloudflare", r["cdn_warning"])
        self.assertIn("CDN/proxy", build_markdown(r))
        self.assertIn("CDN\\/proxy".replace("\\/", "/"), build_html(r))

    def test_banner_when_few_non_vendor_ips_fail(self):
        r = summarize(["203.0.113.1"] * 40 + ["203.0.113.2"] * 40)
        self.assertIn("2 IP address", r["cdn_warning"])

    def test_no_banner_for_many_scattered_fakes(self):
        r = summarize(["203.0.113.%d" % i for i in range(1, 60)])
        self.assertIsNone(r["cdn_warning"])

    def test_no_banner_when_most_are_verified(self):
        r = summarize(["198.51.100.%d" % (i % 14 + 1) for i in range(80)] + ["104.16.0.1"] * 10)
        self.assertIsNone(r["cdn_warning"])

    def test_no_banner_on_tiny_data_or_without_verification(self):
        self.assertIsNone(cdn_warning(5, 0, {"104.16.0.1": 5}))
        agg = Aggregator(M)
        for _ in range(50):
            agg.add_line(line("104.16.0.1"))
        self.assertIsNone(agg.summarize(Verifier(enabled=False))["cdn_warning"])


class ListBannerTests(unittest.TestCase):
    def _fail(self, url):
        raise OSError("offline")

    def test_banner_when_no_list_and_no_cache(self):
        r = summarize(["198.51.100.1"] * 3, fetch=self._fail)
        md = build_markdown(r)
        self.assertIn("could not be downloaded", md)
        self.assertIn("could not be downloaded", build_html(r))

    def test_banner_with_stale_cache_date(self):
        cache = tempfile.mkdtemp()
        summarize(["198.51.100.1"], cache_dir=cache)
        path = [os.path.join(cache, n) for n in os.listdir(cache)][0]
        os.utime(path, (1700000000, 1700000000))  # 2023-11-14
        r = summarize(["198.51.100.1"], fetch=self._fail, cache_dir=cache)
        md = build_markdown(r)
        self.assertIn("older cached copy was used (cached on 2023-11-14)", md)

    def test_no_banner_when_downloads_work(self):
        self.assertNotIn("Warning", build_markdown(summarize(["198.51.100.1"])))


class CacheDateTests(unittest.TestCase):
    def test_future_mtime_is_stale(self):
        cache = tempfile.mkdtemp()
        s1 = RangeStore(cache_dir=cache, fetch=lambda u: LIST, warn=lambda m: None, now=lambda: 1000000.0)
        s1.get("https://x.test/a.json")
        path = s1._cache_path("https://x.test/a.json")
        os.utime(path, (2000000, 2000000))  # modified "after" now
        calls = []

        def fetch(u):
            calls.append(u)
            return LIST
        s2 = RangeStore(cache_dir=cache, fetch=fetch, warn=lambda m: None, now=lambda: 1000100.0)
        s2.get("https://x.test/a.json")
        self.assertEqual(calls, ["https://x.test/a.json"])  # refetched, cache not trusted
        self.assertEqual(s2.sources[0]["origin"], "download")

    def test_future_mtime_with_failed_download_reported_stale(self):
        cache = tempfile.mkdtemp()
        s1 = RangeStore(cache_dir=cache, fetch=lambda u: LIST, warn=lambda m: None, now=lambda: 1000000.0)
        s1.get("https://x.test/a.json")
        os.utime(s1._cache_path("https://x.test/a.json"), (2000000, 2000000))

        def bad(u):
            raise OSError("offline")
        s2 = RangeStore(cache_dir=cache, fetch=bad, warn=lambda m: None, now=lambda: 1000100.0)
        s2.get("https://x.test/a.json")
        self.assertEqual(s2.sources[0]["origin"], "stale cache")


class TruncatedGzTests(unittest.TestCase):
    def test_truncated_gz_keeps_lines_and_reports(self):
        with tempfile.TemporaryDirectory() as d:
            text = "".join(line("192.0.2.%d" % (i % 200 + 1)) + "\n" for i in range(20000)).encode()
            import random
            rnd = random.Random(1)
            noisy = bytes(rnd.getrandbits(8) for _ in range(300000))  # incompressible tail
            raw = gzip.compress(text + noisy)
            path = os.path.join(d, "cut.log.gz")
            with open(path, "wb") as f:
                f.write(raw[: len(raw) * 3 // 4])
            out = os.path.join(d, "rep")
            code, stdout, stderr = run(["analyze", path, "--out-dir", out, "--quiet"])
            self.assertEqual(code, 0, stderr)
            self.assertIn("warning", stderr)
            with open(os.path.join(out, "report.md")) as f:
                md = f.read()
            self.assertIn("ended early or is corrupt", md)
            self.assertIn("cut.log.gz", md)
            self.assertTrue(os.path.exists(os.path.join(out, "report.html")))
            self.assertRegex(md, r"Lines read \| (?!0 )\d")

    def test_corrupt_header_still_reports(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "bad.gz")
            with open(path, "wb") as f:
                f.write(b"\x1f\x8b\x08\x00garbage-garbage-garbage")
            out = os.path.join(d, "rep")
            code, _, stderr = run(["analyze", path, "--out-dir", out, "--quiet"])
            self.assertEqual(code, 0, stderr)
            self.assertTrue(os.path.exists(os.path.join(out, "report.md")))


class NewBotTests(unittest.TestCase):
    CASES = {
        "FacebookExternalHit": "facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)",
        "Meta-ExternalAds": "meta-externalads/1.1 (+https://developers.facebook.com/docs/sharing/webmasters/web-crawlers/)",
        "GoogleOther": "Mozilla/5.0 (Linux; Android 6.0.1) (compatible; GoogleOther)",
        "Google-CloudVertexBot": "Mozilla/5.0 (compatible; Google-CloudVertexBot) Chrome/126.0 Safari/537.36",
    }

    def test_matching_and_generator(self):
        for name, ua in self.CASES.items():
            self.assertEqual(M.match(ua).name, name)
            self.assertIn(name, BOT_UAS)
            self.assertIn(name, PROFILE)

    def test_googlebot_not_confused(self):
        self.assertEqual(M.match("Mozilla/5.0 (compatible; Googlebot/2.1)").name, "Googlebot")

    def test_verification_methods(self):
        self.assertFalse(M.by_name["FacebookExternalHit"].has_verification_method)
        self.assertFalse(M.by_name["Meta-ExternalAds"].has_verification_method)
        self.assertTrue(M.by_name["GoogleOther"].ip_ranges)
        self.assertTrue(M.by_name["Google-CloudVertexBot"].ip_ranges)


if __name__ == "__main__":
    unittest.main()
