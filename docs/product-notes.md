# Product notes: AI Crawler Log Analyzer

Status: v0.1.0. Owner: Kunal Yadav.

## Problem

AI products now fetch website content for training, for AI search indexes, and on demand when a person asks an assistant about a page. Site owners cannot easily answer three questions: which of these bots visit, what do they read, and are they who they claim to be? User-agent text is trivially faked, vendor docs are scattered across sites, and the raw logs are large and unreadable to non-developers.

## Target users

- Marketers and site owners who need to decide whether to allow or block AI bots, and want evidence, not guesses.
- Agencies reporting on AI-bot activity for several clients.
- Developers and hosts who are asked these questions by the two groups above.

## Jobs to be done

- "Show me which AI bots hit my site last month, in plain language."
- "Tell me whether my blocking rules work (are bots getting 403/429?)."
- "Tell me which visits are fake, so I do not count or trust them."
- "Give me something I can paste into a client report or a spreadsheet."

## Why now

- Vendors document separate bots for training, search and user-requested fetching (OpenAI, Anthropic, Perplexity, Meta each list several), so one robots.txt decision no longer fits all.
- Per vendor docs, user-triggered fetchers may not follow robots.txt: Perplexity says Perplexity-User generally ignores robots.txt because a user initiated the request, and Meta says Meta-ExternalFetcher may bypass it. Logs are the only place to see this traffic.
- Several vendors publish IP lists (OpenAI, Anthropic, Perplexity, Common Crawl, Google, Apple), which makes real verification possible.
- Google-Extended and Applebot-Extended are robots.txt-only tokens; site owners see them in guides and expect them in logs. They never appear there.

## Key decisions and trade-offs

- **Standard library only, Python 3.9+.** Users run it from a downloaded zip with no install step. Cost: no fast parsing libraries; measured about 27,600 to 36,800 lines/sec wall time (39,300 to 48,700 by CPU time) on a busy laptop (docs/perf.md).
- **Streaming aggregation.** Memory depends on distinct IPs and paths, not line count (peak 20 to 33 MB for 1,000,000 lines). Cost: hard caps per bot, disclosed in the report.
- **Offline by default.** Logs hold visitor IPs; network use happens only with `--verify` or `--dns`. Cost: the default report cannot say "real or fake".
- **Vendor IP lists over user-agent trust.** A name match is a claim; IP membership is evidence. Cost: lists can lag, and some vendors (Meta, ByteDance) publish none, so those visits are labelled unverifiable rather than guessed.
- **Robots-only tokens handled explicitly.** Google-Extended and Applebot-Extended are catalogued but always flagged, with the vendor quote.
- **Demo with documentation IP ranges and a banner.** Lets anyone try the tool without their logs, with no risk of the demo being mistaken for real findings. Cost: demo verification results mean nothing about real crawlers.
- **CSV formula guard and `textContent` in the HTML report.** Log fields come from attackers (user agents, paths); outputs must not execute formulas or script.
- **Every bot cites a vendor source and access date.** Trust in the catalogue is the product. Cost: manual upkeep.

## Success metrics (to track; no results yet)

- Activation: share of people who run the demo and then run on their own log.
- Time to first report: minutes from opening the README to a report on their own log. Target to be set after observing a few users.
- Verification coverage: share of bot visits labelled verified or spoofed versus unverifiable, per report.
- Report usefulness: share of users who change a robots.txt or block rule after reading a report (ask by short follow-up).
- Catalogue freshness: days since last vendor-source check; count of vendor lists that fail to download.
- Support load: issues about log access or CDN real-IP problems (a known failure mode).

## Out of scope

- Hosted service, accounts, or dashboards over time.
- Blocking or editing server rules; the tool only reports.
- Non-AI bots and general web analytics.
- Judging whether training use of content is acceptable or legal.
- Real-time alerting.

## Risks

- Vendor IP lists or bot names change; stale catalogue gives wrong "spoofed" flags. Mitigation: dated sources, documented lag.
- Sites behind a CDN without real-IP logging show all bots as spoofed. Mitigation: README explains the fix; consider detecting it.
- Non-technical users cannot find or export logs (managed hosts keep few days; Kinsta up to 4). Mitigation: per-host instructions.
- Vendors without official docs (Bytespider) rest on third-party reports.
- Certificate errors on python.org macOS builds block list downloads. Mitigation: error hint and `--ca-file`.

## Roadmap candidates (next 3)

1. Detect the CDN real-IP problem (all bots from a handful of CDN addresses) and warn instead of reporting mass spoofing.
2. Compare two periods (this month vs last) to show change per bot and after a robots.txt edit.
3. A robots.txt checker: fetch the site's robots.txt and show which catalogued bots it allows or blocks, next to what they actually did.
