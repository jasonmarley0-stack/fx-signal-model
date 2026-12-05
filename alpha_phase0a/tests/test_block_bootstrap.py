import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import block_bootstrap as bb


def rows_for(day_values: dict) -> list[dict]:
    rows = []
    for day, vals in day_values.items():
        for v in vals:
            rows.append({"bar_close_utc": f"{day}T00:00:00+00:00", "r_multiple": v})
    return rows


def test_cluster_by_day_groups_correctly():
    rows = rows_for({"2026-01-01": [1, 2], "2026-01-02": [3]})
    clusters = bb.cluster_by_day(rows)
    assert len(clusters["2026-01-01"]) == 2
    assert len(clusters["2026-01-02"]) == 1


def test_ci_point_estimate_matches_simple_mean():
    rows = rows_for({"2026-01-01": [1.0, 1.0], "2026-01-02": [1.0], "2026-01-03": [1.0]})
    result = bb.block_bootstrap_mean_ci(rows, "r_multiple", n_resamples=200)
    assert abs(result["point_estimate"] - 1.0) < 1e-9
    assert result["n_day_clusters"] == 3
    assert result["n_trades"] == 4


def test_correlated_extreme_days_widen_the_ci_versus_the_same_extremes_spread_out():
    """The realistic correlation scenario this module exists for: a whole
    day tending the same (extreme) direction inflates uncertainty more
    than if those same extreme values were spread across independent
    days -- not "fewer clusters" in the abstract, which (as an earlier,
    flawed version of this test found) depends on the actual variance
    structure, not cluster count alone."""
    extremes = [5.0, 5.0, 4.5, 4.5]  # all SAME direction -- a genuinely correlated/extreme day's cluster mean
    mixed = [0.1, -0.1, 0.1, -0.1, 0.1, -0.1, 0.1, -0.1]
    correlated = rows_for({"2026-01-01": extremes, **{f"2026-01-{i:02d}": [v] for i, v in enumerate(mixed, start=2)}})
    independent = rows_for({f"2026-01-{i:02d}": [v] for i, v in enumerate(extremes + mixed, start=1)})
    ci_corr = bb.block_bootstrap_mean_ci(correlated, "r_multiple", n_resamples=2000)
    ci_indep = bb.block_bootstrap_mean_ci(independent, "r_multiple", n_resamples=2000)
    width_corr = ci_corr["ci_high"] - ci_corr["ci_low"]
    width_indep = ci_indep["ci_high"] - ci_indep["ci_low"]
    assert width_corr > width_indep


def test_overlapping_cis_are_detected():
    a = {"ci_low": -0.1, "ci_high": 0.1}
    b = {"ci_low": 0.05, "ci_high": 0.2}
    assert bb.cis_overlap(a, b) is True


def test_non_overlapping_cis_are_detected():
    a = {"ci_low": -0.1, "ci_high": 0.0}
    b = {"ci_low": 0.5, "ci_high": 0.6}
    assert bb.cis_overlap(a, b) is False


def test_mbb_summary_reports_ess_as_variance_ratio_not_cluster_count():
    import random
    rng = random.Random(1)
    rows = [{"bar_close_utc": f"2026-01-{(i // 3) + 1:02d}T00:00:00+00:00", "r": rng.gauss(0, 1)} for i in range(90)]
    out = bb.mbb_mean_summary(rows, "r", block_days=1, n_resamples=3000)
    assert out["n_trades"] == 90 and out["n_day_clusters_nonempty"] == 30
    # i.i.d. data: ESS should land near n_trades, and certainly not equal the 30 clusters by construction
    assert 50 < out["effective_sample_size"] < 160


def test_positively_autocorrelated_days_shrink_ess_as_block_length_grows():
    # a slow-moving daily level (strong serial dependence) plus noise
    rows = []
    for d in range(1, 29):
        level = 1.0 if d <= 14 else -1.0
        for k in range(3):
            rows.append({"bar_close_utc": f"2026-02-{d:02d}T0{k}:00:00+00:00", "r": level + 0.1 * k})
    short = bb.mbb_mean_summary(rows, "r", block_days=1, n_resamples=3000)
    long_ = bb.mbb_mean_summary(rows, "r", block_days=7, n_resamples=3000)
    assert long_["effective_sample_size"] < short["effective_sample_size"]
    assert (long_["ci_high"] - long_["ci_low"]) > (short["ci_high"] - short["ci_low"])


def test_paired_difference_is_near_zero_for_identical_samples():
    rows = [{"bar_close_utc": f"2026-03-{d:02d}T00:00:00+00:00", "r": float(d % 5)} for d in range(1, 29)]
    out = bb.paired_day_block_difference(rows, rows, "r", block_days=3, n_resamples=500)
    assert abs(out["point_difference"]) < 1e-12 and abs(out["ci_low"]) < 1e-9 and abs(out["ci_high"]) < 1e-9
