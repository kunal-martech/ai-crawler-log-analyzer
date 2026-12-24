"""Command line interface."""
from __future__ import annotations

import argparse
import os
import sys
import zlib
from datetime import date

from . import __version__
from .aggregate import Aggregator
from .bots import PURPOSE_LABELS, PURPOSE_ORDER, BotMatcher
from .generate import write_demo_ranges, write_log
from .parsers import iter_lines, open_binary
from .report import fmt_bytes, fmt_int, write_report
from .verify import DEFAULT_CACHE_DIR, RangeStore, Verifier


def _err(msg):
    sys.stderr.write("error: %s\n" % msg)


def build_parser():
    p = argparse.ArgumentParser(
        prog="ai-crawler-log",
        description="Which AI bots visit your website, what do they read, and are they real? "
                    "Reads web server access logs (Apache/Nginx combined or common, JSON lines, .gz).",
    )
    p.add_argument("--version", action="version", version="%(prog)s " + __version__)
    sub = p.add_subparsers(dest="command")

    a = sub.add_parser("analyze", help="analyze one or more access logs")
    a.add_argument("logs", nargs="+", metavar="LOG", help="log file(s), .gz allowed, '-' for stdin")
    a.add_argument("--format", choices=["auto", "combined", "json"], default="auto")
    a.add_argument("--verify", action="store_true", help="check IPs against vendor-published lists (uses network)")
    a.add_argument("--dns", action="store_true", help="also reverse+forward DNS check for bots whose vendor documents it, used when an IP is not on the published list (implies --verify)")
    a.add_argument("--cache-dir", default=DEFAULT_CACHE_DIR, help="cache for downloaded IP lists (24h TTL)")
    a.add_argument("--ca-file", default=None, help="CA bundle (PEM) for HTTPS downloads, e.g. /etc/ssl/cert.pem")
    a.add_argument("--ranges-dir", default=None,
                   help="demo mode: load IP lists from local files (manifest.json maps URL to file); no downloads")
    a.add_argument("--out-dir", default="./ai-crawler-report")
    a.add_argument("--top", type=int, default=10, help="top pages per bot (default 10)")
    a.add_argument("--keep-query", action="store_true", help="keep query strings in paths")
    a.add_argument("--site", default="", help="site label for the report title")
    a.add_argument("--quiet", action="store_true")

    g = sub.add_parser("generate", help="write a synthetic sample log (site example.com, documentation IPs only)")
    g.add_argument("--out", required=True)
    g.add_argument("--lines", type=int, default=20000)
    g.add_argument("--days", type=int, default=14)
    g.add_argument("--seed", type=int, default=42)
    g.add_argument("--gzip", action="store_true")
    g.add_argument("--format", choices=["combined", "json"], default="combined")
    g.add_argument("--end-date", default=None, help="YYYY-MM-DD (default: today, UTC)")
    g.add_argument("--write-ranges", default=None, metavar="DIR",
                   help="also write the made-up demo vendor IP lists to DIR (for analyze --ranges-dir)")

    sub.add_parser("bots", help="print the bot catalogue")
    return p


def cmd_bots(out=None):
    out = out or sys.stdout
    m = BotMatcher()
    rows = [("Bot", "Vendor", "Purpose", "Verification", "Source")]
    for purpose in PURPOSE_ORDER:
        for b in m.bots:
            if b.purpose != purpose:
                continue
            how = []
            if b.ip_ranges:
                how.append("IP list")
            if b.rdns_suffixes:
                how.append("DNS")
            rows.append((b.name, b.vendor, PURPOSE_LABELS.get(b.purpose, b.purpose),
                         "+".join(how) or "none (unverifiable)", b.source or "no official source found"))
    for t in m.robots_tokens:
        rows.append((t.name, t.vendor, "robots.txt token only", "never in logs", t.source or ""))
    widths = [max(len(r[i]) for r in rows) for i in range(4)]
    for r in rows:
        out.write("  ".join(r[i].ljust(widths[i]) for i in range(4)) + "  " + r[4] + "\n")
    return 0


def cmd_generate(args):
    end = None
    if args.end_date:
        try:
            end = date.fromisoformat(args.end_date)
        except ValueError:
            _err("--end-date must be YYYY-MM-DD")
            return 2
    if args.lines < 1 or args.days < 1:
        _err("--lines and --days must be at least 1")
        return 2
    try:
        n = write_log(args.out, args.lines, args.days, args.seed, args.format, end, args.gzip)
        extra = []
        if args.write_ranges:
            extra = write_demo_ranges(args.write_ranges)
    except OSError as e:
        _err(str(e))
        return 2
    print("wrote %s lines to %s" % (fmt_int(n), args.out))
    if extra:
        print("wrote %d demo range files to %s" % (len(extra), args.write_ranges))
    return 0


def cmd_analyze(args):
    for path in args.logs:
        if path != "-" and not os.path.isfile(path):
            _err("log file not found: %s" % path)
            return 2
    if args.top < 1:
        _err("--top must be at least 1")
        return 2
    if args.ranges_dir and not os.path.isfile(os.path.join(args.ranges_dir, "manifest.json")):
        _err("--ranges-dir needs a manifest.json: %s" % args.ranges_dir)
        return 2
    matcher = BotMatcher()
    verify_on = bool(args.verify or args.dns or args.ranges_dir)
    store = None
    if verify_on:
        store = RangeStore(cache_dir=args.cache_dir, ranges_dir=args.ranges_dir, ca_file=args.ca_file)
    verifier = Verifier(enabled=verify_on, store=store, dns=args.dns)
    agg = Aggregator(matcher, fmt=args.format, keep_query=args.keep_query)

    def progress(n):
        if not args.quiet:
            sys.stderr.write("... %s lines\n" % fmt_int(n))

    input_warnings = []
    for path in args.logs:
        try:
            f = open_binary(path)
        except OSError as e:
            _err("cannot open %s: %s" % (path, e))
            return 2
        try:
            agg.consume(iter_lines(f), progress)
        except (OSError, EOFError, zlib.error) as e:
            name = os.path.basename(path) if path != "-" else "stdin"
            msg = ("%s ended early or is corrupt (%s). Lines read before the problem were kept; "
                   "the rest of this file is missing from the report." % (name, e))
            sys.stderr.write("warning: %s\n" % msg)
            input_warnings.append(msg)
        finally:
            if path != "-":
                f.close()
    result = agg.summarize(verifier, top=args.top, site=args.site,
                           files=[os.path.basename(p) if p != "-" else "stdin" for p in args.logs],
                           demo=bool(args.ranges_dir), version=__version__,
                           input_warnings=input_warnings)
    try:
        paths = write_report(result, args.out_dir, args.top)
    except OSError as e:
        _err("cannot write report: %s" % e)
        return 2
    if not args.quiet:
        p = result["parse"]
        print("Read %s lines (%s unparsed): %s bot visits, %s other requests."
              % (fmt_int(p["lines"]), fmt_int(p["unparsed"]), fmt_int(p["bot_lines"]), fmt_int(p["other_lines"])))
        for b in result["bots"]:
            print("  %-22s %9s visits  %9s  blocked %5s%%  spoofed %s"
                  % (b["name"], fmt_int(b["hits"]), fmt_bytes(b["bytes"]), b["blocked_pct"], fmt_int(b["spoofed_hits"])))
        print("Report written to:")
        for name in ("report.md", "report.html"):
            print("  " + paths[name])
        print("  CSV files in " + args.out_dir)
    return 0


def main(argv=None):
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code not in (0, None) else 0
    if args.command == "analyze":
        return cmd_analyze(args)
    if args.command == "generate":
        return cmd_generate(args)
    if args.command == "bots":
        return cmd_bots()
    parser.print_help(sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
