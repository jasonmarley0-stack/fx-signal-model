# Project Alpha — Phase 3: Frozen WP16 / WP17 / WP18 Comparison Definitions

**Status: frozen. This file and `alpha_phase0a/frozen_phase3.py` are committed to git before any WP16, WP17 or
WP18 result is computed.** The evidence manifest records the commit hash and SHA-256 of both. Anything not
specified here is exploratory and must be labelled so. No prospective (untouched) data is accessed.

What was looked at before freezing, so the reader can judge independence from outcomes: (i) the *distribution of
component scores* (not returns) — the opening-range-breakout (ORB) score is exactly 0 on all 54,485 H4 bars
across the seven pairs (structural: ORB needs a 30-minute opening-range window, which no H4 bar-start falls in),
and the trend component takes only the values {-1, 0, +1}; and (ii) the Gate C economic baseline (A3's own
dev/validation R results), which motivated asking the signal-level questions at all. No WP16–18 return statistic
was computed before this freeze.

## Common conventions (identical for A3, benchmarks and every variant — reconciliation point 8)

| Item | Frozen rule |
|---|---|
| Decision instant | `bar_close_utc` = H4 bar open + 4h. Entry instant = that instant (no extra delay). |
| Entry price | H4 close of the deciding bar (flagged substitution; sensitivity reported in the Gate D baseline report). |
| Entry eligibility | A real H1 bar must open within 60 s of the decision instant; otherwise `missed_entry`, excluded and counted. |
| Horizon price | Close of the last H1 bar whose END ≤ entry + h; used only if its staleness ≤ 120 s, else unavailable (never a stale close). h ∈ {4, 8, 12, 24, 30} h. |
| Signed return | direction × (horizon price − entry). Units: pips (pair pip), ATR (the deciding bar's ATR14), **R** = initial risk = `max(1.5·ATR, 10·static spread)` — exactly the stop distance `combine_signal()` sets. |
| MFE / MAE | Over H1 bars with start ≥ entry and end ≤ entry + 30 h, independent of any stop/target; reported only when the window has no *unexplained* data gap (weekend closure gaps are explained). Time-to-extreme = start of the extreme bar, hours from entry. |
| Periods | Development 2021-12-05→2024-12-04, Validation 2024-12-05→2026-06-04; a trade whose 30 h window straddles a boundary is purged (periods.py). Embargo/contaminated/prospective data are never read for these analyses. |
| Costs | Round-trip spread (one full spread) in R. **Primary: observed p50** of the WP5A observed-spread distribution (a 5-day sample — a stated limitation, not a 5-year measurement). Sensitivity: p75, p90, p95, static snapshot. Zero-cost (gross) always shown alongside. |
| Inference | Moving-block bootstrap over calendar days, block length **5 days** (primary), 10,000 resamples, seed 20261205, percentile 95% CI, two-sided bootstrap p-value. Sensitivity at 1, 2, 3, 5, 10, 20 days. Effective sample size = s² / Var_boot(mean) (a variance ratio; the day-cluster count is reported separately and is never called an effective sample size). |
| Multiple testing | Holm (family-wise, α = 0.05) over each named family below; Benjamini–Hochberg q-values reported as descriptive. |

## WP16 — primary comparisons (one Holm family of 6)

Primary metric: **mean signed return in R at the 30 h horizon**.
1. A3 development mean R30 vs 0.  2. A3 validation mean R30 vs 0.
3–4. A3 minus **Benchmark E** (direction-matched random entry), development / validation.
5–6. A3 minus **Benchmark D** (MA20/MA50 crossover, H1 closes with bar END ≤ decision instant), development / validation.

* **E**: for each A3 signal, 100 seeded random H4 bar-closes on the *same pair, same period*, same direction, passing the
  identical eligibility/purge rules; the signal's E value is the mean over its draws; the comparison is paired by A3
  signal date with identical resampled blocks (`paired_day_block_difference`).
* **D**: evaluated at the same instants and with the same entry price, R unit and horizon price as A3; D's own direction.
* Everything else in WP16 (accuracy and mean/median at every horizon, quantiles, pips/ATR, MFE/MAE, time-to-excursion,
  payoff asymmetry, cost sensitivity) is **descriptive with CIs and not part of the family**.
* Defect disclosure: the Phase 2 benchmark D implementation (`run_benchmarks.py`) used `index <= entry_time` on bar
  *start* stamps, so its moving averages and its reference price included the H1 bar that opens at the decision
  instant (a one-hour look-ahead of the reference price). Gate D benchmarks are recomputed with the convention above
  and the Phase 2 benchmark table is superseded.

## WP17 — conditional effectiveness

Features use only information available at the decision instant. Population: A3 fired signals, eligible, with a fresh
30 h price. Outcome: signed R at 30 h. Dimensions (11) and levels:
`pair`(7), `direction`(2), `tech_score_magnitude`(terciles of |tech_score|), `session_slot`(H4 close slot, DST-robust:
nearest of 22/02/06/10/14/18 UTC), `volatility_regime`(trailing-250-bar percentile rank of ATR/price, terciles at 1/3, 2/3),
`trend_strength`(|EMA20−EMA50|/ATR terciles), `trend_alignment_20bar`(20-bar H4 return aligned/opposed to direction),
`momentum_6bar`(6-bar H4 return aligned/opposed), `spread_to_atr`(static spread/ATR terciles), `day_of_week`, `calendar_year`.
Tercile cut points are the 33.3/66.7 percentiles of the **development fired-signal feature values only** and are reused
unchanged for validation (they depend on features, never on returns).
* Tested family = every level in **development** with ≥ 30 trades and ≥ 15 day-clusters; test = mean R30 vs 0, Holm over the whole family.
  Smaller levels are descriptive/exploratory and labelled as such.
* `calendar_year` is descriptive only (levels differ between periods and cannot be confirmed out of sample).
* Confirmation: only levels with development Holm-adjusted p < 0.05 are examined once on validation (same sign and p < 0.05,
  Holm across those survivors). No subgroup is promoted on profit alone; a surviving level is a *hypothesis for the
  prospective holdout*, not a result.
* Note carried from the frozen scoring: every fired A3 signal requires trend and pattern to agree with the direction
  (0.3·|trend| + 0.2·|pattern| ≥ 0.35), which is why alignment/strength are measured with the continuous features above
  rather than the discrete component sign.

## WP18 — indicator attribution (DEVELOPMENT evidence only until a candidate passes the frozen rule)

Variants (weights on orb/trend/pattern; same canonical dampening rule applied only when both ORB and trend weights are
non-zero; same `combine_signal(alpha=1.0, pestle=0)` direction rules and direction-change dedup; same R unit/returns):
`full_canonical` (0.5/0.3/0.2); individual components at weight 1.0 (`orb_only`, `trend_only`, `pattern_only`);
leave-one-out **zeroed** (`loo_zero_no_orb/trend/pattern`: drop a component, keep the others' default weights);
leave-one-out **renormalised** (`loo_renorm_*`: drop a component, rescale the remaining default weights to sum to 1).
No other weights, thresholds or parameters are evaluated.
* Per variant: n signals, mean R30 vs 0 (MBB, Holm over variants with ≥ 30 signals), and variant-minus-full difference (paired blocks, Holm).
* Credible-candidate rule: dev mean R30 > 0 with Holm p < 0.05 **and** variant-minus-full > 0 with Holm p < 0.05. Only such a variant
  is evaluated — once — on validation evidence; otherwise validation evidence is **not examined for WP18 at all**.
* Descriptive diagnostics on development bars (no return conditioning): component value distributions, eligibility (non-zero) frequency,
  sign agreement/disagreement matrix, Pearson/Spearman correlation, direction-determining frequency (share of fired A3 signals whose
  direction or existence changes when the component is removed), and independent predictive information = OLS of the 30 h
  forward return in ATR units on (orb, trend, pattern) over all eligible development bars, moving-block-bootstrap CIs on the coefficients.

## Retained thresholds (never optimisation targets)

≥ 500 effective out-of-sample trades; cost-adjusted profit factor ≥ 1.30; positive robust expectancy. Development is
in-sample for hypothesis formation, so only validation/prospective evidence can count toward the out-of-sample requirement.

## Prospective evidence

The prospective holdout may begin only after a candidate and its complete decision rules are frozen. Data observed during
continuing strategy development is not untouched evidence for a later-selected candidate. Nothing in WP16–19 selects a candidate.
