"""Stage 1 reporting functions (power/MDE, reconciled missingness scenarios, return distribution, cost scenarios, frequency, duration)
and the window-restricted real-data loader (exercised on SYNTHETIC Parquet files in a temporary directory)."""
import math

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from alpha_phase0a.lab import boundaries as bd, real_data as rd, stage1, stage1_report as rep


# ---- normal quantiles, power, MDE -------------------------------------------------------------------------------------------------------
def test_normal_quantiles_match_known_values():
    assert rep.norm_ppf(0.975) == pytest.approx(1.959963984540054, abs=1e-9)
    assert rep.norm_ppf(0.8) == pytest.approx(0.8416212335729143, abs=1e-9)
    assert rep.norm_ppf(1 - 0.05 / 16) == pytest.approx(2.7344, abs=1e-3)           # alpha/8 two-sided -> z_{1 - 0.003125}
    assert rep.norm_cdf(rep.norm_ppf(0.123)) == pytest.approx(0.123, abs=1e-12)


def test_mde_and_power_are_consistent():
    se = 0.08
    m = rep.mde(se, 0.05)
    assert m == pytest.approx((1.959963984540054 + 0.8416212335729143) * se)
    assert rep.power_at(m, se, 0.05) == pytest.approx(0.80, abs=2e-4)               # tiny opposite-tail term
    assert rep.power_at(0.0, se, 0.05) == pytest.approx(0.05, abs=1e-9)              # size at the null
    assert rep.mde(se, 0.05 / 8) > m                                                 # stricter level -> larger MDE
    assert math.isnan(rep.mde(float("nan"), 0.05)) and math.isnan(rep.mde(0.0, 0.05))
    blk = rep.power_block(se, 0.03)
    assert blk["power_at_cost_holm_strictest"] < blk["power_at_cost_unadjusted"] < 1


def test_absence_wording_never_claims_no_edge():
    assert rep.absence_evidence(-0.05, 0.02, 0.03) == "EXCLUDES_EFFECT_ABOVE_COST"
    assert rep.absence_evidence(-0.05, 0.08, 0.03) == "NOT_ESTABLISHED_DOES_NOT_EXCLUDE_EFFECT_ABOVE_COST"
    assert rep.absence_evidence(float("nan"), float("nan"), 0.03) == "NOT_ASSESSABLE"


# ---- missingness reconciliation ----------------------------------------------------------------------------------------------------------
def _row(cat, d=None, pair="EURUSD", r=0.1, label="2022-03-01"):
    return {"category": cat, "d": d, "pair": pair, "gross_r": r, "risk_unit": 0.01, "label": label}


def test_missingness_reconciles_every_accepted_signal_and_labels_scenarios():
    rows = [_row("RESOLVED", 0.5), _row("RESOLVED", -0.1), _row("RESOLVED", None), _row("UNRESOLVED_EXIT_GAP"), _row("UNRESOLVED_ENTRY_GAP"),
            _row("UNRESOLVED_EXIT_NO_BAR"), _row("MISSED_ENTRY"), _row("EXCLUDED_BOUNDARY")]
    m = rep.missingness(rows)
    assert m["accepted"] == 8 and m["with_d"] == 2 and m["resolved_no_benchmark"] == 1 and m["unresolved"] == 3 and m["missed_entry"] == 1 and m["excluded_boundary"] == 1
    assert m["missing_population"] == 4                                      # unresolved + resolved without a benchmark; missed entry / boundary are not in it
    assert m["observed_mean_d"] == pytest.approx(0.2)
    assert m["scenario_minus1R_mean_d"] == pytest.approx((0.4 - 4) / 6) and m["scenario_plus1R_mean_d"] == pytest.approx((0.4 + 4) / 6)
    assert m["tipping_mean_d"] == pytest.approx(-0.4 / 4)
    assert "scenarios" in m["note"] and "bound" in m["note"]
    with pytest.raises(ValueError):
        rep.missingness([_row("SOMETHING_ELSE")])


def test_missingness_with_no_missing_population_is_the_observed_mean():
    m = rep.missingness([_row("RESOLVED", 0.2), _row("RESOLVED", 0.4)])
    assert m["scenario_minus1R_mean_d"] == m["scenario_plus1R_mean_d"] == pytest.approx(0.3) and math.isnan(m["tipping_mean_d"])


# ---- distribution -------------------------------------------------------------------------------------------------------------------------
def test_return_distribution_hand_values():
    d = rep.return_distribution([1.0, -0.5, 2.0, -1.0, 0.0, float("nan")])
    assert d["n"] == 5 and d["mean"] == pytest.approx(0.30) and d["median"] == 0.0
    assert d["accuracy"] == pytest.approx(2 / 5) and d["share_zero"] == pytest.approx(1 / 5)
    assert d["mean_favourable"] == pytest.approx(1.5) and d["mean_adverse"] == pytest.approx(-0.75) and d["payoff_ratio"] == pytest.approx(2.0)
    assert math.isnan(rep.return_distribution([])["mean"])


# ---- costs: complete finite inputs are mandatory -------------------------------------------------------------------------------------------
def test_cost_scenarios_hand_values_and_breakeven():
    rows = [_row("RESOLVED", r=0.5), _row("RESOLVED", r=0.1, pair="USDJPY"), _row("UNRESOLVED_EXIT_GAP", pair="GBPUSD")]
    sp = {"EURUSD": 0.0002, "USDJPY": 0.02}
    c = rep.cost_scenarios(rows, sp)                                         # D = 0.01 for every row
    assert c["gross_mean_R"] == pytest.approx(0.3)
    assert c["cost_R_1x"] == pytest.approx((0.02 + 2.0) / 2) and c["cost_R_0.5x"] == pytest.approx(c["cost_R_1x"] / 2) and c["cost_R_2x"] == pytest.approx(c["cost_R_1x"] * 2)
    assert c["net_mean_R_1x"] == pytest.approx(0.3 - 1.01) and c["breakeven_multiple_of_1x"] == pytest.approx(0.3 / 1.01)


@pytest.mark.parametrize("bad", [None, float("nan"), float("inf"), 0.0, -0.1, "0.001"])
def test_missing_or_non_finite_cost_input_is_an_error_not_a_bypass(bad):
    rows = [_row("RESOLVED", r=0.5), _row("RESOLVED", r=0.1, pair="USDJPY")]
    sp = {"EURUSD": 0.0002, "USDJPY": bad}
    assert rep.complete_cost_inputs(sp, ["EURUSD", "USDJPY"]) == ["USDJPY"]
    with pytest.raises(rep.MissingCostInputs):
        rep.cost_scenarios(rows, sp)
    with pytest.raises(rep.MissingCostInputs):
        rep.cost_scenarios(rows, {"EURUSD": 0.0002})                         # pair absent altogether


def test_unresolved_only_pairs_do_not_require_a_cost():
    rows = [_row("RESOLVED", r=0.5), _row("UNRESOLVED_EXIT_GAP", pair="GBPUSD")]
    assert rep.cost_scenarios(rows, {"EURUSD": 0.0001})["cost_R_1x"] == pytest.approx(0.01)


def test_label_refuses_to_run_the_economic_screen_without_a_cost():
    r = stage1.HypothesisResult("X", {}, {"outcome_coverage": 1.0, "benchmark_coverage": 1.0}, {"n": 300, "ess": 200.0, "mean": 0.2, "status": "OK"},
                                [], 0.2, float("nan"), 0.2, {}, {}, p_holm=0.001)
    with pytest.raises(rep.MissingCostInputs):
        stage1.label_hypothesis(r, stage1.Stage1Config())
    assert stage1.label_hypothesis(r, stage1.Stage1Config(require_complete_costs=False)) == "PASS"


# ---- frequency and duration --------------------------------------------------------------------------------------------------------------
def test_frequency_and_duration_hand_values():
    rows = [_row("RESOLVED", label="2022-03-01")] * 6 + [_row("RESOLVED", label="2023-03-01")] * 3 + [_row("MISSED_ENTRY", label="2023-04-01")]
    f = rep.signal_frequency(rows, "2022-01-01", "2024-01-01")
    assert f["window_years"] == pytest.approx(730 / 365.25) and f["accepted_by_year"] == {2022: 6, 2023: 4}
    assert f["resolved_per_year"] == pytest.approx(9 / (730 / 365.25))
    d = rep.qualification_duration(50.0, 2.0)
    assert d["years_de_1"] == pytest.approx(10.0) and d["years_de_measured"] == pytest.approx(20.0) and d["years_de_2x"] == pytest.approx(40.0)
    assert rep.qualification_duration(50.0, 0.7)["design_effect_used"] == 1.0         # DE floored at 1
    assert math.isnan(rep.qualification_duration(0.0, 1.5)["years_de_1"])


# ---- loader: window-restricted read on synthetic parquet --------------------------------------------------------------------------------------
def _write_month(root, pair, month, start, end):
    idx = pd.date_range(start, end, freq="1h", tz="UTC", inclusive="left")
    df = pd.DataFrame({"open": np.linspace(1, 2, len(idx)), "high": 2.0, "low": 0.5, "close": 1.5, "volume": 1}, index=pd.Index(idx, name="time"))
    d = root / pair / "H1"
    d.mkdir(parents=True, exist_ok=True)
    df.to_parquet(d / f"{month}.parquet")


def test_loader_never_materialises_rows_at_or_after_the_window_end(tmp_path):
    w = bd.SampleWindow(pd.Timestamp("2022-01-01", tz="UTC"), pd.Timestamp("2022-02-03", tz="UTC"))
    _write_month(tmp_path, "EURUSD", "2021-12", "2021-12-20", "2022-01-01")          # entirely before the window: contributes nothing
    _write_month(tmp_path, "EURUSD", "2022-01", "2022-01-01", "2022-02-01")
    _write_month(tmp_path, "EURUSD", "2022-02", "2022-02-01", "2022-03-01")          # straddles the end
    _write_month(tmp_path, "EURUSD", "2022-03", "2022-03-01", "2022-04-01")          # wholly after the end: never opened
    df = rd.load_pair("EURUSD", w, tmp_path)
    assert df.index.min() == w.start and df.index.max() == pd.Timestamp("2022-02-02 23:00", tz="UTC") and df.index.is_monotonic_increasing and df.index.is_unique
    assert len(df) == 33 * 24 and list(df.columns) == ["open", "high", "low", "close"]


def test_loader_fingerprint_is_deterministic_and_sensitive(tmp_path):
    w = bd.SampleWindow(pd.Timestamp("2022-01-01", tz="UTC"), pd.Timestamp("2022-01-10", tz="UTC"))
    _write_month(tmp_path, "EURUSD", "2022-01", "2022-01-01", "2022-02-01")
    a, b = rd.fingerprint(rd.load_pair("EURUSD", w, tmp_path)), rd.fingerprint(rd.load_pair("EURUSD", w, tmp_path))
    assert a == b and a["rows"] == 9 * 24
    df = rd.load_pair("EURUSD", w, tmp_path)
    df.iloc[3, 0] += 1e-9
    assert rd.fingerprint(df)["sha256_canonical"] != a["sha256_canonical"]


def test_loader_rejects_a_pair_with_no_in_window_data_and_non_hour_aligned_bars(tmp_path):
    w = bd.SampleWindow(pd.Timestamp("2022-01-01", tz="UTC"), pd.Timestamp("2022-01-10", tz="UTC"))
    with pytest.raises(FileNotFoundError):
        rd.load_pair("EURUSD", w, tmp_path)
    idx = pd.DatetimeIndex(["2022-01-01 00:30"], tz="UTC")
    (tmp_path / "EURUSD" / "H1").mkdir(parents=True)
    pd.DataFrame({"open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "volume": 1}, index=pd.Index(idx, name="time")).to_parquet(tmp_path / "EURUSD" / "H1" / "2022-01.parquet")
    with pytest.raises(AssertionError):
        rd.load_pair("EURUSD", w, tmp_path)


def test_months_covering_the_window_stop_at_the_month_of_the_last_included_instant():
    assert list(rd._months(pd.Timestamp("2021-12-05", tz="UTC"), pd.Timestamp("2026-06-05", tz="UTC")))[-1] == "2026-06"
    assert list(rd._months(pd.Timestamp("2022-01-01", tz="UTC"), pd.Timestamp("2022-02-01", tz="UTC"))) == ["2022-01"]      # end is exclusive
