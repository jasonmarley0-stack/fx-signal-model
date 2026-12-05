# Project Alpha — Phase 3 (Gate D): Signal Effectiveness (WP16) and Conditional Effectiveness (WP17)

Every comparison below was defined and committed before it was computed (`ALPHA_PHASE3_FROZEN_COMPARISONS.md`, commit `6ed09e3`;
results commit `b559564`). All statuses are **historical development / historical validation** evidence; nothing here is prospective, and no
untouched data was read. Code: `signal_returns.py` (shared measurement), `wp16_signal_effectiveness.py`, `wp17_conditional_effectiveness.py`.
Data: `ALPHA_SIGNAL_RETURN_DISTRIBUTIONS.csv` (all populations × periods × horizons × units, with quantiles), `ALPHA_CONDITIONAL_EFFECTIVENESS_RESULTS.csv`,
per-signal table `alpha_phase0a/output_gate_d/wp16_a3_signals.csv`.

## Verdict

Independent of any stop or target, canonical A3's direction call has **no measurable predictive value** at 4, 8, 12, 24 or 30 hours: directional
accuracy is 47–52% with every 95% interval containing 50%, mean signed return in R-units is indistinguishable from zero in both periods, and A3 is not
distinguishable from either a direction-matched random entry or a naive trend-following rule. The ≈50% accuracy does **not** conceal a favourable
return-magnitude asymmetry. No subgroup survives multiple-testing correction.

## Measurement conventions (identical for A3, benchmarks, and the WP18 variants)

Entry = H4 close at the decision instant (`bar_close_utc`); eligible only if a real H1 bar opens within 60 s; horizon price = close of the last H1 bar ending at or
before entry + h and not older than 120 s (otherwise unavailable — never a stale carry-forward); units = pips, ATR14 of the deciding bar, and **R** = initial risk
distance `max(1.5·ATR, 10·static spread)`. Development 2021-12-05→2024-12-04 and validation 2024-12-05→2026-06-04, boundary-straddling trades purged. The shared
implementation reproduces all 7,318 horizon returns of the independently built V3 economic file to 1e-9 and agrees on all 41 missed entries, which is the
population-consistency evidence for reconciliation point 8. Inference: moving-block bootstrap over calendar days, 5-day blocks (frozen), 10,000 resamples.

**Availability limit (stated, not corrected):** the 30 h horizon price does not exist when the deadline falls inside the weekend closure, so the 30 h and 24 h samples contain
no Friday entries and only part of Thursday (development: 813 of 1,126 eligible signals have a fresh 30 h price; validation 392 of 554). Longer-horizon results therefore describe
Monday–Thursday entries; the 4 h and 8 h rows cover the full eligible population (1,126 / 554 and 1,063 / 511).

## WP16 — A3 directional accuracy and signed return in R

| Horizon | n | A3 accuracy [95% CI] (p vs 50%) | D trend | E random | A3 mean R [95% CI] | median R | payoff ratio |
|---|---|---|---|---|---|---|---|
| **Development** | | | | | | | |
| 4 h | 1,126 | 0.498 [0.465, 0.531] (0.91) | 0.505 | 0.498 | −0.0052 [−0.026, +0.016] | 0.000 | 0.95 |
| 8 h | 1,063 | 0.519 [0.484, 0.553] (0.29) | 0.520 | 0.499 | +0.0130 [−0.018, +0.045] | +0.011 | 1.00 |
| 12 h | 1,024 | 0.520 [0.481, 0.556] (0.32) | 0.525 | 0.500 | +0.0342 [−0.008, +0.077] | +0.016 | 1.10 |
| 24 h | 915 | 0.522 [0.478, 0.565] (0.33) | 0.516 | 0.503 | +0.0445 [−0.027, +0.115] | +0.032 | 1.06 |
| 30 h | 813 | 0.517 [0.469, 0.562] (0.50) | 0.507 | 0.499 | +0.0613 [−0.030, +0.148] | +0.015 | 1.13 |
| **Validation** | | | | | | | |
| 4 h | 554 | 0.495 [0.438, 0.552] (0.87) | 0.489 | 0.497 | +0.0117 [−0.022, +0.046] | −0.001 | 1.14 |
| 8 h | 511 | 0.489 [0.430, 0.548] (0.72) | 0.485 | 0.503 | −0.0016 [−0.049, +0.043] | −0.009 | 1.02 |
| 12 h | 484 | 0.488 [0.432, 0.541] (0.66) | 0.494 | 0.501 | −0.0019 [−0.061, +0.055] | −0.011 | 1.04 |
| 24 h | 436 | 0.475 [0.418, 0.530] (0.37) | 0.468 | 0.503 | −0.0168 [−0.100, +0.064] | −0.024 | 1.03 |
| 30 h | 392 | 0.474 [0.400, 0.547] (0.49) | 0.472 | 0.506 | −0.0452 [−0.162, +0.068] | −0.020 | 0.95 |

Benchmarks use the same instants, entry price, R unit and horizon price as A3 (D: MA20/MA50 of H1 closes ending at or before the decision instant, own direction; E: the
mean of 100 seeded random same-pair/same-period/same-direction entries per signal, passing the identical eligibility and purge rules). D agrees with A3's direction on 93.9% of A3 signals,
which is why the two are nearly indistinguishable: A3's fired condition (trend ±1 **and** a same-direction candlestick pattern of magnitude ≥ 0.8; ORB never contributes — see WP18) is
a trend-following rule. Distribution shape for A3 R at 30 h: development quantiles q05/q25/q50/q75/q95 = −1.41/−0.33/+0.015/+0.48/+1.68 (skew −0.08);
validation −1.42/−0.38/−0.02/+0.33/+1.29 (skew −0.43). Pips and ATR-normalised distributions for every row are in `ALPHA_SIGNAL_RETURN_DISTRIBUTIONS.csv`
(A3 30 h mean: +0.108 ATR / +3.0 pips development; −0.101 ATR / −4.5 pips validation).

### Primary comparisons (frozen family of six, Holm-corrected)

| # | Comparison (mean R at 30 h) | Estimate [95% CI] | n | p | Holm p | BH q |
|---|---|---|---|---|---|---|
| 1 | A3 development vs 0 | +0.0613 [−0.030, +0.148] | 813 | 0.179 | 1.00 | 0.54 |
| 2 | A3 validation vs 0 | −0.0452 [−0.162, +0.068] | 392 | 0.428 | 1.00 | 0.64 |
| 3 | A3 − E, development | +0.0623 [−0.029, +0.150] | 813 | 0.173 | 1.00 | 0.54 |
| 4 | A3 − E, validation | −0.0511 [−0.169, +0.064] | 392 | 0.376 | 1.00 | 0.64 |
| 5 | A3 − D, development | +0.0041 [−0.031, +0.040] | 813 | 0.814 | 1.00 | 0.81 |
| 6 | A3 − D, validation | −0.0096 [−0.046, +0.028] | 392 | 0.630 | 1.00 | 0.76 |

Estimated effective sample sizes at 30 h: 474 (development), 223 (validation). **No comparison is significant before or after correction.** The development point
estimate is positive and the validation point estimate is negative; the sign flip is itself what a zero-effect process with this noise level is expected to produce. Not
claiming equivalence: the intervals are wide enough (upper bounds +0.148 R and +0.068 R) that a modest true edge is not excluded, and they are also wide enough that a modest negative one is not.
Block-length sensitivity (1–20 days) leaves the conclusion unchanged: development CI limits move between −0.030/+0.148 (5 d) and −0.018/+0.143 (20 d); validation
between −0.162/+0.068 (5 d) and −0.148/+0.053 (1 d).

### Does ≈50% accuracy conceal an economically useful magnitude asymmetry?

No. The mean-return CIs above already contain the effect of any winner/loser size asymmetry; the components confirm it: payoff ratios (mean win ÷ mean loss) are 0.95–1.13 across
all horizons and periods, the break-even accuracy implied by the payoff ratio is 47–51% against an observed 47–52%, skew is slightly **negative** (no positive-convexity tail),
and the tails are symmetric (30 h q05/q95 = −1.41/+1.68 R development, −1.42/+1.29 R validation). Maximum favourable and adverse excursions over the 30-hour window (windows without
unexplained data gaps; n = 1,122 / 545) are near-identical: median MFE 0.36 R vs MAE 0.35 R (development), 0.30 R vs 0.34 R (validation); MFE exceeds MAE in 51.7% (development) and 47.5% (validation) of
signals; the extremes occur at the same median time (10 h / 7–9 h) with the favourable extreme first in 50.0% / 53.6% of signals. A signal with a magnitude edge would show MFE systematically above MAE; it does not.

### Cost sensitivity (R; frozen primary cost = observed p50 spread, a 5-day sample)

| Horizon | Dev gross | Dev net (obs. p50) | Dev net (static) | Val gross | Val net (obs. p50) | Val net (static) |
|---|---|---|---|---|---|---|
| 4 h | −0.0052 | **−0.0248** [−0.046, −0.004] | −0.0996 | +0.0117 | −0.0080 | −0.0831 |
| 12 h | +0.0342 | +0.0145 | −0.0603 | −0.0019 | −0.0217 | −0.0966 |
| 30 h | +0.0613 | +0.0416 [−0.049, +0.128] | −0.0332 | −0.0452 | −0.0650 | −0.1400 |

At the shortest horizon the observed-spread cost alone produces a significantly negative development mean (−0.0248 R); at no horizon is a net positive mean distinguishable from zero, and
under the static spread snapshot every net development and validation mean is negative.

## WP17 — conditional effectiveness (development discovery; frozen family)

Eleven dimensions (pair, direction, |tech score|, H4-close session slot, volatility regime, trend strength, 20-bar trend alignment, 6-bar momentum, spread/ATR, day of week, calendar year),
all computed from information available at the decision instant, cut points from development fired-signal feature values only. Outcome: signed R at 30 h. Tested family: every
development level with ≥ 30 trades and ≥ 15 day-clusters = **33 levels**; Holm across all 33.

* Smallest unadjusted p-value 0.030 (trend strength = high, mean +0.164 R, n = 271, CI +0.016 to +0.303); **Holm-adjusted p = 0.997, BH q = 0.495.**
* Levels with unadjusted p < 0.05: **1 observed versus 1.65 expected by chance** under the null of no effect anywhere.
* **Surviving levels after Holm: none.** Per the frozen rule, validation evidence was therefore **not examined at all** for WP17.
* Largest development level means, listed for transparency and explicitly **not** as candidates (exploratory, selected on outcome): EURUSD +0.238 R (n = 125, p = 0.12), USDJPY +0.164 (n = 111), trend strength high +0.164, opposed 20-bar trend +0.177 (n = 80, p = 0.051), Tuesday +0.142 (p = 0.055). Lowest: Thursday −0.068, NZDUSD −0.039. All intervals contain zero.
* Structural notes: (i) `tech_score_magnitude` is degenerate — all development fired signals have |tech score| ≤ 0.50 (fired requires trend ±1 and pattern ≥ 0.8 aligned), so the terciles collapse to one level and carry no information; (ii) day-of-week has no Friday level and a partial Thursday for the 30 h metric (availability limit above); (iii) `volatility_regime` has 23 early signals with no 250-bar history (exploratory, n < 30); (iv) `calendar_year` is descriptive only (development 2021: 5, 2022: 263, 2023: 294, 2024: 251 trades; year means +0.086/+0.081/+0.017, none distinguishable from 0).

**Answer to the WP17 question:** nothing in the data shows predictive value concentrating in any predefined category. A concentration finding would need a level whose corrected evidence is strong and which then repeats in validation; none passes the first test. With 33 tests whose levels have estimated effective sample sizes of 31–474 (median 148) and a median 95% interval width of 0.29 R, the family cannot detect true level means much below ≈ 0.2 R after Holm correction — absence of a surviving level is not proof that no such level exists, only that nothing here justifies pursuing one.

## Limitations

Historical only (no prospective data); H4-close entry substitution (sensitivity: ≈ 0.002 R per trade); mid prices with spread charged from a 5-day observed sample; the 24/30 h horizons exclude Friday and late-Thursday entries; benchmark E is a same-pair, same-period random-timing null (it controls for pair drift, not for volatility-timing); no regime classifier beyond the frozen volatility-percentile and trend features was used.
