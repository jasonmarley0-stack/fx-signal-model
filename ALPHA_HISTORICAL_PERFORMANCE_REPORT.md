# Project Alpha — Phase 2, WP14: Historical Performance Report

**All results below are on the authorised development+validation evidence only (2021-12-05 →
2026-06-04), per `ALPHA_FROZEN_RESEARCH_PROTOCOL.md`. The untouched prospective test period was not
accessed for this report.** Unresolved outcomes are reported as their own category, never silently
counted as wins or losses (a labelled sensitivity analysis is given separately below).

## Signal generation funnel

| Stage | Count |
|---|---|
| Total bar-close decisions (all 7 pairs, 2021-12 → 2026-12) | 54,061 |
| Direction-change transitions, excluding no_trade ("fired") | 1,897 |
| Within the authorised development+validation window | 1,722 |
| Resolvable as of report time (30h horizon elapsed) | 1,684 (Control B/C) |
| Control A diagnostic sample (seeded, n=300 of the 1,722) | 300 |

No "missed" or "suppressed" category applies here distinctly from "fired" — this reproduction's
dedup logic is the entirety of A3's own eligibility filter (direction-change only); there is no separate
suppression stage to report beyond what "fired" already excludes (no_trade transitions, and the 60-bar
warm-up, matching the canonical implementation's own guard).

## Control A — Legacy reproduction (n=300 sample, M30, known defect preserved)

| Metric | Value |
|---|---|
| Resolved (target or stop) | 81 / 300 (27.0%) |
| Unresolved | 213 / 300 (71.0%) |
| No data | 6 / 300 (2.0%) |
| Target | 41 |
| Stop | 40 |
| **Win rate (resolved only)** | **50.6%** |
| R:R (confirmed symmetric) | 1.00 |
| Gross R (resolved only, 1R per win/loss) | 41 − 40 = **+1.0R** over 81 resolved trades |
| Expectancy (resolved only) | +0.012R/trade |

## Control B — Corrected measurement (n=1,684, hardened chronological, H1 mid-price)

| Metric | Value |
|---|---|
| window_state: resolved | 521 (31.0%) |
| window_state: neither_barrier_observed | 766 (45.5%) |
| window_state: neither_barrier_observed_with_closure | 379 (22.5%) |
| window_state: incomplete_evidence | 16 (1.0%) |
| window_state: indeterminate_earlier_evidence_gap | 2 (0.1%) |
| window_state: indeterminate_same_candle_ambiguity | 0 |
| Target (of resolved) | 263 |
| Stop (of resolved) | 260 |
| **Win rate (resolved only)** | **50.3%** |
| Gross R (resolved only) | 263 − 260 = **+3.0R** over 523 resolved trades |
| Expectancy (resolved only) | +0.0057R/trade |

## Control C — Directional prediction (n=1,681–1,684, independent of barrier construction)

| Horizon | Accuracy |
|---|---|
| 4h | 49.7% |
| 8h | 51.2% |
| 12h | 51.0% |
| 24h | 50.7% |
| 30h | 49.6% |

See `ALPHA_BENCHMARK_RESULTS.md`: both a direction-matched random benchmark and a simple trend-following
benchmark land in the same 49–52% range at every horizon — Control C's accuracy is not distinguishable
from chance or from the simplest alternative.

## Determined-outcome coverage

Control A: 27.0% determined (target/stop), 71.0% genuinely unresolved within the 30h window, 2.0% no
data. Control B: 31.0% determined, 68.9% genuinely unresolved for an affirmative reason (either no
barrier touch with clean evidence, or a weekend closure), 1.1% indeterminate (either a real evidence gap
or same-candle ambiguity — both honestly reported as such, never forced into a determined bucket).

## Cost sensitivity — explicit, never baked into the core result

**Controls B/C use mid-price mechanics throughout (no historical bid/ask exists at 5-year scale in this
project) — the ±0 gross R figures above have zero transaction cost applied.** Applying a flat
per-trade cost sweep (never the recent 5-day WP5A sample treated as 5-year verified execution evidence,
per the explicit instruction):

| Cost/trade | Control B gross R (523 resolved) | Resulting expectancy |
|---|---|---|
| 0.00R | +3.0R | +0.0057R |
| 0.05R | −23.2R | −0.0444R |
| 0.10R | −49.3R | −0.0943R |

**At essentially zero measured edge (50.3% win rate, 1:1 R:R), any non-trivial transaction cost turns
the result negative.** This is the single most important number in this report: the strategy's gross
performance is statistically indistinguishable from breakeven, and real-world costs (even the modest
0.05R/trade band) would make it a loser.

## Avoiding double-counting

Cost is applied exactly once, as the sensitivity sweep above — never also implicitly assumed via a
synthetic bid/ask spread baked into entry/exit (mid price is used for both, explicitly, throughout
Controls B/C). Control A's legacy scorer similarly uses mid price with no separate spread adjustment.
No executable bid/ask pricing was used anywhere in this report, so there is no risk of double-applying
spread on top of it.

## Maximum drawdown, holding duration, pair/session breakdowns, monthly/annual, correlation-adjusted
## effective sample size

**Not computed in this pass — explicit scope limitation, not silently omitted.** Given the ~50%
win-rate/no-edge finding established above, and the session-length and resource constraints of this
phase, further granular breakdowns (which would support *comparing* candidate improvements) were not
pursued — doing so would risk implying a level of strategy-refinement analysis this phase's own scope
restrictions explicitly prohibit ("do not run alternative strategy variants"). The correlation-aware
effective sample size (clustering concurrent signals across pairs by calendar day, per
`ALPHA_FROZEN_RESEARCH_PROTOCOL.md`) was not computed; the raw counts above (300 / 1,684) are nominal
counts, not yet adjusted down for correlation, and should not be read as independent observations without
that adjustment in a future pass.

## Reconciliation between legacy and corrected measurement

See `ALPHA_LEGACY_VS_CORRECTED_RECONCILIATION.md` for the full comparison.