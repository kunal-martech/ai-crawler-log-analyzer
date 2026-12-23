import gzip
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

import common  # noqa: F401
from crawlerlog.parsers import open_log, parse_line, parse_timestamp

COMBINED = ('203.0.113.7 - - [20/Dec/2026:13:55:36 +0000] "GET /blog/a?x=1 HTTP/1.1" 200 1234 '
            '"https://ref.example/" "Mozilla/5.0 (compatible; GPTBot/1.4)"')


class ParserTests(unittest.TestCase):
    def test_combined(self):
        r = parse_line(COMBINED)
        self.assertEqual(r.ip, "203.0.113.7")
        self.assertEqual((r.method, r.path, r.status, r.bytes), ("GET", "/blog/a", 200, 1234))
        self.assertIn("GPTBot", r.ua)
        self.assertEqual(r.ts.isoformat(), "2026-12-20T13:55:36+00:00")

    def test_keep_query(self):
        self.assertEqual(parse_line(COMBINED, keep_query=True).path, "/blog/a?x=1")

    def test_common_format_has_empty_ua_and_dash_bytes(self):
        r = parse_line('198.51.100.1 - frank [20/Dec/2026:01:02:03 +0530] "GET /x HTTP/1.0" 304 -')
        self.assertEqual(r.ua, "")
        self.assertEqual(r.bytes, 0)
        self.assertEqual(r.status, 304)
        self.assertEqual(r.ts.utcoffset().total_seconds(), 5.5 * 3600)

    def test_escaped_quotes(self):
        r = parse_line('192.0.2.1 - - [20/Dec/2026:01:02:03 +0000] "GET /a\\"b HTTP/1.1" 200 5 "-" "Bot \\"x\\" ClaudeBot/1.0"')
        self.assertEqual(r.path, '/a"b')
        self.assertEqual(r.ua, 'Bot "x" ClaudeBot/1.0')

    def test_ipv6(self):
        r = parse_line('2001:db8::1 - - [20/Dec/2026:01:02:03 +0000] "GET / HTTP/1.1" 200 5 "-" "ua"')
        self.assertEqual(r.ip, "2001:db8::1")

    def test_vhost_prefix(self):
        r = parse_line('example.com:443 192.0.2.5 - - [20/Dec/2026:01:02:03 +0000] "GET /p HTTP/1.1" 200 5 "-" "ua"')
        self.assertEqual((r.ip, r.host, r.path), ("192.0.2.5", "example.com:443", "/p"))

    def test_bad_lines_return_none(self):
        for bad in ("", "garbage", "{not json", "[]", '1.2.3.4 - - [bad] "GET / HTTP/1.1" 200 5', "\x00\x01\x02"):
            self.assertIsNone(parse_line(bad), bad)

    def test_json_cloudflare_rfc3339(self):
        line = json.dumps({"ClientIP": "192.0.2.9", "ClientRequestURI": "/pricing?a=b", "ClientRequestPath": "/pricing",
                           "ClientRequestUserAgent": "ClaudeBot/1.0", "EdgeResponseStatus": 403, "EdgeResponseBytes": 77,
                           "EdgeStartTimestamp": "2026-12-20T13:55:36Z", "ClientRequestMethod": "GET",
                           "ClientRequestHost": "example.com"})
        r = parse_line(line)
        self.assertEqual((r.ip, r.path, r.status, r.bytes, r.method, r.host),
                         ("192.0.2.9", "/pricing", 403, 77, "GET", "example.com"))
        self.assertEqual(r.ts.isoformat(), "2026-12-20T13:55:36+00:00")

    def test_json_timestamp_integers(self):
        base = 1766238936  # 2025-12-20T13:55:36Z
        for v in (base, base * 1000, base * 10 ** 9):
            ts = parse_timestamp(v)
            self.assertEqual(ts.isoformat(), "2025-12-20T13:55:36+00:00", v)
        line = json.dumps({"ClientIP": "192.0.2.9", "ClientRequestURI": "/", "EdgeResponseStatus": 200, "EdgeStartTimestamp": base * 10 ** 9})
        self.assertEqual(parse_line(line).ts.year, 2025)

    def test_json_generic_nginx_style(self):
        line = json.dumps({"remote_addr": "198.51.100.4", "request": "GET /docs/x?y=1 HTTP/1.1", "http_user_agent": "CCBot/2.0",
                           "status": "200", "body_bytes_sent": "10", "time_iso8601": "2026-12-20T15:00:00+02:00"})
        r = parse_line(line)
        self.assertEqual((r.ip, r.method, r.path, r.status, r.bytes, r.ua), ("198.51.100.4", "GET", "/docs/x", 200, 10, "CCBot/2.0"))
        self.assertEqual(r.ts.utcoffset().total_seconds(), 7200)

    def test_json_rejects_hostile_ip_field(self):
        line = json.dumps({"ClientIP": "<script>", "ClientRequestURI": "/", "EdgeResponseStatus": 200, "EdgeStartTimestamp": "2026-12-20T00:00:00Z"})
        self.assertIsNone(parse_line(line))

    def test_forced_format_does_not_cross_parse(self):
        self.assertIsNone(parse_line(COMBINED, fmt="json"))
        self.assertIsNone(parse_line('{"ClientIP":"192.0.2.1"}', fmt="combined"))

    def test_auto_mixed(self):
        j = json.dumps({"ClientIP": "192.0.2.9", "ClientRequestURI": "/", "EdgeResponseStatus": 200, "EdgeStartTimestamp": "2026-12-20T00:00:00Z"})
        self.assertIsNotNone(parse_line(COMBINED, "auto"))
        self.assertIsNotNone(parse_line(j, "auto"))


class RoundThreeTests(unittest.TestCase):
    def test_ipv4_mapped_ipv6_normalised_combined_and_json(self):
        r = parse_line('::ffff:192.0.2.9 - - [20/Dec/2026:01:02:03 +0000] "GET / HTTP/1.1" 200 5 "-" "ua"')
        self.assertEqual(r.ip, "192.0.2.9")
        j = json.dumps({"ClientIP": "::FFFF:198.51.100.7", "ClientRequestURI": "/", "EdgeResponseStatus": 200,
                        "EdgeStartTimestamp": "2026-12-20T00:00:00Z"})
        self.assertEqual(parse_line(j).ip, "198.51.100.7")
        self.assertEqual(parse_line(j.replace("::FFFF:198.51.100.7", "2001:db8::1")).ip, "2001:db8::1")

    def test_mapped_and_plain_ip_count_as_one(self):
        from crawlerlog.aggregate import Aggregator
        from crawlerlog.bots import BotMatcher
        a = Aggregator(BotMatcher())
        for ip in ("192.0.2.9", "::ffff:192.0.2.9"):
            a.add_line('%s - - [20/Dec/2026:01:02:03 +0000] "GET / HTTP/1.1" 200 5 "-" "GPTBot/1.4"' % ip)
        self.assertEqual(len(a.stats["GPTBot"].ips), 1)

    def test_status_must_be_100_to_599(self):
        tpl = '192.0.2.1 - - [20/Dec/2026:01:02:03 +0000] "GET / HTTP/1.1" %s 5 "-" "ua"'
        for bad in ("000", "099", "600", "999", "-"):
            self.assertIsNone(parse_line(tpl % bad), bad)
        self.assertEqual(parse_line(tpl % "599").status, 599)
        j = json.dumps({"ClientIP": "192.0.2.1", "EdgeResponseStatus": 0, "EdgeStartTimestamp": "2026-12-20T00:00:00Z"})
        self.assertIsNone(parse_line(j))

    def test_iter_lines_bom_and_overlong(self):
        from crawlerlog.parsers import iter_lines
        data = b"\xef\xbb\xbfone\n" + b"x" * 300 + b"\nthree\n"
        self.assertEqual(list(iter_lines(io.BytesIO(data), max_line=100)), ["one\n", None, "three\n"])

    def test_overlong_counted_unparsed(self):
        from crawlerlog.aggregate import Aggregator
        from crawlerlog.bots import BotMatcher
        from crawlerlog.parsers import iter_lines
        a = Aggregator(BotMatcher())
        a.consume(iter_lines(io.BytesIO(b"y" * 70000 + b"\n" + COMBINED.encode() + "\n".encode())))
        self.assertEqual((a.lines, a.unparsed, a.parsed), (2, 1, 1))


class OpenLogTests(unittest.TestCase):
    def test_gzip_detected_by_magic_not_extension(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "plain-name.log")
            with open(p, "wb") as f:
                f.write(gzip.compress(b"line1\nline2\n"))
            with open_log(p) as f:
                self.assertEqual(f.read().split(), ["line1", "line2"])

    def test_plain_file_named_gz_still_reads(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.gz")
            with open(p, "wb") as f:
                f.write(b"hello\n")
            with open_log(p) as f:
                self.assertEqual(f.read(), "hello\n")

    def test_invalid_utf8_is_replaced(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.log")
            with open(p, "wb") as f:
                f.write(b"a\xff\xfeb\n")
            with open_log(p) as f:
                self.assertIn("�", f.read())

    def test_stdin_plain_and_gzip(self):
        for payload in (b"x\ny\n", gzip.compress(b"x\ny\n")):
            fake = mock.Mock()
            fake.buffer = io.BytesIO(payload)
            with mock.patch.object(sys, "stdin", fake):
                with open_log("-") as f:
                    self.assertEqual(f.read().split(), ["x", "y"])


if __name__ == "__main__":
    unittest.main()
