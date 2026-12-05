# Project Alpha — Gate E Decision Register (Gate F submission)

Records how each management decision (D1–D10) and mandatory amendment (1–13) from the Gate E conditional approval was implemented, where the evidence is, and what remains open.
Branch `research/alpha-phase0a`. **Stopping at Gate F.** No alternative hypothesis has been run on real data; no candidate selected; no parameter changed or optimised; no prospective or reserve (R0) evidence read;
no production, V2/V3 (Signal IQ) change; no order; no paid data; no provider request (the A0 probe is blocked, see `ALPHA_A0_PROVIDER_PROBE_REPORT.md`).

## 1. Decisions

| ID | Decision | Implementation | Status |
|---|---|---|---|
| D1 | Approve all 8 hypotheses; Holm over all 8; no parameter alteration from historical results | Specifications `*_v1.1.0.json`; `test_phase4_specs.py::test_v110_changes_no_substantive_hypothesis_parameter_or_signal` asserts hypothesis, signal, parameters, sensitivity, family, name and primary metric are byte-equal to v1.0.0; Holm padded to a family of 8 (`stage1.run_stage1`, tested) | Met |
| D2 | Authorise A0 only (14-request practice-API bid/ask probe); no production credentials/droplet/paid data; report the blocker if credentials are unavailable | `alpha_phase0a/a0_probe.py` (hard cap 14, practice-only, key from process environment only, 7 mocked tests). **No OANDA credential exists in this environment; zero requests made; blocker reported.** A1–A4 not started | **Blocked (reported)** |
| D3 | Freeze-instant-only prospective rule; R0 gets one non-gating look after nomination, cannot influence selection | Amendment 9; `boundaries.assert_read_allowed` raises `R0AccessError`; protocol text unchanged otherwise | Met (design + code guard) |
| D4 | Observer V3 is distinct from Alpha's `run_controls_v3.py`; define a strategy-independent interface; no Observer modification; branch not present locally/remotely | `ALPHA_OBSERVER_INTERFACE_REQUIREMENTS.md`. Branch `research/v3-minimum-viable-observer` was not found locally or on the remote, so **requirements are written without sight of Observer code and nothing is assumed about its supported horizons/exits** | Met, with that limitation |
| D5 | Equal 1R risk; report all risk measures; numerical limits fixed before nomination/freeze; no allocation | `csc_v1.1.0.json:risk_limits`; limits are **not** numerically set here (they must be set by management before nomination); measures are listed and the Stage 3 gate (amendment 11) enforces positive-contribution concentration | Partially met: numeric limits outstanding by design |
| D6 | Accept Stage 1–3 screening subject to amendments; three final thresholds unchanged | `test_v110_retains_the_three_qualification_thresholds` (PF ≥ 1.30; robust positive expectancy; ≥ 500 effective OOS trades) | Met |
| D7 | Policy-rate/markup scenarios provisional; verify sources, point-in-time, orientation, sign, rollover calendars, conventions; do not present the proxy as observed financing | Section 3 below; `costs_interface.py` defines `FinancingModel` as an interface that carries an evidence grade | Verified in part; **proxy unfit for Stage 2 as-is** (see §3) |
| D8 | A3 frozen comparison control, not modified | Phase 3 files untouched; parity test pins `ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS_V3.csv` by SHA-256 | Met |
| D9 | Max 2 concurrent frozen candidates; cumulative hypothesis/qualification ledger including rejected | Ledger in `ALPHA_ALTERNATIVE_HYPOTHESIS_REGISTER.md` (all 8 `NOT_RUN`); cap asserted in `test_retained_thresholds_are_not_weakened` | Met |
| D10 | Bounded Stage 0 on synthetic fixtures only; no real-data alternative execution before Gate F | `boundaries.real_data_guard()` always raises; `stage1.load_real_market` refuses; tested. The only real-data reads were data-quality classification (holiday calendar, coverage impact: bar timestamps/status, no signal or return) inside the sample window | Met |

## 2. Mandatory amendments

| # | Amendment | Where implemented / evidenced |
|---|---|---|
| 1 | Block length for overlapping multi-day returns | `stats.block_length`: L = max(5, ceil(1.4H)) → 7 (H=5), 14 (H=10), 5 (intraday); sensitivity {1,2,3,5,10,20,L,2L,3L}; validated in `ALPHA_STATISTICAL_METHOD_VALIDATION.md` |
| 2 | Validate the primary test | Null-centred paired circular moving-block bootstrap over pooled calendar days; size/power/dependence/degenerate-case study; marginal-CI overlap never a test (`test_overlapping_marginal_intervals_are_not_the_test`) |
| 3 | Single prospective evaluation, fixed ESS stopping rule | Specification (stage 4) + stopping simulation (single look rejects 4–5% under nulls versus 19–25% for monthly peeking) |
| 4 | Daily-bar completeness vs expected sessions | `daily.classify_pair_day`, `holiday_calendar_v1.json` (7 listed labels, derived from slot presence), 28 calendar/daily tests |
| 5 | Closure evidence for delayed exit / missed entry | `execution_s1.closure_explains`; categories RESOLVED / MISSED_ENTRY / UNRESOLVED_* |
| 6 | Risk definition and stop anchor; no spread double-count | R = D = 2.0×ATR14 anchored at entry mid; executable stop distance D + s/2 (spec text; Stage 2 interface only) |
| 7 | Primary slippage and financing; modelled vs observed | Spec: 0.5×spread slippage, policy differential + 1% markup, evidence grades; interfaces only (`costs_interface.py`); see §3 |
| 8 | Outcome categories, coverage ≥ 0.95, missingness sensitivity | `scan.py`, `stage1.label_hypothesis`, `delta_lower/upper_unresolved` bounds exported |
| 9 | Boundaries and purging | `boundaries.SampleWindow.signal_inside` (decision through exit + 96 h inside the window), `R0AccessError` |
| 10 | DST-mismatch weeks, holidays, week boundaries, scheduled exits | `calendar_ny`, `signals.dst_mismatch`, flagged trades; SS-2 mismatch exit at the 16:00 NY bar; tests in `test_lab_calendar_daily.py`, `test_lab_strategies.py`, `test_lab_execution.py` |
| 11 | Stage 3 folds and concentration | Specification; Stage 3 is not executed in Stage 0 (no real data) |
| 12 | Literature verification | `references_verification` in every spec: bibliographic + abstract only; family-level not exact-spec evidence; GHLZ2018 equities only |
| 13 | Prospective feasibility | `feasibility` in every spec: structural maxima TC-1 176.4, VB-1 176.4, TC-2 352.8, MR-1 352.8, VB-2 352.8, RS-1 104, SS-1 756, SS-2 1,764 trades/yr; durations are lower bounds; measured frequency not computed |

## 3. Clarifications added in 1.1.0 (C-1 … C-6)

C-1 pair-lock is outcome-independent · C-2 E_cross_section direction is USD-relative · C-3 freshness needs a defined S_{d-1} · C-4 scheduled exits count weekday dates (closed-all-day labels skipped) · C-5 mismatch-week trades retained and flagged · C-6 E_timing pool excludes the signal's own information window.

**Management confirmation requested (Gate F):** **C-2** and **C-6**. Both change a benchmark's definition, not any hypothesis.
C-6 was found by this stage's own validation: on random-walk markets the Gate E E_timing pool contained the price changes that determined the signal direction, so TC-1 showed mean paired difference ≈ −0.106 R and rejected at 5% in 50% of 12 replications (n ≈ 231); with the exclusion the mean was −0.012 R and the rejection rate 1/12. The fix touches only the benchmark candidate pool; it was confirmed afterwards on the full pipeline simulation (see the validation report). It is limited to the direction lookback, which is the quantity that determines the sign; any residual dependence of other gates is untested and is listed in the limitations.

## 4. D7 financing-source verification (performed 2026-12-05; web pages read, no data series downloaded or used)

| Currency | Series in `carry_system/fred_rates.py` | Type / frequency | Status observed on FRED | Concern |
|---|---|---|---|---|
| USD | `DFF` | Federal funds effective, daily (H.15) | Active; last 2026-12-03 | Policy-adjacent overnight rate; fine as a policy proxy |
| EUR | `ECBMRRFR` | ECB main refinancing rate, daily (step) | Active; last 2026-12-04 | Policy rate (not €STR); step function |
| GBP | `IR3TIB01GBM156N` | 3-month interbank, **monthly** (OECD MEI) | **Stale: last observation Jan 2026 (page updated Feb 16, 2026)** | No GBP rate for ~10 months of the 2026 period; unfit without replacement (e.g. Bank Rate) |
| JPY | `IRSTCI01JPM156N` | call money/interbank, monthly | Active; last Oct 2026 | Overnight market rate, not a policy rate |
| CHF | `IR3TIB01CHM156N` | 3-month interbank, monthly | Active; last Oct 2026 | 3-month tenor, not overnight |
| AUD | `IR3TIB01AUM156N` | 3-month interbank, monthly | Active; last Oct 2026 | 3-month tenor |
| CAD | `IRSTCI01CAM156N` | call money/interbank, monthly | Active; last Oct 2026 | Overnight market rate; the code comments record an earlier Canadian series stopped in Dec 2023 |
| NZD | `IR3TIB01NZM156N` | 3-month interbank, monthly | Active; last Oct 2026 | 3-month tenor |

Findings against the D7 checklist:
- **Not like-for-like.** Eight currencies mix a policy rate, overnight market rates and 3-month interbank rates. A differential built from them contains tenor/basis effects that are not financing.
- **Point-in-time availability is not established.** The monthly OECD series are published with a lag, the pages list "next release date: not available", and the pages do not state whether the monthly value is an average or an end-of-month level. FRED's current vintage may differ from what was known at the time; ALFRED vintages have not been checked. Forward-filling a monthly observation across its own month is look-ahead if it is a monthly average. **The proxy therefore may not be used for historical net-R without lagging each monthly value to its publication date.**
- **Orientation/sign (verified by reasoning, tested in Stage 2 only):** long base/short quote earns (r_base − r_quote) before markup; short earns the negative. The 1% markup is applied adversely to both directions (amendment 7), so a carry-positive leg is credited less and a carry-negative leg is charged more.
- **Rollover calendar and provider convention (OANDA public pages):** positions open at 17:00 New York are charged/credited; daily amount = units × rate / 365; Wednesday carries three days; holidays can alter the schedule; OANDA states rates comprise an admin fee plus a market rate and are not set by central-bank rates. **The proxy is therefore a scenario, not observed broker financing**, and the actual practice-account financing fields (A5) are the only observed evidence.
- **Conclusion:** the policy-differential proxy stays *provisional and ungraded as evidence* (`MODELLED`). Before any Stage 2 use, management must approve a replacement series set (one overnight/policy series per currency with a daily or publication-lagged form) and a point-in-time rule. Nothing in Stage 0 uses these series.

## 5. Coverage impact of unexplained gaps (requested follow-up to amendment 4)

`alpha_phase0a/lab/tools/coverage_impact.py` → `lab/results/coverage_impact.json` (bar timestamps/OHLC status only, sample window). Per pair 7–10 labels are INVALID_DATA_LOSS (EURUSD: 1,163 COMPLETE, 4 HOLIDAY_CLOSED, 8 INVALID). The share of trading labels whose trailing window has no invalid day (warm-up days at the start counted as lost, ≈ 1.8%):
15-day window 0.898–0.927 · 21-day 0.862–0.902 · 22-day 0.856–0.898 across the seven pairs (NZDUSD lowest, USDCAD highest). **Roughly 10–14% of daily-family decision days are unavailable for the longer lookbacks.** This is a coverage loss, not a bias test; it was not tuned (the amendment rule — no imputation — is retained).

## 6. Open items that need management action at Gate F

1. Confirm C-2 and C-6.
2. Provide or approve numeric D5 risk limits **before** any nomination.
3. Provide approved practice-API credentials (or confirm an alternative route) to run A0; A1–A4 need Gate G.
4. Approve a replacement financing source set and point-in-time rule (D7 §4).
5. Make the Observer branch available (or confirm the interface requirements as the contract) — D4.
