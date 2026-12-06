# Project Alpha — Commercially Constrained Research Design (WP26 / WP27 arithmetic)

> **Amended 2026-12-06 at management direction:** the ESS 500 floor is a minimum, not a sufficient condition; power is reported at economically meaningful effects and distinguished from the probability of meeting *all* commercial thresholds (§2); DE 3–6 is a provisional planning scenario, not an established value; cross pairs are not independent observations without evidence, but their economic and diversification value is not assumed to be zero (§4). Earlier text is in git history (`f16b2ec`).

Management's planning constraints: prefer prospective qualification in 12 months, upper horizon 24 months; ≥ 500 effective out-of-sample trades; cost-adjusted PF ≥ 1.30; robust positive expectancy; no independence assumed across currencies or overlapping horizons.
This note translates them into numbers. It reads no market data and runs no backtest; every input is stated as an assumption or comes from the completed Stage 1 outputs. Reproducible arithmetic: `alpha_phase0a/lab/tools/wp27_feasibility.py`.

## 1. What PF ≥ 1.30 means as an effect size
For a trade-return distribution with mean absolute return m, PF = GW/GL implies net expectancy E = m·(PF−1)/(PF+1) = **0.130·m**. Stage 1 measured sd ≈ 1.33–1.35 × m (normal would be 1.25), so the net expectancy must be about **0.097–0.104 standard deviations of the per-trade return**. Costs add to this: the gross effect must be ≥ 0.10 sd + spread/σ_trade.

## 2. The 500-ESS floor is necessary, not sufficient
* With ESS = 500, the power to detect an effect of exactly PF 1.30 is **58–65%** (two-sided) at α = 0.05 and **47–54%** at α = 0.025 (a family of two).
* ESS needed for 80% power at exactly PF 1.30: **≈ 720–840** (α = 0.05) and **≈ 870–1,020** (α = 0.025).
* **Two different probabilities.** *Power to detect positive expectancy* (one-sided p < 0.05, ESS 500, true PF exactly 1.30, normal trade returns) is about **76%**. The *probability of satisfying all thresholds at once* (ESS ≥ 500, realised PF ≥ 1.30 and p < 0.05) is only about **50%**, because a strategy whose true PF is 1.30 has a realised PF above 1.30 half the time. For a true PF of 1.15 these are about 34% and 14%; for 1.50, about 97% and 90%; for 2.00, essentially 100% (simulation, `alpha_phase0a/lab/tools/wp29_arithmetic.py`). Qualification statements should always report both. The floor is kept as management specified and is a minimum, not a sufficient condition; the qualification rule should state its power explicitly, and strategies with true PF ≈ 1.5 (≈ 0.15 sd net) are detected with roughly 90% power at ESS 500. This is a statement about the evidence, not a request to lower any standard.

## 3. Trade frequency required for 12- and 24-month qualification
Months to ESS 500 = 500 × DE / resolved trades per month. Required resolved trades per month (all pairs pooled):

| Design effect (DE) | 12 months | 24 months |
|---|---|---|
| 1.5 | 63 | 31 |
| 2 | 84 | 42 |
| 3 | 125 | 63 |
| 4 | 167 | 83 |
| 6 | 250 | 125 |

Stage 1 measured DE of 1.2–2.1 for rules that fire on a handful of days per month across seven pairs. Observed rates were 59.7 (SS-1), 12.2 (SS-2), 6.0 (VB-2), 5.9 (RS-1), 3.9 (TC-1), 1.7 (TC-2), 1.6 (MR-1) and 1.2 (VB-1) per month. **Only SS-1 reached the 24-month requirement, and it showed no effect.**

## 4. Dependence: more pairs do not buy proportionally more evidence
The seven pairs all contain the US dollar. If the common-factor correlation of per-trade returns is ρ, seven simultaneous same-direction pair trades are worth 7/(1+6ρ) independent trades:

| ρ | 0.3 | 0.5 | 0.7 |
|---|---|---|---|
| Effective independent trades per 7 | 2.5 | 1.75 | 1.35 |

Cross pairs (EURJPY, GBPJPY, EURGBP …) are deterministic functions of the USD legs, so they must not be counted as additional independent observations without evidence. That is a statement about statistical independence, not about economics: a cross pair can express a relative-value view that no USD pair expresses, and it can change a portfolio's diversification and risk, so its economic contribution is not assumed to be zero (it also carries its own spread). Overlapping holding periods raise DE further. For rules whose trades are dominated by common USD exposure, **DE 3–6 is adopted as a provisional planning scenario**, not an empirically established universal value; each hypothesis must still report its measured DE. The correlation figures in the table are scenarios, not estimates.

## 5. Frequency, cost and effect trade off against each other
Assumptions: EURUSD daily ATR14 ≈ 68–75 pips (Stage 1 evidence), daily σ ≈ 45 pips (ATR/1.6), σ scaling with √time (intraday seasonality ignored), full spread 1–2 pips per round trip (the Stage 1 assumption was 1.0 for EURUSD and up to 2.0 for NZDUSD; observed spreads are not available).

| Holding horizon | σ of move (pips) | Spread as share of σ | Gross effect needed for PF 1.30 (sd units) | Gross effect needed (pips) |
|---|---|---|---|---|
| 1 hour | 9 | 11–22% | 0.21–0.32 | 1.9–2.9 |
| 4 hours | 18 | 5–11% | 0.155–0.21 | 2.9–3.8 |
| 1 day | 45 | 2–4% | 0.12–0.145 | 5.5–6.5 |
| 5 days | 100 | 1–2% | 0.11–0.12 | 11–12 |

Short horizons give the trade counts the constraints require but demand gross effects of 0.15–0.3 sd, which is large for a documented intraday FX anomaly; long horizons make cost trivial but give too few trades (Stage 1). The constraints select a narrow region: high frequency, tiny cost relative to the move, and a large effect. Nothing verified in the literature review (see `ALPHA_EMPIRICAL_MARKET_BEHAVIOUR_REVIEW.md`) sits in it.

## 6. What the existing historical sample can and cannot deliver
Sample: 54 months (Dec 2021–Jun 2026), stored H1/H4 only; no M15 or finer history exists for it (the M15/M5/M1 pilot files cover Nov–Dec 2026, inside the excluded period).
Resolved trades per month needed for **80% historical power** at α = 0.025 (ESS needed = 951 / 660 / 422 / 238 at an effect of 0.10 / 0.12 / 0.15 / 0.20 sd):

| Gross effect to detect (sd) | DE = 2 | DE = 3 | DE = 4 |
|---|---|---|---|
| 0.10 | 35/month | 53 | 70 |
| 0.12 | 24 | 37 | 49 |
| 0.15 | 16 | 24 | 31 |
| 0.20 | 9 | 13 | 18 |

So the existing sample can give meaningful evidence at economically relevant effect sizes only for ideas that fire roughly **15–55 resolved trades per month** (depending on DE and the size of effect that matters). Below about 10 per month it cannot, and the remedy is more calendar time, not looser standards: months of additional evidence = (ESS needed × DE / rate) − 54. The reserved periods (R0 and the excluded period, about three months each) are too short to add power at these rates (≈ 60–120 ESS at 40 trades/month) and, being single-use, are better kept as sanity checks than spent as evidence.

## 7. Further constraints that follow
* **Multiplicity and re-use.** The sample has already been used for eight tests. A new family must be literature-led, rules fixed before any data look, and carry its own Holm family plus a cumulative ledger. Choosing rules after seeing descriptive statistics of this sample would contaminate it.
* **Costs.** Observed spread by time of day is the largest unknown for intraday rules (spreads widen around rollover and releases; the amount is an assumption until measured). Until observed spreads exist, any cost screen is preliminary.
* **Data.** H1 and H4 only for the sample window; anything needing M15 or finer requires new acquisition (not authorised).

## 8. Decisions requested from management (all accepted by management 2026-12-06, with the wording amendments above)
1. Confirm that the 500-ESS floor stays as a minimum while the qualification rule reports its power at PF 1.30 (approximately 50–65%).
2. Confirm DE planning assumptions of 3–6 for USD-common-factor rules.
3. Confirm that no cross pairs are added for signal-count purposes.
