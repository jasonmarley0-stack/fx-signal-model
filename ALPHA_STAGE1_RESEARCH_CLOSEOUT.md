# Project Alpha — Stage 1 Research Closeout (WP25)

Gate G is accepted by management at exported-evidence level (commit `892d554`). This note closes Stage 1. It changes nothing in the completed results, specifications, evidence or classifications.

## 1. What is preserved, unchanged
All eight hypotheses (TC-1, TC-2, MR-1, VB-1, VB-2, RS-1, SS-1, SS-2), their v1.1.0 specifications, the frozen protocol and manifest, the signal-level evidence (4,972 accepted signals), the reproduction record and every classification remain as delivered. No promotion, re-test, parameter variation, subgroup analysis or optimisation is authorised or has been done.

| Hyp | Frozen classification | Absolute gross mean (R) | Paired Δ vs benchmark (R) | 95% CI for Δ | Holm p |
|---|---|---|---|---|---|
| TC-1 | REJECT_NO_EFFECT | +0.134 | +0.155 | −0.034 … +0.341 | 0.758 |
| TC-2 | INCONCLUSIVE_UNDERPOWERED | +0.159 | +0.236 | +0.048 … +0.417 | 0.099 |
| MR-1 | INCONCLUSIVE_UNDERPOWERED | −0.198 | −0.173 | −0.425 … +0.045 | 0.758 |
| VB-1 | INCONCLUSIVE_UNDERPOWERED | +0.241 | +0.130 | −0.210 … +0.427 | 1.000 |
| VB-2 | REJECT_NO_EFFECT | −0.052 | −0.050 | −0.169 … +0.074 | 1.000 |
| RS-1 | REJECT_NO_EFFECT | −0.032 | −0.050 | −0.114 … +0.015 | 0.758 |
| SS-1 | REJECT_NO_EFFECT | +0.002 | +0.001 | −0.009 … +0.010 | 1.000 |
| SS-2 | REJECT_NO_EFFECT | +0.001 | +0.003 | −0.021 … +0.028 | 1.000 |

(Source: `ALPHA_STAGE1_HYPOTHESIS_RESULTS.csv`. The TC-2 interval excludes zero but the Holm-adjusted test is applied to the family of eight and the sample is below the n and ESS gates.)

## 2. Scientific absence of evidence versus a commercial decision to discontinue
These are different statements and should be recorded separately.

| Question | What Stage 1 supports | What it does not support |
|---|---|---|
| Is a market-behaviour advantage established? | No, for any of the eight under the frozen rules. | — |
| Is an advantage excluded? | Only weakly and only for SS-1: its interval upper bound (+0.010R) sits at the assumed spread cost (0.0098R), so no spread-viable effect is supported there. | Not for the other seven: none has an interval below the assumed cost; the multi-day tests could not detect effects below roughly 0.27–0.46R (0.34–0.58R at the Holm level) for TC-1, TC-2, MR-1 and VB-1. |
| Should commercial research on these rules continue? | This is a management decision. The relevant commercial fact is time to qualification: at historical signal rates TC-1, TC-2, MR-1 and VB-1 would need about 15, 47, 46 and 54 years to reach an ESS of 500. | A finding that "no edge exists". |

## 3. Unresolved findings (not candidates)
TC-1, TC-2 and VB-1 are preserved as **unresolved research findings**: positive paired Δ estimates (+0.155R, +0.236R, +0.130R), none Holm-significant, with samples that cannot distinguish a modest edge from zero. They are not approved candidates, not rejections of an edge, and not to be re-tested on the same sample. Three cautions travel with them:
* They are trend-type rules on overlapping periods and shared pairs; their positive estimates are not independent confirmations.
* TC-2's raw p of 0.012 is about what the best of eight tests produces by chance roughly one time in ten.
* Any future look requires a new pre-registered protocol and fresh (prospective) evidence; the qualification time above makes that impractical for the daily family as specified.

## 4. Protocol changes for future versions (not applied retrospectively)
1. **Label.** Replace `REJECT_NO_EFFECT` with `NOT_ESTABLISHED` (size gates met, no Holm-significant positive effect), keeping `INCONCLUSIVE_UNDERPOWERED` for samples below the gates. Add `EFFECT_ABOVE_COST_EXCLUDED` only when the confidence interval lies below the cost. The completed Stage 1 outputs keep their original labels.
2. **Two estimands, always stated.** The absolute economic expectancy (net mean R, PF) answers "does this make money after costs"; the paired incremental expectancy (Δ versus the benchmark) answers "is the rule distinguishable from the market's own drift and timing". They differ materially: VB-1's absolute mean is +0.241R but its benchmark expectation is +0.111R, so Δ is +0.130R; TC-2's benchmark is −0.077R, so Δ (+0.236R) exceeds its absolute mean (+0.159R). A future protocol should pre-specify which estimand carries each decision: commercial qualification on absolute net expectancy and PF, with Δ as attribution evidence, and report both with their own intervals, ESS and power.
3. **Fragility flag** computed and reported only for PASS candidates.

## 5. Statement of limits
Gate G acceptance is at exported-evidence level; independent reproduction from the stored historical data remains outstanding. The costs used were assumed spreads; no financing, slippage or observed-spread evidence was used.
