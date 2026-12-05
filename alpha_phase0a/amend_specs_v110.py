"""Project Alpha Gate F: generate the amended, versioned specifications (CSC 1.1.0 and the eight hypothesis specifications 1.1.0)
from the Gate E files (1.0.0, kept unmodified as superseded evidence), applying exactly the thirteen management amendments of the Gate E
conditional approval plus five documented clarifications. No hypothesis, signal rule or parameter is changed (asserted below and by a test).

    .venv/bin/python alpha_phase0a/amend_specs_v110.py
"""
from __future__ import annotations

import copy
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import spec_registry as sr  # noqa: E402

OLD, NEW = "1.0.0", "1.1.0"
SPEC_DIR = HERE / "phase4_specs"
FILES = {"TC-1": "tc1", "TC-2": "tc2", "MR-1": "mr1", "VB-1": "vb1", "VB-2": "vb2", "RS-1": "rs1", "SS-1": "ss1", "SS-2": "ss2"}

AMENDMENTS = [
    (1, "Bootstrap block length for overlapping multi-day returns", "Primary block L = max(5, ceil(1.4 x H)) calendar days for a horizon of H trading days (7 for H = 5, 14 for H = 10, 5 for intraday holds), fixed by this rule before any result. Sensitivity block lengths: 1, 2, 3, 5, 10, 20 and 2L, 3L. A result significant at the primary length whose raw p-value at 2L or 3L is not below 0.05 is labelled PASS_FRAGILE for management review at Gate G; it is not an automatic failure and not an automatic pass."),
    (2, "Primary statistical test: null-centred paired block bootstrap", "Test statistic Delta = mean of paired differences d_i = gross R_i - benchmark e_i. H0: E[d] = 0 is tested by centring d_i - dbar and resampling the centred series with the same circular day blocks over the pooled calendar-day axis (all pairs share the axis, so common market shocks stay inside a block); p = (1 + #{|T*c| >= |dbar|}) / (B + 1). Overlapping marginal confidence intervals are never used as a test. ESS = s_d^2 / Var_boot(mean d). Degenerate cases (n < 5, constant differences, zero bootstrap variance) return an explicit status and p = NaN. The Monte Carlo error of benchmark expectations is reported and flagged MC_NOISE_MATERIAL when its variance exceeds 5 percent of the bootstrap variance. Size and power are demonstrated by simulation in ALPHA_STATISTICAL_METHOD_VALIDATION.md."),
    (3, "Prospective qualification as one pre-specified final evaluation", "Stage 4 has a single final evaluation at the first month-end checkpoint at which the effective sample size of prospective net-R trades, estimated by the frozen variance-ratio estimator, is at least 500. The frozen decision rule is applied once. ESS is a second-moment (variance and dependence) quantity; the mean is never inspected for the stopping decision before that checkpoint; the size of this procedure is demonstrated by simulation. The futility look at ESS 250 is retained and cannot declare success. After a failed final evaluation no further attempt is made without a new management-approved protocol and a new freeze."),
    (4, "Daily-bar completeness against expected session evidence", "A NY trading day is classified per pair as COMPLETE (24/24 expected hourly slots), HOLIDAY_SHORTENED / HOLIDAY_CLOSED (every missing slot lies in a run of at least 6 consecutive slots that is absent in all seven pairs, on a label listed in the versioned holiday calendar) or INVALID_DATA_LOSS. A day with unexplained missing observations is never valid merely because it has 12 or more bars. Invalid days remain in the index as NaN rows; any lookback window that contains one yields no signal; nothing is imputed."),
    (5, "Closure-delayed exits and missed entries need affirmative closure evidence", "A missing entry bar is a missed_entry only if the target instant is inside the weekly closure (Friday 17:00 to Sunday 17:00 New York) or an explained holiday closure run; otherwise the outcome is UNRESOLVED_ENTRY_GAP. A closure-delayed exit requires the target instant inside such a closure and every expected hourly slot up to the first real traded open (within 96 hours) to be closure-explained; otherwise UNRESOLVED_EXIT_GAP; no later bar in 96 hours gives UNRESOLVED_EXIT_NO_BAR."),
    (6, "Risk definition and stop anchor", "R unit D = 2.0 x ATR14, a nominal price distance anchored at the entry mid price (and for intraday hypotheses the ATR14 of the most recent closed NY trading day). The executable entry-to-stop distance is D + s/2 (the half-spread already sits in the executable entry price), so spread is charged once, in the executable prices. Entry slippage and gap excess beyond the stop level are separate, named line items. 1R always means D."),
    (7, "Primary slippage and financing assumptions; modelled versus observed", "Primary slippage: 0.5 x spread adverse on every market fill (0 and 1.0 x are sensitivities). Primary financing: policy-rate differential plus a 1 percent per annum provider markup, applied adversely to both long and short positions, Wednesday roll counted as three days; 0 and 2 percent markups are sensitivities. Every cost input carries an evidence grade: OBSERVED_BID_ASK, MODELLED_SESSION_MEDIAN or MODELLED_SNAPSHOT; Stage 2 results are labelled PROVISIONAL unless the spread grade is OBSERVED_BID_ASK. The financing proxy is never presented as observed broker financing."),
    (8, "Unified outcome categories, coverage and missingness sensitivity", "Every accepted signal receives exactly one of RESOLVED, MISSED_ENTRY, UNRESOLVED_ENTRY_GAP, UNRESOLVED_EXIT_GAP, UNRESOLVED_EXIT_NO_BAR, EXCLUDED_BOUNDARY. Outcome coverage = RESOLVED / (RESOLVED + the three UNRESOLVED categories) must be at least 0.95; benchmark coverage (resolved signals with an available benchmark) must be at least 0.95; otherwise the Stage 1 label is INCONCLUSIVE_MISSINGNESS and the candidate does not advance. Missingness sensitivity: Delta with unresolved outcomes set to -1R and +1R, and the unpaired difference of means. Benchmark availability rules: E_timing pool >= 20; E_placebo_window >= half of the admissible windows; E_permutation stratum >= 5 signals; E_cross_section >= 3 of the other 6 pairs."),
    (9, "Sample boundaries and purging of complete trade horizons", "A signal is eligible only if its decision, entry, nominal exit and the 96-hour closure-delayed look-ahead all lie inside [2021-12-05 00:00 UTC, 2026-06-05 00:00 UTC); benchmark candidates obey the same rule. No outcome, benchmark or cost-calibration read may cross into R0 (2026-06-05 onward) without an explicit named authorisation; the code raises R0AccessError. Cost calibration and any research acquisition are restricted to the authorised evidence windows."),
    (10, "London / New York daylight-saving mismatch weeks", "Calendar logic is tested on the weeks when London and New York are not 5 hours apart, on holidays, week boundaries and scheduled exits. SS-1 placebo admissibility is evaluated from actual instants (non-overlap, same NY day, no 16:00-18:00 NY intersection) and yields 9 admissible windows in normal and mismatch weeks. SS-2 trades in mismatch weeks exit at the open of the 16:00 New York bar (half-open hold interval, it ends where the rollover buffer begins); they are flagged dst_mismatch_week and reported with and without them as a pre-specified sensitivity."),
    (11, "Stage 3 folds, concentration denominators, negative and near-zero contributions", "Informative folds: m folds with >= 20 net trades, m >= 3 required; required positive folds = ceil(0.8 m). Concentration shares use positive contributions only: share_u = max(0, net R_u) / sum_v max(0, net R_v) over units v (pairs, quarters); total net R must be positive and |total net R| >= 5 percent of the sum of absolute unit contributions, else the concentration test FAILS. A leave-one-pair-out set with fewer than 150 remaining trades is inconclusive; Stage 3 is inconclusive if more than 2 of 7 omissions are inconclusive."),
    (12, "Literature references verified; family-level versus exact-specification evidence", "Each reference was checked against bibliographic and abstract records (not full texts). The evidence they provide is family-level (the behaviour class), not evidence for these exact specifications, which are untested; Gao et al. (2018) concerns equity indices only. See references_verification in each specification."),
    (13, "Prospective qualification feasibility", "Per hypothesis: structural maximum trading frequency under the pair-lock, a measured-frequency placeholder to be filled at Stage 1, a design-effect scenario table and illustrative qualification durations (see feasibility). The durations are lower bounds under assumed utilisation, not forecasts."),
]

CLARIFICATIONS = [
    ("C-1", "Pair-lock is outcome-independent", "The lock set is the set of signals accepted by the lock, determined only by signals and nominal schedules; it does not depend on later outcomes (missed entry, stop, data gap), so Stage 1, Stage 2 and the benchmarks see identical populations."),
    ("C-2", "E_cross_section direction is USD-relative", "'Same leg direction' means the same orientation against USD (long or short the non-USD currency), so a short-USDJPY leg is benchmarked by long-foreign-currency legs of the other pairs. The literal pair-sign reading (same long/short of the pair) gives the benchmark the opposite USD exposure for quote-USD pairs and is reported as a descriptive secondary only. Requires management confirmation at Gate F."),
    ("C-3", "Freshness needs a defined previous state", "S_{d-1} must be computable; the first computable day therefore cannot fire, and the effective warm-up is one day longer than the longest lookback."),
    ("C-4", "Scheduled exits count weekday dates", "The N-th trading day after the decision date counts Monday-Friday dates, skipping calendar days listed as closed all day; the schedule never depends on market-data validity. Exit clock 18:00 New York."),
    ("C-5", "Mismatch-week trades are retained and flagged", "Trades in London/New York daylight-saving mismatch weeks are retained and flagged, not dropped; see amendment 10."),
    ("C-6", "E_timing pool excludes the signal's own information window (found by validation)", "Statistical-validation simulations on random-walk markets showed that the Gate E E_timing definition (random same-pair, same-half-year days) is biased for direction-conditioned rules: the pool contains the price changes that determined the signal's direction, so for TC-1 on a random walk the mean paired difference was about -0.11 R and the test rejected in 50 percent of replications at the nominal 5 percent. Candidate days whose forward window overlaps the direction-determining increments of the signal (calendar days from signal date minus ceil((direction_lookback + horizon) x 7/5) up to the signal date) are therefore excluded from the pool. direction_lookback = lookback_days (TC-1), trend_lookback_days (TC-2), move_lookback_days (MR-1), channel_days + 1 (VB-1), 1 (VB-2); magnitude-only gates are sign-symmetric and do not count. This is a methodological correction to the benchmark, not to any hypothesis; it requires management confirmation at Gate F."),
]

REFERENCES = {
    "MOP2012": {"citation": "Moskowitz, Ooi and Pedersen (2012), Time series momentum, Journal of Financial Economics 104(2), 228-250",
                "verified": "bibliographic record and abstract", "evidence_type": "family-level (time-series momentum across 58 liquid instruments including currency forwards)",
                "caveat": "Not a test of this exact daily 20-day z-score rule or of OANDA spot execution."},
    "MSSS2012": {"citation": "Menkhoff, Sarno, Schmeling and Schrimpf (2012), Currency momentum strategies, Journal of Financial Economics 106(3), 660-684",
                 "verified": "bibliographic record and abstract", "evidence_type": "family-level (cross-sectional currency momentum, monthly portfolios)",
                 "caveat": "Horizons and portfolio construction differ from RS-1; profits reported concentrated in high-spread, high-idiosyncratic-volatility currencies."},
    "NWU2009": {"citation": "Neely, Weller and Ulrich (2009), The adaptive markets hypothesis: evidence from the foreign exchange market, Journal of Financial and Quantitative Analysis 44(2), 467-488",
                "verified": "bibliographic record and abstract", "evidence_type": "family-level and cautionary (technical-rule profits in FX had disappeared by the early 1990s and reappear only episodically)",
                "caveat": "A reason for a low prior, not support for any exact rule."},
    "PI2007": {"citation": "Park and Irwin (2007), What do we know about the profitability of technical analysis?, Journal of Economic Surveys 21(4), 786-826",
               "verified": "bibliographic record and abstract", "evidence_type": "family-level survey (mixed evidence; data-snooping and cost caveats)",
               "caveat": "A survey, not a test of these specifications."},
    "BR2013": {"citation": "Breedon and Ranaldo (2013), Intraday patterns in FX returns and order flow, Journal of Money, Credit and Banking 45(5), 953-965",
               "verified": "bibliographic record and abstract", "evidence_type": "family-level (intraday currency-return patterns related to home-market trading hours)",
               "caveat": "Sample period, quotes and trading hours differ; not a test of the exact 08:00-13:00 London windows."},
    "AB1997": {"citation": "Andersen and Bollerslev (1997), Intraday periodicity and volatility persistence in financial markets, Journal of Empirical Finance 4(2-3), 115-158",
               "verified": "bibliographic record and abstract", "evidence_type": "family-level (intraday volatility periodicity, not return direction)",
               "caveat": "Concerns volatility seasonality, not a directional return effect."},
    "AMP2013": {"citation": "Asness, Moskowitz and Pedersen (2013), Value and momentum everywhere, Journal of Finance 68(3), 929-985",
                "verified": "bibliographic record and abstract", "evidence_type": "family-level (cross-asset momentum factor including currencies)",
                "caveat": "Monthly factors; not a weekly one-leg USD-relative strength rule."},
    "GHLZ2018": {"citation": "Gao, Han, Li and Zhou (2018), Market intraday momentum, Journal of Financial Economics 129(2), 394-414",
                 "verified": "bibliographic record and abstract", "evidence_type": "mechanism only; EQUITY-INDEX evidence (S&P 500 ETF), not FX",
                 "caveat": "No evidence for currencies is claimed."},
}
SPEC_REFS = {"TC-1": ["MOP2012", "MSSS2012", "NWU2009"], "TC-2": ["MOP2012", "PI2007"], "MR-1": [], "VB-1": ["PI2007", "NWU2009"], "VB-2": [],
             "RS-1": ["MSSS2012", "AMP2013"], "SS-1": ["BR2013", "AB1997"], "SS-2": ["GHLZ2018", "BR2013"]}
STRUCT_PER_PAIR_YEAR = {"TC-1": 252 / 10, "TC-2": 252 / 5, "MR-1": 252 / 5, "VB-1": 252 / 10, "VB-2": 252 / 5}
PAIRS_N = {"TC-1": 7, "TC-2": 7, "MR-1": 7, "VB-1": 7, "VB-2": 7}
DEFFECTS = (1.5, 2.0, 3.0)
UTILISATION = (1.0, 0.5, 0.25)


def structural_max_per_year(sid: str) -> float:
    if sid in STRUCT_PER_PAIR_YEAR:
        return STRUCT_PER_PAIR_YEAR[sid] * PAIRS_N[sid]
    return {"RS-1": 104.0, "SS-1": 3 * 252.0, "SS-2": 7 * 252.0}[sid]


def feasibility(sid: str) -> dict:
    mx = structural_max_per_year(sid)
    tab = []
    for de in DEFFECTS:
        for u in UTILISATION:
            trades = 500 * de
            tab.append({"design_effect": de, "utilisation_of_structural_max": u, "trades_needed_for_ess_500": trades,
                        "illustrative_years": round(trades / (mx * u), 2), "illustrative_months": round(12 * trades / (mx * u), 1)})
    return {"structural_maximum_trades_per_year": round(mx, 1),
            "structural_maximum_basis": {"TC-1": "7 pairs x 252/10 (pair-lock to the 10-trading-day nominal exit)", "VB-1": "7 pairs x 252/10 (pair-lock, 10-day exit)",
                                         "TC-2": "7 pairs x 252/5", "MR-1": "7 pairs x 252/5", "VB-2": "7 pairs x 252/5",
                                         "RS-1": "52 Mondays x 2 legs", "SS-1": "3 pairs x 252 trading days", "SS-2": "7 pairs x 252 trading days"}[sid],
            "structural_maximum_note": "An upper bound set by the pair-lock or the schedule alone. The realised frequency is determined by the signal rule and has NOT been computed (no hypothesis has been run on real data); it is expected to be a fraction of this bound.",
            "measured_frequency": "NOT_COMPUTED_PENDING_STAGE1 (to be reported per pair-year from the Stage 1 sample at Gate G)",
            "estimated_dependence": "NOT_ESTIMATED; scenario design effects 1.5, 2 and 3 are illustrative (A3 economic baseline: 1.45-1.93). Measured at Stage 1.",
            "illustrative_qualification_duration": tab,
            "duration_reading": "Years needed for 500 effective prospective trades = 500 x design effect / (structural maximum x utilisation). Utilisation 1.0 is unattainable for a signal rule and gives a hard lower bound; durations of years are expected."}


def replace_text(s: str, a: str, b: str) -> str:
    assert a in s, a
    return s.replace(a, b)


def build_common() -> dict:
    c = json.loads((SPEC_DIR / f"csc_v{OLD}.json").read_text())
    old_hash = sr.file_sha256(SPEC_DIR / f"csc_v{OLD}.json")
    n = copy.deepcopy(c)
    n["version"] = NEW
    n["supersedes"] = {"version": OLD, "file": f"csc_v{OLD}.json", "sha256": old_hash}
    n["status_note"] = "Specification. Version 1.1.0 applies the Gate E conditional-approval amendments; becomes binding for Stage 1 only after Gate F acceptance and Gate G authorisation. Any later change requires a new version and a new SHA-256."
    n["amendment_log"] = [{"id": i, "title": t, "change": ch} for i, t, ch in AMENDMENTS]
    n["clarifications"] = [{"id": i, "title": t, "text": x} for i, t, x in CLARIFICATIONS]
    n["clocks"]["trading_day"] = ("NY trading day: 17:00 America/New_York to the next 17:00 America/New_York, labelled by the date of its end. Monday-Friday labels only. "
                                  "Validity is decided per pair by daily_bar_validity, never by a bar-count threshold.")
    n["clocks"]["daily_bar_validity"] = ("Expected session = 24 hourly slots from day start. COMPLETE = 24/24 present. HOLIDAY_SHORTENED / HOLIDAY_CLOSED = every missing slot belongs to a run of >= 6 consecutive slots absent in ALL seven pairs on a label listed in holiday_calendar_v1.json (HOLIDAY_CLOSED: all 24 slots; the label is then not a trading day). "
                                         "INVALID_DATA_LOSS = any other missing slot; the day stays in the index with NaN OHLC and any lookback window containing it yields no signal (not imputed, not skipped). A day with only some bars (for example 12) is not valid merely because of its count. "
                                         "The calendar (7 labels, derived from slot presence only inside the Stage 1-3 window) does not extend beyond 2026-06-04; unlisted closures are INVALID until a calendar version is approved. Three further holiday-adjacent days with staggered pair reopenings are INVALID (conservative).")
    n["clocks"]["scheduling"] = "Scheduled instants are computed from the calendar only (weekday dates minus calendar closed-all-day labels); they never depend on whether market data exist or are valid."
    n["clocks"]["dst_mismatch_weeks"] = "Weeks in which London and New York are not 5 hours apart (about three weeks in March and one in October-November) are detected from the instants; trades are flagged dst_mismatch_week and reported with and without them."
    n["state_and_fresh_signals"]["fresh"] = ("A signal fires at decision day d only if S_d != 0, S_{d-1} is computable and S_d != S_{d-1} (a transition into a long or short state). A persisting state, or an undefined previous state, fires nothing. "
                                              "S_{d-1} is evaluated on the data truncated at d-1.")
    n["entry"]["missed_entry"] = "No real H1 bar within 60 s of the entry target AND the target inside the weekly closure or an explained holiday closure run (affirmative evidence). Without such evidence the outcome is UNRESOLVED_ENTRY_GAP (data loss), which counts against outcome coverage."
    n["exit"]["closure_delayed_exit"] = ("Only if the target instant is inside the weekly closure or an explained holiday closure run AND every expected hourly slot from the target to the first real traded H1 open (within 96 hours) is closure-explained. "
                                         "The exit price is that first real open. Otherwise UNRESOLVED_EXIT_GAP (unexplained gap) or UNRESOLVED_EXIT_NO_BAR (no real bar within 96 hours). No price is carried forward, interpolated or manufactured.")
    n["position_rules"]["pair_lock"] = ("A pair accepts a new signal only if no earlier ACCEPTED signal of that pair has a nominal exit instant after the new signal's entry instant. The lock depends only on signals and nominal schedules (clarification C-1), "
                                        "so Stage 1 (stop-free) and Stage 2 (stops) and the benchmarks see identical populations.")
    n["risk_normalisation"] = {
        "R_unit": "D = 2.0 x ATR14 (price units), a NOMINAL distance anchored at the entry mid price; ATR14 of the decision day (daily families) or of the most recent closed NY trading day (intraday hypotheses). 1R = D.",
        "gross_R": "direction x (exit mid - entry mid) / D (Stage 1; no spread, slippage, financing or stop).",
        "executable_stop_distance": "Entry to stop = D + s/2 for the entry spread s, because the half-spread is already in the executable entry price; the stop level is mid_entry -/+ D adjusted by the executable side (long: stop on the bid side). Spread is therefore charged once, in executable prices.",
        "separate_line_items": "entry slippage; spread paid at exit; gap excess (fill beyond the stop level); financing. Each is reported separately in R; none is hidden inside D.",
        "net_R": "Stage 2 onward: executable prices, primary slippage, financing; Stage 2 results carry an evidence-grade label."}
    n["costs"]["primary_slippage_fraction_of_spread"] = 0.5
    n["costs"]["primary_financing"] = {"rule": "policy-rate differential plus 1 percent per annum markup on every position, adverse to both long and short, daily at the 17:00 New York roll, Wednesday roll counted as 3 days",
                                       "sensitivities_markup_percent": [0, 2], "status": "MODELLED PROXY; never presented as observed broker financing",
                                       "verification_required_before_use": ["historical rate source and point-in-time availability (publication lag)", "currency orientation and long/short sign", "applicable rollover calendar and holiday handling", "provider conventions and day-count"]}
    n["costs"]["evidence_grades"] = ["OBSERVED_BID_ASK", "MODELLED_SESSION_MEDIAN", "MODELLED_SNAPSHOT"]
    n["costs"]["provisional_rule"] = "Stage 2 results are labelled PROVISIONAL unless the spread grade is OBSERVED_BID_ASK."
    n["costs"]["calibration_window_restriction"] = "Cost calibration reads are restricted to the authorised evidence windows (boundaries.assert_read_allowed); the existing 5-day sample remains a scenario input only."
    n["inference"] = {
        "ci_level": 0.95,
        "test": "Null-centred paired circular moving-block bootstrap over calendar days (pooled across pairs); p = (1 + #{|T*c| >= |dbar|}) / (B + 1); percentile CI from the uncentred distribution; never an overlap of marginal intervals.",
        "block_rule": "L = max(5, ceil(1.4 x H_trading_days)) calendar days; H = horizon_days (5 -> 7, 10 -> 14), intraday -> 5",
        "primary_block_days_by_horizon": {"5": 7, "10": 14, "intraday": 5},
        "sensitivity_block_days": "1, 2, 3, 5, 10, 20, L, 2L, 3L",
        "fragile_rule": "PASS_FRAGILE if raw p at 2L or 3L is >= 0.05 or undefined",
        "effective_sample_size": "ESS = s_d^2 / Var_bootstrap(mean d); distinct from the number of signals and of day clusters.",
        "degenerate_cases": {"n_lt_5": "INSUFFICIENT_N", "constant_differences": "DEGENERATE_CONSTANT", "zero_bootstrap_variance": "DEGENERATE_NO_BOOTSTRAP_VARIANCE", "span_lt_2L": "SPAN_SHORT_FOR_BLOCK (flag)"},
        "monte_carlo_error": "benchmark_mc_se = sqrt(sum var_i / K) / n; flagged MC_NOISE_MATERIAL if its variance share of the bootstrap variance exceeds 0.05",
        "resamples": 10000, "seed": 20261206, "family_wise_correction": "Holm over the 8 primary comparisons (un-run members count as p = 1); Benjamini-Hochberg q descriptive.",
        "equivalence": "No equivalence claim is made from non-significance.",
        "legacy_note": "The Phase 3 percentile-interval p-value is not used as a test statistic in Phase 4."}
    n["benchmarks"]["E_cross_section"] = ("Same-decision-date benchmark for relative-strength legs: K = 100 draws of one of the other six USD pairs, same USD-relative orientation (clarification C-2), valued with that pair's own R unit; at least 3 of the 6 must be resolved.")
    n["benchmarks"]["E_placebo_window"] = ("Deterministic placebo windows for fixed calendar windows: mean signed R, same pair, same direction, same duration, same trading day, over every admissible window = start slot >= 18:00 New York, end <= 16:00 New York, not overlapping the test window. "
                                          "Evaluated from actual instants: 9 windows in normal and in mismatch weeks for SS-1; at least half must have both prices.")
    n["benchmarks"]["E_timing"] = n["benchmarks"]["E_timing"] + " The signal's own decision day and every candidate day within ceil((direction_lookback + horizon) x 7/5) calendar days before it are excluded from the pool (clarification C-6); the pool must hold at least 20 resolved days. Draws use rng = default_rng([seed, crc32(signal_id)])."
    n["benchmarks"]["E_permutation"] = n["benchmarks"]["E_permutation"] + " Strata with fewer than 5 signals have no benchmark (counts against benchmark coverage)."
    n["missingness"] = {
        "outcome_categories": ["RESOLVED", "MISSED_ENTRY", "UNRESOLVED_ENTRY_GAP", "UNRESOLVED_EXIT_GAP", "UNRESOLVED_EXIT_NO_BAR", "EXCLUDED_BOUNDARY"],
        "outcome_coverage": "RESOLVED / (RESOLVED + UNRESOLVED_*) >= 0.95",
        "benchmark_coverage": "resolved signals with an available primary benchmark / resolved signals >= 0.95",
        "failure_label": "INCONCLUSIVE_MISSINGNESS (candidate does not advance)",
        "sensitivity": "Delta with unresolved outcomes assigned -1R and +1R; unpaired difference of means; both reported for every hypothesis"}
    n["evidence_status"]["frozen_prospective"] = ("Data with decision instants strictly after a candidate's own freeze instant, collected by the frozen candidate pipeline. The only evidence that counts toward qualification (decision D3): no historical-reserve and no sealed interim evidence counts.")
    n["evidence_status"]["interim_post_exposure"] = "Data after 2026-12-03 and before a candidate's freeze instant: not eligible for qualification (decision D3); it may be used only as clearly labelled exploratory evidence."
    n["evidence_status"]["historical_reserve_R0"] = (c["evidence_status"]["historical_reserve_R0"].replace("Each nominated candidate receives exactly one pre-registered, non-gating look after Stage 3.",
                                                    "Each nominated candidate receives exactly one pre-registered, non-gating look after nomination rules are applied; it cannot influence candidate selection or specification amendments (decision D3). Access is blocked in code (R0AccessError) without explicit authorisation."))
    n["evidence_status"]["boundary_rule"] = AMENDMENTS[8][2]
    s1 = n["stages"]["stage1"]
    s1["labels"] = ["PASS", "PASS_FRAGILE", "REJECT_NO_EFFECT", "REJECT_REVERSE_EFFECT", "REJECT_BELOW_COST", "INCONCLUSIVE_UNDERPOWERED", "INCONCLUSIVE_MISSINGNESS"]
    s1["numeric"] = {"n_signals_min": 150, "ess_min": 100, "alpha": 0.05, "outcome_coverage_min": 0.95, "benchmark_coverage_min": 0.95}
    s1["test"] = "two-sided null-centred paired block-bootstrap p-value (inference.test), Holm over the Stage 1 family at alpha = 0.05; horizon-dependent block length"
    n["stages"]["stage3"]["pass_all_of"] = [
        "at least 3 informative folds (>= 20 net trades each) and net mean R > 0 in at least ceil(0.8 m) of the m informative folds",
        "leave-one-pair-out net PF >= 1.15 for every conclusive omission (omissions leaving < 150 trades are inconclusive; more than 2 of 7 inconclusive makes Stage 3 inconclusive)",
        "every predefined one-at-a-time sensitivity point has net mean R > 0 and at least two thirds have net PF >= 1.30",
        "total net R > 0 and |total net R| >= 5 percent of the sum of absolute unit contributions; positive-contribution share of any single pair <= 40 percent and of any calendar quarter <= 25 percent",
        "lower bound of the 95 percent MBB interval of net mean R > 0 at the primary block length"]
    n["stages"]["stage3"]["concentration_definition"] = "share_u = max(0, net R_u) / sum_v max(0, net R_v) over units v (pairs; quarters). Negative contributions never enter the denominator."
    n["stages"]["stage4"] = {
        "name": "Frozen prospective qualification (single pre-specified final evaluation)", "max_concurrent_candidates": 2,
        "final_evaluation": "Exactly one final evaluation, at the first month-end checkpoint at which prospective ESS >= 500 (frozen variance-ratio estimator on net R). No repeated attempts after a failed final evaluation without a new approved protocol and a new freeze.",
        "ess_monitoring": "ESS is computed monthly from variance and dependence only; the mean is not inspected for the stopping decision; the size of the procedure is validated by simulation.",
        "futility_look": "one non-binding-for-success look at ESS = 250: stop for futility if the 80 percent one-sided upper confidence bound of net mean R is <= 0; no early success claim is permitted",
        "maximum_duration": "Not assumed here; to be set by management at Gate G from the measured Stage 1 frequency and dependence.",
        "success": ["ESS >= 500 on prospective trades only", "net PF >= 1.30 at observed prospective execution costs",
                    "robust positive expectancy as defined in retained_qualification_thresholds", "management-approved risk, drawdown and concentration limits satisfied (decision D5)"]}
    n["risk_limits"] = {"decision": "D5", "status": "Numerical qualification limits are fixed BEFORE candidate nomination and before any prospective freeze; never selected retrospectively.",
                        "measures_reported_in_historical_evaluation": ["max drawdown (signal-ordered, exit-ordered, concurrent)", "tail loss: p95/p99 trade R, 5% expected shortfall, worst day", "net exposure per currency and simultaneous-exposure maxima", "pair and quarter concentration", "leg correlation (RS-1)"],
                        "sizing": "equal nominal 1R risk per trade for research comparison; no capital allocation or live trading is authorised"}
    n["retained_qualification_thresholds"] = c["retained_qualification_thresholds"]
    n["data"]["bid_ask"] = "Not stored historically. Executable prices are MODELLED (mid -/+ half-spread) with evidence grade MODELLED_*; only genuinely observed quotes may carry OBSERVED_BID_ASK. A0 (free practice-API availability probe, 14 requests) is the only acquisition authorised (decision D2)."
    assert n["retained_qualification_thresholds"] == c["retained_qualification_thresholds"]
    return n


def build_spec(sid: str, common_new: dict) -> dict:
    fn = FILES[sid]
    old_path = SPEC_DIR / f"{fn}_v{OLD}.json"
    s = json.loads(old_path.read_text())
    n = copy.deepcopy(s)
    n["version"] = NEW
    n["convention"] = {"id": "CSC", "version": NEW}
    n["supersedes"] = {"version": OLD, "file": old_path.name, "sha256": sr.file_sha256(old_path)}
    n["status_note"] = "Specification text, version 1.1.0 (Gate F). Hypothesis, signal rules and parameters are identical to 1.0.0. Becomes binding for Stage 1 only after Gate F acceptance and Gate G authorisation; any later change requires a new version and a new SHA-256."
    n["amendments"] = [{"id": i, "title": t} for i, t, _ in AMENDMENTS] + [{"id": i, "title": t} for i, t, _ in CLARIFICATIONS]
    horizon = s["parameters"].get("horizon_days")
    L = 5 if not horizon else max(5, math.ceil(1.4 * horizon))
    n["statistics"] = (f"Unit of analysis: one signal-trade. Stage 1 primary comparison: Delta = mean over resolved signals of (gross R minus the benchmark expectation e_i), tested by the null-centred paired circular moving-block bootstrap of CSC 1.1.0 "
                       f"(pooled calendar-day axis; primary block length L = {L} calendar days from L = max(5, ceil(1.4 x H)); sensitivity 1, 2, 3, 5, 10, 20, {L}, {2 * L}, {3 * L}; 10,000 resamples; seed 20261206), "
                       "on the Stage 1-3 window 2021-12-05..2026-06-04 with complete trade horizons inside the window. Holm-adjusted across the Stage 1 family of 8 primary comparisons. Also reported: percentile 95% interval, variance-ratio ESS, "
                       "Benjamini-Hochberg q (descriptive), Monte Carlo error of the benchmark, PASS_FRAGILE flag, outcome and benchmark coverage and the missingness sensitivity.")
    n["minimum_sample"] = (s["minimum_sample"] + " The effective warm-up is one day longer than the longest lookback (clarification C-3). Outcome coverage and benchmark coverage must each be at least 0.95 (INCONCLUSIVE_MISSINGNESS otherwise). "
                           "Trading-day validity follows CSC 1.1.0 daily_bar_validity: windows containing an INVALID_DATA_LOSS day yield no signal.")
    n["entry_eligibility"] = (s["entry_eligibility"].replace("else missed_entry", "else MISSED_ENTRY only with affirmative closure evidence, otherwise UNRESOLVED_ENTRY_GAP")
                              if "else missed_entry" in s["entry_eligibility"] else s["entry_eligibility"] + " A missing entry bar is MISSED_ENTRY only with affirmative closure evidence, otherwise UNRESOLVED_ENTRY_GAP (CSC 1.1.0).")
    n["holding_and_exit"] = s["holding_and_exit"] + " A closure-delayed exit requires affirmative closure evidence for every expected hour to the first real open (CSC 1.1.0); otherwise the outcome is unresolved."
    if sid in ("SS-1", "SS-2"):
        n["holding_and_exit"] += " London/New York daylight-saving mismatch weeks: trades are flagged and reported with and without them" + (
            " (the SS-2 exit then falls at the open of the 16:00 New York bar)." if sid == "SS-2" else ".")
    n["risk_normalisation"] = s["risk_normalisation"] + " The nominal D is anchored at the entry mid; executable entry-to-stop is D + s/2; spread is charged once (CSC 1.1.0 risk_normalisation)."
    n["expected_costs"] = s["expected_costs"] + " Primary assumptions: slippage 0.5 x spread per fill; financing = policy-rate differential + 1% p.a., adverse; all modelled (evidence grade MODELLED_*), never presented as observed."
    if sid == "RS-1":
        n["primary_benchmark"] = "E_cross_section: same decision date, K = 100 draws of one of the other six USD pairs with the same USD-relative orientation as the leg (clarification C-2, requires management confirmation); the literal pair-sign reading is descriptive only."
    if sid == "SS-1":
        n["primary_benchmark"] = s["primary_benchmark"] + " The set is evaluated from actual instants and has 9 admissible windows in normal and mismatch weeks."
    n["references"] = [REFERENCES[k]["citation"] for k in SPEC_REFS[sid]] or s["references"]
    n["references_note"] = ("Verified against bibliographic and abstract records (not full texts). The evidence is family-level, not evidence for this exact specification, which is untested. " + (
        "No literature is relied upon for this rule." if not SPEC_REFS[sid] else ""))
    n["references_verification"] = [REFERENCES[k] for k in SPEC_REFS[sid]] or [{"citation": s["references"][0], "verified": "n/a", "evidence_type": "none relied upon", "caveat": "No literature is cited as support."}]
    n["feasibility"] = feasibility(sid)
    for key in ("hypothesis", "signal", "parameters", "sensitivity", "family", "name", "id", "primary_metric"):
        assert n[key] == s[key], (sid, key)
    return n


def main() -> None:
    common = build_common()
    (SPEC_DIR / f"csc_v{NEW}.json").write_text(sr.canonical_text(common))
    for sid in FILES:
        spec = build_spec(sid, common)
        (SPEC_DIR / f"{FILES[sid]}_v{NEW}.json").write_text(sr.canonical_text(spec))
    print("wrote CSC and 8 specifications at", NEW)


if __name__ == "__main__":
    main()
