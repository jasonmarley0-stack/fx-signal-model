# Project Alpha — Stage 1 Comparative Performance Report

Single historical screen, window [2021-12-05, 2026-06-05) UTC, seven USD pairs, stored H1 bars. Gross R before costs; R = 2.0 × ATR14. Detailed statistics: `ALPHA_STAGE1_STATISTICAL_ANALYSIS.md`.

**Reading rule.** Every classification below is the frozen Stage 1 label. `REJECT_NO_EFFECT` means only that the sample met the size gates (n ≥ 150, ESS ≥ 100, coverage ≥ 0.95) and no Holm-significant positive paired effect was found; it is **not** a finding that no edge exists. The `absence_evidence` column and the power/MDE figures say what each result can and cannot exclude. A non-significant result is not proof of absence of edge.

## 1. Outcome
**PASS:** none. **PASS_FRAGILE:** none. (Neither would constitute approval for commercial trading or candidate nomination.)

| Hyp | Strategy | Stage 1 classification | Promotable to Stage 2 |
|---|---|---|---|
| TC-1 | Volatility-scaled 20-day time-series momentum | REJECT_NO_EFFECT | no |
| TC-2 | Pullback continuation inside an established 60-day trend | INCONCLUSIVE_UNDERPOWERED | no |
| MR-1 | Three-day overshoot reversal in non-trending conditions | INCONCLUSIVE_UNDERPOWERED | no |
| VB-1 | Compression-to-breakout (20-day channel after range contraction) | INCONCLUSIVE_UNDERPOWERED | no |
| VB-2 | Range-expansion thrust closing at the day's extreme | REJECT_NO_EFFECT | no |
| RS-1 | Weekly cross-sectional currency momentum on USD legs | REJECT_NO_EFFECT | no |
| SS-1 | European-hours depreciation of EUR, GBP and CHF against USD | REJECT_NO_EFFECT | no |
| SS-2 | European-morning direction continues into New York hours | REJECT_NO_EFFECT | no |

Counts by classification: INCONCLUSIVE_UNDERPOWERED × 3, REJECT_NO_EFFECT × 5.

## 2. Does the evidence justify Stage 2 expenditure?
**No.** No hypothesis is classified PASS or PASS_FRAGILE, so under the frozen Stage 2 justification rule the Stage 1 evidence does **not** justify Stage 2 expenditure for any of the eight.

Context for management (not a basis for promotion): TC-2 shows a raw p of 0.012 with Δ = +0.236R, but on only 90 signals (ESS 48) and Holm p = 0.099. TC-1 (+0.155R) and VB-1 (+0.130R) are also positive but far inside their intervals. These are hypotheses the data neither support nor exclude; the sample cannot reliably detect effects below about 0.27R–0.46R (0.34R–0.58R at the Holm level) for TC-1, TC-2, MR-1 and VB-1. The only hypothesis with enough information to speak to small effects (SS-1) shows essentially zero effect, with a gross mean (+0.0021R) far below the assumed spread cost (0.0098R).

## 3. Signals, outcomes and coverage
| Hyp | Generated | Pair-lock suppressed | Accepted | Resolved | Missed entry | Unresolved | Boundary excluded | Outcome coverage | Benchmark coverage |
|---|---|---|---|---|---|---|---|---|---|
| TC-1 | 298 | 90 | 208 | 206 | 0 | 0 | 2 | 1.0000 | 1.0000 |
| TC-2 | 106 | 15 | 91 | 90 | 1 | 0 | 0 | 1.0000 | 1.0000 |
| MR-1 | 90 | 5 | 85 | 85 | 0 | 0 | 0 | 1.0000 | 1.0000 |
| VB-1 | 92 | 28 | 64 | 59 | 1 | 0 | 4 | 1.0000 | 1.0000 |
| VB-2 | 384 | 60 | 324 | 323 | 0 | 0 | 1 | 1.0000 | 1.0000 |
| RS-1 | 319 | 0 | 319 | 315 | 0 | 0 | 4 | 1.0000 | 1.0000 |
| SS-1 | 3,220 | 0 | 3,220 | 3,200 | 6 | 2 | 12 | 0.9994 | 0.9997 |
| SS-2 | 661 | 0 | 661 | 658 | 0 | 0 | 3 | 1.0000 | 0.9711 |

## 4. Gross return distribution
| Hyp | Gross mean R | Gross median R | Directional accuracy | Mean favourable R | Mean adverse R | SD R | P05 | P95 | Min | Max |
|---|---|---|---|---|---|---|---|---|---|---|
| TC-1 | +0.1343 | +0.1669 | 0.573 | 0.865 | -0.846 | 1.151 | -1.55 | +1.90 | -3.97 | +5.48 |
| TC-2 | +0.1587 | +0.1806 | 0.622 | 0.567 | -0.513 | 0.675 | -0.84 | +1.31 | -1.43 | +2.18 |
| MR-1 | -0.1984 | -0.1481 | 0.388 | 0.526 | -0.658 | 0.824 | -1.75 | +0.96 | -2.94 | +1.51 |
| VB-1 | +0.2412 | +0.2184 | 0.661 | 0.775 | -0.800 | 1.067 | -1.40 | +1.71 | -3.97 | +3.05 |
| VB-2 | -0.0519 | -0.0368 | 0.483 | 0.616 | -0.676 | 0.817 | -1.36 | +1.15 | -2.12 | +2.63 |
| RS-1 | -0.0325 | -0.0868 | 0.467 | 0.576 | -0.565 | 0.743 | -1.21 | +1.01 | -2.31 | +3.08 |
| SS-1 | +0.0021 | +0.0036 | 0.507 | 0.128 | -0.128 | 0.171 | -0.27 | +0.26 | -0.96 | +1.07 |
| SS-2 | +0.0009 | -0.0081 | 0.479 | 0.186 | -0.170 | 0.240 | -0.34 | +0.38 | -2.05 | +0.85 |

Directional accuracy is the share of resolved signals with positive gross R. Favourable/adverse are the mean positive and negative gross R.

## 5. Gross versus primary benchmark
| Hyp | Gross mean R | Primary benchmark mean R | Paired Δ R | 95% CI | p raw | p Holm | ESS |
|---|---|---|---|---|---|---|---|
| TC-1 | +0.1343 | -0.0208 | +0.1551 | [-0.034, +0.341] | 0.1083 | 0.7580 | 149 |
| TC-2 | +0.1587 | -0.0771 | +0.2358 | [+0.048, +0.417] | 0.0124 | 0.0992 | 48 |
| MR-1 | -0.1984 | -0.0250 | -0.1734 | [-0.425, +0.045] | 0.1412 | 0.7583 | 48 |
| VB-1 | +0.2412 | +0.1110 | +0.1303 | [-0.210, +0.427] | 0.4159 | 1.0000 | 42 |
| VB-2 | -0.0519 | -0.0018 | -0.0502 | [-0.169, +0.074] | 0.4123 | 1.0000 | 180 |
| RS-1 | -0.0325 | +0.0178 | -0.0502 | [-0.114, +0.015] | 0.1264 | 0.7583 | 273 |
| SS-1 | +0.0021 | +0.0014 | +0.0006 | [-0.009, +0.010] | 0.8899 | 1.0000 | 1542 |
| SS-2 | +0.0009 | -0.0015 | +0.0033 | [-0.021, +0.028] | 0.7941 | 1.0000 | 314 |

Paired Δ is the mean of per-signal differences from the benchmark expectation for that signal, not the difference of the two column means shown (the columns are over different populations when benchmark coverage < 1).

## 6. Preliminary spread-only cost feasibility — **PRELIMINARY**
Assumed full spreads (pips): EURUSD 1.0, GBPUSD 1.5, USDJPY 1.2, USDCHF 1.8, AUDUSD 1.5, USDCAD 1.8, NZDUSD 2.0, expressed in R per signal. These are **assumed scenario values, not observed evidence**; no financing/rollover; the D7 financing proxy is not approved and is not used. This is not a Stage 2 economic simulation.

| Hyp | Assumed 1× spread (R) | Gross − 0.5× spread | Gross − 1× spread | Gross − 2× spread | Break-even multiple of 1× spread (gross mean ÷ cost) |
|---|---|---|---|---|---|
| TC-1 | 0.0110 | +0.1288 | +0.1233 | +0.1123 | +12.2 |
| TC-2 | 0.0101 | +0.1537 | +0.1486 | +0.1385 | +15.7 |
| MR-1 | 0.0106 | -0.2037 | -0.2090 | -0.2196 | -18.6 |
| VB-1 | 0.0115 | +0.2355 | +0.2298 | +0.2183 | +21.0 |
| VB-2 | 0.0111 | -0.0575 | -0.0630 | -0.0741 | -4.7 |
| RS-1 | 0.0101 | -0.0375 | -0.0426 | -0.0527 | -3.2 |
| SS-1 | 0.0098 | -0.0027 | -0.0076 | -0.0174 | +0.2 |
| SS-2 | 0.0106 | -0.0044 | -0.0097 | -0.0203 | +0.1 |

A positive "gross − spread" figure is not evidence of an economic edge where the gross effect is itself not established (it is not, for any hypothesis).

## 7. Signal frequency and prospective qualification duration
Accepted signals per calendar year (SS-1/SS-2 2021 counts are December only; 2026 counts end 4 June):

| Hyp | 2022 | 2023 | 2024 | 2025 | 2026 (to 4 Jun) | 2021 (Dec only) | Accepted / month | Resolved / year |
|---|---|---|---|---|---|---|---|---|
| TC-1 | 22 | 51 | 53 | 56 | 26 | 0 | 3.85 | 45.8 |
| TC-2 | 7 | 13 | 29 | 36 | 6 | 0 | 1.69 | 20.0 |
| MR-1 | 9 | 21 | 22 | 23 | 10 | 0 | 1.57 | 18.9 |
| VB-1 | 0 | 8 | 11 | 29 | 16 | 0 | 1.19 | 13.1 |
| VB-2 | 61 | 76 | 73 | 79 | 35 | 0 | 6.00 | 71.8 |
| RS-1 | 58 | 77 | 68 | 84 | 32 | 0 | 5.91 | 70.0 |
| SS-1 | 643 | 720 | 735 | 777 | 330 | 15 | 59.65 | 711.4 |
| SS-2 | 173 | 151 | 114 | 161 | 58 | 4 | 12.25 | 146.3 |

Estimated years of prospective evidence to reach an ESS of 500, by resolved signals per year × measured/assumed design effect (planning arithmetic, not a forecast of results):

| Hyp | Years to ESS 500 — measured design effect | — design effect 1.0 (optimistic) | — 2× measured |
|---|---|---|---|
| TC-1 | 15.1 | 10.9 | 30.1 |
| TC-2 | 46.5 | 25.0 | 93.1 |
| MR-1 | 46.4 | 26.5 | 92.8 |
| VB-1 | 54.0 | 38.1 | 108.0 |
| VB-2 | 12.5 | 7.0 | 25.0 |
| RS-1 | 8.2 | 7.1 | 16.5 |
| SS-1 | 1.5 | 0.7 | 2.9 |
| SS-2 | 7.0 | 3.4 | 13.9 |

The daily-family hypotheses (TC-1, TC-2, MR-1, VB-1) would need 15–54 years at their historical signal rates and measured design effects; this limits prospective qualification of those rules as specified, regardless of Stage 1 outcomes. RS-1, VB-2 and SS-2 would need about 7–13 years; SS-1 about 1.5 years.

## 8. Per-hypothesis summary
* **TC-1 — Volatility-scaled 20-day time-series momentum**: REJECT_NO_EFFECT. n paired 206, Δ +0.155R (95% CI -0.034 to +0.341), p raw 0.108, Holm 0.758, ESS 149, MDE(80%, α=0.05) 0.269R.
* **TC-2 — Pullback continuation inside an established 60-day trend**: INCONCLUSIVE_UNDERPOWERED. n paired 90, Δ +0.236R (95% CI +0.048 to +0.417), p raw 0.012, Holm 0.099, ESS 48, MDE(80%, α=0.05) 0.266R.
* **MR-1 — Three-day overshoot reversal in non-trending conditions**: INCONCLUSIVE_UNDERPOWERED. n paired 85, Δ -0.173R (95% CI -0.425 to +0.045), p raw 0.141, Holm 0.758, ESS 48, MDE(80%, α=0.05) 0.336R.
* **VB-1 — Compression-to-breakout (20-day channel after range contraction)**: INCONCLUSIVE_UNDERPOWERED. n paired 59, Δ +0.130R (95% CI -0.210 to +0.427), p raw 0.416, Holm 1.000, ESS 42, MDE(80%, α=0.05) 0.458R.
* **VB-2 — Range-expansion thrust closing at the day's extreme**: REJECT_NO_EFFECT. n paired 323, Δ -0.050R (95% CI -0.169 to +0.074), p raw 0.412, Holm 1.000, ESS 180, MDE(80%, α=0.05) 0.172R.
* **RS-1 — Weekly cross-sectional currency momentum on USD legs**: REJECT_NO_EFFECT. n paired 315, Δ -0.050R (95% CI -0.114 to +0.015), p raw 0.126, Holm 0.758, ESS 273, MDE(80%, α=0.05) 0.092R.
* **SS-1 — European-hours depreciation of EUR, GBP and CHF against USD**: REJECT_NO_EFFECT. n paired 3,199, Δ +0.001R (95% CI -0.009 to +0.010), p raw 0.890, Holm 1.000, ESS 1542, MDE(80%, α=0.05) 0.013R.
* **SS-2 — European-morning direction continues into New York hours**: REJECT_NO_EFFECT. n paired 639, Δ +0.003R (95% CI -0.021 to +0.028), p raw 0.794, Holm 1.000, ESS 314, MDE(80%, α=0.05) 0.035R.
