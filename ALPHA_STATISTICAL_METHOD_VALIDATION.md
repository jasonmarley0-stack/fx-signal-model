# Project Alpha — Statistical Method Validation (Gate E amendments 1–3, Gate F)

All results are **simulations on synthetic data**; no market data enter any number below. Raw outputs: `alpha_phase0a/lab/results/*.json`; code: `alpha_phase0a/lab/validate_stats.py`, `validate_pipeline.py`, `stats.py`. Seeds: 20261208 (method studies), pipeline replications seeds 100…299 (+ fixed benchmark seed 20261207), primary test seed 20261206.
Rejection rates are for two-sided raw p < 0.05 unless stated; Monte-Carlo standard error (SE) is stated for each table (≈ √(0.05·0.95/reps)).

## 1. The primary test (amendment 2)

For paired differences d_i = gross R_i − benchmark e_i on pooled calendar days: Δ̂ = mean(d); H0: E[d] = 0. Centre d_i − Δ̂, resample the **same** circular day-blocks of length L over the pooled day axis (all pairs share the axis, so a common market shock stays inside a block), p = (1 + #{|T*c| ≥ |Δ̂|}) / (B + 1). The percentile interval comes from the *uncentred* resamples; ESS = s² / Var_boot(mean). Overlapping marginal confidence intervals are never used as a test (`test_overlapping_marginal_intervals_are_not_the_test`: a +0.15 R shift hidden under large common movement is detected by the paired test while marginal intervals overlap).

Block length (amendment 1): L = max(5, ceil(1.4·H)) calendar days → 7 (H = 5), 14 (H = 10), 5 (intraday). Sensitivity lengths {1, 2, 3, 5, 10, 20, L, 2L, 3L}; PASS_FRAGILE if raw p at 2L or 3L ≥ 0.05.

## 2. Size under H0 (2,000 replications; B = 999; SE ≈ 0.005)

Random directions, overlapping H-day returns, AR(1) (φ = 0.2) returns with a common factor (λ = 0.6) where stated, pair-lock, signal probability q:

| Scenario | mean n | median ESS | L = 1 | L = 5 | **primary L** | L = 14 | L = 28 | legacy percentile p |
|---|---|---|---|---|---|---|---|---|
| iid, H = 5 (L = 7) | 217 | 218 | 0.0555 | 0.0525 | **0.0530** | 0.0605 | – | 0.0560 |
| AR(1)+factor, H = 5 (L = 7) | 217 | 220 | 0.0490 | 0.0500 | **0.0495** | 0.0540 | – | 0.0490 |
| iid, H = 10 (L = 14) | 120 | 122 | 0.0515 | 0.0510 | **0.0520** | – | 0.0525 | 0.0535 |
| AR(1)+factor, H = 10 | 120 | 122 | 0.0565 | 0.0565 | **0.0590** | – | 0.0630 | 0.0620 |
| AR(1)+factor, H = 10, n ≈ 76 | 76 | 77 | 0.0495 | 0.0470 | **0.0490** | – | 0.0500 | 0.0510 |

**Honest reading.** Size is 4.7–6.3% everywhere, i.e. within ≈ 2.6 SE of nominal; the test is not materially anti-conservative in these designs. **These random-direction designs are not stressful for block length**: with directions independent of returns, d_i barely inherits the returns' serial dependence, so even L = 1 gives nominal size and the block rule is not shown to be *necessary* here. The block rule is justified by the persistence stress in §3 and by principle, not by this table. The Phase 3 percentile p-value (CI inversion) performs similarly in these designs; it is retained only as a reported legacy quantity because a bootstrap interval is not a null-centred test.

## 3. Stress: persistent common direction (1,000 replications; B = 999; SE ≈ 0.007)

Directions follow a persistent common process (AR coefficient 0.95 shared by pairs and days, 80% of signals), the situation in which trend-type signals agree across pairs and days:

| Scenario | mean n | median ESS | L = 1 | L = 5 | **primary L** | L = 14 | longest | legacy p |
|---|---|---|---|---|---|---|---|---|
| H = 5, λ = 0.6 (L = 7) | 217 | 197 | 0.058 | 0.055 | **0.055** | 0.057 | 0.055 (L = 21) | 0.053 |
| H = 10, λ = 0.6 (L = 14) | 120 | 111 | 0.062 | 0.057 | **0.060** | 0.060 | 0.058 (L = 42) | 0.058 |
| H = 10, λ = 0.8, n ≈ 75 | 75 | 69 | 0.066 | 0.065 | **0.061** | 0.061 | 0.064 (L = 42) | 0.065 |

ESS falls below n (design effect ≈ 1.1), as it should. Size is 5.5–6.6%: **mildly liberal (≈ 1.5–2.3 SE above 0.05) at the smallest sample**, and no block length tested removes it. A 6% test at the 5% level is a limitation to carry, not a defect to hide; the Holm family of 8 and the PASS_FRAGILE rule add conservatism, and n ≥ 150 / ESS ≥ 100 are required for any PASS.

## 4. Power (666 replications per row; B = 999; SE ≈ 0.008; H = 10, n ≈ 120, ESS ≈ 120)

| True signal-to-return correlation ρ | mean Δ (R) | power at 5% (L = 14) | legacy p |
|---|---|---|---|
| 0.1 | 0.117 | 0.174 | 0.174 |
| 0.2 | 0.234 | 0.551 | 0.565 |
| 0.3 | 0.351 | 0.880 | 0.883 |

At the minimum sample the test **cannot** detect effects below ≈ 0.2 R reliably; an effect of 0.12 R (large by FX standards) is found 17% of the time. This is why INCONCLUSIVE_UNDERPOWERED is a separate label: failing to reject at n ≈ 150 is not evidence of no effect. Power after a Holm adjustment over 8 is lower still (critical raw p = 0.00625 for the best p).

## 5. Degenerate cases (unit tests, `test_lab_stats.py`)

| Input | Status | p |
|---|---|---|
| n < 5 | INSUFFICIENT_N | NaN |
| constant d (variance at floating-point zero) | DEGENERATE_CONSTANT | NaN |
| all observations on one day / block ≥ span (a single block) | DEGENERATE_NO_BOOTSTRAP_VARIANCE | NaN |
| span < 2L but several blocks | SPAN_SHORT_FOR_BLOCK (computed, flagged; counts as undefined for PASS_FRAGILE) | finite |
| NaN pairs | dropped; n counts finite pairs only | – |
Two floating-point bugs were found and fixed while writing these tests (zero-variance tolerance in both the data and the bootstrap).

## 6. Benchmark Monte-Carlo noise
The benchmark e_i is itself an average over K random draws (E_timing 100, E_cross_section 100, E_permutation 200; E_placebo_window is a fixed rule). `benchmark_mc_ratio` reports the share of the paired variance due to benchmark draw noise; MC_NOISE_MATERIAL is flagged above 0.05. The share is an exported per-hypothesis quantity (`mc` in `stage1_summary.json`); it was not summarised across the simulation replications reported here, so no claim is made about its typical size.

## 7. Prospective single-evaluation rule (amendment 3; 300 replications; B = 199; SE ≈ 0.012)
Target ESS **250, not 500**, and 14 trades per month over 60 months, scaled so that the stopping month varies inside the horizon (the first run at target ESS 40 stopped at month 6 and was discarded as degenerate; its block remains in `stat_validation.json` and is superseded).

| DGP | Final look at first month with ESS ≥ 250 | Naive monthly peeking from month 6 |
|---|---|---|
| null | **4.7%** reject | 24.7% |
| null, skewed returns | **4.0%** | 19.3% |
| true effect | 57% (power) | 97% (inflated by the same peeking) |
Median stopping month: 20 (null), 19 (effect); 100% of replications reached the target. The frozen rule keeps size near nominal while repeated looks inflate false positives four- to five-fold, supporting amendment 3. The study uses a scaled ESS target and a simple normal-mean evaluation; it demonstrates the logic, not the exact size at ESS 500 with the production net-R estimator.

## 8. End-to-end size and power of the whole chain (200 replications per null kind, 66 for trend; B = 499; SE ≈ 0.015)

Synthetic markets: seven pairs, 2022-01-03…2024-12-31. Chain: signals → pair-lock → measurement → primary benchmark → paired test. Rates are raw two-sided p < 0.05 (nominal 5%):

| Hypothesis | iid daily-interpolated | factor daily-interpolated | **H1-native iid** | **H1-native + factor** | mean n (native) | mean Δ (native) |
|---|---|---|---|---|---|---|
| TC-1 | 7.0% | 3.5% | 6.0% | 7.0% | 173 | 0.000 |
| TC-2 | 3.5% | 4.5% | 4.0% | 4.5% | 94 | −0.004 |
| MR-1 | 5.5% | **10.5%** | 7.5% | 6.5% | 78 | −0.017 |
| VB-1 | 4.0% | 5.5% | 7.0% | 3.5% | 74 | +0.005 |
| VB-2 | 6.0% | 8.5% | 5.5% | 3.0% | 198 | +0.006 |
| RS-1 | 5.0% | 5.5% | 5.0% | 4.0% | 302 | +0.002 |
| SS-1 | 4.5% | 4.5% | 5.5% | 6.0% | 2,301 | 0.000 |
| SS-2 | **13.5%** | **17.5%** | 4.5% | 4.0% | 422 | −0.001 |

**Finding that changed the design of the study.** The daily-interpolated generator (`synthetic.market`, daily OHLC plus an interpolated intraday path) *built continuation into every trading day* (average first-8-hour / last-8-hour return correlation ≈ +0.1, versus ≈ 0 in the H1-native generator; `test_h1_native_random_walk_is_a_true_intraday_null...`), so it is not a null for SS-2, and SS-2's 13.5–17.5% rejections (all positive Δ, mean +0.008 R) were the pipeline correctly detecting a real effect in a mis-specified null. With an H1-native random walk (independent hourly increments) SS-2 rejects 4.0–4.5%, SS-1 5.5–6.0%. SS-2's benchmark coverage under the flawed generator (0.92) also fell below the 0.95 missingness gate; under the native null it is 0.99. Both generators are retained, the first only for daily-family rules (whose signals use daily bars only) and the second for intraday rules.

Remaining items to read carefully (not explained away):
- **MR-1** rejects 10.5% in one design (daily generator with a factor; 3.4 SE above 5%), and 5.5–7.5% elsewhere, with a consistently *negative* mean Δ (−0.017 to −0.03 R) at n ≈ 78. The bias is in the conservative direction for the pass criterion (positive-effect rejections 0.5–3%), but it shows E_timing is not perfectly neutral for MR-1; this residual is **not** removed and is listed as a limitation (the C-6 exclusion covers `move_lookback_days` only).
- With 8 hypotheses at ≈ 5% each, the chance that at least one rejects in a null market is ≈ 1 − 0.95⁸ ≈ 34% before Holm; Holm over the family of 8 controls this to 5% (checked by `test_label_rules_cover_every_label` and the padded-family test, not by a separate simulation).

**C-6 confirmation.** In the Gate-E-form benchmark TC-1 had mean Δ ≈ −0.106 R and rejected in 50% of 12 replications (n ≈ 231). With the exclusion: mean Δ = +0.004 / −0.002 / 0.000 / +0.003 and rejection 7.0 / 3.5 / 6.0 / 7.0% over the four 200-replication null kinds.

**Power sanity (trend market, φ = 0.97, 66 replications).** Where the market has a persistent drift, TC-1 (+0.44 R, 97%), VB-1 (+0.59 R, 100%), VB-2 (+0.26 R, 100%) and RS-1 (+0.64 R, 100%) reject with positive Δ and MR-1 rejects with negative Δ (−0.43 R, 95.5%), while TC-2 (pullback continuation inside a 60-day trend, −0.07 R, 16.7%, almost never a positive rejection) and SS-1/SS-2 (≈ 6–9%, no intraday structure planted) do not. This is a plumbing check on sign and detection, **not** evidence about any real market.

## 9. Limitations of this validation
1. Synthetic data only; real FX has volatility clustering, fat tails, announcement effects, regime changes and cross-pair structure the generators lack. Size in real data may be worse.
2. Method studies use a simplified signal process (random or persistent directions); the pipeline study uses the real rules but only random-walk nulls with a one-factor structure.
3. 200 replications limit resolution to ± 3 percentage points per cell (SE 0.015): individual cells above 7% are not individually significant except MR-1 (10.5%).
4. Benchmarks that reuse the same half-year/period (all four) are retrospective constructs; none was validated against a *known-positive* benchmark-neutral signal beyond the trend plumbing check.
5. Power is measured for one dependence design (H = 10, n ≈ 120) only.
6. The stopping study uses ESS 250 and a normal mean; the production estimator at ESS 500 is untested.
7. B = 999 (method studies) / 499 (pipeline) / 10,000 (production setting): p-value resolution at the Holm-adjusted threshold is 1/(B+1), i.e. B = 499 cannot show p < 0.002 and is adequate only for size, not for the production decision.
