# Project Alpha — Stage 1 Statistical Analysis

Single predefined historical screen of the eight registered hypotheses. Window [2021-12-05 00:00 UTC, 2026-06-05 00:00 UTC). Specification v1.1.0, protocol `stage1_protocol_v1.json`
(sha256 `8e161d06a117aaa5865d5c602d376b78b070e1e848237b40e014feea17d3d2f8`), frozen manifest sha256 `98e35a8ec05dca6a3f670986a7dab4a81d3258b6bb48f12ad6393d7fae886010`. Seeds: primary 20261206, benchmark 20261207.
Raw numbers: `ALPHA_STAGE1_HYPOTHESIS_RESULTS.csv` (one row per hypothesis, all quantities below) and `ALPHA_STAGE1_SIGNAL_AND_BENCHMARK_EVIDENCE.csv` (one row per accepted signal).

**Reading rule.** Every classification below is the frozen Stage 1 label. `REJECT_NO_EFFECT` means only that the sample met the size gates (n ≥ 150, ESS ≥ 100, coverage ≥ 0.95) and no Holm-significant positive paired effect was found; it is **not** a finding that no edge exists. The `absence_evidence` column and the power/MDE figures say what each result can and cannot exclude. A non-significant result is not proof of absence of edge.

## 1. Method (as frozen; nothing changed after the data were opened)
* Estimand: mean paired incremental return Δ = mean(gross R − benchmark expectation e) per signal; R = D = 2.0 × ATR14; stop-free fixed-horizon outcomes.
* Test: null-centred paired circular moving-block bootstrap over pooled calendar days, B = 10,000, block L = max(5, ⌈1.4H⌉) = 7 (H=5), 14 (H=10), 5 (intraday).
  Two-sided p-value; 95% percentile CI from the uncentred distribution. ESS = s²/Var_boot; design effect = n·Var_boot/s².
* Multiplicity: Holm over the registered family of **eight** (MR-1 retains its place; it was not made diagnostic-only, see the decision register); Benjamini–Hochberg q is descriptive only.
* Benchmarks: E_timing (K=100) TC-1, TC-2, MR-1, VB-1, VB-2; E_cross_section (K=100) RS-1; E_placebo_window SS-1; E_permutation (K=200) SS-2. MR-1 uses the C-6 information-window exclusion extended to its 60-day regime lookback (corrected before any real result was seen).
* Cost screen: **preliminary, spread-only, assumed spreads** (no observed-spread evidence from the excluded period was used; no financing; see the decision register).

## 2. Inference
| Hyp | n paired | Δ mean (R) | 95% CI (block bootstrap) | p raw (2-sided) | p Holm (family 8) | q BH (descriptive) | ESS | Design effect | Day clusters | Block L (days) | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TC-1 | 206 | +0.155 | [-0.034, +0.341] | 0.1083 | 0.7580 | 0.2824 | 149 | 1.38 | 149 | 14 | OK |
| TC-2 | 90 | +0.236 | [+0.048, +0.417] | 0.0124 | 0.0992 | 0.0992 | 48 | 1.86 | 62 | 7 | OK |
| MR-1 | 85 | -0.173 | [-0.425, +0.045] | 0.1412 | 0.7583 | 0.2824 | 48 | 1.75 | 61 | 7 | OK |
| VB-1 | 59 | +0.130 | [-0.210, +0.427] | 0.4159 | 1.0000 | 0.5545 | 42 | 1.42 | 45 | 14 | OK |
| VB-2 | 323 | -0.050 | [-0.169, +0.074] | 0.4123 | 1.0000 | 0.5545 | 180 | 1.80 | 168 | 7 | OK |
| RS-1 | 315 | -0.050 | [-0.114, +0.015] | 0.1264 | 0.7583 | 0.2824 | 273 | 1.15 | 197 | 7 | OK |
| SS-1 | 3,199 | +0.001 | [-0.009, +0.010] | 0.8899 | 1.0000 | 0.8899 | 1542 | 2.08 | 1,078 | 5 | OK |
| SS-2 | 639 | +0.003 | [-0.021, +0.028] | 0.7941 | 1.0000 | 0.8899 | 314 | 2.04 | 352 | 5 | OK |

Only TC-2 has a raw p below 0.05 (p = 0.0124); after Holm over eight it is 0.0992 and the sample (n = 90, ESS = 48) is below the n ≥ 150 and ESS ≥ 100 gates, so it is classified `INCONCLUSIVE_UNDERPOWERED`. No hypothesis reaches Holm p < 0.05.

## 3. Block-length sensitivity (raw two-sided p; `–` = length not evaluated for that horizon)
| Hyp | L=1 | L=2 | L=3 | L=5 | L=7 | L=10 | L=14 | L=15 | L=20 | L=21 | L=28 | L=42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TC-1 | 0.098 | 0.093 | 0.107 | 0.112 | – | 0.107 | 0.108 | – | 0.103 | – | 0.097 | 0.103 |
| TC-2 | 0.008 | 0.007 | 0.010 | 0.012 | 0.012 | 0.014 | 0.019 | – | 0.021 | 0.018 | – | – |
| MR-1 | 0.162 | 0.162 | 0.163 | 0.155 | 0.141 | 0.142 | 0.131 | – | 0.124 | 0.122 | – | – |
| VB-1 | 0.430 | 0.434 | 0.437 | 0.430 | – | 0.428 | 0.416 | – | 0.420 | – | 0.418 | 0.431 |
| VB-2 | 0.420 | 0.408 | 0.416 | 0.416 | 0.412 | 0.402 | 0.387 | – | 0.376 | 0.371 | – | – |
| RS-1 | 0.126 | 0.131 | 0.128 | 0.125 | 0.126 | 0.113 | 0.107 | – | 0.101 | 0.096 | – | – |
| SS-1 | 0.901 | 0.899 | 0.900 | 0.890 | – | 0.893 | – | 0.894 | 0.892 | – | – | – |
| SS-2 | 0.802 | 0.792 | 0.791 | 0.794 | – | 0.793 | – | 0.781 | 0.784 | – | – | – |

Effective sample size by block length:

| Hyp | L=1 | L=2 | L=3 | L=5 | L=7 | L=10 | L=14 | L=15 | L=20 | L=21 | L=28 | L=42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TC-1 | 156 | 158 | 148 | 143 | – | 146 | 149 | – | 151 | – | 158 | 151 |
| TC-2 | 58 | 57 | 52 | 49 | 48 | 47 | 44 | – | 43 | 44 | – | – |
| MR-1 | 44 | 44 | 44 | 46 | 48 | 49 | 51 | – | 55 | 55 | – | – |
| VB-1 | 40 | 40 | 40 | 40 | – | 42 | 42 | – | 41 | – | 40 | 38 |
| VB-2 | 173 | 177 | 177 | 175 | 180 | 186 | 194 | – | 209 | 215 | – | – |
| RS-1 | 271 | 265 | 267 | 272 | 273 | 294 | 300 | – | 308 | 319 | – | – |
| SS-1 | 1457 | 1456 | 1467 | 1542 | – | 1522 | – | 1514 | 1544 | – | – | – |
| SS-2 | 292 | 315 | 323 | 314 | – | 318 | – | 348 | 362 | – | – | – |

The ordering of results does not depend on the block length: no hypothesis crosses 0.05 at any evaluated length except TC-2 (raw p between 0.007 and 0.021 across lengths, never Holm-significant).
The `fragile` column in the CSV is computed for every hypothesis but is only meaningful for a PASS candidate; none exists.

## 4. Statistical power and minimum detectable effect
Normal approximation using the bootstrap standard error; MDE = (z₁₋α/₂ + z₀.₈)·SE.

| Hyp | Bootstrap SE (R) | iid SE (R) | MDE 80% α=0.05 (R) | MDE 80% α=0.05/8 (R) | Assumed 1× spread (R) | Power at spread cost (α=0.05) | Power at 0.10R (α=0.05) | Power at 0.10R (α=0.05/8) |
|---|---|---|---|---|---|---|---|---|
| TC-1 | 0.0960 | 0.0817 | 0.269 | 0.343 | 0.0110 | 0.052 | 0.181 | 0.045 |
| TC-2 | 0.0949 | 0.0696 | 0.266 | 0.339 | 0.0101 | 0.051 | 0.184 | 0.046 |
| MR-1 | 0.1200 | 0.0906 | 0.336 | 0.429 | 0.0106 | 0.051 | 0.133 | 0.029 |
| VB-1 | 0.1634 | 0.1372 | 0.458 | 0.584 | 0.0115 | 0.051 | 0.094 | 0.017 |
| VB-2 | 0.0613 | 0.0457 | 0.172 | 0.219 | 0.0111 | 0.054 | 0.372 | 0.135 |
| RS-1 | 0.0328 | 0.0305 | 0.092 | 0.117 | 0.0101 | 0.061 | 0.862 | 0.624 |
| SS-1 | 0.0048 | 0.0033 | 0.013 | 0.017 | 0.0098 | 0.534 | 1.000 | 1.000 |
| SS-2 | 0.0126 | 0.0088 | 0.035 | 0.045 | 0.0106 | 0.135 | 1.000 | 1.000 |

How to read this: a hypothesis whose MDE exceeds the effect sizes that would matter economically cannot be rejected by this sample, whatever its p-value. The five multi-day tests TC-1, TC-2, MR-1, VB-1 and VB-2 have an 80%-power MDE of 0.17R–0.46R unadjusted (0.22R–0.58R at the Holm-strictest level), far above the assumed spread cost of about 0.01R; RS-1 is 0.09R (0.12R). Only SS-1 (MDE 0.013R) and, partly, SS-2 (0.035R) have enough information to speak to economically small effects.

## 5. What each result can exclude
| Hyp | Frozen classification | What the interval says about an effect above the assumed spread cost |
|---|---|---|
| TC-1 | REJECT_NO_EFFECT | effect above cost not excluded |
| TC-2 | INCONCLUSIVE_UNDERPOWERED | effect above cost not excluded |
| MR-1 | INCONCLUSIVE_UNDERPOWERED | effect above cost not excluded |
| VB-1 | INCONCLUSIVE_UNDERPOWERED | effect above cost not excluded |
| VB-2 | REJECT_NO_EFFECT | effect above cost not excluded |
| RS-1 | REJECT_NO_EFFECT | effect above cost not excluded |
| SS-1 | REJECT_NO_EFFECT | effect above cost not excluded |
| SS-2 | REJECT_NO_EFFECT | effect above cost not excluded |

No hypothesis has a confidence interval that lies entirely below the assumed spread cost, so none is classified as having excluded an effect above cost. SS-1 is closest (interval upper bound 0.0100R against an assumed cost of 0.0098R).

## 6. Benchmark Monte Carlo uncertainty
| Hyp | Mean benchmark expectation (R) | Benchmark MC SE (R) | MC variance share of Δ variance | Material (>0.05)? |
|---|---|---|---|---|
| TC-1 | -0.0208 | 0.0070 | 0.0053 | no |
| TC-2 | -0.0771 | 0.0073 | 0.0060 | no |
| MR-1 | -0.0250 | 0.0075 | 0.0039 | no |
| VB-1 | +0.1110 | 0.0144 | 0.0078 | no |
| VB-2 | -0.0018 | 0.0040 | 0.0043 | no |
| RS-1 | +0.0178 | 0.0025 | 0.0057 | no |
| SS-1 | +0.0014 | 0.0000 | 0.0000 | no |
| SS-2 | -0.0015 | 0.0006 | 0.0026 | no |

Benchmark Monte Carlo noise is immaterial (variance share ≤ 0.0078, threshold 0.05) for every hypothesis.

## 7. Missingness sensitivity
Reconciliation: accepted = with Δ + resolved-without-benchmark + unresolved + missed entry + excluded boundary. The missing population is unresolved + resolved-without-benchmark. The ±1R fills are **scenarios**, not guaranteed bounds (an outcome can lie outside ±1R).

| Hyp | Accepted | With Δ | Missing population | of which resolved without benchmark | Observed mean Δ | Scenario: missing Δ = −1R | Scenario: missing Δ = +1R | Tipping mean Δ of missing |
|---|---|---|---|---|---|---|---|---|
| TC-1 | 208 | 206 | 0 | 0 | +0.1551 | +0.1551 | +0.1551 | – |
| TC-2 | 91 | 90 | 0 | 0 | +0.2358 | +0.2358 | +0.2358 | – |
| MR-1 | 85 | 85 | 0 | 0 | -0.1734 | -0.1734 | -0.1734 | – |
| VB-1 | 64 | 59 | 0 | 0 | +0.1303 | +0.1303 | +0.1303 | – |
| VB-2 | 324 | 323 | 0 | 0 | -0.0502 | -0.0502 | -0.0502 | – |
| RS-1 | 319 | 315 | 0 | 0 | -0.0502 | -0.0502 | -0.0502 | – |
| SS-1 | 3,220 | 3,199 | 3 | 1 | +0.0006 | -0.0003 | +0.0016 | -0.672 |
| SS-2 | 661 | 639 | 19 | 19 | +0.0033 | -0.0257 | +0.0321 | -0.111 |

Six of eight hypotheses have no missing population. For SS-1 (3 missing) the scenario means (-0.0003R to +0.0016R) stay within two thousandths of R of the observed mean. For SS-2 (19 missing, all resolved signals lacking a benchmark expectation, 2.9% of accepted) the extremes are -0.026R and +0.032R; the +1R extreme would require all 19 signals to beat their benchmark by a full R, more than four standard deviations of SS-2's gross return distribution, so it is a stress scenario rather than a plausible outcome. The tipping values (missing-population mean Δ needed to move the full-sample mean to zero) are -0.672R and -0.111R. SS-2's benchmark coverage (0.9711) exceeds the 0.95 gate.

## 8. DST sensitivity
| Hyp | Δ mean (R), all | Δ mean (R), excluding DST-mismatch weeks |
|---|---|---|
| TC-1 | +0.1551 | +0.1463 |
| TC-2 | +0.2358 | +0.2313 |
| MR-1 | -0.1734 | -0.1921 |
| VB-1 | +0.1303 | +0.0910 |
| VB-2 | -0.0502 | -0.0207 |
| RS-1 | -0.0502 | -0.0572 |
| SS-1 | +0.0006 | +0.0017 |
| SS-2 | +0.0033 | +0.0013 |

Excluding the US/Europe DST-mismatch weeks does not change any conclusion.

## 9. Limits of inference (stated, not hidden)
* One look at one 4.5-year sample, eight hypotheses, Holm over eight. A raw p of 0.012 for TC-2 is the kind of value expected by chance in a family of eight about 1 time in 10; it is neither evidence of an edge nor evidence against.
* TC-1, TC-2 and VB-1 are trend-type hypotheses on overlapping calendar periods and shared pairs; their positive Δ estimates are positively correlated and are not independent confirmations. Holm treats the tests as arbitrarily dependent (conservative), but reading the three together as "triple confirmation" would be wrong.
* The 95% intervals are bootstrap intervals with dependence-aware blocks; with ≤ 200 day clusters for the daily family, interval coverage in the tails is itself approximate (see the Stage 0 size/power validation).
* MR-1's negative Δ (-0.173R, directional accuracy 0.388) is a descriptive observation of continuation rather than reversal. It was **not** used to flip the rule, change the benchmark or select anything (research restrictions).
* Spread-only, assumed-spread cost; no financing or slippage. Net-of-spread means in the comparative report are labelled preliminary and are meaningful only where the gross effect is itself established, which is nowhere.
