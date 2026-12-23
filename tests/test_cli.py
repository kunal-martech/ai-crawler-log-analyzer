import gzip
import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from unittest import mock

import common
from crawlerlog.cli import main
from crawlerlog.generate import generate_lines, write_demo_ranges, write_log


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class CliTests(unittest.TestCase):
    def test_end_to_end_with_demo_ranges(self):
        with tempfile.TemporaryDirectory() as d:
            log = os.path.join(d, "a.log.gz")
            ranges = os.path.join(d, "ranges")
            self.assertEqual(run(["generate", "--out", log, "--lines", "3000", "--gzip", "--end-date", "2026-12-20",
                                  "--write-ranges", ranges])[0], 0)
            with open(log, "rb") as f:
                self.assertEqual(f.read(2), b"\x1f\x8b")
            out = os.path.join(d, "rep")
            with mock.patch("urllib.request.urlopen", side_effect=AssertionError("network used")):
                code, stdout, stderr = run(["analyze", log, "--ranges-dir", ranges, "--out-dir", out, "--site", "example.com"])
            self.assertEqual(code, 0, stderr)
            self.assertIn("report.md", stdout)
            with open(os.path.join(out, "report.md")) as f:
                md = f.read()
            self.assertIn("Demo mode: IP lists loaded from local files", md)
            self.assertIn("GPTBot", md)
            self.assertIn("Google-Extended", md)
            self.assertIn("spoofed", md.lower())
            self.assertTrue(os.path.getsize(os.path.join(out, "report.html")) > 1000)

    def test_missing_file_exit_2(self):
        code, _, err = run(["analyze", "/nonexistent/file.log"])
        self.assertEqual(code, 2)
        self.assertIn("not found", err)

    def test_usage_error_exit_2(self):
        self.assertEqual(run([])[0], 2)
        self.assertEqual(run(["analyze"])[0], 2)

    def test_bots_command(self):
        code, out, _ = run(["bots"])
        self.assertEqual(code, 0)
        self.assertIn("GPTBot", out)
        self.assertIn("unverifiable", out)

    def test_stdin_input(self):
        fake = mock.Mock()
        fake.buffer = io.BytesIO(("\n".join(generate_lines(300, 2, 1, "combined", date(2026, 12, 20))) + "\n").encode())
        with tempfile.TemporaryDirectory() as d, mock.patch.object(sys, "stdin", fake):
            code, out, err = run(["analyze", "-", "--out-dir", d, "--quiet"])
            self.assertEqual(code, 0, err)
            self.assertTrue(os.path.exists(os.path.join(d, "bots.csv")))

    def test_module_entrypoint(self):
        env = dict(os.environ, PYTHONPATH=common.ROOT)
        p = subprocess.run([sys.executable, "-m", "crawlerlog", "bots"], capture_output=True, text=True, env=env)
        self.assertEqual(p.returncode, 0)
        self.assertIn("ClaudeBot", p.stdout)

    def test_bad_end_date(self):
        self.assertEqual(run(["generate", "--out", "x", "--end-date", "nope"])[0], 2)


class GeneratorTests(unittest.TestCase):
    def test_deterministic_bytes_including_gzip(self):
        with tempfile.TemporaryDirectory() as d:
            for fmt in ("combined", "json"):
                for name in ("a.log", "b.log.gz"):
                    p1, p2 = os.path.join(d, "1" + name), os.path.join(d, "2" + name)
                    write_log(p1, 500, 3, 7, fmt, date(2026, 12, 20))
                    write_log(p2, 500, 3, 7, fmt, date(2026, 12, 20))
                    with open(p1, "rb") as f1, open(p2, "rb") as f2:
                        self.assertEqual(f1.read(), f2.read())
            write_log(os.path.join(d, "c.log"), 500, 3, 8, "combined", date(2026, 12, 20))
            with open(os.path.join(d, "1a.log"), "rb") as f1, open(os.path.join(d, "c.log"), "rb") as f2:
                self.assertNotEqual(f1.read(), f2.read())

    def test_only_documentation_ips(self):
        import ipaddress
        nets = [ipaddress.ip_network(n) for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24", "2001:db8::/32")]
        from crawlerlog.parsers import parse_line
        n = 0
        for ln in generate_lines(3000, 3, 42, "combined", date(2026, 12, 20)):
            r = parse_line(ln)
            if r is None:
                continue
            n += 1
            ip = ipaddress.ip_address(r.ip)
            self.assertTrue(any(ip in net for net in nets), r.ip)
        self.assertGreater(n, 2900)

    def test_demo_ranges_cover_every_url(self):
        from crawlerlog.bots import load_bots_data
        with tempfile.TemporaryDirectory() as d:
            write_demo_ranges(d)
            import json
            with open(os.path.join(d, "manifest.json")) as fh:
                m = json.load(fh)
            for b in load_bots_data()["bots"]:
                for u in b["verify"]["ip_ranges"]:
                    self.assertIn(u, m)
                    self.assertTrue(os.path.exists(os.path.join(d, m[u])))


if __name__ == "__main__":
    unittest.main()
