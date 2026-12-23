# AI crawler report for example.com

Generated 2026-12-23T09:13:27Z by ai-crawler-log-analyzer 0.1.0. All times are UTC.

> **Demo mode: IP lists loaded from local files. The lists and every IP address in this report are made up (documentation address ranges), so verified/spoofed results only show how the report works. They say nothing about real crawlers.**

## Summary

- 4,326 of 19,989 requests (21.64%) came from bots in the catalogue; 3,484 of them (17.43%) from AI bots.
- 264 bot visits (6.1%) came from IPs that failed verification (likely fake).
- Vendor lists change; a fresh IP may be missing from an older list, so treat 'spoofed' as 'not confirmed by the vendor list dated 2026-12-01'.
- 10.7% of AI bot requests got 403/429 (blocked or rate limited).

### Bot by bot

- GPTBot (OpenAI) visited 776 times; 1.2% of requests got 403/429. 0.5% of its requests got a 5xx server error. 97 of those visits (12.5%) came from IP addresses not on OpenAI's published list, so they are probably fake.
- ClaudeBot (Anthropic) visited 715 times; 14.1% of requests got 403/429, so it is partly being blocked. 0.1% of its requests got a 5xx server error. 47 of those visits (6.6%) came from IP addresses not on Anthropic's published list, so they are probably fake.
- Meta-ExternalAgent (Meta) visited 349 times; none of its requests got 403/429. 0.3% of its requests got a 5xx server error. This vendor publishes no IP list, so these visits cannot be checked.
- Bytespider (ByteDance) visited 314 times; 81.8% of requests got 403/429, so it is mostly being blocked. No official vendor documentation or IP list was found, so these visits cannot be checked.
- CCBot (Common Crawl) visited 221 times; none of its requests got 403/429. 6 of those visits (2.7%) came from IP addresses not on Common Crawl's published list, so they are probably fake.
- Google-Extended appeared 22 times in your logs. It is a robots.txt token only and never sends that user agent, so every one of those visits is fake.
- Applebot-Extended appeared 4 times in your logs. It is a robots.txt token only and never sends that user agent, so every one of those visits is fake.
- OAI-SearchBot (OpenAI) visited 326 times; none of its requests got 403/429. 0.3% of its requests got a 5xx server error. 6 of those visits (1.8%) came from IP addresses not on OpenAI's published list, so they are probably fake.
- PerplexityBot (Perplexity) visited 194 times; 2.6% of requests got 403/429. 0.5% of its requests got a 5xx server error. 31 of those visits (16.0%) came from IP addresses not on Perplexity's published list, so they are probably fake.
- Claude-SearchBot (Anthropic) visited 81 times; none of its requests got 403/429. All visits came from IP addresses on the vendor's published list.
- Meta-WebIndexer (Meta) visited 30 times; none of its requests got 403/429. This vendor publishes no IP list, so these visits cannot be checked.
- ChatGPT-User (OpenAI) visited 253 times; none of its requests got 403/429. 0.4% of its requests got a 5xx server error. 6 of those visits (2.4%) came from IP addresses not on OpenAI's published list, so they are probably fake.
- Claude-User (Anthropic) visited 85 times; none of its requests got 403/429. All visits came from IP addresses on the vendor's published list.
- Perplexity-User (Perplexity) visited 55 times; none of its requests got 403/429. 2 of those visits (3.6%) came from IP addresses not on Perplexity's published list, so they are probably fake.
- Meta-ExternalFetcher (Meta) visited 49 times; none of its requests got 403/429. This vendor publishes no IP list, so these visits cannot be checked.
- Googlebot (Google) visited 647 times; none of its requests got 403/429. 0.2% of its requests got a 5xx server error. 39 of those visits (6.0%) came from IP addresses not on Google's published list, so they are probably fake.
- Applebot (Apple) visited 169 times; none of its requests got 403/429. 4 of those visits (2.4%) came from IP addresses not on Apple's published list, so they are probably fake.
- OAI-AdsBot (OpenAI) visited 36 times; none of its requests got 403/429. All visits came from IP addresses on the vendor's published list.

## Who is visiting

Visits are claimed by the user-agent text. "Verified" means the IP is on the vendor's published list (or passes reverse + forward DNS). "Not verified" = unverified + unverifiable (no list, or checking was off).

### Training

Collects pages that may be used to train AI models.

| Bot | Vendor | Visits | Data served | IPs | Verified | Spoofed | Not verified | 403/429 | 5xx |
|---|---|---|---|---|---|---|---|---|---|
| GPTBot | OpenAI | 776 | 23.9 MB | 96 | 679 | 97 | 0 | 1.2% | 0.5% |
| ClaudeBot | Anthropic | 715 | 19.2 MB | 58 | 668 | 47 | 0 | 14.1% | 0.1% |
| Meta-ExternalAgent | Meta | 349 | 11.3 MB | 30 | 0 | 0 | 349 | 0.0% | 0.3% |
| Bytespider | ByteDance | 314 | 1.7 MB | 30 | 0 | 0 | 314 | 81.8% | 0.0% |
| CCBot | Common Crawl | 221 | 7.1 MB | 20 | 215 | 6 | 0 | 0.0% | 0.0% |
| Google-Extended | Google | 22 | 830.2 KB | 21 | 0 | 22 | 0 | 0.0% | 0.0% |
| Applebot-Extended | Apple | 4 | 201.0 KB | 4 | 0 | 4 | 0 | 0.0% | 0.0% |

### AI search

Builds an AI search index so pages can be shown and linked in AI answers.

| Bot | Vendor | Visits | Data served | IPs | Verified | Spoofed | Not verified | 403/429 | 5xx |
|---|---|---|---|---|---|---|---|---|---|
| OAI-SearchBot | OpenAI | 326 | 10.3 MB | 20 | 320 | 6 | 0 | 0.0% | 0.3% |
| PerplexityBot | Perplexity | 194 | 5.6 MB | 43 | 163 | 31 | 0 | 2.6% | 0.5% |
| Claude-SearchBot | Anthropic | 81 | 2.6 MB | 14 | 81 | 0 | 0 | 0.0% | 0.0% |
| Meta-WebIndexer | Meta | 30 | 1.1 MB | 20 | 0 | 0 | 30 | 0.0% | 0.0% |

### User-triggered fetchers

Fetches a page because a person asked an AI assistant about it (not a crawl).

| Bot | Vendor | Visits | Data served | IPs | Verified | Spoofed | Not verified | 403/429 | 5xx |
|---|---|---|---|---|---|---|---|---|---|
| ChatGPT-User | OpenAI | 253 | 9.2 MB | 20 | 247 | 6 | 0 | 0.0% | 0.4% |
| Claude-User | Anthropic | 85 | 3.1 MB | 14 | 85 | 0 | 0 | 0.0% | 0.0% |
| Perplexity-User | Perplexity | 55 | 1.9 MB | 16 | 53 | 2 | 0 | 0.0% | 0.0% |
| Meta-ExternalFetcher | Meta | 49 | 1.6 MB | 23 | 0 | 0 | 49 | 0.0% | 0.0% |

### Search engines

Classic search engine crawlers, listed for comparison.

| Bot | Vendor | Visits | Data served | IPs | Verified | Spoofed | Not verified | 403/429 | 5xx |
|---|---|---|---|---|---|---|---|---|---|
| Googlebot | Google | 647 | 20.9 MB | 56 | 608 | 39 | 0 | 0.0% | 0.2% |
| Applebot | Apple | 169 | 5.6 MB | 18 | 165 | 4 | 0 | 0.0% | 0.0% |

### Other

Other vendor bots (ads checks, link previews).

| Bot | Vendor | Visits | Data served | IPs | Verified | Spoofed | Not verified | 403/429 | 5xx |
|---|---|---|---|---|---|---|---|---|---|
| OAI-AdsBot | OpenAI | 36 | 1.3 MB | 12 | 36 | 0 | 0 | 0.0% | 0.0% |

## Visits per bot per day

| Date | GPTBot | ClaudeBot | Meta-ExternalAgent | Bytespider | CCBot | Google-Extended | Applebot-Extended | OAI-SearchBot | PerplexityBot | Claude-SearchBot | Meta-WebIndexer | ChatGPT-User | Claude-User | Perplexity-User | Meta-ExternalFetcher | Googlebot | Applebot | OAI-AdsBot |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-07 | 73 | 38 | 26 | 9 | 19 | 1 | 1 | 21 | 19 | 4 | 1 | 19 | 8 | 5 | 3 | 52 | 7 | 3 |
| 2026-12-08 | 51 | 45 | 23 | 24 | 19 |  |  | 24 | 17 | 8 | 1 | 13 | 8 | 7 | 3 | 53 | 15 | 2 |
| 2026-12-09 | 62 | 51 | 17 | 27 | 14 | 2 | 1 | 33 | 12 | 9 | 3 | 20 | 3 | 3 | 4 | 43 | 11 | 1 |
| 2026-12-10 | 57 | 55 | 29 | 25 | 19 | 3 | 1 | 19 | 22 | 7 | 3 | 20 | 8 | 5 | 4 | 46 | 15 | 4 |
| 2026-12-11 | 47 | 53 | 25 | 23 | 17 | 2 |  | 22 | 19 | 9 |  | 19 | 7 | 4 | 2 | 44 | 10 | 3 |
| 2026-12-12 | 54 | 58 | 27 | 22 | 16 | 2 |  | 16 | 10 | 4 | 3 | 18 | 5 | 1 | 2 | 53 | 10 | 1 |
| 2026-12-13 | 50 | 58 | 27 | 21 | 12 | 2 |  | 16 | 15 | 9 | 1 | 16 | 5 | 6 | 8 | 41 | 10 | 5 |
| 2026-12-14 | 53 | 54 | 27 | 25 | 14 |  |  | 22 | 6 | 4 | 1 | 18 | 3 | 4 | 3 | 47 | 15 | 3 |
| 2026-12-15 | 61 | 44 | 26 | 26 | 14 |  |  | 21 | 14 | 2 | 4 | 20 | 4 | 3 | 5 | 42 | 11 | 2 |
| 2026-12-16 | 49 | 50 | 28 | 24 | 16 | 5 |  | 28 | 6 | 5 | 5 | 19 | 11 |  | 2 | 42 | 13 |  |
| 2026-12-17 | 56 | 59 | 27 | 18 | 14 | 2 |  | 43 | 20 | 4 | 2 | 22 | 3 | 4 | 2 | 40 | 17 | 4 |
| 2026-12-18 | 55 | 49 | 23 | 29 | 11 | 1 |  | 22 | 12 | 5 | 1 | 14 | 9 | 6 | 5 | 39 | 11 | 3 |
| 2026-12-19 | 47 | 54 | 18 | 17 | 16 |  | 1 | 16 | 10 | 5 | 3 | 14 | 5 | 4 | 2 | 52 | 16 | 2 |
| 2026-12-20 | 61 | 47 | 26 | 24 | 20 | 2 |  | 23 | 12 | 6 | 2 | 21 | 6 | 3 | 4 | 53 | 8 | 3 |

## Top pages per bot

Top 10 paths each (query strings removed unless --keep-query was used).

### GPTBot

| Path | Visits |
|---|---|
| `/pricing` | 29 |
| `/robots.txt` | 29 |
| `/` | 28 |
| `/docs/` | 25 |
| `/features` | 23 |
| `/contact` | 19 |
| `/blog/` | 18 |
| `/blog/customer-story-retail` | 17 |
| `/about` | 16 |
| `/blog/cloudflare-bot-settings` | 16 |

### ClaudeBot

| Path | Visits |
|---|---|
| `/docs/` | 22 |
| `/blog/` | 21 |
| `/pricing` | 21 |
| `/features` | 20 |
| `/blog/monitoring-crawl-errors` | 19 |
| `/robots.txt` | 19 |
| `/blog/crawl-budget` | 18 |
| `/about` | 16 |
| `/docs/getting-started` | 16 |
| `/` | 15 |

### Meta-ExternalAgent

| Path | Visits |
|---|---|
| `/robots.txt` | 16 |
| `/contact` | 15 |
| `/features` | 15 |
| `/pricing` | 11 |
| `/blog/security-update` | 9 |
| `/docs/` | 9 |
| `/docs/billing` | 9 |
| `/about` | 8 |
| `/blog/how-ai-crawlers-work` | 8 |
| `/blog/site-speed-tips` | 8 |

### Bytespider

| Path | Visits |
|---|---|
| `/contact` | 11 |
| `/` | 10 |
| `/blog/crawl-budget` | 10 |
| `/blog/` | 9 |
| `/robots.txt` | 9 |
| `/about` | 8 |
| `/blog/waf-rules-for-bots` | 8 |
| `/docs/troubleshooting` | 8 |
| `/blog/sitemap-best-practices` | 7 |
| `/blog/user-agent-spoofing` | 7 |

### CCBot

| Path | Visits |
|---|---|
| `/docs/` | 9 |
| `/robots.txt` | 9 |
| `/docs/api-reference` | 8 |
| `/contact` | 7 |
| `/` | 6 |
| `/blog/` | 6 |
| `/blog/block-gptbot` | 6 |
| `/blog/security-update` | 6 |
| `/blog/waf-rules-for-bots` | 6 |
| `/docs/changelog` | 6 |

### Google-Extended

| Path | Visits |
|---|---|
| `/blog/content-freshness` | 2 |
| `/blog/nginx-log-formats` | 2 |
| `/` | 1 |
| `/blog/` | 1 |
| `/blog/apache-log-formats` | 1 |
| `/blog/api-changelog` | 1 |
| `/blog/block-gptbot` | 1 |
| `/blog/cdn-bot-rules` | 1 |
| `/blog/old-post-26` | 1 |
| `/blog/old-post-28` | 1 |

### Applebot-Extended

| Path | Visits |
|---|---|
| `/blog/` | 1 |
| `/blog/block-gptbot` | 1 |
| `/blog/reverse-dns-checks` | 1 |
| `/docs/installation` | 1 |

### OAI-SearchBot

| Path | Visits |
|---|---|
| `/robots.txt` | 12 |
| `/blog/block-gptbot` | 10 |
| `/docs/glossary` | 10 |
| `/pricing` | 10 |
| `/sitemap.xml` | 9 |
| `/` | 8 |
| `/blog/` | 8 |
| `/blog/security-update` | 8 |
| `/blog/cloudflare-bot-settings` | 7 |
| `/blog/nginx-log-formats` | 7 |

### PerplexityBot

| Path | Visits |
|---|---|
| `/robots.txt` | 10 |
| `/blog/user-agent-spoofing` | 9 |
| `/` | 7 |
| `/blog/customer-story-retail` | 6 |
| `/blog/release-notes-q4` | 6 |
| `/docs/sdk-javascript` | 6 |
| `/features` | 6 |
| `/about` | 5 |
| `/blog/` | 5 |
| `/blog/ip-verification` | 5 |

### Claude-SearchBot

| Path | Visits |
|---|---|
| `/features` | 5 |
| `/blog/` | 4 |
| `/about` | 3 |
| `/docs/` | 3 |
| `/docs/api-reference` | 3 |
| `/blog/apache-log-formats` | 2 |
| `/blog/how-ai-crawlers-work` | 2 |
| `/blog/monitoring-crawl-errors` | 2 |
| `/blog/rate-limiting-bots` | 2 |
| `/blog/release-notes-q4` | 2 |

### Meta-WebIndexer

| Path | Visits |
|---|---|
| `/pricing` | 3 |
| `/blog/apache-log-formats` | 2 |
| `/blog/nginx-log-formats` | 2 |
| `/contact` | 2 |
| `/docs/` | 2 |
| `/docs/changelog` | 2 |
| `/` | 1 |
| `/blog/ai-search-visibility` | 1 |
| `/blog/citation-tracking` | 1 |
| `/blog/crawl-budget` | 1 |

### ChatGPT-User

| Path | Visits |
|---|---|
| `/docs/getting-started` | 40 |
| `/` | 38 |
| `/docs/api-reference` | 36 |
| `/pricing` | 35 |
| `/blog/robots-txt-guide` | 34 |
| `/features` | 31 |
| `/blog/how-ai-crawlers-work` | 29 |
| `/blog/old-post-37` | 2 |
| `/blog/old-post-7` | 2 |
| `/blog/old-post-11` | 1 |

### Claude-User

| Path | Visits |
|---|---|
| `/docs/api-reference` | 15 |
| `/pricing` | 15 |
| `/blog/how-ai-crawlers-work` | 13 |
| `/features` | 11 |
| `/blog/robots-txt-guide` | 10 |
| `/docs/getting-started` | 10 |
| `/` | 8 |
| `/blog/old-post-22` | 1 |
| `/blog/old-post-27` | 1 |
| `/blog/old-post-3` | 1 |

### Perplexity-User

| Path | Visits |
|---|---|
| `/blog/robots-txt-guide` | 11 |
| `/docs/api-reference` | 9 |
| `/` | 8 |
| `/features` | 8 |
| `/blog/how-ai-crawlers-work` | 7 |
| `/pricing` | 6 |
| `/docs/getting-started` | 3 |
| `/blog/old-post-10` | 1 |
| `/blog/old-post-27` | 1 |
| `/blog/old-post-28` | 1 |

### Meta-ExternalFetcher

| Path | Visits |
|---|---|
| `/` | 9 |
| `/docs/getting-started` | 9 |
| `/pricing` | 9 |
| `/docs/api-reference` | 8 |
| `/blog/how-ai-crawlers-work` | 5 |
| `/features` | 5 |
| `/blog/robots-txt-guide` | 3 |
| `/blog/old-post-26` | 1 |

### Googlebot

| Path | Visits |
|---|---|
| `/docs/` | 25 |
| `/features` | 23 |
| `/blog/user-agent-spoofing` | 20 |
| `/` | 19 |
| `/pricing` | 19 |
| `/robots.txt` | 19 |
| `/about` | 17 |
| `/blog/cdn-bot-rules` | 17 |
| `/blog/` | 16 |
| `/blog/sitemap-best-practices` | 15 |

### Applebot

| Path | Visits |
|---|---|
| `/` | 9 |
| `/about` | 7 |
| `/docs/authentication` | 7 |
| `/blog/cdn-bot-rules` | 6 |
| `/blog/ai-search-visibility` | 5 |
| `/blog/bot-traffic-costs` | 5 |
| `/blog/customer-story-retail` | 5 |
| `/blog/sitemap-best-practices` | 5 |
| `/blog/citation-tracking` | 4 |
| `/blog/ip-verification` | 4 |

### OAI-AdsBot

| Path | Visits |
|---|---|
| `/docs/getting-started` | 9 |
| `/blog/robots-txt-guide` | 6 |
| `/features` | 5 |
| `/pricing` | 5 |
| `/blog/how-ai-crawlers-work` | 4 |
| `/docs/api-reference` | 4 |
| `/` | 3 |

## HTTP status codes

| Bot | 200 | 301 | 403 | 404 | 429 | 500 | 502 | 503 |
|---|---|---|---|---|---|---|---|---|
| GPTBot | 710 | 5 | 9 | 48 |  | 2 | 1 | 1 |
| ClaudeBot | 561 | 10 | 60 | 42 | 41 |  |  | 1 |
| Meta-ExternalAgent | 316 | 1 |  | 31 |  | 1 |  |  |
| Bytespider | 48 |  | 215 | 9 | 42 |  |  |  |
| CCBot | 200 | 2 |  | 19 |  |  |  |  |
| Google-Extended | 22 |  |  |  |  |  |  |  |
| Applebot-Extended | 4 |  |  |  |  |  |  |  |
| OAI-SearchBot | 292 | 8 |  | 25 |  | 1 |  |  |
| PerplexityBot | 168 | 2 |  | 18 | 5 | 1 |  |  |
| Claude-SearchBot | 75 | 1 |  | 5 |  |  |  |  |
| Meta-WebIndexer | 29 |  |  | 1 |  |  |  |  |
| ChatGPT-User | 239 | 3 |  | 10 |  |  |  | 1 |
| Claude-User | 82 |  |  | 3 |  |  |  |  |
| Perplexity-User | 52 |  |  | 3 |  |  |  |  |
| Meta-ExternalFetcher | 47 | 1 |  | 1 |  |  |  |  |
| Googlebot | 590 | 9 |  | 47 |  |  |  | 1 |
| Applebot | 152 | 3 |  | 14 |  |  |  |  |
| OAI-AdsBot | 36 |  |  |  |  |  |  |  |

403 and 429 mean your server or CDN refused or rate-limited the request. 5xx are server errors.

## Data served (bytes)

| Bot | Bytes sent | Average per visit |
|---|---|---|
| GPTBot | 23.9 MB | 31.5 KB |
| ClaudeBot | 19.2 MB | 27.6 KB |
| Meta-ExternalAgent | 11.3 MB | 33.1 KB |
| Bytespider | 1.7 MB | 5.6 KB |
| CCBot | 7.1 MB | 33.0 KB |
| Google-Extended | 830.2 KB | 37.7 KB |
| Applebot-Extended | 201.0 KB | 50.2 KB |
| OAI-SearchBot | 10.3 MB | 32.2 KB |
| PerplexityBot | 5.6 MB | 29.4 KB |
| Claude-SearchBot | 2.6 MB | 32.6 KB |
| Meta-WebIndexer | 1.1 MB | 37.2 KB |
| ChatGPT-User | 9.2 MB | 37.0 KB |
| Claude-User | 3.1 MB | 37.4 KB |
| Perplexity-User | 1.9 MB | 35.3 KB |
| Meta-ExternalFetcher | 1.6 MB | 32.7 KB |
| Googlebot | 20.9 MB | 33.1 KB |
| Applebot | 5.6 MB | 33.8 KB |
| OAI-AdsBot | 1.3 MB | 37.2 KB |

## Spoofed visits

These visits claim to be a bot, but the IP is not in the vendor's published list (or, for robots.txt-only tokens, the vendor says that user agent never exists).

| Claimed bot | Spoofed visits | Share of its visits | Spoofing IPs | Top IPs (visits) |
|---|---|---|---|---|
| GPTBot | 97 | 12.5% | 82 | `2001:db8:bad::8 (2)`, `203.0.113.106 (2)`, `203.0.113.121 (2)` |
| ClaudeBot | 47 | 6.6% | 44 | `203.0.113.190 (2)`, `203.0.113.32 (2)`, `203.0.113.55 (2)` |
| CCBot | 6 | 2.7% | 6 | `2001:db8:bad::a (1)`, `203.0.113.116 (1)`, `203.0.113.16 (1)` |
| Google-Extended | 22 | 100.0% | 21 | `203.0.113.48 (2)`, `2001:db8:bad::1b (1)`, `203.0.113.113 (1)` |
| Applebot-Extended | 4 | 100.0% | 4 | `203.0.113.115 (1)`, `203.0.113.12 (1)`, `203.0.113.144 (1)` |
| OAI-SearchBot | 6 | 1.8% | 6 | `203.0.113.124 (1)`, `203.0.113.159 (1)`, `203.0.113.177 (1)` |
| PerplexityBot | 31 | 16.0% | 29 | `203.0.113.197 (3)`, `2001:db8:bad::15 (1)`, `2001:db8:bad::e (1)` |
| ChatGPT-User | 6 | 2.4% | 6 | `203.0.113.126 (1)`, `203.0.113.139 (1)`, `203.0.113.144 (1)` |
| Perplexity-User | 2 | 3.6% | 2 | `203.0.113.121 (1)`, `203.0.113.40 (1)` |
| Googlebot | 39 | 6.0% | 39 | `2001:db8:bad::11 (1)`, `2001:db8:bad::14 (1)`, `2001:db8:bad::6 (1)` |
| Applebot | 4 | 2.4% | 4 | `203.0.113.211 (1)`, `203.0.113.224 (1)`, `203.0.113.41 (1)` |

Full list: spoofed_ips.csv (243 IPs).

## robots.txt fetches

| Bot | robots.txt fetches | Total visits |
|---|---|---|
| GPTBot | 29 | 776 |
| ClaudeBot | 19 | 715 |
| Meta-ExternalAgent | 16 | 349 |
| Bytespider | 9 | 314 |
| CCBot | 9 | 221 |
| OAI-SearchBot | 12 | 326 |
| PerplexityBot | 10 | 194 |
| Claude-SearchBot | 1 | 81 |
| Meta-WebIndexer | 0 | 30 |
| ChatGPT-User | 0 | 253 |
| Claude-User | 0 | 85 |
| Perplexity-User | 0 | 55 |
| Meta-ExternalFetcher | 0 | 49 |
| Googlebot | 19 | 647 |
| Applebot | 2 | 169 |
| OAI-AdsBot | 0 | 36 |

A bot with many visits and zero robots.txt fetches may not be reading your rules. Some user-triggered fetchers skip robots.txt by design.

## Robots tokens that never appear in logs

- **Google-Extended** (Google): Robots.txt token only. Google: 'Google-Extended doesn't have a separate HTTP request user agent string.' It never appears in access logs; a log line claiming to be Google-Extended is not a real Google crawler. **22 log lines claimed this name; they are fake.**
- **Applebot-Extended** (Apple): Robots.txt token only. Apple: 'Applebot-Extended does not crawl webpages.' It never appears in access logs as a real crawler. **4 log lines claimed this name; they are fake.**

## Verification sources

Verification mode: published IP lists.

| IP list URL | List creationTime | Fetched at (UTC) | Origin | Prefixes |
|---|---|---|---|---|
| `https://openai.com/searchbot.json` | 2026-12-01T00:00:00.000000 | 2026-12-22T20:55:56Z | local file (demo) | 1 |
| `https://openai.com/gptbot.json` | 2026-12-01T00:00:00.000000 | 2026-12-22T20:55:56Z | local file (demo) | 1 |
| `https://www.perplexity.ai/perplexitybot.json` | 2026-12-01T00:00:00.000000 | 2026-12-22T20:55:56Z | local file (demo) | 1 |
| `https://index.commoncrawl.org/ccbot.json` | 2026-12-01T00:00:00.000000 | 2026-12-22T20:55:56Z | local file (demo) | 1 |
| `https://search.developer.apple.com/applebot.json` | 2026-12-01T00:00:00.000000 | 2026-12-22T20:55:56Z | local file (demo) | 1 |
| `https://www.perplexity.ai/perplexity-user.json` | 2026-12-01T00:00:00.000000 | 2026-12-22T20:55:56Z | local file (demo) | 1 |
| `https://developers.google.com/static/crawling/ipranges/common-crawlers.json` | 2026-12-01T00:00:00.000000 | 2026-12-22T20:55:56Z | local file (demo) | 2 |
| `https://claude.com/crawling/bots.json` | 2026-12-01T00:00:00.000000 | 2026-12-22T20:55:56Z | local file (demo) | 1 |
| `https://openai.com/chatgpt-user.json` | 2026-12-01T00:00:00.000000 | 2026-12-22T20:55:56Z | local file (demo) | 1 |
| `https://openai.com/adsbot.json` | 2026-12-01T00:00:00.000000 | 2026-12-22T20:55:56Z | local file (demo) | 1 |

## Parse stats

| Metric | Value |
|---|---|
| Files | access.log.gz |
| Lines read | 20,000 |
| Parsed | 19,989 |
| Unparsed (skipped) | 11 |
| Bot lines | 4,326 |
| Other lines | 15,663 |
| First request (UTC) | 2026-12-07T00:00:35Z |
| Last request (UTC) | 2026-12-20T23:56:59Z |
