# Project Alpha Phase 4 (WP21): Independent Strategy Hypothesis Register

**Status: Gate E conditionally approved (all 8 hypotheses, decision D1); specification version 1.1.0 current; amended at Gate F without any change to hypotheses, signals, parameters or sensitivities. These are research hypotheses, not approved trading strategies.** Normative text is in `ALPHA_PREREGISTERED_STRATEGY_SPECIFICATIONS.md` (generated from hashed JSON in `alpha_phase0a/phase4_specs/`). **No hypothesis here has been backtested, inspected or run on historical or prospective data; no historical performance of any variant was consulted when the specifications were written, and no A3 result was used to choose any threshold.** Parameter values are conventional units (one standard deviation, one ATR, a 20- or 60-day window, a round percentile) with the rationale stated in each specification.

## 1. Programme design

Management asked for five families and at most two primary hypotheses per family, preferring simple, economically interpretable rules. Eight are proposed:

| Family | Proposed | Why not two in every family |
|---|---|---|
| Trend continuation | TC-1, TC-2 | Two distinct mechanisms (momentum persistence; pullback within a trend) |
| Mean reversion | MR-1 | A second mean-reversion rule would be a parameter variation of the first; sensitivity analysis covers variation without adding to the multiple-testing burden |
| Volatility compression and breakout | VB-1, VB-2 | Two distinct mechanisms (breakout after contraction; expansion thrust) |
| Relative currency strength | RS-1 | Only seven USD pairs are stored, so cross-sectional trades are executable only against USD; a second rule would add little independent information |
| Session-based behaviour | SS-1, SS-2 | Two distinct mechanisms (calendar home-hours effect; intraday momentum) |

The Stage 1 family is therefore **8 primary comparisons**, controlled by Holm at 0.05.

## 2. Register

"Prior" is a qualitative judgement from the general academic and practitioner literature, not from any data in this programme. References are for orientation and must be verified before reliance (see each specification).

| ID | Claim in one line | Mechanism | Prior | Main failure mode | Cost sensitivity | Overlap with other hypotheses |
|---|---|---|---|---|---|---|
| TC-1 | Large vol-scaled 20-day return continues for 10 days | Information diffusion, policy repricing, flows | Moderate | Regime change, chop; financing against carry | Financing can exceed spread over 10 days | High with TC-2, VB-1, RS-1 (all trend-like) |
| TC-2 | A >= 1 ATR pullback inside a 60-day trend resumes within 5 days | Temporary liquidity-driven retracement | Low-moderate | Pullback marks trend failure | Moderate | High with TC-1 |
| MR-1 | A 2-sigma 3-day move in a non-trending pair reverses within 5 days | Liquidity overshoot, inventory effects | Low | News-driven continuation | Moderate | Negatively related to TC-1 by construction (opposite direction, different regime) |
| VB-1 | A 20-day channel break after volatility contraction continues for 10 days | Contraction-to-expansion transitions | Low-moderate | False breakouts | Financing over 10 days | High with TC-1 on breakout days |
| VB-2 | A 1.5x range day closing in its top or bottom 20 percent continues for 5 days | Delayed absorption of one-sided flow | Low-moderate (two-sided, exhaustion is the rival) | Exhaustion reversals; thin-liquidity spikes | Wider spreads on event days | Moderate with VB-1 |
| RS-1 | Strongest and weakest currency vs the 8-currency basket continue vs USD for 5 days | Cross-sectional momentum | Moderate (execution-limited to USD legs) | One-factor USD markets | Two legs per week | High with TC-1 |
| SS-1 | EUR, GBP, CHF depreciate vs USD during 08:00-13:00 London | Home-hours customer flows | Low (small effect, cost-dominated) | USD-trend days, DST-mismatch weeks | Opening-hour spread decisive | Low |
| SS-2 | A >= 0.5 ATR London-morning move continues 14:00-20:00 London | Intraday momentum | Low-moderate | US-open reversals | Spread around US releases decisive | Low |

Overlap matters for interpretation: if several trend-like hypotheses pass, they are probably the same underlying trend premium, not independent confirmations; the Stage 1 report includes the correlation of their signal-level returns on common dates.

## 3. Family notes

* **Trend continuation.** The literature reports time-series momentum in currencies, with weaker evidence in recent samples. The programme's own earlier finding is relevant exposure: canonical A3 and a naive H1 MA20/50 benchmark showed no measurable edge at 4-30 hours over 2021-2026. The proposed hypotheses use daily bars and 5-10 day horizons, so they are not refuted by that finding, but they are not independent of the same price history.
* **Mean reversion.** Short-horizon FX reversal evidence is mixed; the hypothesis is conditional (non-trending regime) because unconditional reversal is the opposite of momentum and the two cannot both hold unconditionally.
* **Volatility compression and breakout.** Channel-breakout rules are classic and widely traded; reported profitability has declined over time. The compression filter is a testable refinement, with the unconditional breakout reported as a descriptive benchmark.
* **Relative currency strength.** Cross-sectional currency momentum is documented; the main limitation here is execution through USD legs only (no crosses stored or executable in the dataset).
* **Session behaviour.** Intraday seasonalities are documented but small relative to retail spreads; they are included because management asked for the family and because they are cheaply falsifiable at Stage 1.

## 4. Statistical power, stated honestly

For a hypothesis with effective sample size ESS and per-trade standard deviation sigma (in R), the minimum detectable true mean at 80 percent power is about 3.58 x sigma / sqrt(ESS) at the Holm-adjusted level for the smallest of 8 p-values (two-sided alpha = 0.05/8, z = 2.74 plus 0.84). Illustrative sigma values; the measured value will be reported at Stage 1:

| ESS | sigma = 0.5 R | sigma = 0.8 R | sigma = 1.2 R |
|---|---|---|---|
| 100 | 0.18 R | 0.29 R | 0.43 R |
| 200 | 0.13 R | 0.20 R | 0.30 R |
| 400 | 0.09 R | 0.14 R | 0.22 R |
| 500 | 0.08 R | 0.13 R | 0.19 R |

Consequence: Stage 1 on 4.5 years of daily-horizon data is likely to detect only fairly large effects. Weak but real effects will often end as INCONCLUSIVE_UNDERPOWERED. That is accepted deliberately: the thresholds are not weakened to rescue them, and a hypothesis that is only visible with more data than 4.5 years must earn that data prospectively through a frozen, pre-registered design.

Consistency check on the retained thresholds (normal approximation, illustrative): PF >= 1.30 requires net mean R >= 0.1304 x mean|R| ~ 0.104 sigma. At ESS = 500 the standard error is about 0.045 sigma, so a true mean of 0.104 sigma gives a 95 percent lower bound just above zero (0.104 - 1.96 x 0.045 = 0.016 sigma). The profit-factor threshold, the robust-expectancy requirement and the ESS = 500 requirement are therefore mutually consistent, and none is a weakening of another.

## 5. Considered and deliberately not proposed

| Idea | Reason not proposed |
|---|---|
| Repairing A3's ORB or any A3 variant | Option A is preserved only as a future, genuinely new pre-registered hypothesis (management direction); A3 is a frozen control |
| Second mean-reversion or relative-strength rule | Would be a parameter variation (see section 1) |
| Parameter grids, machine-learning models, regime classifiers fitted to outcomes | Prohibited by the no-optimisation principle; no search framework is built |
| Carry and value | Outside the five requested families; `carry_system/` and `trend_system/` are earlier, separate studies not evaluated under Project Alpha standards |
| Executable cross-pair strategies | Crosses are not stored or measured; would need new data authorisation |
| News, event or PESTLE-driven rules | Outside the data and point-in-time evidence available; no calendar feed approved |
| Non-FX instruments | Out of scope |

## 6. Hypothesis ledger and amendments

Ledger size at Gate E: **8**. Any additional primary hypothesis requires management approval, its own hashed specification and an increase of the ledger; each gate report prints the ledger size and the expected number of unadjusted false positives at alpha 0.05 (0.05 x ledger size). Any amendment to an existing specification creates a new version and hash; the superseded version stays in the repository and its results (if any) remain reported.

### Cumulative ledger (D9) — state at Gate F

| Hypothesis | Spec version | Status | Qualification outcome |
|---|---|---|---|
| TC-1, TC-2, MR-1, VB-1, VB-2, RS-1, SS-1, SS-2 | 1.1.0 (1.0.0 superseded) | NOT_RUN on real data (Stage 0 exercised the code on synthetic fixtures only) | none; no hypothesis rejected, passed or nominated; concurrent frozen candidates: 0 of 2 |

Rejected candidates are never removed from this ledger; a rejected hypothesis keeps counting towards the multiplicity of every later family.

## 7. Not authorised

Backtests, candidate selection, parameter optimisation, reading prospective data, production changes, V2 or V3 modification, order placement, and paid data purchases.
