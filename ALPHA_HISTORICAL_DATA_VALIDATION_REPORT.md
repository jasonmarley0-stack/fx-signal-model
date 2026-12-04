# Project Alpha — Phase 2, WP10: Historical Data Validation Report

## Historical depth verification (before acquisition began)

Confirmed via direct bounded probes (not assumed) for all 7 majors at H4, 5 years back: 18-19 real bars
returned for a 3-day window at `now - 5 years` for every pair (EURUSD, GBPUSD, USDJPY, USDCHF, AUDUSD,
USDCAD all 18; NZDUSD 19) — real historical data exists at the full requested depth for every pair, not
assumed from one representative pair alone, correcting Phase 1's own scope limitation on this point.

## 5-year H4 + H1 acquisition (2021-12-04 → 2026-12-04)

| Pair | H4 rows | H1 rows | Duplicates | Monotonic | Gaps (>3 bars) | Request errors |
|---|---|---|---|---|---|---|
| EURUSD | 7,783 | 31,124 | 0 | True | 264 | 0 |
| GBPUSD | 7,783 | 31,124 | 0 | True | 264 | 0 |
| USDJPY | 7,783 | 31,124 | 0 | True | 264 | 0 |
| USDCHF | 7,783 | 31,120 | 0 | True | 264/265 | 0 |
| AUDUSD | 7,783 | 31,119 | 0 | True | 264/265 | 0 |
| USDCAD | 7,783 | 31,125 | 0 | True | 264 | 0 |
| NZDUSD | 7,787 | 31,128 | 0 | True | 264/265 | 0 |

**1,282 chunk-level acquisitions, all status `ok` (fully verified against WP9's partition-verification
check, zero `ok_unverified`, zero `error`, zero `no_data`).** Every sampled gap (confirmed on EURUSD's
full 264) classified `weekend_closure` by the session-aware check (WP9 point 7) — zero `unexplained_gap`
found. Total storage: 17MB for the 5-year H4+H1 pull.

## Representative finer-granularity pilot (M15/M5/M1, 30 days, all 7 pairs)

| Granularity | Chunks | Status |
|---|---|---|
| M15 | 42 (6/pair) | all `ok` |
| M5 | 105 (15/pair) | all `ok` |
| M1 | 210 (26 `ok` + 4 `no_data` per pair) | consistent — the 4 `no_data` days per pair line up exactly with full weekend-closure calendar days, not errors |

Additional storage for the pilot: 7MB. Combined total after WP10: **24MB**, 1,639 manifest entries.

## Targeted M30 acquisition (Control A only)

300 individually-targeted, bounded (≤30h window each) M30 requests for Control A's seeded sample — see
`ALPHA_HISTORICAL_PERFORMANCE_REPORT.md` for results. No blanket multi-year M30 pull was performed.

## No indiscriminate S5 acquisition

Consistent with the explicit instruction: no multi-year S5 pull was performed in this phase. S5 remains
reserved for targeted, specific execution questions (as already demonstrated extensively in Phase 0A/0B
and WP5A) — none arose in this phase that required it, since Controls B/C used H1 (already acquired) and
Control A uses the legacy scorer's own M30 requirement specifically.

## Production impact

Confirmed directly before, during, and after every acquisition step in this phase: both production
observer services, the Signal Engine, the dashboard server, and `live-scanner.timer` remained active.
No production path was written to; all acquisition used the isolated `/root/alpha_phase0a_scratch/`
scratch directory, never a production checkout.