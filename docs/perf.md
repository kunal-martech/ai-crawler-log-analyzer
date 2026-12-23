# Performance measurements

Measured on 2026-12-23. Numbers are single runs, run one after another (not in parallel). Nothing here is extrapolated.

## Machine

- CPU: Apple M1 (`sysctl -n machdep.cpu.brand_string`)
- RAM: 8 GB (`sysctl -n hw.memsize` = 8589934592)
- OS: macOS (Darwin 27.2.0)
- Python 3.14.2 (`python3`) and Python 3.9.6 (`/usr/bin/python3`)

## Test data

Generated with the tool's own generator (synthetic, example.com, documentation IPs only):

```
python3 -m crawlerlog generate --out .tmp/big.log    --lines 1000000 --days 30 --end-date 2026-12-20
python3 -m crawlerlog generate --out .tmp/big.log.gz --lines 1000000 --days 30 --end-date 2026-12-20 --gzip
```

- `big.log`: 1,000,000 lines, 214,042,007 bytes
- `big.log.gz`: same lines, 15,286,060 bytes

## Command

```
/usr/bin/time -l <python> -m crawlerlog analyze .tmp/<file> --out-dir .tmp/out --quiet
```

No `--verify`, so no network access. Lines per second = 1,000,000 divided by wall seconds, or by user CPU seconds (second column). Peak RSS is "maximum resident set size" from `/usr/bin/time -l` (bytes).

## Results

| Interpreter | Input | Wall (s) | User CPU (s) | Lines/sec (wall) | Lines/sec (user CPU) | Peak RSS (bytes) | Peak RSS (MB) |
|---|---|---|---|---|---|---|---|
| python3 (3.14.2) | big.log | 36.27 | 20.55 | 27,572 | 48,662 | 31,227,904 | 29.8 |
| python3 (3.14.2) | big.log.gz | 34.48 | 21.93 | 29,002 | 45,600 | 32,243,712 | 30.7 |
| /usr/bin/python3 (3.9.6) | big.log | 31.74 | 25.43 | 31,506 | 39,324 | 21,889,024 | 20.9 |
| /usr/bin/python3 (3.9.6) | big.log.gz | 27.14 | 23.45 | 36,846 | 42,644 | 20,955,136 | 20.0 |

Re-measured after adding bounded line reading (64 KiB cap), BOM removal, status-range check and IPv4-mapped normalisation. The laptop was busy with other processes during these runs (CPU idle about 41 to 46% in `top` before and after; wall time exceeds user CPU time by 10 to 15 s on the python3 runs), so wall-clock numbers are pessimistic; user CPU time is the steadier figure. Earlier run (before these changes, quieter machine): 16.27 s wall / 14.28 s user on python3 3.14 plain.

Peak RSS stayed in the 20 to 33 MB range for 1,000,000 lines. Memory depends on the number of distinct (bot, IP) pairs and distinct paths per bot (capped at 100,000 and 50,000 per bot), not on the number of lines.
