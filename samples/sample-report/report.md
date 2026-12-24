# AI crawler report for example.com

Generated 2026-12-24T22:48:58Z by ai-crawler-log-analyzer 0.1.0. All times are UTC.

> **Demo mode: IP lists loaded from local files. The lists and every IP address in this report are made up (documentation address ranges), so verified/spoofed results only show how the report works. They say nothing about real crawlers.**

## Summary

- 4,581 of 19,991 requests (22.92%) came from bots in the catalogue; 3,728 of them (18.65%) from AI bots.
- 256 bot visits (5.6%) came from IPs that failed verification (likely fake).
- Vendor lists change; a fresh IP may be missing from an older list, so treat 'spoofed' as 'not confirmed by the vendor list dated 2026-12-01'.
- 9.7% of AI bot requests got 403/429 (blocked or rate limited).

### Bot by bot

- GPTBot (OpenAI) visited 786 times; 1.1% of requests got 403/429. 0.4% of its requests got a 5xx server error. 100 of those visits (12.7%) came from IP addresses not on OpenAI's published list, so they are probably fake.
- ClaudeBot (Anthropic) visited 714 times; 13.2% of requests got 403/429, so it is partly being blocked. 0.1% of its requests got a 5xx server error. 45 of those visits (6.3%) came from IP addresses not on Anthropic's published list, so they are probably fake.
- Meta-ExternalAgent (Meta) visited 352 times; none of its requests got 403/429. This vendor publishes no IP list, so these visits cannot be checked.
- Bytespider (ByteDance) visited 300 times; 84.3% of requests got 403/429, so it is mostly being blocked. No official vendor documentation or IP list was found, so these visits cannot be checked.
- CCBot (Common Crawl) visited 218 times; none of its requests got 403/429. 6 of those visits (2.8%) came from IP addresses not on Common Crawl's published list, so they are probably fake.
- Google-Extended appeared 19 times in your logs. It is a robots.txt token only and never sends that user agent, so every one of those visits is fake.
- Applebot-Extended appeared 4 times in your logs. It is a robots.txt token only and never sends that user agent, so every one of those visits is fake.
- OAI-SearchBot (OpenAI) visited 307 times; none of its requests got 403/429. 0.3% of its requests got a 5xx server error. 8 of those visits (2.6%) came from IP addresses not on OpenAI's published list, so they are probably fake.
- PerplexityBot (Perplexity) visited 170 times; 2.9% of requests got 403/429. 0.6% of its requests got a 5xx server error. 28 of those visits (16.5%) came from IP addresses not on Perplexity's published list, so they are probably fake.
- Claude-SearchBot (Anthropic) visited 80 times; none of its requests got 403/429. All visits came from IP addresses on the vendor's published list.
- Meta-WebIndexer (Meta) visited 30 times; none of its requests got 403/429. This vendor publishes no IP list, so these visits cannot be checked.
- ChatGPT-User (OpenAI) visited 251 times; none of its requests got 403/429. 0.4% of its requests got a 5xx server error. 6 of those visits (2.4%) came from IP addresses not on OpenAI's published list, so they are probably fake.
- Claude-User (Anthropic) visited 87 times; none of its requests got 403/429. All visits came from IP addresses on the vendor's published list.
- Perplexity-User (Perplexity) visited 75 times; none of its requests got 403/429. 3 of those visits (4.0%) came from IP addresses not on Perplexity's published list, so they are probably fake.
- Meta-ExternalFetcher (Meta) visited 35 times; none of its requests got 403/429. This vendor publishes no IP list, so these visits cannot be checked.
- Googlebot (Google) visited 633 times; none of its requests got 403/429. 0.3% of its requests got a 5xx server error. 32 of those visits (5.1%) came from IP addresses not on Google's published list, so they are probably fake.
- Applebot (Apple) visited 197 times; none of its requests got 403/429. 1 of those visits (0.5%) came from IP addresses not on Apple's published list, so they are probably fake.
- FacebookExternalHit (Meta) visited 115 times; none of its requests got 403/429. This vendor publishes no IP list, so these visits cannot be checked.
- GoogleOther (Google) visited 73 times; none of its requests got 403/429. 4 of those visits (5.5%) came from IP addresses not on Google's published list, so they are probably fake.
- Meta-ExternalAds (Meta) visited 55 times; none of its requests got 403/429. This vendor publishes no IP list, so these visits cannot be checked.
- Google-CloudVertexBot (Google) visited 41 times; none of its requests got 403/429. All visits came from IP addresses on the vendor's published list.
- OAI-AdsBot (OpenAI) visited 39 times; none of its requests got 403/429. All visits came from IP addresses on the vendor's published list.

## Who is visiting

Visits are claimed by the user-agent text. "Verified" means the IP is on the vendor's published list (or passes reverse + forward DNS). "Not verified" = unverified + unverifiable (no list, or checking was off).

### Training

Collects pages that may be used to train AI models.

| Bot | Vendor | Visits | Data served | IPs | Verified | Spoofed | Not verified | 403/429 | 5xx |
|---|---|---|---|---|---|---|---|---|---|
| GPTBot | OpenAI | 786 | 23.8 MB | 99 | 686 | 100 | 0 | 1.1% | 0.4% |
| ClaudeBot | Anthropic | 714 | 20.0 MB | 57 | 669 | 45 | 0 | 13.2% | 0.1% |
| Meta-ExternalAgent | Meta | 352 | 11.2 MB | 30 | 0 | 0 | 352 | 0.0% | 0.0% |
| Bytespider | ByteDance | 300 | 1.4 MB | 30 | 0 | 0 | 300 | 84.3% | 0.0% |
| CCBot | Common Crawl | 218 | 7.6 MB | 20 | 212 | 6 | 0 | 0.0% | 0.0% |
| Google-Extended | Google | 19 | 810.7 KB | 19 | 0 | 19 | 0 | 0.0% | 0.0% |
| Applebot-Extended | Apple | 4 | 210.6 KB | 4 | 0 | 4 | 0 | 0.0% | 0.0% |

### AI search

Builds an AI search index so pages can be shown and linked in AI answers.

| Bot | Vendor | Visits | Data served | IPs | Verified | Spoofed | Not verified | 403/429 | 5xx |
|---|---|---|---|---|---|---|---|---|---|
| OAI-SearchBot | OpenAI | 307 | 10.0 MB | 22 | 299 | 8 | 0 | 0.0% | 0.3% |
| PerplexityBot | Perplexity | 170 | 5.0 MB | 41 | 142 | 28 | 0 | 2.9% | 0.6% |
| Claude-SearchBot | Anthropic | 80 | 2.5 MB | 14 | 80 | 0 | 0 | 0.0% | 0.0% |
| Meta-WebIndexer | Meta | 30 | 1.1 MB | 22 | 0 | 0 | 30 | 0.0% | 0.0% |

### User-triggered fetchers

Fetches a page because a person asked an AI assistant about it (not a crawl).

| Bot | Vendor | Visits | Data served | IPs | Verified | Spoofed | Not verified | 403/429 | 5xx |
|---|---|---|---|---|---|---|---|---|---|
| ChatGPT-User | OpenAI | 251 | 8.7 MB | 20 | 245 | 6 | 0 | 0.0% | 0.4% |
| Claude-User | Anthropic | 87 | 3.0 MB | 14 | 87 | 0 | 0 | 0.0% | 0.0% |
| Perplexity-User | Perplexity | 75 | 2.6 MB | 17 | 72 | 3 | 0 | 0.0% | 0.0% |
| Meta-ExternalFetcher | Meta | 35 | 1.2 MB | 22 | 0 | 0 | 35 | 0.0% | 0.0% |

### Search engines

Classic search engine crawlers, listed for comparison.

| Bot | Vendor | Visits | Data served | IPs | Verified | Spoofed | Not verified | 403/429 | 5xx |
|---|---|---|---|---|---|---|---|---|---|
| Googlebot | Google | 633 | 19.8 MB | 48 | 601 | 32 | 0 | 0.0% | 0.3% |
| Applebot | Apple | 197 | 6.4 MB | 15 | 196 | 1 | 0 | 0.0% | 0.0% |

### Other

Other vendor bots (ads checks, link previews).

| Bot | Vendor | Visits | Data served | IPs | Verified | Spoofed | Not verified | 403/429 | 5xx |
|---|---|---|---|---|---|---|---|---|---|
| FacebookExternalHit | Meta | 115 | 4.5 MB | 29 | 0 | 0 | 115 | 0.0% | 0.0% |
| GoogleOther | Google | 73 | 2.6 MB | 21 | 69 | 4 | 0 | 0.0% | 0.0% |
| Meta-ExternalAds | Meta | 55 | 1.8 MB | 27 | 0 | 0 | 55 | 0.0% | 0.0% |
| Google-CloudVertexBot | Google | 41 | 1.2 MB | 16 | 41 | 0 | 0 | 0.0% | 0.0% |
| OAI-AdsBot | OpenAI | 39 | 1.5 MB | 14 | 39 | 0 | 0 | 0.0% | 0.0% |

## Visits per bot per day

| Date | GPTBot | ClaudeBot | Meta-ExternalAgent | Bytespider | CCBot | Google-Extended | Applebot-Extended | OAI-SearchBot | PerplexityBot | Claude-SearchBot | Meta-WebIndexer | ChatGPT-User | Claude-User | Perplexity-User | Meta-ExternalFetcher | Googlebot | Applebot | FacebookExternalHit | GoogleOther | Meta-ExternalAds | Google-CloudVertexBot | OAI-AdsBot |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-07 | 71 | 43 | 22 | 12 | 19 | 3 |  | 23 | 19 | 3 | 1 | 20 | 7 | 7 | 1 | 51 | 15 | 6 | 2 | 1 | 4 | 2 |
| 2026-12-08 | 58 | 41 | 21 | 23 | 16 | 1 |  | 19 | 10 | 9 | 2 | 15 | 7 | 7 | 2 | 51 | 21 | 6 | 5 | 5 | 2 | 3 |
| 2026-12-09 | 61 | 57 | 18 | 21 | 13 |  |  | 34 | 8 | 5 | 1 | 23 | 9 | 5 | 2 | 44 | 16 | 9 | 6 | 3 | 3 | 1 |
| 2026-12-10 | 57 | 50 | 30 | 28 | 16 | 4 |  | 22 | 17 | 7 | 1 | 19 | 4 | 8 | 1 | 40 | 13 | 11 | 9 | 4 | 8 | 5 |
| 2026-12-11 | 55 | 53 | 20 | 18 | 21 | 1 |  | 18 | 17 | 6 | 5 | 26 | 13 | 6 | 1 | 50 | 16 | 5 | 5 | 7 | 1 | 4 |
| 2026-12-12 | 49 | 52 | 23 | 17 | 13 | 2 |  | 16 | 11 | 6 | 2 | 16 | 5 | 3 | 3 | 46 | 8 | 9 | 3 | 4 | 2 | 3 |
| 2026-12-13 | 54 | 58 | 29 | 21 | 16 |  |  | 17 | 17 | 10 | 3 | 15 | 3 | 3 | 1 | 45 | 15 | 10 | 6 | 4 | 2 | 5 |
| 2026-12-14 | 55 | 57 | 31 | 27 | 20 | 3 |  | 18 | 10 | 4 | 2 | 13 | 4 | 4 | 1 | 42 | 11 | 7 | 5 | 7 | 3 | 2 |
| 2026-12-15 | 66 | 39 | 27 | 26 | 15 |  |  | 20 | 10 | 5 | 3 | 26 | 6 | 4 | 4 | 37 | 14 | 9 | 4 | 3 | 1 | 2 |
| 2026-12-16 | 45 | 49 | 27 | 22 | 16 | 1 | 1 | 24 | 10 | 2 | 2 | 20 | 10 | 4 | 4 | 43 | 11 | 6 | 9 | 2 | 3 |  |
| 2026-12-17 | 53 | 58 | 32 | 17 | 10 | 1 | 1 | 40 | 14 | 5 | 4 | 17 | 4 | 9 | 5 | 44 | 8 | 4 | 6 | 2 | 5 | 4 |
| 2026-12-18 | 54 | 51 | 22 | 27 | 12 |  |  | 19 | 7 | 6 |  | 10 | 8 | 5 | 2 | 38 | 17 | 13 | 6 | 2 | 1 |  |
| 2026-12-19 | 48 | 60 | 23 | 21 | 16 | 1 | 2 | 13 | 9 | 6 | 1 | 14 | 1 | 7 | 4 | 53 | 17 | 10 | 2 | 2 | 5 | 2 |
| 2026-12-20 | 60 | 46 | 27 | 20 | 15 | 2 |  | 24 | 11 | 6 | 3 | 17 | 6 | 3 | 4 | 49 | 15 | 10 | 5 | 9 | 1 | 6 |

## Top pages per bot

Top 10 paths each (query strings removed unless --keep-query was used).

### GPTBot

| Path | Visits |
|---|---|
| `/robots.txt` | 34 |
| `/features` | 30 |
| `/docs/` | 24 |
| `/` | 23 |
| `/blog/customer-story-retail` | 20 |
| `/pricing` | 20 |
| `/blog/` | 17 |
| `/blog/ai-search-visibility` | 17 |
| `/about` | 16 |
| `/blog/cloudflare-bot-settings` | 16 |

### ClaudeBot

| Path | Visits |
|---|---|
| `/docs/` | 25 |
| `/features` | 21 |
| `/contact` | 20 |
| `/robots.txt` | 20 |
| `/blog/` | 18 |
| `/pricing` | 18 |
| `/about` | 15 |
| `/blog/crawl-budget` | 15 |
| `/blog/ip-verification` | 15 |
| `/blog/structured-data-intro` | 15 |

### Meta-ExternalAgent

| Path | Visits |
|---|---|
| `/robots.txt` | 17 |
| `/features` | 14 |
| `/pricing` | 12 |
| `/contact` | 11 |
| `/docs/billing` | 10 |
| `/about` | 9 |
| `/blog/apache-log-formats` | 9 |
| `/` | 8 |
| `/blog/cloudflare-bot-settings` | 8 |
| `/blog/security-update` | 8 |

### Bytespider

| Path | Visits |
|---|---|
| `/features` | 11 |
| `/about` | 10 |
| `/` | 9 |
| `/blog/` | 9 |
| `/blog/block-gptbot` | 9 |
| `/robots.txt` | 8 |
| `/blog/bot-traffic-costs` | 7 |
| `/blog/sitemap-best-practices` | 7 |
| `/blog/structured-data-intro` | 7 |
| `/blog/user-agent-spoofing` | 7 |

### CCBot

| Path | Visits |
|---|---|
| `/contact` | 8 |
| `/docs/` | 8 |
| `/docs/changelog` | 8 |
| `/robots.txt` | 8 |
| `/docs/cli` | 7 |
| `/pricing` | 7 |
| `/blog/` | 6 |
| `/blog/ai-search-visibility` | 6 |
| `/blog/log-analysis-101` | 6 |
| `/docs/api-reference` | 6 |

### Google-Extended

| Path | Visits |
|---|---|
| `/blog/bot-traffic-costs` | 2 |
| `/blog/site-speed-tips` | 2 |
| `/` | 1 |
| `/about` | 1 |
| `/blog/apache-log-formats` | 1 |
| `/blog/api-changelog` | 1 |
| `/blog/case-study-saas` | 1 |
| `/blog/content-freshness` | 1 |
| `/blog/customer-story-retail` | 1 |
| `/blog/old-post-5` | 1 |

### Applebot-Extended

| Path | Visits |
|---|---|
| `/blog/release-notes-q4` | 1 |
| `/blog/robots-txt-guide` | 1 |
| `/docs/migration` | 1 |
| `/sitemap.xml` | 1 |

### OAI-SearchBot

| Path | Visits |
|---|---|
| `/pricing` | 15 |
| `/robots.txt` | 13 |
| `/` | 10 |
| `/docs/glossary` | 10 |
| `/blog/` | 9 |
| `/docs/getting-started` | 9 |
| `/sitemap.xml` | 9 |
| `/blog/security-update` | 8 |
| `/features` | 8 |
| `/blog/block-gptbot` | 7 |

### PerplexityBot

| Path | Visits |
|---|---|
| `/robots.txt` | 8 |
| `/about` | 6 |
| `/docs/sdk-javascript` | 6 |
| `/` | 5 |
| `/blog/cdn-bot-rules` | 5 |
| `/blog/release-notes-q4` | 5 |
| `/blog/user-agent-spoofing` | 5 |
| `/blog/` | 4 |
| `/blog/cloudflare-bot-settings` | 4 |
| `/blog/ip-verification` | 4 |

### Claude-SearchBot

| Path | Visits |
|---|---|
| `/features` | 5 |
| `/blog/` | 4 |
| `/blog/case-study-saas` | 4 |
| `/blog/release-notes-q4` | 4 |
| `/pricing` | 4 |
| `/about` | 3 |
| `/blog/apache-log-formats` | 3 |
| `/blog/security-update` | 3 |
| `/docs/` | 3 |
| `/docs/errors` | 3 |

### Meta-WebIndexer

| Path | Visits |
|---|---|
| `/about` | 2 |
| `/blog/release-notes-q4` | 2 |
| `/contact` | 2 |
| `/docs/` | 2 |
| `/docs/configuration` | 2 |
| `/blog/ai-search-visibility` | 1 |
| `/blog/api-changelog` | 1 |
| `/blog/cdn-bot-rules` | 1 |
| `/blog/citation-tracking` | 1 |
| `/blog/cloudflare-bot-settings` | 1 |

### ChatGPT-User

| Path | Visits |
|---|---|
| `/docs/getting-started` | 41 |
| `/docs/api-reference` | 39 |
| `/` | 38 |
| `/blog/robots-txt-guide` | 33 |
| `/pricing` | 32 |
| `/features` | 31 |
| `/blog/how-ai-crawlers-work` | 25 |
| `/blog/old-post-7` | 2 |
| `/blog/old-post-11` | 1 |
| `/blog/old-post-12` | 1 |

### Claude-User

| Path | Visits |
|---|---|
| `/docs/api-reference` | 19 |
| `/pricing` | 16 |
| `/features` | 14 |
| `/blog/robots-txt-guide` | 13 |
| `/docs/getting-started` | 9 |
| `/blog/how-ai-crawlers-work` | 6 |
| `/` | 5 |
| `/blog/old-post-22` | 1 |
| `/blog/old-post-27` | 1 |
| `/blog/old-post-3` | 1 |

### Perplexity-User

| Path | Visits |
|---|---|
| `/blog/robots-txt-guide` | 14 |
| `/` | 13 |
| `/docs/api-reference` | 11 |
| `/features` | 10 |
| `/pricing` | 9 |
| `/docs/getting-started` | 8 |
| `/blog/how-ai-crawlers-work` | 6 |
| `/blog/old-post-3` | 2 |
| `/blog/old-post-10` | 1 |
| `/blog/old-post-17` | 1 |

### Meta-ExternalFetcher

| Path | Visits |
|---|---|
| `/pricing` | 9 |
| `/docs/api-reference` | 7 |
| `/docs/getting-started` | 7 |
| `/` | 3 |
| `/blog/how-ai-crawlers-work` | 3 |
| `/blog/robots-txt-guide` | 3 |
| `/features` | 3 |

### Googlebot

| Path | Visits |
|---|---|
| `/docs/` | 30 |
| `/` | 28 |
| `/robots.txt` | 20 |
| `/blog/bot-traffic-costs` | 19 |
| `/blog/cdn-bot-rules` | 18 |
| `/features` | 17 |
| `/pricing` | 16 |
| `/about` | 15 |
| `/blog/sitemap-best-practices` | 15 |
| `/blog/user-agent-spoofing` | 15 |

### Applebot

| Path | Visits |
|---|---|
| `/docs/` | 9 |
| `/robots.txt` | 9 |
| `/blog/` | 7 |
| `/blog/robots-txt-guide` | 7 |
| `/blog/block-gptbot` | 6 |
| `/blog/cdn-bot-rules` | 6 |
| `/contact` | 6 |
| `/pricing` | 6 |
| `/` | 5 |
| `/blog/crawl-budget` | 5 |

### FacebookExternalHit

| Path | Visits |
|---|---|
| `/pricing` | 22 |
| `/docs/getting-started` | 19 |
| `/docs/api-reference` | 17 |
| `/` | 15 |
| `/features` | 15 |
| `/blog/robots-txt-guide` | 14 |
| `/blog/how-ai-crawlers-work` | 12 |
| `/blog/old-post-26` | 1 |

### GoogleOther

| Path | Visits |
|---|---|
| `/` | 3 |
| `/blog/ai-search-visibility` | 3 |
| `/blog/cdn-bot-rules` | 3 |
| `/blog/monitoring-crawl-errors` | 3 |
| `/blog/nginx-log-formats` | 3 |
| `/docs/faq` | 3 |
| `/about` | 2 |
| `/blog/` | 2 |
| `/blog/api-changelog` | 2 |
| `/blog/citation-tracking` | 2 |

### Meta-ExternalAds

| Path | Visits |
|---|---|
| `/` | 11 |
| `/blog/how-ai-crawlers-work` | 10 |
| `/blog/robots-txt-guide` | 9 |
| `/docs/api-reference` | 9 |
| `/docs/getting-started` | 8 |
| `/features` | 4 |
| `/pricing` | 4 |

### Google-CloudVertexBot

| Path | Visits |
|---|---|
| `/robots.txt` | 4 |
| `/blog/bot-traffic-costs` | 3 |
| `/docs/configuration` | 3 |
| `/` | 2 |
| `/blog/` | 2 |
| `/blog/case-study-saas` | 2 |
| `/blog/customer-story-retail` | 2 |
| `/blog/log-analysis-101` | 2 |
| `/blog/release-notes-q4` | 2 |
| `/blog/robots-txt-guide` | 2 |

### OAI-AdsBot

| Path | Visits |
|---|---|
| `/docs/getting-started` | 8 |
| `/blog/robots-txt-guide` | 7 |
| `/blog/how-ai-crawlers-work` | 6 |
| `/` | 5 |
| `/docs/api-reference` | 5 |
| `/features` | 5 |
| `/pricing` | 3 |

## HTTP status codes

| Bot | 200 | 301 | 403 | 404 | 429 | 500 | 503 |
|---|---|---|---|---|---|---|---|
| GPTBot | 712 | 6 | 9 | 56 |  | 2 | 1 |
| ClaudeBot | 577 | 4 | 50 | 38 | 44 |  | 1 |
| Meta-ExternalAgent | 321 | 1 |  | 30 |  |  |  |
| Bytespider | 40 |  | 216 | 7 | 37 |  |  |
| CCBot | 203 | 2 |  | 13 |  |  |  |
| Google-Extended | 19 |  |  |  |  |  |  |
| Applebot-Extended | 4 |  |  |  |  |  |  |
| OAI-SearchBot | 282 | 4 |  | 20 |  | 1 |  |
| PerplexityBot | 144 | 1 |  | 19 | 5 | 1 |  |
| Claude-SearchBot | 75 | 2 |  | 3 |  |  |  |
| Meta-WebIndexer | 27 | 2 |  | 1 |  |  |  |
| ChatGPT-User | 235 | 3 |  | 12 |  |  | 1 |
| Claude-User | 82 |  |  | 5 |  |  |  |
| Perplexity-User | 69 | 2 |  | 4 |  |  |  |
| Meta-ExternalFetcher | 34 | 1 |  |  |  |  |  |
| Googlebot | 570 | 11 |  | 50 |  |  | 2 |
| Applebot | 178 | 4 |  | 15 |  |  |  |
| FacebookExternalHit | 114 |  |  | 1 |  |  |  |
| GoogleOther | 68 | 1 |  | 4 |  |  |  |
| Meta-ExternalAds | 55 |  |  |  |  |  |  |
| Google-CloudVertexBot | 39 |  |  | 2 |  |  |  |
| OAI-AdsBot | 39 |  |  |  |  |  |  |

403 and 429 mean your server or CDN refused or rate-limited the request. 5xx are server errors.

## Data served (bytes)

| Bot | Bytes sent | Average per visit |
|---|---|---|
| GPTBot | 23.8 MB | 31.1 KB |
| ClaudeBot | 20.0 MB | 28.7 KB |
| Meta-ExternalAgent | 11.2 MB | 32.6 KB |
| Bytespider | 1.4 MB | 4.9 KB |
| CCBot | 7.6 MB | 35.6 KB |
| Google-Extended | 810.7 KB | 42.7 KB |
| Applebot-Extended | 210.6 KB | 52.6 KB |
| OAI-SearchBot | 10.0 MB | 33.4 KB |
| PerplexityBot | 5.0 MB | 29.9 KB |
| Claude-SearchBot | 2.5 MB | 32.5 KB |
| Meta-WebIndexer | 1.1 MB | 36.7 KB |
| ChatGPT-User | 8.7 MB | 35.6 KB |
| Claude-User | 3.0 MB | 35.9 KB |
| Perplexity-User | 2.6 MB | 35.0 KB |
| Meta-ExternalFetcher | 1.2 MB | 36.5 KB |
| Googlebot | 19.8 MB | 32.1 KB |
| Applebot | 6.4 MB | 33.4 KB |
| FacebookExternalHit | 4.5 MB | 40.4 KB |
| GoogleOther | 2.6 MB | 37.0 KB |
| Meta-ExternalAds | 1.8 MB | 32.7 KB |
| Google-CloudVertexBot | 1.2 MB | 29.3 KB |
| OAI-AdsBot | 1.5 MB | 39.0 KB |

## Spoofed visits

These visits claim to be a bot, but the IP is not in the vendor's published list (or, for robots.txt-only tokens, the vendor says that user agent never exists).

| Claimed bot | Spoofed visits | Share of its visits | Spoofing IPs | Top IPs (visits) |
|---|---|---|---|---|
| GPTBot | 100 | 12.7% | 85 | `203.0.113.146 (3)`, `2001:db8:bad::8 (2)`, `2001:db8:bad::c (2)` |
| ClaudeBot | 45 | 6.3% | 43 | `203.0.113.190 (2)`, `203.0.113.32 (2)`, `2001:db8:bad::10 (1)` |
| CCBot | 6 | 2.8% | 6 | `2001:db8:bad::a (1)`, `203.0.113.121 (1)`, `203.0.113.16 (1)` |
| Google-Extended | 19 | 100.0% | 19 | `2001:db8:bad::5 (1)`, `2001:db8:bad::7 (1)`, `203.0.113.117 (1)` |
| Applebot-Extended | 4 | 100.0% | 4 | `2001:db8:bad::14 (1)`, `203.0.113.158 (1)`, `203.0.113.249 (1)` |
| OAI-SearchBot | 8 | 2.6% | 8 | `203.0.113.124 (1)`, `203.0.113.15 (1)`, `203.0.113.159 (1)` |
| PerplexityBot | 28 | 16.5% | 27 | `203.0.113.197 (2)`, `2001:db8:bad::12 (1)`, `2001:db8:bad::15 (1)` |
| ChatGPT-User | 6 | 2.4% | 6 | `203.0.113.118 (1)`, `203.0.113.126 (1)`, `203.0.113.139 (1)` |
| Perplexity-User | 3 | 4.0% | 3 | `203.0.113.179 (1)`, `203.0.113.197 (1)`, `203.0.113.84 (1)` |
| Googlebot | 32 | 5.1% | 31 | `203.0.113.207 (2)`, `2001:db8:bad::11 (1)`, `2001:db8:bad::c (1)` |
| Applebot | 1 | 0.5% | 1 | `203.0.113.139 (1)` |
| GoogleOther | 4 | 5.5% | 4 | `203.0.113.164 (1)`, `203.0.113.211 (1)`, `203.0.113.41 (1)` |

Full list: spoofed_ips.csv (237 IPs).

## robots.txt fetches

| Bot | robots.txt fetches | Total visits |
|---|---|---|
| GPTBot | 34 | 786 |
| ClaudeBot | 20 | 714 |
| Meta-ExternalAgent | 17 | 352 |
| Bytespider | 8 | 300 |
| CCBot | 8 | 218 |
| OAI-SearchBot | 13 | 307 |
| PerplexityBot | 8 | 170 |
| Claude-SearchBot | 2 | 80 |
| Meta-WebIndexer | 0 | 30 |
| ChatGPT-User | 0 | 251 |
| Claude-User | 0 | 87 |
| Perplexity-User | 0 | 75 |
| Meta-ExternalFetcher | 0 | 35 |
| Googlebot | 20 | 633 |
| Applebot | 9 | 197 |
| FacebookExternalHit | 0 | 115 |
| GoogleOther | 1 | 73 |
| Meta-ExternalAds | 0 | 55 |
| Google-CloudVertexBot | 4 | 41 |
| OAI-AdsBot | 0 | 39 |

A bot with many visits and zero robots.txt fetches may not be reading your rules. Some user-triggered fetchers skip robots.txt by design.

## Robots tokens that never appear in logs

- **Google-Extended** (Google): Robots.txt token only. Google: 'Google-Extended doesn't have a separate HTTP request user agent string.' It never appears in access logs; a log line claiming to be Google-Extended is not a real Google crawler. **19 log lines claimed this name; they are fake.**
- **Applebot-Extended** (Apple): Robots.txt token only. Apple: 'Applebot-Extended does not crawl webpages.' It never appears in access logs as a real crawler. **4 log lines claimed this name; they are fake.**

## Verification sources

Verification mode: published IP lists.

| IP list URL | List creationTime | Fetched at (UTC) | Origin | Prefixes |
|---|---|---|---|---|
| `https://openai.com/searchbot.json` | 2026-12-01T00:00:00.000000 | 2026-12-24T22:48:57Z | local file (demo) | 1 |
| `https://openai.com/gptbot.json` | 2026-12-01T00:00:00.000000 | 2026-12-24T22:48:57Z | local file (demo) | 1 |
| `https://www.perplexity.ai/perplexitybot.json` | 2026-12-01T00:00:00.000000 | 2026-12-24T22:48:57Z | local file (demo) | 1 |
| `https://index.commoncrawl.org/ccbot.json` | 2026-12-01T00:00:00.000000 | 2026-12-24T22:48:57Z | local file (demo) | 1 |
| `https://developers.google.com/static/crawling/ipranges/common-crawlers.json` | 2026-12-01T00:00:00.000000 | 2026-12-24T22:48:57Z | local file (demo) | 2 |
| `https://www.perplexity.ai/perplexity-user.json` | 2026-12-01T00:00:00.000000 | 2026-12-24T22:48:57Z | local file (demo) | 1 |
| `https://claude.com/crawling/bots.json` | 2026-12-01T00:00:00.000000 | 2026-12-24T22:48:57Z | local file (demo) | 1 |
| `https://search.developer.apple.com/applebot.json` | 2026-12-01T00:00:00.000000 | 2026-12-24T22:48:57Z | local file (demo) | 1 |
| `https://openai.com/chatgpt-user.json` | 2026-12-01T00:00:00.000000 | 2026-12-24T22:48:57Z | local file (demo) | 1 |
| `https://openai.com/adsbot.json` | 2026-12-01T00:00:00.000000 | 2026-12-24T22:48:57Z | local file (demo) | 1 |

## Parse stats

| Metric | Value |
|---|---|
| Files | access.log.gz |
| Lines read | 20,000 |
| Parsed | 19,991 |
| Unparsed (skipped) | 9 |
| Bot lines | 4,581 |
| Other lines | 15,410 |
| First request (UTC) | 2026-12-07T00:00:01Z |
| Last request (UTC) | 2026-12-20T23:58:14Z |
