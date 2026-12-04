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
