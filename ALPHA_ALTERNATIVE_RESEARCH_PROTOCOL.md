# Project Alpha Phase 4 (WP22): Research Protocol for Alternative Strategies

**Status (Gate F update): Gate E conditionally approved; specification version 1.1.0 (13 amendments, clarifications C-1..C-6) supersedes 1.0.0 — see `ALPHA_GATE_E_DECISION_REGISTER.md`. Nothing in this protocol has been executed on real data.** It operates on the eight hypotheses in `ALPHA_PREREGISTERED_STRATEGY_SPECIFICATIONS.md` (hashed JSON in `alpha_phase0a/phase4_specs/`, shared conventions CSC 1.1.0; version 1.0.0 retained unmodified as superseded evidence). It extends and, where stated, supersedes `ALPHA_FROZEN_RESEARCH_PROTOCOL.md`; every retained threshold is unchanged.

## 1. Principles

1. **Eliminate cheaply, qualify expensively.** Each stage costs more than the last; a hypothesis that cannot show a market effect is never economically simulated.
2. **All historical data is research-exposed** for every Phase 4 hypothesis (section 6). Stages 1-3 therefore produce *exploratory / historical* evidence only. Only Stage 4 can qualify a candidate.
3. **No fitting.** Every parameter is a fixed convention. Sensitivity points are reported, never used to choose a value. Winner selection among survivors follows a rule written in advance (section 5).
4. **Thresholds are not targets.** Cost-adjusted profit factor >= 1.30, robust positive expectancy and >= 500 effective out-of-sample trades are retained exactly and never relaxed for any candidate.
5. **Negative findings are acceptable and expected.** A programme in which every hypothesis is rejected at Stage 1 is a successful, cheap elimination.

## 2. The four stages

| Stage | Question | Population and data | Costs | Inference | Advance rule (CSC `stages`) |
|---|---|---|---|---|---|
| 1 Market-behaviour effectiveness | Does the rule's signal predict forward return better than its matched benchmark? | Fired, entered signals; mid-to-mid, stop-free fixed-horizon returns in R | None, except a break-even screen using the 5-day-sample p50 spread | Paired MBB (5-day blocks), Holm over the 8-hypothesis family at 0.05 | Delta > 0; Holm p < 0.05; gross mean >= modelled round-trip cost; n >= 150; ESS >= 100 |
| 2 Cost-adjusted economic feasibility | Does the effect survive realistic execution? | Stage 1 survivors; executable bid/ask prices, stops, closure-delayed exits, financing | WP23 model; stresses at p95, static snapshot, 1.5x | Net PF, net mean R, bootstrap probability net mean > 0; Bonferroni over survivors | Net PF >= 1.30; net mean > 0 at the p95 stress; P(net mean > 0) >= 0.80 |
| 3 Historical robustness and chronological assessment | Is the result stable in time, across pairs, parameters and costs? | Same trades, partitioned | As Stage 2 plus stress | Descriptive pass/fail rules, MBB lower bound at the primary block | Section 4 |
| 4 Frozen prospective qualification | Does the frozen candidate qualify on data that did not exist when it was frozen? | Prospective data only, collected by the frozen pipeline | Actually observed bid/ask at decision, entry and exit | Pre-registered primary comparison, MBB | Section 5 |

Stage 1 fixes the effect first, on a statistic that needs no stop, target, cost model or financing assumptions, which is why it is the screen.

### Stage 1 details
* Primary comparison per hypothesis: Delta = mean(gross R - benchmark expectation) at the specification's primary horizon, against the named primary benchmark (E_timing, E_placebo_window, E_permutation or E_cross_section as defined in CSC).
* Test (amended, Gate F): null-centred paired circular moving-block bootstrap over pooled calendar days, block length L = max(5, ceil(1.4 x horizon trading days)) = 7 / 14 / 5 calendar days for 5-day / 10-day / intraday holds, 10,000 resamples, seed 20261206 (the 5-day block of version 1.0.0 is superseded); p = (1 + #{|T*c| >= |dbar|}) / (B + 1); a result whose raw p at 2L or 3L is >= 0.05 is PASS_FRAGILE; overlapping marginal intervals are never a test; ESS = s^2 / bootstrap variance; Holm over all primary comparisons at family-wise alpha 0.05; Benjamini-Hochberg q reported as description; block lengths 1, 2, 3, 5, 10, 20, L, 2L, 3L reported as sensitivity.
* Descriptive companion output: the date-aligned correlation matrix of signal-level returns across all eight hypotheses, so that overlapping trend-like passes are not mistaken for independent confirmations.
* Outcome labels: PASS, REJECT_NO_EFFECT, REJECT_REVERSE_EFFECT, REJECT_BELOW_COST, INCONCLUSIVE_UNDERPOWERED. Only PASS advances. A reverse effect is recorded but is never converted into a reversed strategy.
* The one-sided "Delta > 0" requirement is applied together with a two-sided significance test; the two-sided test is deliberately conservative.

### Stage 2 details
* Executable prices, modelled spread by pair and session bucket, slippage scenarios (0, 0.5, 1.0 x spread), catastrophic stop 2.0 x ATR14, closure-delayed exits, financing (WP23).
* Metrics: net profit factor, net mean R with MBB interval, net hit rate, payoff ratio, holding distribution, exit-type mix, concurrency profile.
* Arithmetic fact used throughout: net PF >= 1.30 is equivalent to net mean R >= 0.1304 x mean |R| (since (PF - 1)/(PF + 1) = 0.1304). A rule must therefore show an expectancy of roughly one-eighth of its mean absolute trade size, after costs; this is why a significant but tiny gross effect cannot qualify.

### Stage 3 details (chronological, no refitting)
* Five consecutive folds from 2021-12-05: four 12-month folds and a half-length fifth fold ending 2026-06-04. A fold with fewer than 20 trades is uninformative. At least 3 informative folds are required; net mean R > 0 in at least 4 of 5 folds (all informative folds if fewer than 5).
* Leave-one-pair-out net PF >= 1.15 for every omitted pair; no pair contributes more than 40 percent of total net R and no calendar quarter more than 25 percent.
* Every predefined one-at-a-time sensitivity point has net mean R > 0, and at least two thirds have net PF >= 1.30.
* The 95 percent MBB lower bound of net mean R is above zero at the primary block length.
* **Walk-forward note.** Because no parameter is estimated, re-estimation walk-forward is neither possible nor implied; the folds test the stability of one fixed rule. Rolling windows inside a rule (for example the 120-day percentile in VB-1) are point-in-time by construction.
* The Stage 3 numeric rules are management-adjustable at Gate E and locked thereafter; they are proposals, not results-driven values.

## 3. Multiple-testing burden

| Item | Maximum | Control |
|---|---|---|
| Primary hypotheses proposed | 8 (TC-1, TC-2, MR-1, VB-1, VB-2, RS-1, SS-1, SS-2); at most 2 per family | Fixed at Gate E |
| Stage 1 primary comparisons | 8, one per hypothesis | Holm, family-wise alpha 0.05 over all 8 |
| Stage 2 inferential checks | At most the number of Stage 1 survivors | Bonferroni over survivors; threshold rules are not tests |
| Stage 3 | None (descriptive pass/fail rules) | n/a |
| Stage 4 | One primary comparison per candidate; at most 2 candidates frozen concurrently | Confidence level 1 - 0.05/k, k = number of candidates frozen concurrently |
| Cumulative ledger | 8 hypotheses at Gate E | Any later hypothesis needs management approval and increases the ledger; the expected number of unadjusted false positives at alpha 0.05 (0.05 x ledger size) is reported at every gate |

Honest accounting: Holm at Stage 1 bounds the probability that *any* true-null hypothesis passes Stage 1 at 5 percent. Later stages can only reduce it. But Stage 1-3 evidence is research-exposed and the final claim of qualification rests entirely on Stage 4, whose own error control (k-adjusted interval) is not inflated by the earlier screens because Stage 4 uses data that played no role in selection. The earlier stages control *cost*, not the final false-qualification rate.

Why one hypothesis per family in two cases (mean reversion, relative strength): a second hypothesis that is only a parameter variation of the first would add multiple-testing burden without adding economic content. The sensitivity analysis covers parameter variation without selection.

## 4. Stage 3 to Stage 4: nomination and freeze

* At most two candidates may be nominated. If more than two survive Stage 3, the rule written now is: prefer the hypothesis with fewer parameters, then the larger Stage 3 minimum fold net mean R, then the larger Stage 1 effective sample size. Management may override only for stated non-outcome reasons. Selection among survivors inflates historical estimates (winner's curse); Stage 4 is unaffected because it never uses those data.
* **Freeze package** (hashed and recorded before Stage 4 begins): specification JSON and version; code commit and hash of the signal, measurement and cost modules; cost-model parameters; seeds; decision calendar; observer or recorder configuration; management-approved risk limits; the primary comparison and confidence level; the futility rule; the freeze instant T_freeze (UTC, to the second).
* After T_freeze the candidate is immutable. A defect fix that does not touch signal, entry, exit, cost or population logic is logged and hashed; any other change creates a new candidate with a new T_freeze and a new Stage 4 clock.

## 5. Stage 4: frozen prospective qualification

* **Evidence:** only signals with decision instants strictly after T_freeze, produced by the frozen pipeline. Stages 1-3 data are not mixed in.
* **Execution evidence:** actual bid/ask at decision, entry and exit as captured by the observer (WP23); no modelled spread is used for qualification except as a stress.
* **Primary comparison:** one pre-registered net-R test per candidate (net mean R > 0, MBB interval at level 1 - 0.05/k).
* **Qualification (all required):** effective sample size >= 500 prospective trades (variance-ratio ESS, not the trade or cluster count); net PF >= 1.30 at observed execution costs; robust positive expectancy (interval lower bound > 0 and net mean R > 0 under the p95 spread stress); risk, drawdown and concentration measures within management-approved limits (section 8).
* **Futility look:** one look at ESS = 250: stop for futility if the 80 percent one-sided upper confidence bound of net mean R is <= 0. There is no early-success look; a candidate cannot qualify before ESS >= 500.
* **Calendar time is not assumed.** The date at which ESS reaches 500 depends on the rule's trade frequency and design effect: months = 500 x DE / (trades per month), where DE is n/ESS. Illustrative only: at 25, 50 and 100 trades per month with DE = 1.5, about 30, 15 and 7.5 months. Slower daily rules may need years; this is a stated cost of the qualification standard and not a reason to weaken it.

## 6. Treatment of research-exposed evidence

| Evidence | Status | Permitted use |
|---|---|---|
| H4/H1 2021-12-05 to 2026-06-04 (Phase 3 development plus validation span) | **Research-exposed.** Read by A3, benchmark and WP15-WP18 work | Stages 1-3, labelled exploratory/historical; never called an untouched holdout |
| H1 2026-06-05 to 2026-09-04 (Phase 1 embargo), **historical reserve R0** | Previously unexamined for any strategy outcome (Phases 0-3 excluded it as `excluded_beyond_validation`). Disclosure: median-ATR and spread-to-ATR arithmetic computed during specification development used full-sample data and so included it; no signal or return was computed | Withheld from Stages 1-3. After Stage 3 each nominated candidate receives exactly one pre-registered, non-gating look (about 65 trading days; far too short to demonstrate any threshold). It is evidence class "historical reserve, single look", not prospective |
| 2026-09-05 to 2026-12-03, incl. 14-signal sample and sub-hourly pilot | Known-contaminated | Excluded from Stages 1-3 for comparability; never eligible as untouched |
| 2026-12-04 to the candidate's T_freeze | Interim: unread for Phase 4, but market-visible and accumulating | Not eligible for qualification unless management approves the sealed-reserve procedure (section 7) |
| After T_freeze, for that candidate | Frozen prospective | The only qualification evidence |

The earlier frozen-protocol designation of 2026-12-05 onward as the untouched period is **amended**: for each Phase 4 candidate the prospective period starts at that candidate's own T_freeze, never earlier. The single look at R0 may not be used to choose between candidates or to alter any specification.

## 7. Reserving previously unexamined evidence (sealed reserve, optional, needs management approval)

Data produced after 2026-12-03 and before a candidate's freeze can be reserved *procedurally*, not technically (the provider keeps history that anyone can re-download):

1. Acquire new H1 candles only through the platform's manifest process, which records the SHA-256 of every partition and the acquisition timestamp.
2. Place a read lock on partitions dated after the seal date (file permissions plus an access-log convention) and record that no Phase 4 analysis opens them.
3. Record a sealed-reserve attestation at T_freeze: the seal date, partition hashes, the access log showing no reads, and a statement that the specification did not depend on reserve data.
4. Classify the result as *sealed-reserve (procedurally untouched)*, a weaker class than frozen prospective, and give it no weight unless management expressly accepts it as qualification evidence in addition to the frozen prospective window.

**Recommendation:** do not count the sealed reserve toward qualification (the cost is calendar time, the benefit is a clean standard). Use it only for pipeline dry-runs on data not otherwise used. Management decision D3 (`ALPHA_RESOURCE_AND_DECISION_GATE_PLAN.md`).

**Cross-candidate contamination rule.** A data window may serve as prospective evidence only for candidates frozen before the window began, and no specification or amendment may be informed by any result from a window used as prospective evidence for another candidate.

## 8. Additional risk, drawdown and concentration measures (for management approval)

These measures are reported at Stages 2-4. The limit values are placeholders for management to set at Gate E or before any Stage 4 freeze; they are not weakening or replacing the three qualification thresholds.

| Measure | Definition | Proposed limit (to be set by management) |
|---|---|---|
| Max drawdown, concurrent mark-to-market | Peak-to-trough of the hourly marked equity in R using the Gate D concurrent method | L1 |
| Time under water | Longest period below a prior equity peak | L2 |
| Worst 5-day and 20-day loss | Rolling sum of net R | L3 |
| Tail loss | CVaR 95 of trade net R; worst single trade (including stop-gap slippage) | L4 |
| Concurrency | Max and p95 simultaneous open positions | L5 |
| Net currency exposure | Net long or short R per currency, summed over open positions; max absolute per currency | L6 |
| Effective independent positions | (sum |w|)^2 / (w' C w) using trailing 60-day pair return correlations | L7 |
| Concentration | Maximum share of total net R by pair, by currency and by calendar quarter | 40 / 40 / 25 percent proposed (as in Stage 3) |
| Stop-gap exposure | Share of stop exits that filled beyond the stop level; mean excess | L8 |
| Drawdown to profit ratio | Max drawdown divided by total net R | L9 |

## 9. Governance and reporting

* Every stage report states the evidence class (exploratory / historical / frozen prospective), the hashed specification version, the data manifest used and the seed.
* A stage never begins before management has approved the preceding gate in `ALPHA_RESOURCE_AND_DECISION_GATE_PLAN.md`.
* The A3 canonical configuration remains a frozen comparison control and is not modified (see `ALPHA_A3_RESEARCH_CLOSEOUT.md`).
* No production, V2 or V3 change, order placement or paid-data purchase occurs under this protocol.

## Gate F addendum (binding on Stage 1 only after Gate G)

* **Prospective qualification is a single final evaluation** (amendment 3): the first month-end at which the frozen variance-ratio ESS of prospective net-R trades is >= 500; futility look at ESS 250; no repeated attempt after a failure. Only records with decision time at or after the candidate's own freeze instant count (D3); the R0 historical reserve receives one non-gating look after nomination and may not influence selection or amendments.
* **Boundaries** (amendment 9): signal decision through nominal exit plus 96 h inside [2021-12-05, 2026-06-05); no outcome, benchmark or cost-calibration read into R0 or the excluded period (`R0AccessError`).
* **Concurrency and ledger** (D9): at most 2 concurrent frozen candidates; the cumulative ledger (8 hypotheses, all NOT_RUN at Gate F, including future rejected ones) is carried in `ALPHA_ALTERNATIVE_HYPOTHESIS_REGISTER.md`.
* **Risk** (D5): equal nominal 1R per trade; all risk measures reported; numerical limits are set by management before nomination and freeze; no capital allocation.
* **Execution of A1-A4** needs explicit Gate G authorisation; only A0 (14 requests) was authorised at Gate E and is blocked (`ALPHA_A0_PROVIDER_PROBE_REPORT.md`).
