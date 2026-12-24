"""Report writers: Markdown, self-contained HTML, CSV."""
from __future__ import annotations

import csv
import html
import json
import os

DEMO_NOTE = (
    "Demo mode: IP lists loaded from local files. The lists and every IP address in this "
    "report are made up (documentation address ranges), so verified/spoofed results only "
    "show how the report works. They say nothing about real crawlers."
)
CSV_DANGEROUS = ("=", "+", "-", "@", "\t", "\r")


# ---------------------------------------------------------------- helpers

def fmt_int(n):
    return "{:,}".format(int(n))


def fmt_bytes(n):
    n = float(n)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return ("%d %s" % (n, unit)) if unit == "B" else ("%.1f %s" % (n, unit))
        n /= 1024.0
    return "%.1f TB" % n


def csv_safe(v):
    if isinstance(v, str) and v and v[0] in CSV_DANGEROUS:
        return "'" + v
    return v


def md_cell(v):
    s = str(v).replace("\\", "\\\\").replace("|", "\\|").replace("<", "&lt;").replace(">", "&gt;")
    return s.replace("\r", " ").replace("\n", " ")


def md_code(v):
    s = str(v).replace("`", "'").replace("|", "\\|").replace("\r", " ").replace("\n", " ")
    return "`" + s + "`"


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


# ---------------------------------------------------------------- narrative

def headline(b, verification_on):
    name = "%s (%s)" % (b["name"], b["vendor"])
    if b["robots_only"]:
        return ("%s appeared %s times in your logs. It is a robots.txt token only and never sends "
                "that user agent, so every one of those visits is fake." % (b["name"], fmt_int(b["hits"])))
    s = "%s visited %s times" % (name, fmt_int(b["hits"]))
    bp = b["blocked_pct"]
    if b["blocked_hits"] and bp >= 50:
        s += "; %s%% of requests got 403/429, so it is mostly being blocked" % bp
    elif b["blocked_hits"] and bp >= 10:
        s += "; %s%% of requests got 403/429, so it is partly being blocked" % bp
    elif b["blocked_hits"]:
        s += "; %s%% of requests got 403/429" % bp
    else:
        s += "; none of its requests got 403/429"
    s += "."
    if b["error_5xx_hits"]:
        s += " %s%% of its requests got a 5xx server error." % b["error_5xx_pct"]
    if verification_on and b["spoofed_hits"]:
        pct = round(100.0 * b["spoofed_hits"] / b["hits"], 1)
        s += (" %s of those visits (%s%%) came from IP addresses not on %s's published list, "
              "so they are probably fake." % (fmt_int(b["spoofed_hits"]), pct, b["vendor"]))
    elif verification_on and b["verified_hits"] == b["hits"]:
        s += " All visits came from IP addresses on the vendor's published list."
    elif b["unverifiable_hits"] == b["hits"]:
        s += (" No official vendor documentation or IP list was found, so these visits cannot be checked."
              if not b.get("source") else
              " This vendor publishes no IP list, so these visits cannot be checked.")
    return s


def list_banners(result):
    """Banner texts for IP-list download problems (failed download, or a stale cached list)."""
    ver = result["verification"]
    if not ver["enabled"] or ver["demo"]:
        return []
    out = []
    failed = [s["url"] for s in ver["sources"] if s["origin"] == "unavailable"]
    stale = [s for s in ver["sources"] if s["origin"] == "stale cache"]
    if failed:
        out.append("Vendor IP lists could not be downloaded for %d list(s) (%s) and no cached copy existed. "
                   "Visits to those bots are shown as not verified."
                   % (len(failed), ", ".join(failed)))
    if stale:
        dates = sorted((s["fetched_at"] or "unknown")[:10] for s in stale)
        out.append("The download of %d vendor IP list(s) failed, so an older cached copy was used (cached on %s). "
                   "Results may be out of date." % (len(stale), dates[0] if dates[0] == dates[-1] else "%s to %s" % (dates[0], dates[-1])))
    return out


def all_banners(result):
    b = []
    for w in result.get("input_warnings") or []:
        b.append(w)
    b.extend(list_banners(result))
    if result.get("cdn_warning"):
        b.append(result["cdn_warning"])
    return b


def enrich(result):
    """Add narrative fields (shared by Markdown and HTML)."""
    v_on = result["verification"]["enabled"]
    p = result["parse"]
    ai = [b for b in result["bots"] if b["purpose"] != "search_engine" and not b["robots_only"]]
    ai_hits = sum(b["hits"] for b in ai)
    bot_hits = sum(b["hits"] for b in result["bots"])
    overall = []
    if p["parsed"]:
        overall.append(
            "%s of %s requests (%s%%) came from bots in the catalogue; %s of them (%s%%) from AI bots."
            % (fmt_int(bot_hits), fmt_int(p["parsed"]), round(100.0 * bot_hits / p["parsed"], 2),
               fmt_int(ai_hits), round(100.0 * ai_hits / p["parsed"], 2)))
    else:
        overall.append("No log lines could be parsed.")
    spoofed = sum(b["spoofed_hits"] for b in result["bots"])
    if v_on and bot_hits:
        overall.append("%s bot visits (%s%%) came from IPs that failed verification (likely fake)."
                       % (fmt_int(spoofed), round(100.0 * spoofed / bot_hits, 1)))
        cts = sorted(x["creationTime"][:10] for x in result["verification"]["sources"] if x.get("creationTime"))
        when = "unknown" if not cts else (cts[0] if cts[0] == cts[-1] else "%s to %s, see Verification sources" % (cts[0], cts[-1]))
        overall.append("Vendor lists change; a fresh IP may be missing from an older list, so treat 'spoofed' as "
                       "'not confirmed by the vendor list dated %s'." % when)
    elif not v_on:
        overall.append("IP ownership was not checked, so any visit could be fake. Re-run with --verify to compare IPs with vendor lists.")
    blocked = sum(b["blocked_hits"] for b in ai)
    if ai_hits:
        overall.append("%s%% of AI bot requests got 403/429 (blocked or rate limited)." % round(100.0 * blocked / ai_hits, 1))
    result = dict(result)
    result["overall"] = overall
    result["banners"] = all_banners(result)
    result["headlines"] = [headline(b, v_on) for b in result["bots"]]
    return result


# ---------------------------------------------------------------- markdown

def build_markdown(result, top=None):
    r = enrich(result)
    top = top or r.get("top", 10)
    p = r["parse"]
    ver = r["verification"]
    L = []
    title = "AI crawler report" + (" for %s" % md_cell(r["site"]) if r["site"] else "")
    L.append("# " + title)
    L.append("")
    L.append("Generated %s by ai-crawler-log-analyzer %s. All times are UTC." % (r["generated_at"], r["version"]))
    L.append("")
    if ver["demo"]:
        L.append("> **" + DEMO_NOTE + "**")
        L.append("")
    for bn in r["banners"]:
        L.append("> **Warning: " + md_cell(bn) + "**")
        L.append("")
    L.append("## Summary")
    L.append("")
    for s in r["overall"]:
        L.append("- " + md_cell(s))
    L.append("")
    if r["headlines"]:
        L.append("### Bot by bot")
        L.append("")
        for s in r["headlines"]:
            L.append("- " + md_cell(s))
        L.append("")

    L.append("## Who is visiting")
    L.append("")
    L.append("Visits are claimed by the user-agent text. \"Verified\" means the IP is on the vendor's published list "
             "(or passes reverse + forward DNS). \"Not verified\" = unverified + unverifiable (no list, or checking was off).")
    L.append("")
    for purpose in r["purpose_order"]:
        group = [b for b in r["bots"] if b["purpose"] == purpose]
        if not group:
            continue
        L.append("### " + md_cell(r["purpose_labels"].get(purpose, purpose)))
        L.append("")
        L.append(md_cell(_purpose_blurb(purpose)))
        L.append("")
        rows = []
        for b in group:
            rows.append([
                md_cell(b["name"]), md_cell(b["vendor"]), fmt_int(b["hits"]), fmt_bytes(b["bytes"]),
                fmt_int(b["unique_ips"]), fmt_int(b["verified_hits"]), fmt_int(b["spoofed_hits"]),
                fmt_int(b["unverified_hits"] + b["unverifiable_hits"]),
                "%s%%" % b["blocked_pct"], "%s%%" % b["error_5xx_pct"],
            ])
        L.append(md_table(["Bot", "Vendor", "Visits", "Data served", "IPs", "Verified", "Spoofed", "Not verified",
                           "403/429", "5xx"], rows))
        L.append("")
    if not r["bots"]:
        L.append("No known bots found in these logs.")
        L.append("")

    # visits per day
    days = sorted({d for b in r["bots"] for d in b["by_day"]})
    L.append("## Visits per bot per day")
    L.append("")
    if days:
        shown = days[-31:]
        names = [b["name"] for b in r["bots"]]
        if len(days) > len(shown):
            L.append("Showing the last %d of %d days. Full data: daily.csv." % (len(shown), len(days)))
            L.append("")
        rows = []
        for d in shown:
            row = [d] + [fmt_int(b["by_day"].get(d, 0)) if d in b["by_day"] else "" for b in r["bots"]]
            rows.append(row)
        L.append(md_table(["Date"] + [md_cell(n) for n in names], rows))
    else:
        L.append("No data.")
    L.append("")

    L.append("## Top pages per bot")
    L.append("")
    L.append("Top %d paths each (query strings removed unless --keep-query was used)." % top)
    L.append("")
    for b in r["bots"]:
        L.append("### " + md_cell(b["name"]))
        L.append("")
        rows = [[md_code(pg), fmt_int(c)] for pg, c in b["top_pages"][:top]]
        L.append(md_table(["Path", "Visits"], rows))
        if b["other_paths_hits"]:
            L.append("")
            L.append("%s visits went to paths beyond the %s-path limit and are not listed." % (
                fmt_int(b["other_paths_hits"]), fmt_int(b["distinct_paths"])))
        L.append("")

    L.append("## HTTP status codes")
    L.append("")
    codes = sorted({int(c) for b in r["bots"] for c in b["status"]})
    if codes:
        rows = []
        for b in r["bots"]:
            rows.append([md_cell(b["name"])] + [fmt_int(b["status"].get(str(c), 0)) if str(c) in b["status"] else "" for c in codes])
        L.append(md_table(["Bot"] + [str(c) for c in codes], rows))
        L.append("")
        L.append("403 and 429 mean your server or CDN refused or rate-limited the request. 5xx are server errors.")
    L.append("")

    L.append("## Data served (bytes)")
    L.append("")
    L.append(md_table(["Bot", "Bytes sent", "Average per visit"],
                      [[md_cell(b["name"]), fmt_bytes(b["bytes"]), fmt_bytes(b["bytes"] / b["hits"] if b["hits"] else 0)]
                       for b in r["bots"]]))
    L.append("")

    L.append("## Spoofed visits")
    L.append("")
    sp = [b for b in r["bots"] if b["spoofed_hits"]]
    if not ver["enabled"] and not sp:
        L.append("IP ownership was not checked. Run with --verify to find fake bots.")
    elif not sp:
        L.append("No spoofed visits found.")
    else:
        L.append("These visits claim to be a bot, but the IP is not in the vendor's published list "
                 "(or, for robots.txt-only tokens, the vendor says that user agent never exists).")
        L.append("")
        rows = []
        for b in sp:
            rows.append([md_cell(b["name"]), fmt_int(b["spoofed_hits"]),
                         "%s%%" % round(100.0 * b["spoofed_hits"] / b["hits"], 1),
                         fmt_int(b["spoofed_ips"]),
                         ", ".join(md_code("%s (%s)" % (ip, fmt_int(c))) for ip, c in b["top_spoofing_ips"][:3]) or "n/a"])
        L.append(md_table(["Claimed bot", "Spoofed visits", "Share of its visits", "Spoofing IPs", "Top IPs (visits)"], rows))
        L.append("")
        L.append("Full list: spoofed_ips.csv (%s IPs)." % fmt_int(r["spoofed_ips_total"]))
    L.append("")

    L.append("## robots.txt fetches")
    L.append("")
    rb = [b for b in r["bots"] if not b["robots_only"]]
    L.append(md_table(["Bot", "robots.txt fetches", "Total visits"],
                      [[md_cell(b["name"]), fmt_int(b["robots_txt_hits"]), fmt_int(b["hits"])] for b in rb]))
    L.append("")
    L.append("A bot with many visits and zero robots.txt fetches may not be reading your rules. "
             "Some user-triggered fetchers skip robots.txt by design.")
    L.append("")

    L.append("## Robots tokens that never appear in logs")
    L.append("")
    for t in r["robots_tokens"]:
        extra = (" **%s log lines claimed this name; they are fake.**" % fmt_int(t["seen_hits"])) if t["seen_hits"] else " Not seen in these logs, as expected."
        L.append("- **%s** (%s): %s%s" % (md_cell(t["name"]), md_cell(t["vendor"]), md_cell(t["note"]), extra))
    L.append("")

    if r["unseen_bots"]:
        L.append("## Bots in the catalogue with no visits")
        L.append("")
        L.append(", ".join(md_cell(n) for n in r["unseen_bots"]))
        L.append("")

    L.append("## Verification sources")
    L.append("")
    L.append("Verification mode: %s." % md_cell(ver["mode"]))
    L.append("")
    if ver["sources"]:
        rows = [[md_code(s["url"]), md_cell(s["creationTime"] or "unknown"), md_cell(s["fetched_at"] or "n/a"),
                 md_cell(s["origin"]), fmt_int(s["prefixes"])] for s in ver["sources"]]
        L.append(md_table(["IP list URL", "List creationTime", "Fetched at (UTC)", "Origin", "Prefixes"], rows))
    elif ver["enabled"]:
        L.append("No IP lists were needed or loaded.")
    else:
        L.append("None: no network access was used.")
    L.append("")

    L.append("## Parse stats")
    L.append("")
    L.append(md_table(["Metric", "Value"], [
        ["Files", md_cell(", ".join(r["files"]) or "n/a")],
        ["Lines read", fmt_int(p["lines"])],
        ["Parsed", fmt_int(p["parsed"])],
        ["Unparsed (skipped)", fmt_int(p["unparsed"])],
        ["Bot lines", fmt_int(p["bot_lines"])],
        ["Other lines", fmt_int(p["other_lines"])],
        ["First request (UTC)", md_cell(p["first"] or "n/a")],
        ["Last request (UTC)", md_cell(p["last"] or "n/a")],
    ]))
    L.append("")
    return "\n".join(L)


def _purpose_blurb(purpose):
    return {
        "training": "Collects pages that may be used to train AI models.",
        "search": "Builds an AI search index so pages can be shown and linked in AI answers.",
        "user_fetch": "Fetches a page because a person asked an AI assistant about it (not a crawl).",
        "search_engine": "Classic search engine crawlers, listed for comparison.",
        "other": "Other vendor bots (ads checks, link previews).",
    }.get(purpose, "")


# ---------------------------------------------------------------- csv

def _write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        for row in rows:
            w.writerow([csv_safe(c) for c in row])


def write_csvs(result, out_dir, top=10):
    bots = result["bots"]
    rows = []
    for b in sorted(bots, key=lambda x: x["name"]):
        for d, c in b["by_day"].items():
            rows.append((d, b["name"], b["vendor"], b["purpose"], c, b["by_day_bytes"].get(d, 0)))
    rows.sort(key=lambda t: (t[0], t[1]))
    _write_csv(os.path.join(out_dir, "daily.csv"), ["date", "bot", "vendor", "purpose", "hits", "bytes"], rows)
    _write_csv(os.path.join(out_dir, "top_pages.csv"), ["bot", "path", "hits"],
               [(b["name"], pg, c) for b in bots for pg, c in b["top_pages"][:top]])
    _write_csv(os.path.join(out_dir, "status.csv"), ["bot", "status_code", "hits"],
               [(b["name"], int(code), c) for b in bots for code, c in b["status"].items()])
    _write_csv(os.path.join(out_dir, "bots.csv"),
               ["bot", "vendor", "purpose", "hits", "bytes", "unique_ips", "verified_hits", "spoofed_hits",
                "unverified_hits", "unverifiable_hits", "blocked_pct", "error_5xx_pct", "robots_txt_hits",
                "first_seen", "last_seen"],
               [(b["name"], b["vendor"], b["purpose"], b["hits"], b["bytes"], b["unique_ips"], b["verified_hits"],
                 b["spoofed_hits"], b["unverified_hits"], b["unverifiable_hits"], b["blocked_pct"],
                 b["error_5xx_pct"], b["robots_txt_hits"], b["first_seen"] or "", b["last_seen"] or "")
                for b in bots])
    _write_csv(os.path.join(out_dir, "spoofed_ips.csv"),
               ["bot", "ip", "hits", "bytes", "blocked_hits", "first_seen", "last_seen"],
               [(s["bot"], s["ip"], s["hits"], s["bytes"], s["blocked_hits"], s["first_seen"] or "", s["last_seen"] or "")
                for s in result["spoofed_ips"]])


# ---------------------------------------------------------------- html

_CSS = """
:root{--fg:#1b1f24;--muted:#5b6670;--line:#d8dee4;--bg:#fff;--accent:#1f6feb;--bad:#b42318;--ok:#067647}
*{box-sizing:border-box}
body{font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;color:var(--fg);background:var(--bg);margin:0}
main{max-width:1100px;margin:0 auto;padding:24px 16px 64px}
h1{font-size:26px;margin:0 0 4px}h2{font-size:20px;margin:36px 0 8px;border-bottom:1px solid var(--line);padding-bottom:4px}
h3{font-size:16px;margin:20px 0 6px}
.muted{color:var(--muted)}
.demo{border:2px solid #b54708;background:#fffaeb;padding:10px 14px;border-radius:6px;font-weight:600}
table{border-collapse:collapse;width:100%;margin:8px 0 16px;font-size:14px}
th,td{border:1px solid var(--line);padding:5px 8px;text-align:left;vertical-align:top}
th{background:#f6f8fa}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
td.path{font-family:ui-monospace,Menlo,Consolas,monospace;word-break:break-all}
.bad{color:var(--bad);font-weight:600}.ok{color:var(--ok);font-weight:600}
.bars{margin:8px 0}.barrow{display:flex;align-items:center;gap:8px;font-size:13px;margin:2px 0}
.barrow .lbl{width:90px;flex:none;font-variant-numeric:tabular-nums}
.barrow .track{flex:1;background:#eef2f6;height:14px;border-radius:2px}
.barrow .fill{background:var(--accent);height:14px;border-radius:2px;min-width:1px}
.barrow .val{width:70px;text-align:right;flex:none;font-variant-numeric:tabular-nums}
details{margin:6px 0 12px}summary{cursor:pointer;font-weight:600}
svg.spark{display:block;margin:4px 0}svg.spark rect{fill:var(--accent)}
ul.sum li{margin:4px 0}
@media print{body{font-size:12px}main{max-width:none;padding:0}details{display:block}h2{break-after:avoid}table{break-inside:auto}tr{break-inside:avoid}}
"""

_JS = r"""
(function () {
  "use strict";
  var D = JSON.parse(document.getElementById("data").textContent);
  var app = document.getElementById("app");
  var SVGNS = "http:" + "//www.w3.org/2000/svg";
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) { e.className = cls; }
    if (text !== undefined && text !== null) { e.textContent = String(text); }
    return e;
  }
  function add(parent, child) { parent.appendChild(child); return child; }
  function num(n) { return Number(n).toLocaleString("en-US"); }
  function bytes(n) {
    var u = ["B", "KB", "MB", "GB", "TB"], i = 0, v = Number(n);
    while (v >= 1024 && i < u.length - 1) { v /= 1024; i++; }
    return i === 0 ? v + " B" : v.toFixed(1) + " " + u[i];
  }
  function table(parent, headers, rows, numFrom) {
    var t = add(parent, el("table"));
    var thead = add(t, el("thead")), hr = add(thead, el("tr"));
    headers.forEach(function (h, i) {
      add(hr, el("th", numFrom !== undefined && i >= numFrom ? "num" : "", h));
    });
    var tb = add(t, el("tbody"));
    rows.forEach(function (r) {
      var tr = add(tb, el("tr"));
      r.forEach(function (c, i) {
        var cls = numFrom !== undefined && i >= numFrom ? "num" : "";
        if (c && typeof c === "object") { cls += " " + (c.cls || ""); c = c.text; }
        add(tr, el("td", cls.trim(), c));
      });
    });
    return t;
  }
  function section(title) { var s = add(app, el("section")); add(s, el("h2", "", title)); return s; }

  add(app, el("h1", "", "AI crawler report" + (D.site ? " for " + D.site : "")));
  add(app, el("p", "muted", "Generated " + D.generated_at + " by " + D.tool + " " + D.version + ". All times are UTC."));
  if (D.verification.demo) { add(app, el("p", "demo", D.demo_note)); }
  D.banners.forEach(function (t) { add(app, el("p", "demo", "Warning: " + t)); });

  var s = section("Summary");
  var ul = add(s, el("ul", "sum"));
  D.overall.forEach(function (t) { add(ul, el("li", "", t)); });
  if (D.headlines.length) {
    add(s, el("h3", "", "Bot by bot"));
    var ul2 = add(s, el("ul", "sum"));
    D.headlines.forEach(function (t) { add(ul2, el("li", "", t)); });
  }

  s = section("Who is visiting");
  add(s, el("p", "muted", "Verified = IP on the vendor's published list (or passes reverse and forward DNS). Not verified = unverified or unverifiable."));
  D.purpose_order.forEach(function (p) {
    var group = D.bots.filter(function (b) { return b.purpose === p; });
    if (!group.length) { return; }
    add(s, el("h3", "", D.purpose_labels[p] || p));
    table(s, ["Bot", "Vendor", "Visits", "Data served", "IPs", "Verified", "Spoofed", "Not verified", "403/429", "5xx"],
      group.map(function (b) {
        return [b.name, b.vendor, num(b.hits), bytes(b.bytes), num(b.unique_ips), num(b.verified_hits),
          { text: num(b.spoofed_hits), cls: b.spoofed_hits ? "bad" : "" },
          num(b.unverified_hits + b.unverifiable_hits),
          { text: b.blocked_pct + "%", cls: b.blocked_pct >= 10 ? "bad" : "" }, b.error_5xx_pct + "%"];
      }), 2);
  });
  if (!D.bots.length) { add(s, el("p", "", "No known bots found in these logs.")); }

  s = section("Visits per day");
  var days = {};
  D.bots.forEach(function (b) { Object.keys(b.by_day).forEach(function (d) { days[d] = (days[d] || 0) + b.by_day[d]; }); });
  var dayList = Object.keys(days).sort();
  var max = 1;
  dayList.forEach(function (d) { if (days[d] > max) { max = days[d]; } });
  var bars = add(s, el("div", "bars"));
  dayList.forEach(function (d) {
    var row = add(bars, el("div", "barrow"));
    add(row, el("span", "lbl", d));
    var tr = add(row, el("div", "track")), f = add(tr, el("div", "fill"));
    f.style.width = (100 * days[d] / max).toFixed(1) + "%";
    add(row, el("span", "val", num(days[d])));
  });
  D.bots.forEach(function (b) {
    var bmax = 1;
    dayList.forEach(function (d) { if ((b.by_day[d] || 0) > bmax) { bmax = b.by_day[d]; } });
    add(s, el("h3", "", b.name + " (" + num(b.hits) + " visits)"));
    var h = 40, w = Math.max(dayList.length * 10, 10);
    var svg = document.createElementNS(SVGNS, "svg");
    svg.setAttribute("class", "spark");
    svg.setAttribute("width", w); svg.setAttribute("height", h);
    svg.setAttribute("viewBox", "0 0 " + w + " " + h);
    dayList.forEach(function (d, i) {
      var v = b.by_day[d] || 0, bh = Math.max(v ? 1 : 0, Math.round(h * v / bmax));
      var r = document.createElementNS(SVGNS, "rect");
      r.setAttribute("x", i * 10); r.setAttribute("y", h - bh);
      r.setAttribute("width", 8); r.setAttribute("height", bh);
      var tt = document.createElementNS(SVGNS, "title"); tt.textContent = d + ": " + v;
      r.appendChild(tt); svg.appendChild(r);
    });
    s.appendChild(svg);
  });

  s = section("Top pages per bot");
  add(s, el("p", "muted", "Top " + D.top + " paths each."));
  D.bots.forEach(function (b) {
    var d = add(s, el("details")); d.open = false;
    add(d, el("summary", "", b.name + " (" + num(b.hits) + " visits)"));
    var t = table(d, ["Path", "Visits"], b.top_pages.map(function (p) { return [{ text: p[0], cls: "path" }, num(p[1])]; }), 1);
    var codes = Object.keys(b.status);
    if (codes.length) {
      add(d, el("h3", "", "Status codes"));
      table(d, ["Status", "Visits"], codes.map(function (c) { return [c, num(b.status[c])]; }), 1);
    }
  });

  s = section("Spoofed visits");
  var sp = D.bots.filter(function (b) { return b.spoofed_hits > 0; });
  if (!sp.length) {
    add(s, el("p", "", D.verification.enabled ? "No spoofed visits found." : "IP ownership was not checked. Run with --verify to find fake bots."));
  } else {
    table(s, ["Claimed bot", "Spoofed visits", "Share of its visits", "Spoofing IPs", "Top IPs (visits)"], sp.map(function (b) {
      return [b.name, num(b.spoofed_hits), (100 * b.spoofed_hits / b.hits).toFixed(1) + "%", num(b.spoofed_ips),
        b.top_spoofing_ips.slice(0, 3).map(function (x) { return x[0] + " (" + num(x[1]) + ")"; }).join(", ")];
    }), 1);
  }

  s = section("robots.txt fetches");
  table(s, ["Bot", "robots.txt fetches", "Total visits"], D.bots.filter(function (b) { return !b.robots_only; })
    .map(function (b) { return [b.name, num(b.robots_txt_hits), num(b.hits)]; }), 1);

  s = section("Robots tokens that never appear in logs");
  var ul3 = add(s, el("ul"));
  D.robots_tokens.forEach(function (t) {
    add(ul3, el("li", "", t.name + " (" + t.vendor + "): " + t.note + (t.seen_hits ? " " + num(t.seen_hits) + " log lines claimed this name; they are fake." : " Not seen in these logs, as expected.")));
  });
  if (D.unseen_bots.length) {
    s = section("Bots in the catalogue with no visits");
    add(s, el("p", "", D.unseen_bots.join(", ")));
  }

  s = section("Verification sources");
  add(s, el("p", "", "Verification mode: " + D.verification.mode + "."));
  if (D.verification.sources.length) {
    table(s, ["IP list URL", "creationTime", "Fetched at (UTC)", "Origin", "Prefixes"], D.verification.sources.map(function (x) {
      return [{ text: x.url, cls: "path" }, x.creationTime || "unknown", x.fetched_at || "n/a", x.origin, num(x.prefixes)];
    }), 4);
  } else {
    add(s, el("p", "", D.verification.enabled ? "No IP lists were needed or loaded." : "None: no network access was used."));
  }

  s = section("Parse stats");
  var P = D.parse;
  table(s, ["Metric", "Value"], [
    ["Files", D.files.join(", ") || "n/a"], ["Lines read", num(P.lines)], ["Parsed", num(P.parsed)],
    ["Unparsed (skipped)", num(P.unparsed)], ["Bot lines", num(P.bot_lines)], ["Other lines", num(P.other_lines)],
    ["First request (UTC)", P.first || "n/a"], ["Last request (UTC)", P.last || "n/a"]
  ]);
})();
"""


def _json_for_html(obj):
    s = json.dumps(obj, ensure_ascii=True, separators=(",", ":"))
    return s.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def build_html(result):
    r = enrich(result)
    r["demo_note"] = DEMO_NOTE
    r["spoofed_ips"] = r["spoofed_ips"][:200]  # the CSV has the full list; keep the page small
    title = "AI crawler report" + (" for %s" % r["site"] if r["site"] else "")
    return (
        "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; style-src 'unsafe-inline'; "
        "script-src 'unsafe-inline'; img-src data:\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        "<title>" + html.escape(title) + "</title>\n<style>" + _CSS + "</style>\n</head>\n<body>\n<main>\n"
        "<div id=\"app\"></div>\n"
        "<noscript><p>This report needs JavaScript to display. The same content is in report.md "
        "and the CSV files next to this file.</p></noscript>\n</main>\n"
        "<script type=\"application/json\" id=\"data\">" + _json_for_html(r) + "</script>\n"
        "<script>" + _JS + "</script>\n</body>\n</html>\n"
    )


# ---------------------------------------------------------------- driver

def write_report(result, out_dir, top=10):
    os.makedirs(out_dir, exist_ok=True)
    paths = {}
    with open(os.path.join(out_dir, "report.md"), "w", encoding="utf-8") as f:
        f.write(build_markdown(result, top))
    with open(os.path.join(out_dir, "report.html"), "w", encoding="utf-8") as f:
        f.write(build_html(result))
    write_csvs(result, out_dir, top)
    for n in ("report.md", "report.html", "daily.csv", "top_pages.csv", "status.csv", "bots.csv", "spoofed_ips.csv"):
        paths[n] = os.path.join(out_dir, n)
    return paths
