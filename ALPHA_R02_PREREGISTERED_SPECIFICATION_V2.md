# R02 Pre-Registered Specification, Version 2 (DRAFT, NOT FROZEN)

Date: 2026-12-06. Supersedes nothing by deletion: the original `ALPHA_R02_PREREGISTERED_SPECIFICATION.md` and `alpha_phase0a/portfolio_lab/r02_specification_draft.json` (SHA-256 `7fe004227dcd3f22349d9a46523d06799f39ca14746c76488da59dd0269cb79e`) are preserved unchanged.
Machine-readable form: `alpha_phase0a/portfolio_lab/r02_specification_v2_draft.json` (SHA-256 `2b8aefdc260788bdd82c0f581ac0d836d6de6e5dfa4c8361f763c9e1f2920d9f` for this draft; any later edit changes the hash and must be re-recorded).
Status: no market data has been acquired or read. The specification is not frozen until management approves it (section 11).

## 1. Question and scope
Does a monthly trend filter (V1_MA10, V2_SIGN12) applied to a 60% US equity / 40% US 10-year Treasury portfolio reduce maximum drawdown by at least 25% relative to the matched passive portfolio, without an annualised net return shortfall greater than 1 percentage point and with an improved net Sharpe ratio, after costs?
Scope limit (management decision D1): findings apply to P_US only and are not extrapolated to global diversified futures, other portfolio strategies or other overlay rules. Two registered variants only; trial count 2.

## 2. Management decisions applied (D1, option A)
Criteria retained: 25% relative drawdown reduction; annualised net return shortfall no greater than 1pp; 90% one-sided confidence; improved net Sharpe; doubled transaction-cost stress; one-month execution-delay stress; 15% minimum drawdown reduction when any concentration episode is excluded. The statistical limitations are acknowledged: with 16 years of monthly data and tracking error near 4.5%, the closed-form chance of clearing the −1pp bound is 35% at zero true excess and 69% at +1pp (power table). INCONCLUSIVE is therefore an expected and legitimate outcome and does not justify changing a threshold or repeating the experiment on the same segment.

## 3. Evidence segments and exposure declarations
| Segment | Months | Role | Use |
|---|---|---|---|
| E | inception to 2006-12 | literature-exposed | warm-up and descriptive reproduction only, never a decision input |
| P | 2007-01 to 2022-12 (192 months) | post-publication, researcher-exposed | the single decision segment |
| Z | 2023-01 to 2026-11 (or the last month all series cover) | reserved | read once, only on explicit written management release |

Exposure declaration (to be reproduced in every report): P is post-publication but not pristine out-of-sample. Faber updated the evidence through 2012; the 2008–09, 2020 and 2022 episodes, and the general result that trend filters cut equity drawdowns, are known to the researcher; later trend and volatility-management studies overlap P. What is true: no R02-asset data had been opened in Project Alpha before the study, and the rules, thresholds and costs are fixed before any read. As of 2026-12-06 the proposed US equity source lists data only to 2026-09, so Z's end is the last common month at release.

## 4. Amendments against the original draft (source-review findings D2.1–D2.12)
| ID | Finding | Amendment in V2 | Where enforced |
|---|---|---|---|
| A1 | Wrapper authorises a segment by name without validating input frames or evaluation boundaries | Study accepts only guard-issued objects; every input frame (including warm-up) must lie in authorised segments or authorised warm-up windows; evaluation months must equal the segment months | access_controls; engineering item E1 |
| A2 | Reserved access and consumption are in memory only | Persistent append-only ledger with file locking, fail-closed consumption (a started read counts); repeats allowed only as recorded deterministic REPRODUCTION with identical spec, data and code hashes and identical output hash | access_controls; E2 |
| A3 | Delayed-execution stress shortened the window | Same evaluation months as the primary run; one extra authorised warm-up month; segment E warm-up authorised as warm-up only | warmup; evaluation_dates_rule; E3 |
| A4 | Holm adjustment not in classification; unadjusted percentile bound used | Criterion C3 passes only on Holm-adjusted p ≤ 0.10 across both variants; the lower-tail family drives DO_NOT_ADVANCE; unadjusted bounds are reported but never decide | multiplicity; classification; E4 |
| A5 | Bootstrap B, block length and seeds differ between specification and runtime | One set: B=5000, block 12 primary, 6 and 24 robustness, base seed 20261206 with fixed offsets; runtime reads them from the frozen specification, has no defaults and aborts on mismatch; executed values are echoed to the manifest | inference; E5 |
| A6 | No concentration logic | Three calendar-fixed episodes (GFC, COVID, 2022) removed one at a time; criteria C6; synthetic concentrated-benefit cases are required tests | concentration_episodes; E6 |
| A7 | No establishment cost; initial state undocumented | Every portfolio starts in cash and pays the same entry cost in month 1 | initial_state; E7 |
| A8 | Missing costs default to zero | Every risky asset needs finite non-negative spread and fee inputs; otherwise abort | cost_model; E8 |
| A9 | Signal-to-execution timing not checked for feasibility | Lag 0 labelled idealised upper bound; one-month delay is a conservative proxy, not an executable estimate; executable next-session test needs daily data and separate approval; ADVANCE under lag 0 must be reported as idealised | execution_regimes |
| A10 | Only annualised arithmetic inference reported | Add CAGR, terminal value of 1.00 and month-end maximum drawdown with intervals (descriptive) for every portfolio | required_reporting_every_portfolio; E9 |
| A11 | Exposure-matched comparator not reported | Report the exposure-matched static blend and the timing-attributable share of drawdown reduction; flag PREDOMINANTLY_EXPOSURE above 50% (flag, not a criterion; threshold [A]) | required_reporting_comparisons; E10 |
| A12 | Return-enhancement standard undefined | Separate standard RE1–RE6 with its own Holm families; proposed, needs approval | return_enhancement_standard |

## 5. Data construction (names only; acquisition not authorised)
US equity: Mkt-RF plus RF from the Kenneth French monthly factors file (value-weighted CRSP market, total return). US 10-year Treasury: constructed total return from month-end CMT yields (par-bond approximation, labelled CONSTRUCTED_TOTAL_RETURN, with Damodaran annual returns as validation only). Cash: H.15 one-month CMT yield for P and Z, French RF for E. Currency USD only. See `ALPHA_R02_DATA_ACQUISITION_MANIFEST.csv`. The constructed bond series is a known approximation (duration and convexity effects of a rolling par bond; no coupon timing; vendor-revised yields). It is acceptable for a drawdown-overlay screen, not for performance claims.

## 6. Strategy rules
V1_MA10: hold an asset in month t+1 if its total-return index at month-end t exceeds the mean of the last 10 month-end levels including t, otherwise cash. V2_SIGN12: hold if the 12-month compounded asset return exceeds the 12-month compounded cash return. Weights: 60% / 40% strategic; a failed signal moves that sleeve to cash. Monthly rebalance to target.

## 7. Costs and initial state
Scenario half-spreads 5bp one-way and fund charges 10bp a year for both assets are placeholders [A] pending verified fund and platform schedules and must be approved before freezing. Missing or invalid inputs abort. Stress doubles half-spreads only. Initial state: all comparators begin in cash and pay establishment cost in month 1.

## 8. Inference and multiplicity
Statistic: annualised arithmetic mean monthly difference × 12, overlay minus matched passive. Paired circular moving-block bootstrap, B=5000, block 12 (6 and 24 reported), null-centred p-values. Families (Holm, α=0.10): non-inferiority over two variants (H0: excess ≤ −1pp); its lower-tail counterpart (H0: excess ≥ −1pp) for DO_NOT_ADVANCE; the return-enhancement superiority family and its counterpart. Holm over all four is a sensitivity report only.

## 9. Classification
ADVANCE: C1 (drawdown reduction ≥ 25%), C2 (excess ≥ −1pp), C3 (Holm-adjusted non-inferiority), C4 (net Sharpe improved), C5 (both stresses keep excess ≥ −1pp), C6 (each episode exclusion: excess ≥ −1pp, Sharpe improved, drawdown reduction ≥ 15%) all pass. DO_NOT_ADVANCE: C1, C2 or C4 fails, or the lower-tail family rejects. INCONCLUSIVE: otherwise. ADVANCE is permission to continue to economic feasibility and independent validation; it is not commercial qualification. The return-enhancement classification (RE1–RE6) is reported separately and cannot be inferred from the drawdown classification.

## 10. Reporting
For every portfolio: CAGR, terminal value, annualised arithmetic return, volatility, net Sharpe, month-end maximum drawdown (intramonth drawdown is not observable), time under water, worst 12-month return, average invested fraction, annual turnover, total costs and fees. For comparisons: excess in arithmetic and CAGR terms, terminal-wealth ratio, drawdown reduction, exposure-matched blend result and timing-attributable share. Robustness (block 6 and 24, episode exclusions, stresses) is reported and cannot rescue a failed primary criterion.

## 11. Approvals required before any acquisition or execution
1. This specification version and its hash. 2. Cost scenario values. 3. Episode dates after verification against the official recession dates. 4. Return-enhancement thresholds. 5. The named acquisition manifest and licence assessment. 6. Independent verification of the corrective engineering (`ALPHA_CODEX_ASSIGNMENT_R02_PORTFOLIO_LAB.md`). 7. Written release of Z, only after P is decided.
Stop conditions: unlicensed series; price-return series without declared construction; any read outside authorised months; hash mismatch; invalid cost input; runtime parameters differing from this document.
