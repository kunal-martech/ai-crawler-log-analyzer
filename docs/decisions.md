# Decision log: ai-crawler-log-analyzer

Six product decisions behind this tool. Each one lists the problem, the options, the choice and the cost. Metrics are proposed. None has been measured, because no one outside the author has used the tool yet.

## 1. Use the Python standard library only

- **Context:** The users are marketers, site owners and agencies. Many cannot install packages or manage a Python environment.
- **Options considered:** (a) a package with fast parsing libraries; (b) a hosted service; (c) standard library only, run from a downloaded zip.
- **Chosen:** Standard library only. Python 3.9 or newer. No install step.
- **Why:** A user can unzip the repo and run one command. Nothing else needs to be set up.
- **Trade-off accepted:** No fast parsing libraries. On a synthetic 1,000,000-line log, runs took 27 to 36 seconds wall time (Apple M1, Python 3.14.2 and 3.9.6). The laptop was busy, so the README calls the wall numbers pessimistic.
- **How we'd measure it (proposed):** Time from opening the README to a first report on the user's own log. Count of issues about install or Python version.
- **Evidence:** README "Quick start" and "Performance". `docs/perf.md`. Test `test_stdlib_only` in `tests/test_repo.py`.

## 2. Verify bots by vendor IP lists, not by user-agent alone

- **Context:** The bot name in a log line is text that anyone can fake. A site owner who counts or trusts fake visits may block or allow the wrong traffic.
- **Options considered:** (a) trust the user-agent; (b) check the IP against the vendor's published list; (c) add reverse and forward DNS for vendors that document it.
- **Chosen:** Match by user-agent first, then label each visit verified, spoofed, unverified or unverifiable. IP lists are the main check. DNS is an extra check, only for IPs not on the list, and only for vendors that document it.
- **Why:** A name match is a claim. IP membership is evidence.
- **Trade-off accepted:** Vendor lists can lag, so a real visit may show as spoofed. Without `--verify`, every visit is only "claimed". The catalogue is a dated snapshot and needs manual upkeep.
- **How we'd measure it (proposed):** Share of bot visits labelled verified or spoofed rather than unverifiable. Count of IP lists that fail to download.
- **Evidence:** README "Reading the report", "Bot catalogue" and "Limitations". `docs/product-notes.md` ("Key decisions and trade-offs"). Tests in `tests/test_verify.py`, for example `test_robots_token_always_spoofed` and `test_dns_total_time_cap_keeps_unverified`.

## 3. Work offline by default, with `--verify` as opt-in

- **Context:** Access logs contain visitor IP addresses. Users may not want those sent anywhere or looked up.
- **Options considered:** (a) always verify online; (b) never verify; (c) offline by default, with opt-in flags.
- **Chosen:** Offline by default. The network is used only with `--verify` or `--dns`. Then it downloads the vendors' public IP lists and runs DNS lookups on bot IPs.
- **Why:** The default run cannot leak anything. The privacy claim is simple to state and easy to test.
- **Trade-off accepted:** The default report cannot say whether a bot is real or fake. The user must run a second command.
- **How we'd measure it (proposed):** Share of runs that use `--verify`. Share of users who run the offline demo and then run on their own log.
- **Evidence:** README "Privacy" and "Quick start". Tests `test_no_network_without_verify`, `test_no_network_end_to_end_analysis_without_verify` and `test_local_ranges_dir_never_touches_network` in `tests/test_verify.py`.

## 4. Warn when the site may be behind a CDN

- **Context:** Behind a CDN, the origin server sees the CDN's address, not the visitor's. With `--verify`, every real bot then looks fake. A user could wrongly conclude that all bots are spoofed.
- **Options considered:** (a) report the result as it is; (b) detect the pattern and show a warning banner; (c) refuse to verify.
- **Chosen:** A banner appears when at least 90% of verifiable bot visits (20 or more) fail verification. Also, either most of them come from Cloudflare's published ranges, or they come from five IP addresses or fewer. The README explains how to log the real visitor IP.
- **Why:** It catches the most likely user error before it is reported as a finding.
- **Trade-off accepted:** It is a hint, not proof. Only Cloudflare's ranges are built in. Other CDNs are caught only by the "few IP addresses" rule.
- **How we'd measure it (proposed):** Count of issues about all bots showing as spoofed. Share of banner reports followed by a re-run with real-IP logging.
- **Evidence:** `crawlerlog/cdn.py`. Test `test_banner_when_cdn_ips_fail_verification` in `tests/test_improvements.py`. Git commit `0e28604`. README "If your site sits behind Cloudflare or another CDN" and "Open issues".

## 5. Mark bots with no published IP list as unverifiable

- **Context:** Meta and ByteDance (Bytespider) publish no IP list that the tool could use. Calling their visits fake, or real, would be a guess.
- **Options considered:** (a) treat them as spoofed; (b) treat them as verified on name alone; (c) give them their own label.
- **Chosen:** Label them "unverifiable", even with `--verify`. The report counts them under "Not verified". Bytespider's purpose rests on third-party reports, and the README says so.
- **Why:** The report says what it knows and what it does not know.
- **Trade-off accepted:** The user gets no verdict on these bots. The catalogue shows the vendor source or "No official doc reachable".
- **How we'd measure it (proposed):** Share of bot visits that are unverifiable in a typical report. Whether a vendor later publishes a list that closes the gap.
- **Evidence:** README "Bot catalogue" and "Open issues". Tests `test_meta_unverifiable_even_with_verify` and the Bytespider check in `tests/test_verify.py`.

## 6. Read the log line by line and cap memory

- **Context:** Access logs are large. One month can be hundreds of megabytes. Non-technical users should not need a big machine.
- **Options considered:** (a) load the whole file into memory; (b) stream lines and keep running counts.
- **Chosen:** Stream lines, and also read `.gz` files directly. Memory depends on distinct IPs and paths, not line count. Per bot, 100,000 IPs and 50,000 paths are tracked. Later paths are grouped as "(other paths)" and the report says so. A line over 64 KiB is skipped and counted as unparsed. A cut-off `.gz` keeps the lines read so far and shows a warning.
- **Why:** On a synthetic 1,000,000-line log (214 MB), peak memory was 20 to 33 MB.
- **Trade-off accepted:** Hard caps, which are disclosed. Very large sites may see grouped paths.
- **How we'd measure it (proposed):** Count of runs that hit a cap. Count of reports of out-of-memory or slow runs.
- **Evidence:** `iter_lines` in `crawlerlog/parsers.py`. README "Performance" and "Limitations". `docs/perf.md`. Tests `test_path_cap_uses_other_bucket` in `tests/test_report.py` and `test_truncated_gz_keeps_lines_and_reports` in `tests/test_improvements.py`.
