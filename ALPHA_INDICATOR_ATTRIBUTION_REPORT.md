# Project Alpha — Phase 3 (Gate D): Indicator Attribution (WP18)

Status of all evidence: **historical development only**. Per the frozen rule (`ALPHA_PHASE3_FROZEN_COMPARISONS.md`, commit `6ed09e3`), validation evidence is examined for a variant
only if it clears the development test; **no variant did, so validation was not examined at all** for WP18. Nothing here is prospective, and nothing here is a candidate.
Code: `wp18_indicator_attribution.py` (+ `tests/test_wp18_variants.py`); results: `ALPHA_INDICATOR_COMPARISON_RESULTS.csv`, `output_gate_d/wp18.json`.

## Verdict

1. **The ORB component of canonical A3 is inert.** It is exactly 0 on all 31,206 development decision bars (and on all 54,485 H4 bars): the 30-minute opening-range window never contains an H4 bar start. A3's nominal 0.5 ORB weight therefore never contributes.
2. A3 is mechanically **"trend = ±1 AND an aligned candlestick pattern ≥ 0.8"**. Removing either trend or pattern deletes 100% of the canonical development signals (n = 1,155); removing ORB changes nothing. There is no weighting question to optimise because the weights act only through a threshold that these two components jointly cross.
3. **No component, and no component subset, shows predictive value** for 30-hour forward return, and **no variant is a credible candidate** under the frozen rule (smallest Holm-adjusted p = 1.0; every variant-minus-full difference has Holm p ≥ 0.729).

## Variants (frozen definitions, development 2021-12-05 → 2024-12-04)

Same signal-generation threshold (|score| ≥ 0.35 and direction change), same measurement conventions as WP16 (entry = H4 close, eligibility, 30 h R, 5-day moving-block bootstrap, 10,000 resamples). Weights are **not** tuned: the variants are the 8 predefined ablations only.

| Variant | Weights (ORB / trend / pattern) | Dev signals (30 h) | Mean R30 [95% CI] | Acc. 30 h | ESS | p | Holm p | Variant − full [95% CI] | Holm p (diff) |
|---|---|---|---|---|---|---|---|---|---|
| **full_canonical** | 0.5 / 0.3 / 0.2 | 813 | +0.0613 [−0.030, +0.148] | 51.7% | 474 | 0.179 | 1.00 | — | — |
| loo_zero_no_orb | 0 / 0.3 / 0.2 | 813 (identical to full) | +0.0613 | 51.7% | 474 | 0.179 | 1.00 | 0 (identical) | 1.00 |
| trend_only | 0 / 1 / 0 | 1,954 | +0.0223 [−0.041, +0.084] | 50.4% | 854 | 0.493 | 1.00 | −0.039 [−0.098, +0.022] | 0.729 |
| loo_renorm_no_pattern | 0.625 / 0.375 / 0 | 1,954 (identical to trend_only) | +0.0223 | 50.4% | 854 | 0.493 | 1.00 | −0.039 | 0.729 |
| pattern_only | 0 / 0 / 1 | 5,263 | +0.0058 [−0.019, +0.030] | 50.5% | 5,124 | 0.653 | 1.00 | −0.055 [−0.134, +0.026] | 0.729 |
| loo_renorm_no_orb | 0 / 0.6 / 0.4 | 5,433 | +0.0031 [−0.025, +0.032] | 50.4% | 3,973 | 0.835 | 1.00 | −0.058 [−0.134, +0.020] | 0.729 |
| orb_only | 1 / 0 / 0 | **0** — never fires | — | — | — | — | — | — | — |
| loo_zero_no_trend | 0.5 / 0 / 0.2 | **0** — never fires | — | — | — | — | — | — | — |
| loo_zero_no_pattern | 0.5 / 0.3 / 0 | **0** — never fires | — | — | — | — | — | — | — |
| loo_renorm_no_trend | 0.714 / 0 / 0.286 | **0** — never fires | — | — | — | — | — | — | — |

Notes. (i) Variants with zero signals are reported, not dropped: their absence *is* the finding that ORB (the heaviest weight) cannot produce a signal alone or with pattern alone. (ii) `loo_zero_no_orb` reproduces the full canonical list exactly (asserted in code), which is the direct proof that ORB is inert. (iii) `loo_renorm_no_pattern` coincides with `trend_only` because, with ORB identically 0, the renormalised trend weight 0.375 × 1 = 0.375 ≥ 0.35 fires on trend alone. (iv) Comparisons are on each variant's own signal set: `variant − full` is a paired day-block difference of mean R30 using identical resampled blocks, with the full-canonical signal set as the base, so a variant with more signals is not "better" simply for having a different sample.

Mean R30 falls monotonically as the signal set broadens (+0.061 → +0.022 → +0.006 → +0.003) while sample size grows 813 → 5,433; the narrowest set has the highest point estimate and the widest interval. That pattern is what noise plus selection on the narrowness of the filter looks like, and it is not evidence that "trend and pattern together" add information: none of the differences is distinguishable from zero.

## Component diagnostics (development decision bars, n = 31,206; 23,647 with a fresh 30 h price)

| Component | Non-zero share | Distinct values |
|---|---|---|
| ORB | **0.0%** | {0} |
| Trend | 22.4% | {−1, 0, +1} (+1: 3,740; −1: 3,259) |
| Pattern | 24.5% | {0, ±0.1…±1}; most mass at ±1 (5,930), ±0.8 (1,366), ±0.9 (235) |

* **Collinearity:** ORB has zero variance, so its correlation with anything is undefined (reported as null, not 0). Trend–pattern Pearson = 0.126, Spearman = 0.125. Among the 1,479 bars where both are non-zero, 1,193 (80.7%) agree in sign, 286 disagree.
* **Overlap:** only 1,479 of 31,206 bars have both active; 5,520 have trend alone and 6,151 pattern alone — so most pattern signals are not trend-confirmed, and A3 fires on the small overlap subset.
* **Bar-level forward-return association** (direction-aligned 30 h forward return in ATR, 5-day block bootstrap):

  | Component | n bars | Mean aligned fwd 30 h (ATR) | 95% CI | p | ESS |
  |---|---|---|---|---|---|
  | ORB | 0 | no estimate (component never non-zero) | — | — | — |
  | Trend | 5,175 | +0.033 | [−0.124, +0.187] | 0.69 | 645 |
  | Pattern | 5,805 | +0.016 | [−0.047, +0.079] | 0.63 | 4,077 |

* **Joint OLS** of 30 h forward ATR return on (trend, pattern) (ORB dropped as a constant; n = 23,647; block-bootstrap intervals): trend +0.031 [−0.125, +0.187] (p 0.72), pattern +0.007 [−0.056, +0.070] (p 0.83), intercept +0.018 [−0.034, +0.068]. Both coefficients are tiny relative to their uncertainty; the trend interval alone spans ± 0.19 ATR.
* **Direction-determining shares among the 1,155 canonical development signals:** ORB 0% (changes nothing); trend 100% (removing it makes the signal disappear); pattern 100% (same). Because every fired signal needs both, "which indicator drives direction" has no marginal answer: direction is set by the trend sign, with the pattern acting as a necessary confirming gate (sign agreement is enforced by the threshold arithmetic, not by a separate test).

## Frozen credible-candidate rule — outcome

Rule: *development mean R30 > 0 with Holm p < 0.05 across tested variants AND variant-minus-full difference > 0 with Holm p < 0.05; only such a variant would then be evaluated once on validation.*
* Variants tested: 6 for the mean-vs-0 family (full_canonical plus 5 ablations; the 4 non-firing variants are excluded because they produce no data); the variant-minus-full family has 5 members.
* Variants with positive Holm-significant mean: **0** (smallest Holm p = 1.00).
* Variants with positive Holm-significant improvement over full: **0** (smallest Holm p = 0.729; all point differences negative).
* **Credible candidates: none. Validation examined for WP18: none.**

## Interpretation and limits

* A negative result for these ablations does **not** show that trend-following or candlestick patterns cannot have value in other forms; it shows that this A3 construction, with these definitions of the components, has no demonstrated indicator-level information, on this data.
* The ORB inertness is a construction defect (a time-window/bar-granularity mismatch), discovered by diagnostics rather than modelled. Repairing it (e.g. computing ORB from H1 or M15 bars) would create a **new strategy**, not a variant of A3, which must be pre-specified and tested prospectively (see `ALPHA_RESEARCH_OPPORTUNITY_REGISTER.md`). Only 30 days of M15 data exist, so no ORB repair can be evaluated historically on this data platform.
* Per-component attribution cannot separate trend from pattern effects on A3's outcomes because they are jointly necessary (a collinearity of construction, not of the data).
* Explicitly **not done**: weight optimisation, threshold search, or inspection of any validation or prospective data for WP18.
