"""WP36: builds r02_specification_v3_draft.json from the preserved V2 draft with the management D1/D2 reconciliations of 2026-12-06 (no data access)."""
import json, hashlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
P = ROOT / "alpha_phase0a" / "portfolio_lab"
v2 = json.loads((P / "r02_specification_v2_draft.json").read_text())
v2_hash = hashlib.sha256((P / "r02_specification_v2_draft.json").read_bytes()).hexdigest()
s = json.loads(json.dumps(v2))
s["spec_id"] = "R02-DRAFT-3"
s["supersedes"] = f"R02-DRAFT-2 (r02_specification_v2_draft.json, sha256 {v2_hash}); R02-DRAFT-1 sha256 7fe004227dcd3f22349d9a46523d06799f39ca14746c76488da59dd0269cb79e; both preserved unchanged"
s["status"] = "DRAFT_NOT_FROZEN_AWAITING_ENGINEERING_ACCEPTANCE_AND_CODEX_RECONCILIATION"
s["created"] = "2026-12-06"
s["management_decisions_applied"] = {
    "D1_principles": "V2 research principles approved; C1-C6 retained; two registered variants (V1_MA10, V2_SIGN12)",
    "approved_parameters": {"concentration_exclusion_drawdown_reduction_floor": 0.15, "exposure_dominance_diagnostic_flag": 0.50, "RE1_to_RE6": "approved as proposed",
                            "cost_scenarios": "5bp one-way spread and 10bp annual fund charge are EXPLICITLY HYPOTHETICAL scenarios, not verified executable costs"},
    "multiplicity": "combined four-test Holm family is the primary advancement family; separate Holm families are diagnostic only; lower-tail treatment reconciled below",
    "episodes": "confirmed (NBER peak-to-trough for two; calendar year for 2022)",
    "execution": "idealised same-close execution is distinguished from an executable strategy and is not described as a performance bound",
    "no_historical_execution_authorised": True, "no_acquisition_before_engineering_acceptance": True}
s["segments"][0]["name"] = "E"
s["segments"][0]["start"] = "first month with all series (2001-08 on the cash series; equity route A or B may start earlier)"
s["segments"][0]["note"] = "E is shortened by the cash series start (H.15 1-month CMT from mid-2001 [B, verify at acquisition]); descriptive only"
s["cost_model"]["scenario_values_to_approve"] = {"status": "HYPOTHETICAL SCENARIO (approved as scenario, not as executable cost)", "half_spread_bps_one_way": {"US_EQUITY_TR": 5, "US_10Y_GOV_TR": 5},
    "ter_bps_per_year": {"US_EQUITY_TR": 10, "US_10Y_GOV_TR": 10},
    "equity_fund_charge_note": "if the equity series is an ETF total-return series (route B) the fund's own expense ratio is already embedded in the returns; the explicit equity fee is then set to 0 and the embedded charge is reported, so that the charge is not double counted. The constructed Treasury sleeve embeds no charge, so its 10bp scenario is applied explicitly."}
s["execution_regimes"] = {
    "REGIME_I_idealised": {"definition": "signal formed from the month-end value is traded at the same month-end close (lag 0, literature convention)",
                           "status": "IDEALISED AND NOT EXECUTABLE (the close is not known before it prints). It is not a performance bound: an executable implementation can do better or worse for any given sample. Results must be labelled idealised.",},
    "REGIME_X_conservative_proxy": {"definition": "one-month delay stress: signal at month-end t traded at month-end t+1", "status": "stress test of timing sensitivity, not an estimate of executable performance"},
    "executable_next_session": "requires daily total-return data with a registered execution price definition; not authorised; separate approval",
    "point_in_time": "every series carries known_from_days_after_month_end; vendor-revised files are used and the absence of revision history is stated"}
s["multiplicity"] = {
    "primary_advancement_family": {"id": "FAM_ADV4", "tests": ["NI_V1", "NI_V2", "SUP_V1", "SUP_V2"],
        "definitions": {"NI_Vk": "H0: annualised net excess of variant k over matched passive <= -1pp", "SUP_Vk": "H0: annualised net excess of variant k over matched passive <= 0"},
        "method": "Holm step-down over all four tests", "alpha": 0.10,
        "use": "C3 passes for variant k iff NI_Vk is rejected in FAM_ADV4; RE2 passes for variant k iff SUP_Vk is rejected in FAM_ADV4"},
    "diagnostic_families_not_decisive": {"NI_over_variants": ["NI_V1", "NI_V2"], "SUP_over_variants": ["SUP_V1", "SUP_V2"], "lower_tail_harm": ["LT_NI_V1", "LT_NI_V2", "LT_SUP_V1", "LT_SUP_V2"],
        "note": "each reported with its own Holm adjustment; they cannot change a classification"},
    "lower_tail_reconciliation": {"treatment": "lower-tail tests (H0: excess >= -1pp, or >= threshold of the objective) are diagnostic only and have no decision role",
        "reason": "rejection of a lower-tail null at any alpha < 0.5 requires the point estimate to lie below the threshold, which already fails criterion C2 (excess >= -1pp) or RE1 (excess >= +1pp); including them in the decision adds no classification information and consumes alpha",
        "DO_NOT_ADVANCE": "determined only by point-estimate failures (C1, C2 or C4; or RE1, RE3 or RE6 for the return-enhancement objective)"},
    "power_consequence": "see ALPHA_R02_POWER_TABLE_V3.csv: at zero true excess P(C3) falls from 0.35 (unadjusted) to 0.16 (four-test Holm); at +1pp from 0.69 to 0.45; INCONCLUSIVE is the expected outcome unless the true excess is about +2pp"}
s["classification"] = {
    "ADVANCE_DRAWDOWN": "C1-C6 all pass (C3 by FAM_ADV4)",
    "DO_NOT_ADVANCE_DRAWDOWN": "C1, C2 or C4 fails at the point estimate",
    "INCONCLUSIVE_DRAWDOWN": "C1, C2, C4 pass and C3, C5 or C6 fails",
    "ADVANCE_RE": "RE1-RE6 all pass (RE2 by FAM_ADV4)", "DO_NOT_ADVANCE_RE": "RE1, RE3 or RE6 fails at the point estimate", "INCONCLUSIVE_RE": "otherwise",
    "meaning": "ADVANCE is permission to proceed to economic feasibility and independent validation; it is not commercial qualification, does not satisfy trade-based requirements, and must be reported with its execution regime",
    "after_INCONCLUSIVE": "no threshold change; no repetition of the experiment on the same segment; Z only on explicit management release"}
s["concentration_episodes"] = {
    "rule": "boundaries fixed by calendar and official chronology, not by observing drawdowns; inclusive months; signals use full history; episode months are removed from the evaluated series and the remaining months are concatenated (artificial path: stated limitation)",
    "GFC": {"start": "2007-12", "end": "2009-06", "basis": "NBER peak (December 2007) to trough (June 2009), inclusive peak-to-trough stress window", "confirmed_by_management": True},
    "COVID": {"start": "2020-02", "end": "2020-04", "basis": "NBER peak (February 2020) to trough (April 2020), inclusive", "confirmed_by_management": True},
    "RATES_2022": {"start": "2022-01", "end": "2022-12", "basis": "calendar-defined market stress period (not an NBER chronology)", "confirmed_by_management": True},
    "floor": 0.15, "leave_one_asset_class_out": "not applicable in P_US; reported descriptively as overlay-on-equity-only and overlay-on-bond-only"}
s["exposure_dominance_flag"] = {"threshold": 0.50, "status": "APPROVED diagnostic flag (not a criterion)"}
s["cash_and_treasury_construction"] = {
    "document": "ALPHA_R02_CASH_AND_TREASURY_RETURN_CONSTRUCTION.md", "test_vectors": "ALPHA_R02_BOND_CONSTRUCTION_TEST_VECTORS.csv",
    "cash": {"source": "H.15 one-month Treasury constant maturity, month-end observation", "return_for_month_m": "y_{m-1} * D_m / 365, where y_{m-1} is the yield observed at the previous month-end observation date and D_m the actual calendar days between the two observation dates",
             "look_ahead": "none: the return earned over month m is fixed by the yield known at the start of month m",
             "basis_check": "bond-equivalent (365-day) basis to be confirmed in the official methodology text at acquisition; a 365/360 basis error changes annual cash by about 1.4% of the rate and is covered by tolerance V-C1"},
    "treasury": {"source": "H.15 ten-year Treasury constant maturity, month-end observation", "construction": "10-year par bond bought at par at the previous month-end with coupon equal to that month-end yield, valued at the current month-end at the current ten-year yield with 9 years 11 months remaining, semiannual compounding, dirty price including accrued coupon; return = dirty price - 1",
                 "labelled": "CONSTRUCTED_TOTAL_RETURN", "known_limitations": ["roll-down along the curve ignored (ten-year yield used for a 9y11m bond)", "CMT is a fitted par curve, not a traded index", "last business day observation dates, not calendar month-end", "no financing or transaction cost beyond the cost scenario"]},
    "validation": {
        "V-1_implementation": "independent implementation reproduces the test vectors to 1e-10",
        "V-2_data_sanity": "yields between 0% and 20%; observation dates are business days within the last 5 days of each month; no gap larger than 5 business days; |constructed monthly return| above 12% triggers review, not automatic exclusion",
        "V-3_independent_actual_return_reference": {"reference": "iShares 7-10 Year Treasury Bond ETF (IEF) split+dividend adjusted daily total return, months 2002-08 to 2022-12 only (Z sealed)",
            "regression": "r_IEF = a + b * r_constructed + e, monthly",
            "pass_all_of": {"b_range": [0.70, 1.10], "R2_min": 0.90, "abs_annualised_intercept_pp_max": 1.0, "residual_sd_pct_per_month_max": 0.50, "sign_agreement_when_abs_constructed_above_1pct": "all months"},
            "rationale_for_ranges": "IEF is a 7-10 year index with lower duration than a ten-year par bond (about 7.5 versus 8.1 [B]) and a 0.15% expense ratio [B]; ranges are derived from this arithmetic and fixed before any data are read [A]",
            "on_failure": "stop; do not recalibrate the tolerances, do not substitute another series without a new management-approved specification"},
        "V-4_supplementary": "annual consistency with the Damodaran historical T-bond return (usage rules verified; acknowledgement requested); no pass/fail role because the construction may share the yield-based approach",
        "V-C1_cash": "compounded annual constructed cash return within 0.25pp of the arithmetic mean of the twelve month-start yields; monthly cash return between 0 and 1%",
        "V-E1_equity": "monthly returns reconstruct from the adjusted daily series within 1e-6; derived annual dividend yield between 1.0% and 3.5%; supplementary annual comparison with Damodaran S&P 500 total return within 0.6pp"},
    "stop_rule": "an unvalidated or failing bond-return series is never substituted; R02 does not execute"}
s["data_sources"] = {
    "US_EQUITY_TR": {"route_A_French_Mkt-RF_plus_RF": "NOT RELIED ON: the page carries a copyright notice and no licence; management will not request clarification; use only if public terms granting the use are later found",
                     "route_B_SPY_adjusted_daily_FirstRate": "RECOMMENDED CANDIDATE: split+dividend adjusted daily series from the SPY intraday dataset (licence terms verified in ALPHA_R02_LICENCE_ASSESSMENT_V2.md); starts 2000-01-03; the same purchase serves R20"},
    "US_10Y_YIELD_and_1M_YIELD": "Federal Reserve Board H.15 Data Download Program (public domain, cite the Board); FRED copy not used (FRED terms prohibit storing or caching content and require an API key)",
    "bond_validation": "IEF daily total return (FirstRate); optional Damodaran annual file for supplementary checks"}
s["approvals_required_before_execution"] = [
    "engineering acceptance of E1-E12 and the minimum acquisition-control foundations (independent verification report)",
    "final specification reconciliation with Codex (hash recorded)",
    "named acquisition manifest V2 with immutable file identities and series-level permission confirmation", "release of Z in writing only after P is decided"]
s["amendments_V3_vs_V2"] = ["B1 approved parameters", "B2 combined four-test Holm primary family and explicit lower-tail treatment", "B3 episodes confirmed", "B4 idealised execution wording", "B5 cash convention", "B6 Treasury construction and validation tolerances", "B7 equity source routes", "B8 hypothetical cost labelling and double-counting rule", "B9 acquisition gating"]
out = P / "r02_specification_v3_draft.json"
out.write_text(json.dumps(s, indent=1, ensure_ascii=False) + "\n")
print(hashlib.sha256(out.read_bytes()).hexdigest())
