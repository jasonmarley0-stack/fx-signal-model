# R02 Pre-Registered Specification, Version 3 (DRAFT, NOT FROZEN)

Date: 2026-12-06. Reconciles management's decisions of 2026-12-06 (D1–D3) with Version 2. Versions 1 and 2 are preserved unchanged (V2 JSON SHA-256 `2b8aefdc260788bdd82c0f581ac0d836d6de6e5dfa4c8361f763c9e1f2920d9f`).
Machine-readable form: `alpha_phase0a/portfolio_lab/r02_specification_v3_draft.json` (SHA-256 `27c21f9044afabe4e7b5c314f3927e246abfea0240be7683cfc497dd8eace0f0` for this draft; any edit changes the hash). No market data has been acquired; no historical execution is authorised. Final reconciliation with Codex remains open (section 9).

## 1. Approved and unchanged
V2 research principles; criteria C1–C6; two registered variants (V1_MA10, V2_SIGN12; trial count 2); universe P_US only; segments E / P (2007-01 to 2022-12) / Z (2023-01 to 2026-11, written release only); INCONCLUSIVE does not justify a threshold change or repetition on the same segment. Newly approved: 15% drawdown-reduction floor in concentration exclusions; 50% exposure-dominance diagnostic flag; RE1–RE6 thresholds; 5bp one-way spread and 10bp annual fund charge **as explicitly hypothetical scenarios, not verified executable costs**.

## 2. Amendments against V2
| ID | Amendment | Where |
|---|---|---|
| B1 | Approved parameters recorded (15% floor, 50% flag, RE1–RE6, cost scenarios labelled hypothetical) | JSON `management_decisions_applied`, `cost_model` |
| B2 | One primary Holm family over four tests (NI and superiority, for each variant) decides C3 and RE2; the earlier separate families remain diagnostic; lower-tail tests have no decision role | section 3 |
| B3 | Episodes confirmed: December 2007 to June 2009 and February to April 2020 (NBER peak-to-trough, inclusive); January to December 2022 (calendar-defined market stress, not an NBER chronology) | JSON `concentration_episodes` |
| B4 | Same-close execution is "idealised and not executable", not "an upper bound": an executable implementation can do better or worse in any given sample | section 5 |
| B5 | Cash yield-to-return convention without look-ahead | `ALPHA_R02_CASH_AND_TREASURY_RETURN_CONSTRUCTION.md` |
| B6 | Constructed Treasury total-return methodology, test vectors and validation tolerances fixed before data access; an unvalidated series is never substituted | same document |
| B7 | Equity source: the French library is not relied on (copyright notice, no licence, management will not request clarification); SPY split+dividend adjusted daily series (FirstRate, terms verified) is the recommended candidate | section 6 |
| B8 | Embedded ETF expense ratio is not double counted with the 10bp hypothetical fund charge | JSON `cost_model` |
| B9 | No acquisition before engineering acceptance | section 8 |

## 3. Multiplicity and classification (B2)
**Primary family FAM_ADV4, Holm, α = 0.10.** NI_V1, NI_V2 (H0: annualised net excess ≤ −1pp) and SUP_V1, SUP_V2 (H0: excess ≤ 0). C3 passes for a variant when its NI test is rejected in FAM_ADV4; RE2 passes when its SUP test is rejected. **Diagnostics (no decision role):** the two-variant families NI and SUP, each with its own Holm adjustment; and the lower-tail "evidence of harm" tests.
**Lower-tail reconciliation.** A lower-tail test rejects only if the point estimate is below the criterion threshold by a margin, which means C2 (excess ≥ −1pp) or RE1 (excess ≥ +1pp) has already failed at the point estimate. Giving it a decision role would add no information and consume alpha, so DO_NOT_ADVANCE is defined solely by point-estimate failures (C1, C2, C4; RE1, RE3, RE6).
**Consequence for power** (`ALPHA_R02_POWER_TABLE_V3.csv`; tracking error 4.5%, 16 years, variants correlated 0.8 [A]): the chance of passing C3 at zero true excess is 35% unadjusted and 16% under the four-test family; at +1pp, 69% falls to 45%; at +2pp, 92% to 79%. Return-enhancement superiority (RE2) passes with probability 6%, 25% and 61% at 0, +1pp and +2pp. INCONCLUSIVE is therefore the expected result unless the true excess is near +2pp; this follows from the approved criteria and the 16-year P segment, and is not grounds to change them.
Classification: ADVANCE_DRAWDOWN = C1–C6; DO_NOT_ADVANCE = C1, C2 or C4 fails; INCONCLUSIVE = otherwise; the return-enhancement objective is classified separately by RE1–RE6. ADVANCE is permission to continue to economic feasibility and independent validation, never commercial qualification.

## 4. Episodes and concentration (B3)
Each episode is removed in turn (inclusive months); signals use full history; remaining months are concatenated (an artificial path, stated). In every exclusion: excess ≥ −1pp, Sharpe improved, drawdown reduction ≥ 15%. The 2022 window is a calendar choice made before any data are read; the two NBER windows are official-chronology peak-to-trough windows. The NBER business-cycle page was checked for February to April 2020; the 2007–09 months follow management's confirmation and the standard NBER chronology and are verified against the NBER announcement at freeze.

## 5. Execution regimes (B4)
Regime I (same-close, lag 0) is idealised and not executable; results under it are always labelled so and are never described as a bound. Regime X (one-month delay) is a stress on timing sensitivity, not an estimate of executable performance. An executable next-session test needs daily data and a separate approval.

## 6. Data routes (B5–B8)
Cash, Treasury: Federal Reserve Board H.15 (public domain, cite the Board), constructed as specified in the construction document. Equity: route B (SPY, split+dividend adjusted daily, FirstRate) is recommended; route A (French Mkt-RF + RF) is not relied on. With route B the earliest evaluable month is set by the cash series (mid-2001 [B]); E is shortened to 2001-08 to 2006-12 and remains descriptive and warm-up only. Z is sealed by the quarantine protocol before any analysis. Independent bond validation uses an actual fund return series (IEF) with tolerances fixed in advance.

## 7. Costs (B8)
5bp one-way half-spread and 10bp annual fund charge are hypothetical scenarios. Missing, non-finite or negative inputs abort the run. Under route B the equity sleeve already embeds the fund's expense ratio (about 9.45bp [B]), so the explicit equity fee is set to zero and the embedded charge reported; the constructed Treasury sleeve carries the 10bp scenario explicitly.

## 8. Gate to execution
1. Engineering acceptance of E1–E12 and the minimum acquisition-control foundations (Codex implementation; independent verification report). 2. This specification reconciled with Codex and re-hashed. 3. Manifest V2 with immutable file identities. 4. Series-level permission confirmation for the Board files (public-domain statement verified; series pages recorded at acquisition). 5. Written release of any reserved segment. Until then R02 is stopped.

## 9. Open specification ambiguities for Codex reconciliation
(a) The exact monotone mapping from Holm-adjusted p-values to the FAM_ADV4 decisions when two variants tie; (b) the day-count of the first and last cash months at segment edges; (c) treatment of observation dates when the last business day falls on a month-end holiday; (d) whether the exposure-matched blend is rebuilt per variant (proposed: yes); (e) file-locking semantics for the reserved ledger across network filesystems. Project Alpha resolves these on request; Codex implements, and does not duplicate research decisions.
