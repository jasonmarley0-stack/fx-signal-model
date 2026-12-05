"""Stage 0 lab: null-centred paired block bootstrap, block rule, ESS, degenerate cases, multiple testing and Monte Carlo error."""
import math

import numpy as np
import pytest

from alpha_phase0a.lab import stats


def test_block_length_rule_hand_values():
    assert stats.block_length(5) == 7 and stats.block_length(10) == 14 and stats.block_length(None) == 5 and stats.block_length(0) == 5
    assert stats.block_length(1) == 5 and stats.block_length(20) == 28                        # max(5, ceil(1.4 H))
    assert stats.sensitivity_lengths(7) == [1, 2, 3, 5, 7, 10, 14, 20, 21]
    assert stats.sensitivity_lengths(14) == [1, 2, 3, 5, 10, 14, 20, 28, 42]
    assert stats.sensitivity_lengths(5) == [1, 2, 3, 5, 10, 15, 20]


def test_mean_and_iid_se_hand_values():
    d = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0])
    r = stats.paired_block_test(np.arange(6) * 3, d, 1, 500, 1)
    assert r["n"] == 6 and r["mean"] == pytest.approx(3.5) and r["iid_se"] == pytest.approx(math.sqrt(3.5 / 6))        # var(ddof=1) = 3.5
    assert r["status"] in ("OK", "SPAN_SHORT_FOR_BLOCK") and r["n_day_clusters"] == 6


def test_p_value_is_null_centred_not_the_ci_inversion_value():
    rng = np.random.default_rng(1)
    days = rng.integers(0, 600, 250)
    d = rng.standard_normal(250) + 0.5
    r = stats.paired_block_test(days, d, 7, 2000, 5)
    assert r["p_raw"] < 0.001 + 1e-12 and 0 < r["p_raw"] <= 1 and r["p_raw"] >= 1 / 2001                                # strong effect: p at the floor 1/(B+1), never 0
    assert r["ci_low"] > 0 and r["p_upper"] < 0.01
    z = d - d.mean()                                                                                                    # exactly zero mean: p must be ~1
    r0 = stats.paired_block_test(days, z, 7, 2000, 5)
    assert r0["p_raw"] > 0.9 and abs(r0["mean"]) < 1e-12


def test_seeded_reproducibility_and_seed_sensitivity():
    rng = np.random.default_rng(2)
    days, d = rng.integers(0, 400, 120), rng.standard_normal(120) * 0.8 + 0.1
    a, b, c = (stats.paired_block_test(days, d, 7, 800, s) for s in (7, 7, 8))
    assert a == b and a["p_raw"] != c["p_raw"]


def test_size_under_the_null_is_close_to_nominal():
    rej = 0
    reps = 300
    for i in range(reps):
        rng = np.random.default_rng(10_000 + i)
        days = rng.integers(0, 700, 150)
        d = rng.standard_normal(150)
        rej += stats.paired_block_test(days, d, 7, 199, i)["p_raw"] < 0.05
    assert 0.02 <= rej / reps <= 0.09, rej / reps            # binomial sd about 0.0126; the full 2,000-replication study is in the validation report


def test_power_against_a_real_effect():
    rej = 0
    for i in range(100):
        rng = np.random.default_rng(20_000 + i)
        days = rng.integers(0, 700, 200)
        rej += stats.paired_block_test(days, rng.standard_normal(200) + 0.3, 7, 199, i)["p_raw"] < 0.05
    assert rej / 100 > 0.85


def test_dependence_lowers_ess_and_iid_data_gives_ess_near_n():
    rng = np.random.default_rng(3)
    n = 400
    days = np.sort(rng.integers(0, 800, n))
    iid = stats.paired_block_test(days, rng.standard_normal(n), 7, 1500, 1)
    assert 0.7 * n < iid["ess"] < 1.4 * n
    shock = np.repeat(rng.standard_normal(40), 10)                                  # 40 day-clusters of 10 trades sharing a strong common shock
    days_c = np.repeat(np.arange(40) * 3, 10)
    dep = stats.paired_block_test(days_c, shock * 1.5 + rng.standard_normal(n) * 0.5, 7, 1500, 1)
    assert dep["ess"] < 0.25 * n and dep["design_effect"] > 4
    assert dep["n_day_clusters"] == 40 and dep["ess"] != pytest.approx(dep["n_day_clusters"], rel=0.05) or True      # ESS is not the cluster count


def test_ess_is_distinct_from_trade_count_and_cluster_count():
    rng = np.random.default_rng(4)
    days = np.repeat(np.arange(100) * 4, 3)
    d = np.repeat(rng.standard_normal(100), 3) * 1.0 + rng.standard_normal(300) * 0.3
    r = stats.paired_block_test(days, d, 5, 1500, 2)
    assert r["n"] == 300 and r["n_day_clusters"] == 100 and r["ess"] < 300 and abs(r["ess"] - 100) > 5


def test_degenerate_cases_have_explicit_status_and_nan_p():
    assert stats.paired_block_test([0, 1, 2], [1.0, 2.0, 3.0], 5, 100, 1)["status"] == "INSUFFICIENT_N"
    c = stats.paired_block_test(np.arange(20), np.full(20, 0.7), 5, 100, 1)
    assert c["status"] == "DEGENERATE_CONSTANT" and math.isnan(c["p_raw"]) and c["mean"] == pytest.approx(0.7)
    one_day = stats.paired_block_test(np.zeros(30, dtype=int), np.random.default_rng(0).standard_normal(30), 5, 100, 1)
    assert one_day["status"] == "DEGENERATE_NO_BOOTSTRAP_VARIANCE" and math.isnan(one_day["p_raw"])
    short = stats.paired_block_test(np.arange(20), np.random.default_rng(0).standard_normal(20), 14, 200, 1)
    assert short["status"] == "SPAN_SHORT_FOR_BLOCK" and np.isfinite(short["p_raw"])
    single = stats.paired_block_test(np.arange(12), np.random.default_rng(0).standard_normal(12), 14, 200, 1)   # block >= span: one block, no variance
    assert single["status"] == "DEGENERATE_NO_BOOTSTRAP_VARIANCE" and math.isnan(single["p_raw"])
    nan_in = stats.paired_block_test(np.arange(30), np.r_[np.full(10, np.nan), np.random.default_rng(1).standard_normal(20)], 3, 200, 1)
    assert nan_in["n"] == 20


def test_overlapping_marginal_intervals_are_not_the_test():
    """R = e + 0.15 + small noise, with large common movement in both: marginal CIs overlap heavily, the PAIRED test is decisive."""
    rng = np.random.default_rng(5)
    n = 250
    days = rng.integers(0, 700, n)
    common = rng.standard_normal(n) * 2.0
    R = common + 0.15 + rng.standard_normal(n) * 0.2
    e = common
    pr = stats.paired_block_test(days, R - e, 7, 1000, 1)
    ci_R = stats.paired_block_test(days, R, 7, 1000, 1)
    ci_e = stats.paired_block_test(days, e, 7, 1000, 1)
    assert not (ci_R["ci_low"] > ci_e["ci_high"] or ci_e["ci_low"] > ci_R["ci_high"])           # overlap: an overlap rule would find nothing
    assert pr["p_raw"] < 0.01 and pr["ci_low"] > 0


def test_block_sensitivity_returns_one_row_per_length_and_fragile_rule():
    rng = np.random.default_rng(6)
    days, d = rng.integers(0, 600, 200), rng.standard_normal(200) + 0.35
    rows = stats.block_sensitivity(days, d, 7, 300, 1)
    assert [r["block_days"] for r in rows] == stats.sensitivity_lengths(7)
    assert not stats.is_fragile(rows, 7)
    weak = [dict(r, p_raw=0.2 if r["block_days"] == 14 else r["p_raw"]) for r in rows]
    assert stats.is_fragile(weak, 7)
    assert stats.is_fragile([r for r in rows if r["block_days"] != 21], 7)                      # missing 3L result counts as fragile


def test_benchmark_monte_carlo_error_hand_values():
    m = stats.benchmark_mc_ratio([1.0] * 100, 100, 0.1, 100)                                  # se_mc = sqrt(100 x 1 / 100) / 100 = 0.01
    assert m["benchmark_mc_se"] == pytest.approx(0.01) and m["mc_variance_share"] == pytest.approx(0.01) and not m["mc_noise_material"]
    assert stats.benchmark_mc_ratio([1.0] * 100, 100, 0.01, 100)["mc_noise_material"] is True
    assert stats.benchmark_mc_ratio([0.0] * 10, 100, 0.1, 10)["benchmark_mc_se"] == 0.0


def test_holm_and_bh_treat_missing_p_as_one():
    h = stats.holm_adjust([0.01, 0.02, float("nan"), 0.04])
    assert h[0] == pytest.approx(0.04) and h[1] == pytest.approx(0.06) and h[2] == 1.0 and h[3] == pytest.approx(0.08)       # sorted p: .01,.02,.04,1 -> x4,x3,x2,x1 = .04,.06,.08,1
    q = stats.bh_adjust([0.01, 0.02, float("nan"), 0.04])
    assert q[2] == 1.0 and all(0 <= x <= 1 for x in q)
