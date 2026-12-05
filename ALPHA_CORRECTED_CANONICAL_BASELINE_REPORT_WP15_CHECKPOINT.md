> **SUPERSEDED — WP15 checkpoint version (commit ee456c7), preserved unmodified below this banner for audit.** The Gate D version in `ALPHA_CORRECTED_CANONICAL_BASELINE_REPORT.md` corrects several statements made here (see its "Corrections to the WP15 checkpoint" section).

# Project Alpha — Phase 3, WP15: Corrected Canonical Economic Baseline

Authorization: Gate C Conditional Acceptance / Phase 3. Scope: complete and reconcile the canonical
economic baseline for the A3 strategy, now explicitly a **research control**, not a candidate requiring
profitability. All 12 WP15 correction points below. Population-count reconciliation detail lives in
[ALPHA_POPULATION_RECONCILIATION.md](ALPHA_POPULATION_RECONCILIATION.md); this report is the narrative
and the performance baseline built on the corrected data. Source data:
[ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS.csv](ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS.csv) (1,897
rows). Phase 2's original outputs are preserved unmodified alongside these; nothing has been deleted.

## Summary

The corrected pipeline resolves a real classification bug (point 1), recovers 38 real signals that were
silently invisible to every previous report (point 3), and — for the first time — computes an actual
economic outcome (not just "unresolved") for the 1,145 signals that never touch a barrier. Separated by
period, the result does **not** support A3 as a profitable candidate: development-period expectancy is
small and statistically indistinguishable from zero once trade-day correlation is accounted for, and the
validation period's point estimate is negative. Neither period's correlation-aware CI excludes zero.

## Population (points 1, 2, 3, 6)

| | Count |
|---|---|
| Total fired signals (A3, non-`no_trade`) | 1,897 |
| — `target` | 262 |
| — `stop` | 258 |
| — `time_exit` (barrier never touched, exited at 30h deadline) | 1,145 |
| — `unresolved_closure` (window wholly inside a weekly market closure) | 38 |
| — `indeterminate_evidence_gap` | 18 |
| — `purged_boundary_straddle` | 1 |
| — `excluded_beyond_validation` (embargo + known-contaminated window) | 175 |

Determined-outcome population for Control-B-style barrier-only comparisons: **521** (262 target + 259
stop — see reconciliation doc for why this is 2 lower than Phase 2's 523). Every row maps to exactly one
category by construction (`economic_outcome.py`); no row is double-counted or silently dropped.

## Economic performance, by period (points 5, 6, 7, 8, 9)

Dev = 2021-12-05→2024-12-04, Validation = 2024-12-05→2026-06-04. R-multiples include the 1,145 time-exit
trades (a real economic outcome, not "unresolved") alongside the 521 barrier-determined trades.

| | Development | Validation |
|---|---|---|
| n (period) | 1,154 | 567 |
| n determined (has an R-multiple) | 1,121 (97.1%) | 544 (95.9%) |
| Win rate | 51.6% | 47.6% |
| Gross R | +27.98 | -13.90 |
| Expectancy (R/trade) | **+0.0250** | **-0.0255** |
| Profit factor | 1.104 | 0.897 |
| Max drawdown (R) | 16.73 | 38.66 |

**Correlation-aware 95% CI** (block bootstrap over trade-day clusters, not raw trades —
[block_bootstrap.py](alpha_phase0a/block_bootstrap.py)):

| | Point estimate | 95% CI | Effective n (day-clusters) |
|---|---|---|---|
| Development expectancy | +0.0250 R | **[-0.0216, +0.0717]** | 498 |
| Validation expectancy | -0.0255 R | **[-0.0851, +0.0339]** | 244 |

Both CIs span zero: neither period shows a statistically distinguishable edge once realistic day-level
correlation (multiple signals firing on correlated days/pairs) is accounted for, rather than treating each
trade as an independent observation. The nominal trade counts (1,121 / 544) considerably overstate
effective sample size; 498 falls just short of, and 244 falls well short of, the 500-effective-trade
qualification minimum carried over from Phase 1.

**Cost sensitivity**: development expectancy turns negative at a flat 0.05R/trade transaction-cost
assumption (-28.07R aggregate); validation is already negative at zero assumed cost. A3 has no cost
margin to spare in either period.

## Pips correction (point 4)

Control C's pip fields in `ALPHA_CONTROL_C_RESULTS.csv` (Phase 2) were raw signed price differences, not
pips. `economic_outcome.to_pips()` applies the correct pair-specific pip size (0.01 for JPY pairs, 0.0001
otherwise); corrected values are in the `pips_at_*h` columns of the corrected CSV.

## Benchmark verification (point 10)

`run_benchmarks.py` reviewed line-by-line against the corrected 1,897-signal population; no bugs found.
Rerun confirms stability:

| Horizon | Random (direction-matched) | Trend (MA20/50 crossover) |
|---|---|---|
| 4h | 50.5% (n=1678) | 50.7% (n=1681) |
| 8h | 50.9% (n=1678) | 51.3% (n=1681) |
| 12h | 51.1% (n=1678) | 52.2% (n=1681) |
| 24h | 49.5% (n=1678) | 50.1% (n=1681) |
| 30h | 49.5% (n=1678) | 49.1% (n=1684) |

A3's directional accuracy sits inside this same ~49-52% band at every horizon (see
`ALPHA_HISTORICAL_PERFORMANCE_REPORT.md` for A3's own per-horizon figures, unchanged by this phase's
corrections) — consistent with Phase 2's finding of no measurable directional edge over either benchmark.
Benchmark population, eligibility windows, and entry-time alignment (`entry_time = bar_close + 4h`,
matching A3's own convention) were verified correct; no fix was required here.

## Control A vs. B reconciliation (point 11)

See [ALPHA_POPULATION_RECONCILIATION.md#11](ALPHA_POPULATION_RECONCILIATION.md) for detail. On the
identical 300-signal sample: 80/81 barrier-determined outcomes agree exactly; the one disagreement is a
legitimate, explainable case (an unflagged earlier evidence gap in Control A's legacy path). Control B
additionally determines an economic outcome for 290/300 signals via time-exit, versus Control A's 81 —
not a discrepancy, but the intended benefit of the corrected pipeline. Full-population legacy
reproduction beyond this 300-signal sample remains out of scope for cost reasons, as in Phase 2.

## Entry-price substitution sensitivity (point 12)

[wp15_entry_sensitivity.py](alpha_phase0a/wp15_entry_sensitivity.py) compared the H4-close entry
substitute (used throughout, since no 5-year tick history exists) against a simulated realistic fill — a
random 0-30 minute delay (matching `live_scanner.py`'s own polling cadence) priced on M5 pilot data, for
the 30-day pilot window where finer granularity exists. Result: **median absolute difference 0.00048
price units**, mean pulled upward by a small number of outliers (max 0.14, attributable to JPY-pair scale
effects) — small relative to typical stop/target distances. The substitution is not a major source of
distortion in this dataset, though the test is necessarily limited to a 30-day window and does not cover
higher-volatility historical periods.

## Unmet items / explicit limitations

- Point 2's erratum has not yet been back-ported as a visible correction note inside Phase 2's original
  `ALPHA_CANONICAL_REPRODUCTION_REPORT.md` / `ALPHA_HISTORICAL_PERFORMANCE_REPORT.md` files themselves;
  this document and the reconciliation doc are the authoritative correction, cross-referenced from here.
- Full-population (beyond 300-signal sample) Control A legacy reproduction remains unexecuted (resource
  cost), per point 11's framing that this is secondary to the corrected baseline.
- The entry-sensitivity test (point 12) covers only the most recent 30-day pilot window; it is evidence of
  the substitution's magnitude in one recent, specific period, not a guarantee across all 5 years.

## Conclusion

The corrected economic baseline is now complete, internally reconciled, and reproducible from a single
script (`run_controls_v2.py`) and a single classification function
(`economic_outcome.classify_economic_outcome()`). It does not reverse Phase 2's qualitative finding: A3
shows no statistically robust economic edge in either the development or validation period once
day-level correlation is properly accounted for, and the validation-period point estimate is negative.
This is consistent with — and sharpens — Gate C's framing of A3 as a research control rather than a
strategy to be made profitable.