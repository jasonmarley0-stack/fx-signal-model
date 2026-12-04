# Project Alpha — Phase 1, WP7: Resource Estimate for 3-Year and 5-Year Datasets

**Estimate only — no multi-year acquisition has been started.** H4 figures are directly measured from the
90-day/7-pair pilot (`ALPHA_PILOT_DATA_VALIDATION_REPORT.md`); H1/M15/M5/M1 figures are extrapolated from
that measurement using each granularity's bar-density ratio relative to H4, not independently re-measured
at scale — flagged as such, not presented as equally certain.

## Measured basis (H4, 90 days, 7 pairs)

385 bars/pair, 59.4KB/pair, 21 total requests (3 chunks × 7 pairs, `CHUNK_DAYS["H4"]=30`), 0 errors.

## Projected storage and request volume

| Granularity | Density vs. H4 | Chunk size (days) | 90d storage (measured/est.) | 3y storage (est.) | 5y storage (est.) | 90d requests | 3y requests (est.) | 5y requests (est.) |
|---|---|---|---|---|---|---|---|---|
| H4 | 1x | 30 | **416KB** (measured) | ~5.1MB | ~8.4MB | **21** (measured) | ~259 | ~427 |
| H1 | 4x | 15 | ~1.67MB | ~20.3MB | ~33.9MB | ~42 | ~511 | ~854 |
| M15 | 16x | 5 | ~6.65MB | ~80.9MB | ~135MB | ~126 | ~1,533 | ~2,555 |
| M5 | 48x | 2 | ~20MB | ~243MB | ~406MB | ~315 | ~3,836 | ~6,391 |
| M1 | 240x | 1 | ~100MB | ~1.2GB | ~2.0GB | ~630 | ~7,665 | ~12,775 |
| S5 | ~2,880x | n/a | not estimated | **not applicable** | **not applicable** | n/a | n/a | n/a |

All totals are across all 7 pairs. "3y"/"5y" scale the 90-day figure by 1095/90≈12.17x and 1825/90≈20.28x
respectively (calendar days, not trading days — a slight overestimate, conservative in the safe
direction).

## S5 is deliberately excluded from this multi-year projection

Per the explicit instruction against indiscriminate multi-year S5 acquisition, and because
`data_platform.py`'s own `CHUNK_DAYS` table has no S5 entry by design. A back-of-envelope figure would be
alarming and not useful: at ~2,880x H4's bar density, 5 years of S5 across 7 pairs would be on the order
of tens of gigabytes and tens of thousands of requests — exactly the acquisition this project is
instructed not to perform. The existing, already-validated pattern (targeted S5 pulls for specific
signals or specific research questions, as done throughout Phase 0A/0B/WP5A) remains the right tool for
S5, not bulk historical acquisition.

## Practical conclusion

H4 through M15 are trivially affordable at 5-year scale (low tens of megabytes, low thousands of
requests, well within OANDA's rate limits spread over a reasonable acquisition schedule). M5 and
especially M1 grow quickly and would warrant a deliberately paced acquisition schedule (not a single
run) if ever authorized at multi-year scale — but none of H1 through M1 poses a storage problem on
typical modern storage. The constraining resource throughout is request *count* and pacing, not storage
volume, which argues for `RATE_LIMIT_SLEEP_SECONDS` possibly increasing (not decreasing) for any future
large-scale run, never the reverse.