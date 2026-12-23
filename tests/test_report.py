import csv
import io
import json
import os
import re
import tempfile
import unittest

import common  # noqa: F401
from crawlerlog.aggregate import Aggregator
from crawlerlog.bots import BotMatcher
from crawlerlog.report import (build_html, build_markdown, csv_safe, fmt_bytes, md_cell, write_report)
from crawlerlog.verify import Verifier

M = BotMatcher()


def line(ip, path, status, ua, size=100):
    return '%s - - [20/Dec/2026:01:02:03 +0000] "GET %s HTTP/1.1" %d %d "-" "%s"' % (ip, path, status, size, ua)


def analyze(lines, top=10):
    agg = Aggregator(M)
    for ln in lines:
        agg.add_line(ln)
    return agg.summarize(Verifier(enabled=False), top=top, site="t.example", files=["x.log"], version="0")


class ReportTests(unittest.TestCase):
    def test_blocked_pct_math(self):
        ua = "ClaudeBot/1.0"
        lines = [line("192.0.2.1", "/a", 403, ua)] * 3 + [line("192.0.2.1", "/a", 429, ua)] + \
                [line("192.0.2.1", "/a", 200, ua)] * 14 + [line("192.0.2.1", "/a", 503, ua)] * 2
        b = analyze(lines)["bots"][0]
        self.assertEqual(b["hits"], 20)
        self.assertEqual(b["blocked_pct"], 20.0)
        self.assertEqual(b["error_5xx_pct"], 10.0)

    def test_robots_txt_hits_and_totals(self):
        r = analyze([line("192.0.2.1", "/robots.txt", 200, "GPTBot/1.4"), line("192.0.2.2", "/", 200, "Mozilla/5.0 Chrome")])
        self.assertEqual(r["bots"][0]["robots_txt_hits"], 1)
        self.assertEqual((r["parse"]["bot_lines"], r["parse"]["other_lines"], r["parse"]["lines"]), (1, 1, 2))

    def test_csv_formula_guard(self):
        for bad in ("=1+1", "+cmd", "-1", "@SUM(A1)", "\tx", "\rx"):
            self.assertTrue(csv_safe(bad).startswith("'"), bad)
        self.assertEqual(csv_safe("/normal"), "/normal")
        self.assertEqual(csv_safe(5), 5)

    def test_csv_files_guard_attacker_paths(self):
        r = analyze([line("192.0.2.1", "/=HYPERLINK(1)", 200, "GPTBot/1.4")])
        with tempfile.TemporaryDirectory() as d:
            write_report(r, d)
            with open(os.path.join(d, "top_pages.csv"), newline="") as f:
                rows = list(csv.reader(f))
            self.assertEqual(rows[0], ["bot", "path", "hits"])
            self.assertEqual(rows[1][1], "/=HYPERLINK(1)")  # starts with "/", safe
        r = analyze(['192.0.2.1 - - [20/Dec/2026:01:02:03 +0000] "GET =cmd HTTP/1.1" 200 5 "-" "GPTBot/1.4"'])
        with tempfile.TemporaryDirectory() as d:
            write_report(r, d)
            with open(os.path.join(d, "top_pages.csv"), newline="") as f:
                self.assertEqual(list(csv.reader(f))[1][1], "'=cmd")

    def test_all_outputs_written(self):
        r = analyze([line("192.0.2.1", "/", 200, "GPTBot/1.4")])
        with tempfile.TemporaryDirectory() as d:
            write_report(r, d)
            self.assertEqual(sorted(os.listdir(d)), sorted(
                ["report.md", "report.html", "daily.csv", "top_pages.csv", "status.csv", "bots.csv", "spoofed_ips.csv"]))

    def test_md_pipe_and_newline_escaping(self):
        self.assertEqual(md_cell("a|b\nc"), "a\\|b c")
        r = analyze([line("192.0.2.1", "/a|b", 200, "GPTBot/1.4")])
        md = build_markdown(r)
        self.assertIn("`/a\\|b`", md)

    def test_html_is_self_contained_and_safe(self):
        r = analyze([line("192.0.2.1", "/</script><img/src=x/onerror=alert(1)>", 200, "GPTBot/1.4")])
        h = build_html(r)
        self.assertNotIn("innerHTML", h)
        self.assertNotIn("outerHTML", h)
        self.assertNotIn("document.write", h)
        self.assertIsNone(re.search(r"""(src|href)\s*=\s*["']?\s*(https?:)?//""", h, re.I))
        self.assertIsNone(re.search(r"\son[a-z]+\s*=", re.sub(r'<script type="application/json".*?</script>', "", h, flags=re.S)))
        self.assertIn("Content-Security-Policy", h)
        self.assertIn("default-src 'none'", h)
        self.assertIn("<noscript>", h)
        self.assertEqual(h.count("</script>"), 2)  # data block + code block only
        m = re.search(r'<script type="application/json" id="data">(.*?)</script>', h, re.S)
        data = json.loads(m.group(1))
        self.assertEqual(data["bots"][0]["top_pages"][0][0], "/</script><img/src=x/onerror=alert(1)>")

    def test_demo_note_only_in_demo_mode(self):
        r = analyze([line("192.0.2.1", "/", 200, "GPTBot/1.4")])
        self.assertNotIn("Demo mode", build_markdown(r))
        r["verification"]["demo"] = True
        self.assertIn("Demo mode: IP lists loaded from local files", build_markdown(r))

    def test_fmt_bytes(self):
        self.assertEqual(fmt_bytes(512), "512 B")
        self.assertEqual(fmt_bytes(1536), "1.5 KB")
        self.assertEqual(fmt_bytes(5 * 1024 ** 3), "5.0 GB")

    def test_headline_mentions_blocking(self):
        r = analyze([line("192.0.2.1", "/", 403, "Bytespider")] * 9 + [line("192.0.2.1", "/", 200, "Bytespider")])
        md = build_markdown(r)
        self.assertIn("Bytespider (ByteDance) visited 10 times; 90.0% of requests got 403/429, so it is mostly being blocked", md)

    def test_path_cap_uses_other_bucket(self):
        agg = Aggregator(M, max_paths=3)
        for i in range(10):
            agg.add_line(line("192.0.2.1", "/p%d" % i, 200, "GPTBot/1.4"))
        b = agg.summarize(Verifier(enabled=False))["bots"][0]
        self.assertEqual(b["distinct_paths"], 3)
        self.assertEqual(b["other_paths_hits"], 7)


if __name__ == "__main__":
    unittest.main()
