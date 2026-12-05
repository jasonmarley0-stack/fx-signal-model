# Project Alpha — Phase 3 (Gate D): Research Opportunity Register (WP19)

**Purpose.** Catalogue what the evidence does and does not support doing next. **This register selects nothing, optimises nothing, and does not assume A3 has an edge.**
Entries are research *options*, each with supporting evidence, contradicting evidence, what it would cost, and the evidence standard it would have to meet. Every statistic
cited is historical development/validation evidence from Phase 3 (`ALPHA_CORRECTED_CANONICAL_BASELINE_REPORT.md`, `ALPHA_SIGNAL_EFFECTIVENESS_REPORT.md`, `ALPHA_INDICATOR_ATTRIBUTION_REPORT.md`,
`ALPHA_STATISTICAL_UNCERTAINTY_REPORT.md`). No untouched prospective data has been read.

## Evidence base in one table

| Question | Finding |
|---|---|
| Does A3 have an economic edge (gross)? | Development +0.0195 R/trade [−0.033, +0.070], PF 1.08; validation −0.0239 R [−0.093, +0.044], PF 0.90. Neither distinguishable from 0. |
| After observed costs? | Development −0.0002 R (PF 0.999); validation −0.0435 R (PF 0.83). Under the static spread snapshot both are clearly negative. |
| Does the direction call predict returns independent of stop/target? | No: accuracy 47–52% at 4–30 h, every interval contains 50%; mean 30 h R +0.061 dev / −0.045 val, not distinguishable from 0 or from a random same-direction entry or a naive MA20/50 trend rule (A3−D ≈ 0). |
| Is there hidden magnitude asymmetry? | No: payoff ratios 0.95–1.13, symmetric MFE/MAE, slightly negative skew. |
| Does it concentrate anywhere? | No: 33 predefined levels, 1 nominal p < 0.05 (1.65 expected), Holm p ≥ 0.997; validation not examined. |
| Which indicator matters? | ORB is identically 0; trend ±1 AND a same-sign pattern ≥ 0.8 are each necessary; no ablation is distinguishable from zero or from the full rule. |
| Retained thresholds | PF ≥ 1.30: **not met**. Positive robust expectancy: **not met**. 500 effective out-of-sample trades: **not met** (validation ESS ≈ 305). |

Interpretation guard: "not distinguishable from zero" is **not** "proven zero". The intervals are wide enough (95% half-width ≈ 0.05 R in development, ≈ 0.07 R in validation) to hide a small true edge of either sign; the retained thresholds, however, demand a much larger effect than the data could be hiding.

## Standing rules for any option below

1. Anything that adjusts a rule, threshold, weight, horizon or filter after looking at the above results is a **new candidate** and cannot be validated on development or validation data already seen; at best those data are *exploratory*.
2. A candidate is eligible for a prospective holdout only after its **complete decision rules** (signal, entry, exit, cost model, sizing, population, primary metric, multiple-testing plan) are frozen and hashed. Data observed during continuing development (including everything through 2026-12-04 and any later data seen while deciding) is not untouched evidence for a later-selected candidate.
3. Qualification thresholds (cost-adjusted PF ≥ 1.30, positive robust expectancy, ≥ 500 effective out-of-sample trades) stay thresholds, not optimisation targets.
4. No production, V2, V3 (Signal IQ) change, order placement, paid data or deployment is implied by any option.

## Option A — improved signal construction

*Idea:* repair/replace weak components and test the result as a new strategy.

| | |
|---|---|
| Supporting | ORB is a documented construction defect (30-minute opening window cannot contain an H4 bar start), so 50% of the nominal score weight is dead. Fixing it would test the strategy the designers described rather than the one that runs. Trend ±1 and pattern ≥ 0.8 produce sparse signals (≈ 3.7% of H4 bars), so there is room for a different design. |
| Contradicting | The surviving rule is already a trend-following filter and is indistinguishable from naive MA20/50 trend (agreement 93.9%, A3 − D ≈ 0). Trend alone: +0.022 R (CI includes 0); pattern alone: +0.006 R. No component shows predictive value in bar-level or OLS tests. Any repaired ORB would be a *new* untested hypothesis with no supporting historical evidence in this program. |
| Data limits | M15/M5/M1 exist only for the 30-day pilot (2026-11-04 → 12-03); an intraday ORB cannot be backtested on the platform without an extended acquisition (free OANDA practice data, but a resource decision). H1-based ORB is possible on the 5-year H1 history but is a different definition. |
| Cost | Moderate: specification, 5-year H1 research, then prospective freeze. |
| Evidence standard | Pre-registered construction → frozen → prospective holdout; development/validation results can only motivate, never qualify. |
| Prior | Low-to-moderate. Evidence says A3's *current* construction is uninformative, which constrains nothing about a redesigned one; but nothing here suggests one either. |

## Option B — alternative trade management

*Idea:* change exits, holding horizon or stop/target geometry.

| | |
|---|---|
| Supporting | The 30 h time exit (not barriers) decides 69% of trades and a 24–30 h horizon is arbitrary; closure-delayed exits (379) show management rules materially change individual outcomes (11 trades > 0.5 R). |
| Contradicting | The entry signal itself shows no directional skill at any horizon 4–30 h, so exit geometry has nothing to work on: with accuracy ≈ 50% and symmetric MFE/MAE (median 0.36 R vs 0.35 R), no exit rule can create positive expectancy except through luck or cost. Cost-adjusted mean at 4 h is significantly negative (−0.0248 R). Searching exit parameters over this sample would be a textbook multiple-comparison trap. |
| Cost | Low computationally; high risk of overfitting. |
| Evidence standard | Only as part of a candidate with a pre-specified exit rule; a 'better exit' cannot be selected from these results. |
| Prior | Low. |

## Option C — regime-specific selection

*Idea:* deploy A3 (or a variant) only in particular volatility/session/trend regimes.

| | |
|---|---|
| Supporting | Pair and trend-strength levels have the largest nominal point estimates (EURUSD +0.238 R n=125, p 0.12; trend strength high +0.164 R, p 0.030). |
| Contradicting | WP17's 33 frozen levels gave 1 nominal p < 0.05 vs 1.65 expected by chance, Holm p ≥ 0.997, **no survivors**; validation was not examined. Level ESS 31–474 (median 148) with median CI width 0.29 R means only effects ≥ ≈ 0.2 R could survive correction — absence is not proof of absence, but it removes any case for pursuing these levels. The largest dev levels were selected on outcome. |
| Cost | Low to evaluate; risk is data-snooping. |
| Evidence standard | A regime classifier defined from signal-time information **before** examining outcomes, applied to a fresh sample. The current sample cannot serve. |
| Prior | Low. The structured search was run and was null. |

## Option D — independent alternative strategies

*Idea:* abandon A3's construction; research other hypotheses (e.g. carry/value signals, volatility-targeted trend, cross-pair relative strength, event-driven models, mean-reversion at longer horizons).

| | |
|---|---|
| Supporting | The program's infrastructure (look-ahead-safe data platform, measurement conventions, frozen-comparison workflow, block-bootstrap inference, drawdown/ESS tooling) is reusable; the negative A3 result is informative about measurement, not about the universe of strategies. The repository contains other research directories (e.g. carry, trend, mean-reversion systems) that were outside Project Alpha's scope and have not been evaluated under these standards. |
| Contradicting | No evidence in Phase 3 favours any particular alternative. Free OANDA mid-price data gives no order-book, no bid/ask history (spread cost relies on a 5-day observed sample), no fundamentals, and only a 5-year window of one volatility regime sequence, which limits what can be validated. 500 effective out-of-sample trades at A3-like trade frequency takes ≈ 29 months. |
| Cost | Highest (new specification and data work); highest option value. |
| Evidence standard | Same as any candidate: hypothesis written before data, economic rationale, frozen rules, prospective holdout, cost model with explicit bid/ask evidence. |
| Prior | Unknown — neither supported nor undermined by Phase 3. |

## Option E — discontinue A3 as a candidate

| | |
|---|---|
| Supporting | All three retained thresholds fail; development edge is not distinguishable from zero and validation is negative; net of costs the validation PF is 0.83 and development ≈ 1.00; no subgroup, indicator or horizon survives correction; the direction call is statistically equal to naive trend following and to random timing; the only component-level finding is a defect (ORB inert). Retaining A3 would require a positive hypothesis nothing here supports. |
| Contradicting | Wide intervals leave a small true edge (≤ ≈ 0.07 R) not excluded; the historical sample is one 5-year window; entry/cost proxies (H4 close, 5-day spread sample) are imperfect; discontinuation is a management decision about opportunity cost, not a statistical conclusion. |
| Cost | Zero. Preserves the infrastructure; stops spending effort on a rule the evidence does not support. |
| Prior | Best supported by the evidence. |

## Summary matrix

| Option | Evidence for | Evidence against | Needs new data | Overfitting risk | Evidence-based priority |
|---|---|---|---|---|---|
| A improved construction | weak (defect fixable) | strong (trend benchmark equals A3) | yes (intraday history) | high | low-moderate, only as a pre-registered new strategy |
| B trade management | none | strong (no entry skill, symmetric excursions) | no | very high | low |
| C regime selection | none after correction | strong (null family) | fresh sample | very high | low |
| D alternative strategies | none either way | none specific | yes | depends on discipline | open — management decision |
| **E discontinue A3** | strong | weak | no | none | **highest supported by the evidence** |

## What this register does not decide

It does not pick between A–D, does not choose a candidate, does not freeze anything, and does not begin a prospective holdout. If management elects to pursue A or D, the next step is a **specification
document written and hashed before any data for that candidate is examined**, followed by an explicit prospective-holdout start date, a predefined primary comparison, a multiple-testing plan, and a power statement
(minimum detectable effect and the calendar time to reach 500 effective trades under the candidate's own trade frequency).
