# Project Alpha Phase 4: Resource Estimate and Decision-Gate Plan

**Status: for Gate E.** No work under this plan beyond the specification package has begun. Effort and request figures are estimates (details in `ALPHA_RESEARCH_ARCHITECTURE.md` and `ALPHA_EXECUTION_COST_EVIDENCE_PLAN.md`).

## 1. Gate sequence

| Gate | Occurs when | Management approves | Work released |
|---|---|---|---|
| **E** (this package) | Specification complete | Common conventions, the eight specifications, the protocol, decisions D1-D10 below | Stage 0 build on synthetic data and tests only; conditional data authorisation as decided in D2 |
| **F** | Stage 0 done | Infrastructure evidence: all tests pass; the executor reproduces the 1,897-row V3 economic file exactly; future-perturbation tests pass for all eight strategies; data manifests verified | Stage 1 execution (first contact with Phase 4 market-behaviour results) |
| **G** | Stage 1 reported | Stage 1 outcomes for all eight hypotheses (family-wise Holm); any rejections are final | Stage 2 for survivors only; conditional acquisition A1-A4 released if not already |
| **H** | Stage 2 reported | Stage 2 outcomes, evidence grade stated | Stage 3 for survivors |
| **I** | Stage 3 and the single R0 look reported | Candidate nomination (at most 2, by the pre-written ranking), freeze package, risk and concentration limits L1-L9 | Stage 4 begins at T_freeze |
| **J** | Prospective ESS = 250 | Futility look result (stop or continue) | Continue to ESS 500 |
| **K** | Prospective ESS >= 500 | Qualification decision against the three retained thresholds and approved limits | Any move toward commercial use is a separate, later management decision outside this plan |

**Stop rule.** If all eight hypotheses are rejected at Stage 1, the programme reports the negative result and ends; further hypotheses require a new pre-registration and management approval. This is a cheap, acceptable outcome.

## 2. Estimated effort (one developer, excluding management review)

| Stage | Person-days | Calendar (working weeks, indicative) | Gate |
|---|---|---|---|
| Stage 0 build and tests | about 23 | 4-5 | F |
| Stage 1 | 2-3 | about 1 | G |
| Stage 2 | 3-4 | 1-2 | H |
| Stage 3 and R0 look | 3 | about 1 | I |
| Freeze package, observer adapter, recorder | 4-6 | 1-2 | I |
| Stage 4 monitoring | about 0.5 per month per candidate | Open-ended | J, K |

Stage 4 duration is **not assumed**. It is the time for the variance-ratio effective sample size to reach 500: months = 500 x DE / (trades per month). Illustration only (not a prediction): with DE = 1.5, 25 / 50 / 100 trades per month would need about 30 / 15 / 7.5 months. Daily-horizon rules with one trade per signal and heavy cross-pair dependence may need several years; that is the cost of the standard and is stated up front.

## 3. Provider requests, storage and compute

| Item | Estimate | Condition |
|---|---|---|
| A0 probe | 14 requests | D2 |
| A1 H1 bid/ask | about 860 (about 60 with larger chunks) | D2; recommended to release at Gate G only if at least one hypothesis survives Stage 1 |
| A2 rollover windows | 280 | as A1 |
| A3 event and high-volatility windows | 595 | as A1 |
| A4 financing rate series | 8 | free sources only |
| A5 prospective daily snapshots | 1 per day | Stage 4 only; read-only, no orders |
| Total A0-A4 | about 1,760 requests (about 960 reduced) | Free practice API; no paid data |
| Storage | about 120 MB acquired plus under 50 MB outputs | Local |
| Compute | One laptop; Stage 1 minutes per hypothesis; Stages 2-3 hours at most; measured in Stage 0 | |
| Cost to the project | Developer time only; no purchases | |

Staging acquisition behind the Stage 1 result is the main efficiency: if every hypothesis is rejected on the mid-price Stage 1 evidence, no bid/ask acquisition is needed at all.

## 4. Decisions requested at Gate E

| ID | Decision | Recommendation |
|---|---|---|
| D1 | Approve the Common Specification Conventions (CSC 1.0.0) and the eight specifications (TC-1, TC-2, MR-1, VB-1, VB-2, RS-1, SS-1, SS-2), or amend them. Amendments are made before the hashes in `ALPHA_SPECIFICATION_MANIFEST.md` are treated as final | Approve; consider dropping SS-1 and SS-2 (documented low prior: cost-dominated micro-effects) to reduce the Holm burden from 8 to 6 |
| D2 | Authorise bounded free-API acquisition A0-A4 (about 1,760 requests, about 120 MB) | Authorise A0 now; release A1-A4 automatically only if Stage 1 has at least one survivor |
| D3 | Prospective-data rule: start at each candidate's own freeze instant (default) or additionally allow the sealed-reserve procedure of protocol section 7 | Freeze-instant only; use the sealed reserve for dry runs only |
| D4 | Confirm what "Observer V3" is and approve the closed exit vocabulary (time exit, ATR stop) as the only exit types a candidate may use without a measurement-version change | Approve; supply or confirm the Observer V3 interface description |
| D5 | Set the risk, drawdown and concentration limits L1-L9 (protocol section 8) | Defer to Gate I, before any freeze, but before Stage 4 and not after |
| D6 | Accept or adjust the Stage 1-3 numeric rules (break-even screen, fold rule, 40 / 25 percent concentration caps, leave-one-pair-out PF 1.15, bootstrap probability 0.80). They lock at Gate E; the three qualification thresholds are not adjustable | Accept as written |
| D7 | Accept the financing proxy (FRED policy-rate differential plus 0, 1, 2 percent markup scenarios) for Stages 2-3, with observed provider rates in Stage 4 | Accept |
| D8 | Keep canonical A3 as a frozen comparison control; decide whether the existing production observers' continuing A3 log is treated as additional descriptive control evidence. No production change is implied | Keep as control; treat the continuing log as descriptive only |
| D9 | Cap of two candidates frozen concurrently; ledger policy that any later hypothesis needs approval and increases the reported multiple-testing ledger | Approve |
| D10 | Release Stage 0 (build and test on synthetic data only, no Phase 4 market-behaviour run) immediately on Gate E approval | Approve |

## 5. Risks to the plan

| Risk | Mitigation |
|---|---|
| Hypotheses are underpowered at the available sample (4.5 years, 7 correlated pairs) | Reported as INCONCLUSIVE_UNDERPOWERED; thresholds never relaxed; power statement per hypothesis |
| Practice-account quotes differ from live retail execution | Stated limitation; Stage 4 observed quotes; stresses |
| Look-ahead or implementation defects | Future-perturbation tests, hand-computed formula tests, V3 parity test, independent review at Gate F |
| Researcher degrees of freedom | Hashed specifications, closed exit vocabulary, no search framework, pre-written selection ranking |
| Long prospective time | Stated up front; futility look; at most two concurrent candidates |
| Scope creep into A3 revival | A3 is a frozen control; any new construction is a new pre-registered hypothesis |

## 6. Not authorised by this plan

Executing any Phase 4 hypothesis on market data, selecting a candidate, optimising a parameter, reading any data after 2026-12-03, acquiring any data, changing any production scanner or observer, V2 or V3 (Signal IQ), placing orders, buying data, or deploying anything.
