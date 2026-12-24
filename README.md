# AI Crawler Log Analyzer

**Which AI bots actually visit my website, what do they read, and are they real?**

A free command-line tool that reads your web server access logs and produces a report on AI crawlers (GPTBot, ClaudeBot, PerplexityBot and others): how often they visit, which pages they read, whether your server blocked them, and whether the visit really came from the vendor or from someone faking the bot's name. It runs on your own computer. There is nothing to install beyond Python.

## What you get

Running the tool writes a folder with:

- `report.html`: a single-file report you open in your browser (needs JavaScript to display).
- `report.md`: the same findings as plain text.
- Five CSV files, ready for a spreadsheet: `bots.csv`, `daily.csv`, `top_pages.csv`, `status.csv` and `spoofed_ips.csv`.

That is 7 files in total. If something looks wrong (your server may be behind a CDN, an IP list could not be downloaded, or a log file was cut off), a warning banner appears at the top of the report.

The report contains a plain-English summary, a bot-by-bot breakdown grouped by purpose, visits per bot per day, the top pages each bot reads, and the list of IP addresses that pretended to be a bot.

Sample report (made-up demo data): [report.html](samples/sample-report/report.html) and [report.md](samples/sample-report/report.md).

Excerpt from the sample (demo data, example.com):

> - 4,581 of 19,991 requests (22.92%) came from bots in the catalogue; 3,728 of them (18.65%) from AI bots.
> - 256 bot visits (5.6%) came from IPs that failed verification (likely fake).
> - 9.7% of AI bot requests got 403/429 (blocked or rate limited).

| Bot | Vendor | Visits | Data served | IPs | Verified | Spoofed | Not verified | 403/429 | 5xx |
|---|---|---|---|---|---|---|---|---|---|
| GPTBot | OpenAI | 786 | 23.8 MB | 99 | 686 | 100 | 0 | 1.1% | 0.4% |
| ClaudeBot | Anthropic | 714 | 20.0 MB | 57 | 669 | 45 | 0 | 13.2% | 0.1% |

The sample uses made-up IP addresses and made-up vendor IP lists, so its verified/spoofed numbers only show how the report works. They say nothing about real crawlers.

## Quick start

You need Python 3.9 or newer. No pip install, no extra libraries.

- macOS: `/usr/bin/python3` is already there (this is the 3.9.6 build measured below). Use `python3` in the commands.
- Windows: install Python from [python.org](https://www.python.org/downloads/) and use `python` instead of `python3`.

1. On GitHub, open `kunal-martech/ai-crawler-log-analyzer`, click Code, then Download ZIP. Unzip it and open a terminal in the unzipped folder.
2. Try the demo (creates a made-up log, then analyzes it using made-up IP lists, no internet needed):

```
python3 -m crawlerlog generate --out demo.log
python3 -m crawlerlog analyze demo.log --ranges-dir samples/demo-ranges --out-dir demo-report
```

Open `demo-report/report.html`.

3. Run it on your own log (`.log` or `.gz` files both work; you can list several files):

```
python3 -m crawlerlog analyze path/to/access.log.gz --site yourdomain.com --out-dir my-report
```

4. Check that each bot is real, using the vendors' published IP lists (this downloads those lists; lists are cached for 24 hours):

```
python3 -m crawlerlog analyze path/to/access.log.gz --verify --site yourdomain.com
```

5. Add a reverse and forward DNS lookup for bots whose vendor documents one (Googlebot, GoogleOther, Google-CloudVertexBot, Applebot, CCBot). It is used only for IPs that are not on the vendor's published list; an IP that passes is marked verified. This implies `--verify`.

```
python3 -m crawlerlog analyze path/to/access.log.gz --dns --site yourdomain.com
```

Other options: `--top N` (pages listed per bot, default 10), `--keep-query` (keep `?parameters` in page paths), `--format combined|json` (default: auto-detect), `--cache-dir DIR`, `--quiet`. If the download of IP lists fails with a certificate error, see Limitations for `--ca-file PATH`. To list the bots the tool knows: `python3 -m crawlerlog bots`.

## How to get your access logs

An access log is a text file where your web server records every request. Ask your host for it if you cannot find it. Docs checked on 2026-12-23.

**cPanel.** Metrics > Raw Access, then click the download icon next to your domain for a `.gz` file ([cPanel docs](https://docs.cpanel.net/cpanel/metrics/raw-access/)). In "Configure Logs", the Archive option stores compressed logs in `/home/username/logs` after statistics processing (every 24 hours by default); enable it if you want older days. Your host can disable this feature.

**Plesk.** Websites & Domains > your domain > Logs > Manage Log Files, then use the download (green arrow) icon next to the file ([Plesk docs](https://docs.plesk.com/en-US/obsidian/reseller-guide/website-management/customer-account-administration/viewing-statistics/log-files.65210/)). Log rotation settings are under Logs > Log Rotation. Menu names can differ by Plesk version.

**Cloudflare.** Cloudflare does not hand you a ready-made log file in the dashboard. Its official FAQ says Logpush, which pushes request logs to a storage destination you set up, "is available on Free, Pro, Business, and Enterprise plans", and that available datasets depend on the products on your account ([Cloudflare Logs FAQ](https://developers.cloudflare.com/logs/faq/general-faq/)). The older Logpull API is Enterprise only ([Logpull](https://developers.cloudflare.com/logs/logpull/)). Some HTTP request fields (for example bot scores) need Bot Management ([HTTP requests dataset](https://developers.cloudflare.com/logs/logpush/logpush-job/datasets/zone/http_requests/)). Setting up Logpush needs a destination and some technical work, so the simplest route for most sites is the logs of your origin server (your host, below). Cloudflare also has AI Crawl Control, a dashboard that shows AI crawler activity and which crawlers follow robots.txt; its docs say it works on all plans, with some features limited to paid plans ([AI Crawl Control](https://developers.cloudflare.com/ai-crawl-control/)). It is a dashboard, not a log export, and it does not check bot IPs the way this tool does.

**Managed WordPress hosts.**
- Kinsta: the MyKinsta Logs tab (Sites > your site > Logs) is a viewer, not a download. To get files, open Sites > your site > Files, go to the `logs` folder and download from there, or use SFTP. Logs are kept for up to 4 days ([Kinsta docs](https://kinsta.com/docs/wordpress-hosting/wordpress-troubleshooting/view-server-logs/)). Download often.
- WP Engine: the User Portal shows Access and Error logs per environment under Logs ([WP Engine docs](https://wpengine.com/support/wp-engine-user-portal/)). We could not verify how to download log files or how long they are kept; check WP Engine's docs or ask their support.
- SiteGround: Site Tools > Statistics > Access Log shows only the latest 300 entries. Older days are in `/home/username/www/domain.com/logs` (File Manager, FTP or SSH), up to 30 days back ([SiteGround docs](https://www.siteground.com/kb/find-website-raw-access-logs)).

**Your own server (VPS).** Typical locations:
- Nginx: `/var/log/nginx/access.log`
- Apache on Debian/Ubuntu: `/var/log/apache2/access.log`
- Apache on RHEL/CentOS: `/var/log/httpd/access_log`

Rotated older files are usually next to these, often ending in `.gz`; pass them all to the tool. Locations can be changed in your server configuration.

### If your site sits behind Cloudflare or another CDN

Your origin server only sees the CDN's address as the visitor, not the real one. With `--verify`, every bot would then look fake (spoofed), because the CDN's IP is not on OpenAI's or Anthropic's list. The report shows a banner ("You may be behind a CDN/proxy; configure real-IP logging") when at least 90% of verifiable bot visits (20 or more) fail verification and either most of those come from Cloudflare's published ranges or they come from five IP addresses or fewer. Only Cloudflare's ranges are built in; other CDNs are caught only by the "few IP addresses" rule. The banner is a hint, not proof.

Fix it before analyzing: make your server log the real visitor IP from the header the CDN sends. Cloudflare sends it in `CF-Connecting-IP`. Restoring the IP does not authenticate it, so only trust the header from the CDN's own ranges.

- Nginx: the `ngx_http_realip_module` (`set_real_ip_from` for the CDN ranges, `real_ip_header CF-Connecting-IP;`). It is not built by default. [Nginx docs](https://nginx.org/en/docs/http/ngx_http_realip_module.html)
- Apache: `mod_remoteip` (`RemoteIPHeader CF-Connecting-IP`, `RemoteIPTrustedProxy` for the CDN ranges), and use `%a` instead of `%h` in `LogFormat` so the restored IP is logged. [Apache docs](https://httpd.apache.org/docs/current/mod/mod_remoteip.html)
- Cloudflare: [Restoring original visitor IPs](https://developers.cloudflare.com/support/troubleshooting/restoring-visitor-ips/restoring-original-visitor-ips/) and the [list of Cloudflare IP ranges](https://www.cloudflare.com/ips/).

If you are unsure, ask your host or developer to "log the real client IP", and treat spoofed results as unreliable until that is done.

### Privacy

Logs contain visitor IP addresses. The tool runs entirely on your computer and writes only to the output folder. It contacts the internet only when you use `--verify` or `--dns`, and then only to download the vendors' public IP-list URLs listed below and to do DNS lookups on bot IPs.

## Reading the report

Each visit is first matched by the bot name in the request's user-agent text, which anyone can fake. Then, if verification is on:

- **Verified:** the IP is on the vendor's published list (or passes reverse + forward DNS). A real visit.
- **Spoofed:** the IP is not on the vendor's list. Probably someone using the bot's name.
- **Unverified:** the check could not be completed (for example a list failed to download, or verification is off).
- **Unverifiable:** the vendor publishes no IP list (Meta, ByteDance), so no check is possible.

Other columns: **403/429** means your server or CDN refused or rate-limited the request (blocked); 5xx are server errors. Requests for `/robots.txt` are listed as pages like any other, so you can see which bots read your rules.

Bots are grouped by purpose:

- **Training:** collects pages that may be used to train AI models.
- **AI search:** builds an index so pages can be shown and linked in AI answers.
- **User-triggered fetchers:** fetch a page because a person asked an AI assistant about it. Not a crawl; some vendors say they may ignore robots.txt for these.
- **Search engines:** Googlebot and Applebot, listed for comparison.
- **Other:** ads checks and similar.

## Bot catalogue

Generated from `crawlerlog/data/bots.json`. Sources accessed 2026-12-23; FacebookExternalHit, Meta-ExternalAds, GoogleOther and Google-CloudVertexBot checked 2026-12-25. The tool matches only the bot names listed here; other bots are ignored.

| Bot | Vendor | Purpose | How verified | Source |
|---|---|---|---|---|
| GPTBot | OpenAI | Training | IP list (https://openai.com/gptbot.json) | [link](https://developers.openai.com/api/docs/bots) |
| OAI-SearchBot | OpenAI | AI search | IP list (https://openai.com/searchbot.json) | [link](https://developers.openai.com/api/docs/bots) |
| ChatGPT-User | OpenAI | User-triggered fetcher | IP list (https://openai.com/chatgpt-user.json) | [link](https://developers.openai.com/api/docs/bots) |
| OAI-AdsBot | OpenAI | Other | IP list (https://openai.com/adsbot.json) | [link](https://developers.openai.com/api/docs/bots) |
| ClaudeBot | Anthropic | Training | IP list (https://claude.com/crawling/bots.json) | [link](https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler) |
| Claude-SearchBot | Anthropic | AI search | IP list (https://claude.com/crawling/bots.json) | [link](https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler) |
| Claude-User | Anthropic | User-triggered fetcher | IP list (https://claude.com/crawling/bots.json) | [link](https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler) |
| PerplexityBot | Perplexity | AI search | IP list (https://www.perplexity.ai/perplexitybot.json) | [link](https://docs.perplexity.ai/guides/bots) |
| Perplexity-User | Perplexity | User-triggered fetcher | IP list (https://www.perplexity.ai/perplexity-user.json) | [link](https://docs.perplexity.ai/guides/bots) |
| CCBot | Common Crawl | Training | IP list + DNS (https://index.commoncrawl.org/ccbot.json) | [link](https://commoncrawl.org/ccbot) |
| Meta-ExternalAgent | Meta | Training | None published, cannot be verified | [link](https://developers.facebook.com/docs/sharing/webmasters/web-crawlers/) |
| Meta-WebIndexer | Meta | AI search | None published, cannot be verified | [link](https://developers.facebook.com/docs/sharing/webmasters/web-crawlers/) |
| Meta-ExternalFetcher | Meta | User-triggered fetcher | None published, cannot be verified | [link](https://developers.facebook.com/docs/sharing/webmasters/web-crawlers/) |
| FacebookExternalHit | Meta | Other (link previews) | None published, cannot be verified | [link](https://developers.facebook.com/docs/sharing/webmasters/web-crawlers/) |
| Meta-ExternalAds | Meta | Other (ads) | None published, cannot be verified | [link](https://developers.facebook.com/docs/sharing/webmasters/web-crawlers/) |
| Bytespider | ByteDance | Training | None published, cannot be verified | No official doc reachable (third-party reports only) |
| Googlebot | Google | Search engine | IP list + DNS (https://developers.google.com/static/crawling/ipranges/common-crawlers.json) | [link](https://developers.google.com/search/docs/crawling-indexing/google-common-crawlers) |
| GoogleOther | Google | Other | IP list + DNS (https://developers.google.com/static/crawling/ipranges/common-crawlers.json) | [link](https://developers.google.com/search/docs/crawling-indexing/google-common-crawlers) |
| Google-CloudVertexBot | Google | Other | IP list + DNS (https://developers.google.com/static/crawling/ipranges/common-crawlers.json) | [link](https://developers.google.com/search/docs/crawling-indexing/google-common-crawlers) |
| Applebot | Apple | Search engine | IP list + DNS (https://search.developer.apple.com/applebot.json) | [link](https://support.apple.com/en-us/119829) |

Bytespider has no reachable official documentation; its purpose rests on third-party reports only, and its visits cannot be verified. Meta publishes no IP list on the page cited, so Meta bots are also unverifiable. Google lists `common-crawlers.json` as the IP list for common crawlers generally, without naming GoogleOther or Google-CloudVertexBot individually, so a real visit from them that is missing from that file would show as spoofed.

### Robots tokens that never appear in logs

These only work as rules in `robots.txt`. A log line using one of these names is not a real crawler, and the tool counts it as spoofed.

- **Google-Extended** (training). From the catalogue: "Robots.txt token only. Google: 'Google-Extended doesn't have a separate HTTP request user agent string.' It never appears in access logs; a log line claiming to be Google-Extended is not a real Google crawler." Source: [Google](https://developers.google.com/search/docs/crawling-indexing/google-common-crawlers).
- **Applebot-Extended** (training). From the catalogue: "Robots.txt token only. Apple: 'Applebot-Extended does not crawl webpages.' It never appears in access logs as a real crawler." Source: [Apple](https://support.apple.com/en-us/119829).

## Performance

Measured on 2026-12-23 (single runs, one after another, not extrapolated). Full detail in [docs/perf.md](docs/perf.md).

Machine: Apple M1, 8 GB RAM, macOS (Darwin 27.2.0), Python 3.14.2 (`python3`) and Python 3.9.6 (`/usr/bin/python3`). Test data: synthetic log from the tool's own generator, 1,000,000 lines (214,042,007 bytes; 15,286,060 bytes gzipped). Command: `analyze` without `--verify` (no network).

| Interpreter | Input | Wall (s) | User CPU (s) | Lines/sec (wall) | Lines/sec (user CPU) | Peak RSS (bytes) | Peak RSS (MB) |
|---|---|---|---|---|---|---|---|
| python3 (3.14.2) | big.log | 36.27 | 20.55 | 27,572 | 48,662 | 31,227,904 | 29.8 |
| python3 (3.14.2) | big.log.gz | 34.48 | 21.93 | 29,002 | 45,600 | 32,243,712 | 30.7 |
| /usr/bin/python3 (3.9.6) | big.log | 31.74 | 25.43 | 31,506 | 39,324 | 21,889,024 | 20.9 |
| /usr/bin/python3 (3.9.6) | big.log.gz | 27.14 | 23.45 | 36,846 | 42,644 | 20,955,136 | 20.0 |

Re-measured after adding bounded line reading (64 KiB cap), BOM removal, status-range check and IPv4-mapped normalisation. The laptop was busy with other processes during these runs (CPU idle about 41 to 46% in `top` before and after; wall time exceeds user CPU time by 10 to 15 s on the python3 runs), so wall-clock numbers are pessimistic; user CPU time is the steadier figure. Earlier run (before these changes, quieter machine): 16.27 s wall / 14.28 s user on python3 3.14 plain.

## Limitations

- Only the bot names in the catalogue are matched. Other bots, including other Google crawlers such as Googlebot-Image, are not reported (the match is on the listed names only).
- Vendor IP lists change and this tool's catalogue is a snapshot (accessed 2026-12-23). New bots or new vendor lists can be missed, and lists you download can lag behind the vendor's real servers, which may show a real visit as spoofed.
- Memory is capped, not unlimited: per bot, up to 100,000 distinct IPs and 50,000 distinct paths are tracked (later paths are grouped as "(other paths)", and the report says so); at most 10,000 spoofed-IP rows are written. Downloaded IP lists are limited to 5 MB each.
- `--dns` checks are capped at 5,000 addresses, with a 60-second total time limit; the rest stay unverified.
- `report.html` needs JavaScript. Without it, use `report.md` or the CSV files.
- Path and user-agent text from each line is truncated at 2,048 characters.
- SSL certificate errors when downloading IP lists: the python.org macOS installer does not use the system certificates. Run "Install Certificates.command" in `/Applications/Python 3.x/`, or set `SSL_CERT_FILE`, or pass `--ca-file PATH` to `analyze` with a PEM CA bundle (for example `--ca-file /etc/ssl/cert.pem`).
- Lines longer than 64 KiB are skipped and counted as unparsed. Lines with an HTTP status outside 100-599 are counted as unparsed. IPv4-mapped IPv6 addresses (`::ffff:a.b.c.d`) are treated as plain IPv4. A UTF-8 byte order mark at the start of a file is ignored.
- If `--dns` times out or a lookup errors, the visit stays "unverified"; only a definite negative (no PTR record, wrong suffix, forward mismatch) is reported as spoofed.
- A user-agent match proves nothing alone. Without `--verify`, every visit is only "claimed".

## Open issues

Known gaps, not fixed yet:

- `--dns` has been tested only with injected resolvers, not against live DNS.
- Bytespider has no official vendor source, so its purpose rests on third-party reports.
- The CDN banner knows only Cloudflare's address ranges; other CDNs are caught only when few IP addresses account for the failed visits.
- Meta's bots (including FacebookExternalHit and Meta-ExternalAds) cannot be verified because the page cited publishes no IP list.
- Lines inside a truncated `.gz` file that were not yet decompressed when the file ended are lost; everything before that point is kept.

## Running tests

```
python3 -m unittest discover -s tests
```

Why the tool is built this way: see [docs/decisions.md](docs/decisions.md).

## License

MIT. See [LICENSE](LICENSE).
