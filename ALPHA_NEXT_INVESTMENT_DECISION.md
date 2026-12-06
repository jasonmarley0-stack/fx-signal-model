# Project Alpha — Next Investment Decision (WP31)

Companion files: `ALPHA_MULTI_ASSET_EMPIRICAL_REVIEW.md`, `ALPHA_MULTI_ASSET_FEASIBILITY_MATRIX.csv`, `ALPHA_COMMERCIAL_ARCHITECTURE_COMPARISON.md`. Desk research and arithmetic only; no data acquired, no provider contact, no backtest, no production or Observer change; A0–A4 remain deferred.

## 1. Bottom line
1. **No asset class offers a retail-implementable opportunity with strong net-of-cost evidence.** The best-supported behaviour is trend (time-series momentum) across many markets, with multi-decade, multi-market evidence, but its recent record is weak (a Sharpe of about 0.05 in 2010–18 for one trend index, per a secondary source) and fund-level excess returns net of fees were statistically zero over 1994–2012. Everything else reviewed is weaker, decays after publication, or cannot be implemented cheaply by a UK retail participant.
2. **Active value over a passive portfolio cannot be proven statistically within any acceptable horizon.** An information ratio of 0.3 needs about 70 years for 80% power. Evidence must be long history plus rationale plus pre-registered replication; prospective trading only verifies implementation.
3. **Recommendation.** Authorise **one** inexpensive decision gate (R1 below). Suspend all other Signal IQ research spend until it reports. **If R1 fails its pre-registered rejection criteria, or if management will not authorise it, suspend Signal IQ's research programme** and keep the archive and the passive benchmark. Direction R1 has enough support to justify a three-week, near-zero-cost test; it does not have enough to justify building a programme.

## 2. Methodological decisions: how they were applied
| Decision | Applied in |
|---|---|
| ESS 500 retained as a minimum for trade-based qualification, not sufficient | `ALPHA_COMMERCIAL_RESEARCH_CONSTRAINTS.md` §2; framework §4 of the architecture note |
| Power reported at economically meaningful effects; power to detect positive expectancy distinguished from the probability of meeting all thresholds | Constraints §2: about 76% versus about 50% for a true PF of 1.30; matrix columns |
| DE 3–6 provisional planning scenario for USD-dominated rules | Constraints §4 (wording amended) |
| Cross pairs not independent observations without evidence; economic and diversification value not assumed zero | Constraints §4 (wording amended) |
| PF and expectancy thresholds retained for trade-based strategies | Architecture note header and §3 |
| Correct Hsu–Taylor–Wang (2016) | Empirical review §2.4 and summary table amended: the abstract reports substantial predictability and excess profitability with variation across time and currencies; cost treatment unverified |
| Update fixing literature with the published Krohn–Mueller–Whelan paper, liquidity provider versus demander | Empirical review §2.1 amended: the demander's cost-adjusted returns are significantly negative, the provider's positive; for a retail participant the pattern is a cost |
Earlier text is in git history (`f16b2ec`). The matrix and proposal files of WP27/WP28 were updated for the two literature corrections.

## 3. Recommended research directions (maximum three; I recommend one plus one conditional)

### R1 — Rules-based trend filter on a passive core (long/flat, monthly, ETF-implementable)
* **Why it is better supported than the FX hypotheses.** Evidence spans 58–67 markets and, per the publisher page, history back to 1880 (Moskowitz–Ooi–Pedersen 2012; Hurst–Ooi–Pedersen 2017) [V]; the FX work rested on one 4.5-year, seven-pair sample. A simple 10-month moving-average timing rule is reported on US equities since 1900 and Treasuries since 1973 (Faber) [S], with a data-snooping caveat for the chosen window. Monthly decisions on low-cost ETFs make spread a minor share of a monthly move (assumed about 0.01–0.05% against a monthly standard deviation of 4–5%) [A].
* **Why it may be commercially feasible.** UCITS ETFs and cash require no leverage, no CFD financing and no futures account; one decision a month; operations measured in hours. The likely benefit is drawdown reduction, which is measurable in long histories in a way that small alpha is not.
* **Why caution is warranted.** Trend-following has been weak since 2009 [S]; fund-level net excess returns were statistically zero [V]; switching to cash can realise gains outside tax wrappers [B]; the benefit may be a return give-up in exchange for insurance. My judgement (not a measured result): expected return enhancement after costs is near zero; the realistic prize is a smaller drawdown for a modest return cost.
* **Minimum additional data and evidence.** Monthly total-return histories for the published tactical-allocation universe (five asset classes in Faber's formulation: US equities, foreign equities, bonds, real estate, commodities) [B] spanning at least 1973–2025 from free index or academic sources, a cash series, and proxy series to extend the passive benchmark before ETFs existed. The rule is fixed in advance from the literature: two rules only (10-month moving average; 12-month return sign), so the family is two and the trial count is declared. Post-2009 is the held-out segment. Licence terms to be read before use.
* **Existing components reusable.** `stats.paired_block_test` (on monthly increments), ESS and design effect, Holm for a family of two, `stage1_report` power and MDE, `evidence.py` hashing and manifests, the frozen-protocol and tamper-abort pattern, `boundaries.py` window guard for the held-out period, `real_data.py`-style fingerprinting. Not reused: the intraday scan, the NY daily calendar and R-unit machinery.
* **Estimated effort and spend [A].** Gate experiment: 10–15 working days; data £0–£300. Passive-benchmark and monthly-portfolio simulator with cost, financing and tax-wrapper switches: 3–5 days within that.
* **Explicit rejection criteria (proposed; thresholds for management to set).** Reject R1 unless **both** hold on the held-out post-2009 segment, net of costs: (a) either a net annual excess return versus the passive benchmark whose 90% block-bootstrap lower bound is above −1%, or a maximum-drawdown reduction of at least 25% with a net return shortfall of at most 1% a year; and (b) the conclusion survives doubled costs, a one-month execution delay, and removal of 2020 or 2022 on its own. Also reject if the benefit appears only in the pre-publication period, or if realistic fixed costs for the intended capital exceed the expected benefit.
* **Simplest next experiment that could materially change the decision.** The pre-registered, two-rule, no-tuning replication above on free long-history data against the passive benchmark, reporting both absolute and benchmark-relative results with power and effective sample size. It needs your authorisation because it involves data acquisition and a historical strategy test, which this assignment did not permit.

### R2 — Diversified multi-asset futures trend portfolio (conditional on R1 and on a futures-access decision)
* **Why it is better supported than the FX hypotheses.** Same long, multi-market evidence base as R1 with true diversification (60 markets give roughly 3.8–8.7 effective independent bets against 1.35–2.5 for seven USD pairs under the assumed correlations) [A]; shorts and commodities add return sources not available long/flat.
* **Why feasibility is doubtful.** Fund-level net-of-fee results were statistically zero; micro futures or CFDs are needed, with rolls, margin, data and monitoring; CFD financing (benchmark plus admin fee) would absorb a large share of a trend premium; about 80% of retail CFD accounts lose money (FCA).
* **Minimum additional data and evidence.** Continuous futures histories for 20–60 markets (paid; Norgate priced between USD 270 a year and USD 30 a month in conflicting sources; Databento from USD 0.50/GB with licence terms unclear) [S], a futures broker, a retail cost model.
* **Reuse.** Same as R1 plus `data_platform` storage and validation.
* **Effort and spend [A].** 8–12 weeks and roughly £250–£3,000 a year in data, excluding broker and capital.
* **Rejection criteria (proposed).** Do not start unless R1 passes. Reject if, net of realistic retail costs, the portfolio fails the R1 criteria on the held-out segment, if its benefit over R1 is not demonstrable, or if implementation costs and financing exceed the expected benefit.
* **Simplest next experiment.** None before R1; if R1 passes, the same replication extended to a 20–30 market futures universe on a free or one-month-trial data source.

### E0 — Enabling item (not a research direction): passive benchmark and portfolio evidence framework
Define and freeze the passive benchmark and the portfolio-level evidence rules in `ALPHA_COMMERCIAL_ARCHITECTURE_COMPARISON.md` §4 once management approves their principles. Effort 3–5 days [A]; no data cost. Needed by R1 and R2 and by any future claim of value.

## 4. Considered and not recommended
FX (any horizon) on the current universe; equity-index, energy, agricultural or precious-metal standalone signal programmes (components of R2 at most); individual-equity anomalies (decay and cost evidence, high data cost); high-turnover equity reversal (cost evidence negative); announcement and cross-currency microstructure (data and latency). Option C of WP28 (testing the fixing effect) is not pursued per your decision.

## 5. Suspension criteria
Suspend Signal IQ's research programme if any of the following holds: management does not authorise the R1 gate; R1 fails its rejection criteria; the capital or the value definition (§6, decision 1) makes the expected benefit smaller than fixed costs; or legal advice shows that the intended activity is not viable. Suspension would preserve the archive, specifications, evidence, infrastructure and the passive benchmark, and would be a commercial decision, not a scientific finding that no edge exists.

## 6. Decisions requested
1. **What is value?** Net return and risk on capital Signal IQ's owner manages, or revenue from supplying signals or portfolios to others? The second may raise regulatory questions requiring legal advice.
2. **Capital and wrapper:** an order of magnitude, and whether ISA/SIPP, general account or a company.
3. **Authorise the R1 gate**, including acquisition of free long-history data after a licence check, within the effort and spend above.
4. **Approve or amend** the principles of the portfolio evidence framework and the proposed R1 rejection criteria (thresholds are yours to set).
5. **Futures access** (for R2 only): whether a futures-capable broker and paid data would be considered if R1 passes.

## 7. Limits of this assessment
Most sources were verified only at abstract or snippet level; several fees, spreads and prices came from a single page or conflicted between sources and must be re-checked. Effort and spend figures are my estimates. Effect sizes and Sharpe ratios used for planning are scenarios, not measurements. I did not verify current broker products, tax treatment or regulatory permissions for the intended activity.
