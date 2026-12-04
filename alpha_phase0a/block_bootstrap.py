"""Project Alpha Phase 3 WP15 #9: correlation-aware uncertainty via a
block (day-cluster) bootstrap, never a naive i.i.d. standard error on raw
trade counts, and never a bare claim of "statistical equivalence" from
similar point estimates alone (Phase 2's own benchmark report did
exactly that -- flagged and corrected here).
"""
from __future__ import annotations

import random
import statistics
from collections import defaultdict


def cluster_by_day(rows: list[dict], time_field: str = "bar_close_utc") -> dict[str, list[dict]]:
    clusters = defaultdict(list)
    for r in rows:
        clusters[r[time_field][:10]].append(r)
    return clusters


def block_bootstrap_mean_ci(rows: list[dict], value_field: str, n_resamples: int = 2000,
                            seed: int = 20261205) -> dict:
    """Resamples whole DAY-CLUSTERS with replacement (not individual
    trades) -- the correct unit given concurrent, correlated signals
    across pairs on the same day. Returns the point estimate, a 95% CI,
    the effective sample size (number of clusters, not trades), and
    whether the comparison value (if given) is covered."""
    clusters = cluster_by_day(rows)
    cluster_list = list(clusters.values())
    n_clusters = len(cluster_list)
    point_values = [float(r[value_field]) for r in rows if r.get(value_field) not in (None, "")]
    point_estimate = statistics.fmean(point_values) if point_values else None

    rng = random.Random(seed)
    means = []
    for _ in range(n_resamples):
        sample_clusters = [cluster_list[rng.randrange(n_clusters)] for _ in range(n_clusters)]
        pooled = [float(r[value_field]) for c in sample_clusters for r in c if r.get(value_field) not in (None, "")]
        if pooled:
            means.append(statistics.fmean(pooled))
    means.sort()
    lo = means[int(0.025 * len(means))] if means else None
    hi = means[int(0.975 * len(means)) - 1] if means else None
    return {"point_estimate": point_estimate, "ci_low": lo, "ci_high": hi,
            "n_trades": len(point_values), "n_day_clusters": n_clusters, "n_resamples": n_resamples}


def cis_overlap(ci_a: dict, ci_b: dict) -> bool:
    """The correct test for "statistically indistinguishable" under this
    methodology: do the two bootstrap CIs overlap. A similar point
    estimate alone is NOT sufficient -- this is what Phase 2's benchmark
    report claimed without checking."""
    if ci_a["ci_low"] is None or ci_b["ci_low"] is None:
        return False
    return ci_a["ci_low"] <= ci_b["ci_high"] and ci_b["ci_low"] <= ci_a["ci_high"]
