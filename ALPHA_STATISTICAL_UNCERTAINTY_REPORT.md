# Project Alpha — Phase 3 (Gate D): Statistical Uncertainty Methodology and Results

Code: `alpha_phase0a/block_bootstrap.py` (`mbb_mean_summary`, `block_length_sensitivity`, `daily_autocorrelation`, `paired_day_block_difference`),
`multiple_testing.py`; tests `test_block_bootstrap.py`, `test_multiple_testing.py`. Numbers: `alpha_phase0a/output_gate_d/baseline.json`, `wp16.json`, `wp17.json`, `wp18.json`.

## 1. Three different quantities that were previously blurred

| Quantity | Definition | Development / validation (economic baseline) |
|---|---|---|
| Trades | determined trades with an R | 1,122 / 545 |
| Non-empty trading-day clusters | calendar days (UTC) with ≥ 1 trade — **a count** | 499 / 244 (of 1,077 / 546 calendar days) |
| **Estimated effective sample size** | ESS = s² ÷ Var_boot(mean): the number of independent trades that would estimate the mean as precisely as the observed, clustered, serially dependent trades | 582 / 305 (5-day blocks) |

The WP15 checkpoint called 498 and 244 "effective sample sizes". They were cluster counts (a legacy-method input). The cluster count is neither a lower nor an
upper bound on ESS; here ESS exceeds the cluster count in development (several trades on one day still carry some independent information) and is only modestly above it in validation.

## 2. Does the bootstrap preserve serial dependence? (management point 3)

The Phase 2 / checkpoint procedure (`block_bootstrap_mean_ci`) resamples **non-empty days independently**: it preserves within-day dependence (all signals on a day move together) but destroys dependence
**between** adjacent days and between overlapping trade windows (a 30-hour window routinely spans three calendar days, so a trade entered on day *t* and one entered on day *t + 1* share price path). Gate D therefore uses a
**moving-block bootstrap over calendar days** (circular, empty days retained as zero-weight days so that block length is calendar time, pooled-mean ratio estimator, 10,000 resamples, seed 20261205). A block of *L* days
keeps every trade in *L* consecutive days together; any dependence within *L* days is preserved, dependence beyond *L* days is not.

Evidence on how much dependence exists: autocorrelation of the daily mean R at lags 1–10 is small in development (lag 1 = +0.10; |ρ| ≤ 0.11 at all other lags) and larger in validation (lag 1 = +0.22, lag 3 = −0.22,
lag 5 = −0.21), consistent with the validation design effect being no smaller than development's. Overlapping windows are covered by blocks ≥ 2 days; the frozen primary block is **5 days (one trading week)**.

**Block-length sensitivity — economic baseline (mean R per trade)**

Development (n = 1,122):

| Block (days) | Mean R | 95% CI | p | Bootstrap SE | i.i.d. SE | ESS | Design effect |
|---|---|---|---|---|---|---|---|
| 1 | +0.0195 | [−0.0277, +0.0673] | 0.42 | 0.0245 | 0.0191 | 679 | 1.65 |
| 2 | +0.0195 | [−0.0316, +0.0701] | 0.44 | 0.0257 | 0.0191 | 619 | 1.81 |
| 3 | +0.0195 | [−0.0322, +0.0706] | 0.45 | 0.0261 | 0.0191 | 596 | 1.88 |
| **5 (primary)** | +0.0195 | **[−0.0330, +0.0704]** | 0.47 | 0.0265 | 0.0191 | **582** | 1.93 |
| 10 | +0.0195 | [−0.0330, +0.0714] | 0.46 | 0.0263 | 0.0191 | 589 | 1.90 |
| 20 | +0.0195 | [−0.0259, +0.0641] | 0.40 | 0.0229 | 0.0191 | 774 | 1.45 |

Validation (n = 545):

| Block (days) | Mean R | 95% CI | p | Bootstrap SE | i.i.d. SE | ESS | Design effect |
|---|---|---|---|---|---|---|---|
| 1 | −0.0239 | [−0.0863, +0.0382] | 0.45 | 0.0314 | 0.0262 | 379 | 1.44 |
| 2 | −0.0239 | [−0.0908, +0.0414] | 0.47 | 0.0338 | 0.0262 | 328 | 1.66 |
| 3 | −0.0239 | [−0.0930, +0.0435] | 0.48 | 0.0348 | 0.0262 | 310 | 1.76 |
| **5 (primary)** | −0.0239 | **[−0.0927, +0.0442]** | 0.48 | 0.0351 | 0.0262 | **305** | 1.79 |
| 10 | −0.0239 | [−0.0894, +0.0431] | 0.49 | 0.0341 | 0.0262 | 322 | 1.69 |
| 20 | −0.0239 | [−0.0914, +0.0461] | 0.52 | 0.0353 | 0.0262 | 300 | 1.82 |

Reading: moving from independent days to 2–10-day blocks widens the interval by 10–15% and lowers ESS by ≈ 10–15%; the inference (interval spans zero, p ≈ 0.4–0.5) is the same at every
block length. The 20-day development figure (ESS 774) rests on only ≈ 54 blocks and is the least reliable estimate in the table. Legacy day-independent intervals
(development [−0.027, +0.066], validation [−0.085, +0.036]) were therefore slightly too narrow. The primary block length was fixed at 5 days before WP16–18 were run; for the economic baseline the sensitivity table was viewed before
the primary was designated, which is disclosed here (the conclusion does not depend on the choice).

**WP16 30-hour signed-R sensitivity** (A3, 813 / 392 trades): development ESS 546 / 502 / 483 / 474 / 501 / 591 and validation 284 / 244 / 230 / 223 / 251 / 249 at blocks of 1 / 2 / 3 / 5 / 10 / 20 days;
two-sided p between 0.13 and 0.18 (development) and 0.37 and 0.43 (validation) throughout.

## 3. Relationship to the 500-effective-trade qualification criterion (management point 2)

The criterion (retained from Phase 1) is **500 effective out-of-sample trades**.
* **Development is in-sample** for hypothesis formation (Phases 0A–3 read it freely). Its ESS of ≈ 582 cannot satisfy an out-of-sample criterion.
* The only out-of-sample historical window is validation: ESS ≈ 305 (range 300–379 across block lengths) — **criterion not met**, whichever block length is used. Even the optimistic 1-day-block figure (379) is below 500.
* The untouched prospective period (2026-12-05 onward) has not been collected; no candidate has been frozen, so it cannot yet be counted.
* At the validation trade rate (≈ 30 determined trades per month) and design effect 1.79, reaching ESS = 500 needs ≈ 895 trades ≈ 29 further months.
* Power: with the validation standard deviation (0.61 R), a true expectancy must be about 2.8 standard errors from zero to be detected with 80% power at α = 0.05 — ≈ 0.098 R per trade at ESS 305, ≈ 0.077 R at ESS 500. The ≥ 1.30 profit-factor threshold corresponds to a considerably larger expectancy than either.

## 4. Equivalence

Nowhere is statistical equivalence claimed from similar point estimates. Where A3 is compared with a benchmark (WP16), the paired difference with its interval is reported (e.g. A3 − D, development +0.004 R, CI −0.031 to +0.040).
A positive equivalence claim would need a pre-specified margin and a two-one-sided-tests procedure; none was frozen, so "not distinguishable" is the strongest statement made.

## 5. Multiple-testing accounting (frozen before execution)

| Family | Size | Method | Result |
|---|---|---|---|
| WP16 primary comparisons | 6 | Holm (BH q descriptive) | smallest unadjusted p = 0.173; all Holm-adjusted p = 1.00 |
| WP17 conditional levels (development) | 33 | Holm (BH q descriptive) | smallest unadjusted p = 0.030; Holm p = 0.997; BH q = 0.495; 1 of 33 below 0.05 vs 1.65 expected by chance; **no survivors** |
| WP18 variant means vs 0 | 6 variants that produce signals (4 never fire) | Holm | all Holm p = 1.00 |
| WP18 variant − full | 5 (the non-full variants that fire) | Holm | smallest Holm p = 0.729 |
Baseline statistics (the Control B / economic results) are single pre-specified primary quantities per period and are not part of any family.

## 6. Limitations

Percentile bootstrap intervals (no bias correction); ESS is a variance ratio from one bootstrap distribution and is noisy for long blocks; dependence at lags beyond the block length and cross-pair correlation beyond same-day clustering are not modelled; heteroscedasticity across volatility regimes is not modelled;
cost uncertainty (a 5-day observed-spread sample) is reported as scenarios, not propagated into the intervals; every interval conditions on the A3 reproduction and the H4-close entry substitution being correct.
