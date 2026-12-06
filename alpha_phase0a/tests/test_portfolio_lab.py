"""Synthetic-fixture validation of the R02 portfolio research capability. No market data is used anywhere in this file."""
import math

import numpy as np
import pandas as pd
import pytest

from alpha_phase0a.portfolio_lab import fixtures, inference, metrics, power, rules, study
from alpha_phase0a.portfolio_lab.attribution import decompose
from alpha_phase0a.portfolio_lab.segments import Segment, SegmentAccessError, SegmentGuard, SegmentPlan
from alpha_phase0a.portfolio_lab.series import (LicenceEntry, LicenceLedger, PriceReturnSubstitutionError, Series, SeriesValidationError,
                                                require_total_return, to_base_currency, validate)
from alpha_phase0a.portfolio_lab.simulator import CostModel, simulate

COST = CostModel({"EQ": 5.0}, {"EQ": 10.0})
ONE = pd.Series({"EQ": 1.0})


def _plan():
    return SegmentPlan((Segment("lit", "2000-01", "2004-12", "LITERATURE_EXPOSED"), Segment("dev", "2005-01", "2009-12", "POST_PUBLICATION_DEVELOPMENT"),
                        Segment("res", "2010-01", "2014-12", "RESERVED_FINAL")))


# ---- segments / guard
def test_guard_blocks_unauthorised_and_requires_hash():
    with pytest.raises(SegmentAccessError):
        SegmentGuard(_plan(), "")
    g = SegmentGuard(_plan(), "abc")
    df = pd.DataFrame({"x": 1.0}, index=pd.period_range("2003-01", "2006-12", freq="M"))
    with pytest.raises(SegmentAccessError):
        g.assert_no_unauthorised(df)
    with pytest.raises(SegmentAccessError):
        g.authorise("dev", "wrong")
    g.authorise("dev", "abc")
    out, withheld = g.read(df)
    assert withheld == len([p for p in df.index if p.year <= 2004]) and out.index.min() == pd.Period("2005-01")


def test_reserved_segment_is_read_once_and_needs_confirmation():
    g = SegmentGuard(_plan(), "h")
    with pytest.raises(SegmentAccessError):
        g.authorise("res", "h")
    g.authorise("res", "h", confirm_once=True)
    with pytest.raises(SegmentAccessError):
        g.authorise("res", "h", confirm_once=True)


def test_overlapping_segments_rejected():
    with pytest.raises(ValueError):
        SegmentPlan((Segment("a", "2000-01", "2005-12", "LITERATURE_EXPOSED"), Segment("b", "2005-12", "2008-12", "CONFIRMATORY")))


def test_run_study_refuses_without_authorisation():
    a, c, _ = fixtures.regime_assets(200, 1, start="2005-01")
    g = SegmentGuard(_plan(), "h")
    with pytest.raises(SegmentAccessError):
        study.run_study(g, "bad", "dev", a, c, ONE, ONE, COST, "V1_MA10", B=50)
    r = study.run_study(g, "h", "dev", a, c, ONE, ONE, COST, "V1_MA10", B=50)
    assert r["months"] > 100


# ---- series / licence / total return
def _ledger():
    L = LicenceLedger()
    L.add(LicenceEntry("L1", "synthetic", "n/a", "test fixture", "2026-12-06", "0" * 64, True, False))
    return L


def test_price_return_substitution_blocked_and_validation():
    idx = fixtures.month_index(24)
    s = Series("EQ", "PRICE_RETURN", "GBP", pd.Series(0.01, index=idx), "L1")
    with pytest.raises(PriceReturnSubstitutionError):
        require_total_return(s)
    ok = Series("EQ", "TOTAL_RETURN", "GBP", pd.Series(0.01, index=idx), "L1")
    validate(ok, _ledger())
    with pytest.raises(SeriesValidationError):
        validate(Series("EQ", "TOTAL_RETURN", "GBP", pd.Series(0.01, index=idx), "MISSING"), _ledger())
    gap = pd.Series(0.01, index=idx.delete(5))
    with pytest.raises(SeriesValidationError):
        validate(Series("EQ", "TOTAL_RETURN", "GBP", gap, "L1"), _ledger())
    with pytest.raises(SeriesValidationError):
        LicenceLedger().add(LicenceEntry("L2", "", "u", "t", "d", "h", True, False))


def test_currency_conversion_compounds():
    idx = fixtures.month_index(3)
    out = to_base_currency(pd.Series(0.10, index=idx), pd.Series(-0.05, index=idx))
    assert np.allclose(out, 1.10 * 0.95 - 1)


# ---- rules
def test_ma_signal_handcrafted_and_warmup():
    r = fixtures.handcrafted_up_then_down()
    s = rules.ma_signal(r, 10)
    assert s.iloc[:9].isna().all() and s.iloc[9] == 1.0           # rising index is above its mean once the window exists
    assert s.iloc[-1] == 0.0                                       # after a long decline the index is below its 10-month mean


def test_sign_signal_uses_cash_comparison():
    idx = fixtures.month_index(20)
    asset = pd.Series(0.001, index=idx)                            # ~1.2% a year
    assert rules.sign_signal(asset, pd.Series(0.0005, index=idx), 12).iloc[-1] == 1.0
    assert rules.sign_signal(asset, pd.Series(0.002, index=idx), 12).iloc[-1] == 0.0
    assert rules.sign_signal(asset, pd.Series(0.0005, index=idx), 12).iloc[:11].isna().all()


def test_signals_are_point_in_time():
    """Future-perturbation invariance: changing returns after t must not change any signal at or before t."""
    a, c, _ = fixtures.regime_assets(120, 5)
    t = 80
    a2 = a.copy()
    a2.iloc[t + 1:] = np.random.default_rng(0).normal(0, 0.1, size=(len(a) - t - 1, 1))
    for v in ("V1_MA10", "V2_SIGN12"):
        s1, s2 = rules.variant_signals(a, c, v), rules.variant_signals(a2, c, v)
        pd.testing.assert_frame_equal(s1.iloc[: t + 1], s2.iloc[: t + 1])
    with pytest.raises(ValueError):
        rules.variant_signals(a, c, "V3_TUNED")


# ---- simulator identities
def test_always_invested_overlay_equals_passive():
    a, c, _ = fixtures.regime_assets(60, 2)
    ones = pd.DataFrame(1.0, index=a.index, columns=["EQ"])
    ov = simulate(a, c, ONE, COST, signals=ones)
    ps = simulate(a, c, ONE, COST, start=ov.net.index[0])
    assert np.allclose(ov.net, ps.net)


def test_passive_without_costs_is_gross_asset_return():
    a, c, _ = fixtures.regime_assets(60, 2)
    ps = simulate(a, c, ONE, CostModel({}, {}))
    assert np.allclose(ps.net, a["EQ"])


def test_cost_equals_turnover_times_spread_and_doubles():
    a, c, _ = fixtures.regime_assets(120, 3)
    sig = rules.variant_signals(a, c, "V1_MA10")
    r1, r2 = simulate(a, c, ONE, COST, signals=sig), simulate(a, c, ONE, COST.scaled(2.0), signals=sig)
    assert np.allclose(r1.costs, r1.turnover * 5.0 / 1e4)
    assert np.allclose(r2.costs, 2 * r1.costs) and np.allclose(r2.fees, r1.fees)       # TER is not doubled
    assert r1.turnover.sum() > 0


def test_lag_shifts_exposure_by_one_month():
    a, c, _ = fixtures.regime_assets(120, 3)
    sig = rules.variant_signals(a, c, "V1_MA10")
    r0, r1 = simulate(a, c, ONE, COST, signals=sig), simulate(a, c, ONE, COST, signals=sig, lag_months=1)
    common = r1.exposure.index
    assert np.allclose(r1.exposure.loc[common].values[1:], r0.exposure.loc[common].values[:-1])


def test_nan_signal_in_window_raises_and_warmup_excluded():
    a, c, _ = fixtures.regime_assets(60, 2)
    sig = rules.variant_signals(a, c, "V1_MA10")
    with pytest.raises(ValueError):
        simulate(a, c, ONE, COST, signals=sig, start=a.index[0])
    assert simulate(a, c, ONE, COST, signals=sig).net.index[0] == a.index[10]


def test_cash_leg_earns_cash_return_when_out():
    idx = fixtures.month_index(30)
    a = pd.DataFrame({"EQ": -0.02}, index=idx)
    c = pd.Series(0.004, index=idx)
    sig = pd.DataFrame(0.0, index=idx, columns=["EQ"])
    r = simulate(a, c, ONE, CostModel({}, {}), signals=sig)
    assert np.allclose(r.net, 0.004) and np.allclose(r.exposure, 0.0)


# ---- attribution and metrics
def test_attribution_sums_exactly():
    a, c = fixtures.iid_assets(240, {"EQ": 0.07, "BD": 0.03}, {"EQ": 0.16, "BD": 0.05}, 7, corr=0.1)
    strat = pd.Series({"EQ": 0.5, "BD": 0.5})
    ref = pd.Series({"EQ": 0.6, "BD": 0.4})
    cost = CostModel({"EQ": 5.0, "BD": 3.0}, {"EQ": 10.0, "BD": 8.0})
    sig = rules.variant_signals(a, c, "V1_MA10")
    ov = simulate(a, c, strat, cost, signals=sig)
    m = simulate(a, c, strat, cost, start=ov.net.index[0])
    rf = simulate(a, c, ref, cost, start=ov.net.index[0])
    d = decompose(ov, m, rf, c)
    assert abs(d["allocation_effect"] + d["market_exposure_effect"] + d["active_timing_effect"] - d["total_vs_reference"]) < 1e-12
    assert 0.0 < d["avg_invested_fraction"] < 1.0


def test_metrics_known_values():
    r = pd.Series([0.10, -0.50, 0.0, 1.0], index=fixtures.month_index(4))
    assert math.isclose(metrics.max_drawdown(r), 0.5)
    flat = pd.Series(0.01, index=fixtures.month_index(24))
    assert math.isclose(metrics.max_drawdown(flat), 0.0, abs_tol=1e-12)
    assert math.isclose(metrics.ann_return(flat), 1.01 ** 12 - 1, rel_tol=1e-9)


def test_sharpe_and_information_ratio_are_distinct_statistics():
    a, c = fixtures.iid_assets(240, {"EQ": 0.07}, {"EQ": 0.16}, 4)
    r = a["EQ"]
    bench = r * 0.5 + 0.5 * pd.Series(np.random.default_rng(5).normal(0.004, 0.03, len(r)), index=r.index)   # independent benchmark
    assert not math.isclose(metrics.sharpe(r, c), metrics.info_ratio(r, bench))


# ---- inference
def test_excess_test_detects_known_shift_and_is_deterministic():
    rng = np.random.default_rng(1)
    idx = fixtures.month_index(360)
    m = pd.Series(rng.normal(0.005, 0.04, 360), index=idx)
    o = m + 0.02 / 12 + rng.normal(0, 0.002, 360)                    # true excess 2% a year, tiny noise
    r1 = inference.excess_return_test(o, m, B=500, seed=9)
    r2 = inference.excess_return_test(o, m, B=500, seed=9)
    assert r1 == r2 and abs(r1["excess_ann"] - 0.02) < 0.005 and r1["lb90"] > -0.01 and r1["p_margin_upper"] < 0.05


def test_null_world_does_not_clear_positive_bound():
    rng = np.random.default_rng(2)
    idx = fixtures.month_index(240)
    m = pd.Series(rng.normal(0.005, 0.04, 240), index=idx)
    noise = rng.normal(0, 0.02, 240)
    o = m + (noise - noise.mean())                                   # zero sample excess exactly, 6.9% tracking error
    r = inference.excess_return_test(o, m, B=500, seed=3)
    assert r["lb90"] < 0 < r["ub90"]


def test_holm_across_two_variants():
    adj = inference.holm_across_variants({"V1_MA10": 0.03, "V2_SIGN12": 0.04})
    assert math.isclose(adj["V1_MA10"], 0.06) and math.isclose(adj["V2_SIGN12"], 0.06)


def test_drawdown_reduction_identity():
    r = pd.Series([0.1, -0.2, 0.05, -0.3, 0.1], index=fixtures.month_index(5))
    assert math.isclose(inference.drawdown_reduction(r.values, r.values), 0.0)
    assert inference.drawdown_reduction(r.values * 0.5, r.values) > 0.3


# ---- classification boundaries
@pytest.mark.parametrize("dd,ex,sh,lb,ub,stress,conc,expect", [
    (0.40, 0.00, 0.10, 0.00, 0.02, True, True, "ADVANCE"),
    (0.40, 0.00, 0.10, -0.02, 0.02, True, True, "INCONCLUSIVE"),          # all point estimates pass, bound not cleared
    (0.40, 0.00, 0.10, 0.00, 0.02, False, True, "INCONCLUSIVE"),
    (0.40, 0.00, 0.10, 0.00, 0.02, True, False, "INCONCLUSIVE"),
    (0.24, 0.00, 0.10, 0.00, 0.02, True, True, "DO_NOT_ADVANCE"),         # drawdown reduction just below 25%
    (0.40, -0.011, 0.10, -0.03, 0.01, True, True, "DO_NOT_ADVANCE"),      # shortfall beyond 1pp
    (0.40, 0.00, -0.01, 0.00, 0.02, True, True, "DO_NOT_ADVANCE"),        # Sharpe not improved
    (0.40, -0.005, 0.10, -0.05, -0.015, True, True, "DO_NOT_ADVANCE"),    # upper bound below margin
])
def test_classification(dd, ex, sh, lb, ub, stress, conc, expect):
    assert study.classify(dd, ex, sh, lb, ub, stress, conc) == expect


# ---- power
def test_power_closed_form_properties():
    # at true zero excess, a -1pp lower bound is passed with probability that rises with years but starts well below 80%
    p10, p30 = power.excess_bound_pass_prob(0.0, 0.045, 10), power.excess_bound_pass_prob(0.0, 0.045, 30)
    assert 0.2 < p10 < p30 < 0.6
    assert power.excess_bound_pass_prob(-0.01, 0.045, 30) < 0.15           # true shortfall at the margin: pass probability small
    assert power.years_for_bound_pass(-0.02, 0.045) == float("inf")
    assert power.years_for_bound_pass(0.02, 0.045) < power.years_for_bound_pass(0.0, 0.045)


def test_ir_power_and_sharpe_difference_power_are_separate_functions():
    assert math.isclose(power.information_ratio_power(0.0, 20), 0.10, abs_tol=1e-9)
    assert power.information_ratio_power(0.3, 20) > power.information_ratio_power(0.3, 5)
    assert power.sharpe_difference_power(0.0, 0.8, 20) == pytest.approx(0.10, abs=1e-9)
    assert power.sharpe_difference_power(0.2, 0.9, 30) != power.information_ratio_power(0.2, 30)


def test_simulated_worlds_false_advance_low_and_regime_power_higher():
    null = power.simulated_rates("null_iid", 240, 40, 11)
    reg = power.simulated_rates("regime", 240, 40, 11)
    assert null["p_advance_all_criteria"] < 0.15
    assert reg["p_advance_all_criteria"] > null["p_advance_all_criteria"]
    assert power.simulated_rates("null_iid", 240, 40, 11) == null           # deterministic


def test_study_end_to_end_on_regime_world_has_positive_drawdown_benefit():
    pts = []
    for seed in range(21, 29):
        a, c, _ = fixtures.regime_assets(480, seed)
        r = study.run_variant(a, c, ONE, ONE, COST, "V1_MA10", B=100)
        pts.append(r["drawdown_reduction"]["point"])
    assert np.median(pts) > 0.0                                     # in a persistent-bear world the filter usually helps; single seeds can fail
    assert set(r["attribution"]) >= {"allocation_effect", "market_exposure_effect", "active_timing_effect"}
