# Project Alpha — Stage 1 Research Decision Register

Decisions are recorded as they were taken, with their authority. Nothing here authorises Stage 2, provider acquisition, candidate nomination, reserve access or any production change.

## A. Management decisions applied (Gate F conditional acceptance, 2026-12-06)
| Item | Decision | Applied as |
|---|---|---|
| A0 provider probe | Deferred until after Stage 1; no credential search, no production access | Not run. No credentials were searched for or used. |
| A1–A4 | Subject to later explicit authorisation | Not started. |
| C-2 | Approved: USD-relative orientation for E_cross_section, v1.1.0 retained | RS-1 uses it; specifications unchanged. |
| C-6 | Approved in principle; bounded synthetic MR-1 investigation required first | Done before real data; see D-1. |
| D5 | Numeric limits outstanding; no capital allocation; nominal R | Nominal R only. |
| D7 | Financing proxy not approved for economic performance; defer replacement | Not used. Spread-only screen labelled preliminary. |
| Observer V3 | No dependency | No change. |

## B. Decisions taken by the research team within the authorisation
| ID | Decision | Rationale / evidence | Reversibility |
|---|---|---|---|
| D-1 | MR-1 benchmark: the information-window exclusion is extended to the **regime lookback** (60 days, giving 91 calendar days) because the regime gate is signed and conditions on past increments (the earlier 3-day exclusion left residual benchmark bias). MR-1 is **not** diagnostic-only; it keeps its place in the Holm family of eight. | Bounded H1-native synthetic investigation (`alpha_phase0a/lab/results/mr1_investigation.json`, `ALPHA_STAGE1_PREREQUISITE_ACCEPTANCE.md`). The rule is principled (sign-conditioning windows), not chosen for favourable performance; no strategy parameter changed. | Frozen before the real run (commit A). |
| D-2 | Complete, finite cost inputs are required for an economic PASS; missing cost evidence raises, never bypasses. | Pre-execution correction 2. | Frozen. |
| D-3 | Cost scenario table is an assumed, frozen table (0.5×/1×/2×). Observed-spread sources in the excluded period are not used. | Excluded period inaccessible; labelled preliminary. | Replace at Stage 2 under authorisation. |
| D-4 | Power/MDE reported for every hypothesis; absence wording is "does not exclude" unless the CI upper bound is below cost. | Pre-execution correction 4. | Frozen. |
| D-5 | Real-data guard lifted by a separate reviewed commit (B) touching only `real_data_guard()` plus the driver. Token and exact window required. | Frozen-hash verification and test show no strategy/benchmark/statistics file changed between A and B. | n/a |

## C. Results disposition (frozen rule: only PASS / PASS_FRAGILE and promotable may proceed)
| Hyp | Stage 1 classification | Disposition | Recorded reasoning |
|---|---|---|---|
| TC-1 | REJECT_NO_EFFECT | No Stage 2 spend | Not significant after Holm; Δ positive but CI includes zero; MDE 0.27R means a modest edge is neither supported nor excluded. |
| TC-2 | INCONCLUSIVE_UNDERPOWERED | No Stage 2 spend | Raw p 0.012 but Holm 0.099; n 90 < 150, ESS 48 < 100. Underpowered; a candidate for no further spending on this evidence. Do not re-test on the same data. |
| MR-1 | INCONCLUSIVE_UNDERPOWERED | No Stage 2 spend | n 85 < 150, ESS 48. Negative Δ (continuation) is descriptive only; no flipping or retuning (research restriction). |
| VB-1 | INCONCLUSIVE_UNDERPOWERED | No Stage 2 spend | n 59 < 150, ESS 42; almost no information (MDE 0.46R). |
| VB-2 | REJECT_NO_EFFECT | No Stage 2 spend | Powered to 0.17R; Δ −0.050R, not significant; does not exclude small effects above cost. |
| RS-1 | REJECT_NO_EFFECT | No Stage 2 spend | Best powered of the daily/weekly tests (MDE 0.09R); Δ −0.050R, not significant; positive effects above 0.015R are not excluded. |
| SS-1 | REJECT_NO_EFFECT | No Stage 2 spend | Highest information (MDE 0.013R); gross mean 0.002R vs assumed cost 0.0098R; CI upper bound 0.0100R is at the cost level. No evidence of a spread-viable effect. |
| SS-2 | REJECT_NO_EFFECT | No Stage 2 spend | Δ +0.003R, CI [−0.021, +0.028]; gross mean 0.001R vs cost 0.011R; effects above cost are not excluded but nothing supports one. |

**Stage 2 spend:** not justified for any hypothesis under the frozen rule. PASS: none. PASS_FRAGILE: none.

## D. Items requiring management attention
1. **Label vocabulary.** `REJECT_NO_EFFECT` is the frozen label for "size gates met, no Holm-significant positive effect" and reads as stronger than it is. None of the five hypotheses with this label has a CI excluding an effect above the assumed cost (see `absence_evidence`). This is a naming/interpretation issue, not a numerical defect; the label was not altered after results (no post-result changes) and the numbers are unaffected. Recommendation: rename (e.g. `NOT_SIGNIFICANT`) in any future protocol version.
2. **Fragility flag.** The CSV `fragile` column is computed for all hypotheses; it is meaningful only for PASS candidates.
3. **Prospective qualification of the daily family** would take 15–54 years at historical rates (comparative report §7); a different evidence strategy (pooling horizons, more pairs or shorter horizons) would be needed if any daily hypothesis is to be pursued — a design decision for management, not made here.
4. **Open items carried:** D5 numeric limits; D7 financing replacement (only relevant if a multi-day hypothesis survives, none did); A0–A4 authorisations.

## E. Research restrictions observed
One predefined run (plus a byte-identical deterministic reproduction); no tuning, alternative parameters or retrospective benchmark changes; R0, the excluded period and prospective data untouched; no Stage 2 simulation, provider acquisition or candidate selection; no production, V2/V3, Observer or order-placement change. No material implementation defect was found after execution.

## F. Stop point
Gate G — independent market-behaviour screening acceptance. Stage 2 will not commence without explicit management authorisation.
