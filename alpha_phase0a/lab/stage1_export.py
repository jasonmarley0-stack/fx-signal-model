"""Flat CSV exports for the Stage 1 historical screen: one row per hypothesis and one row per accepted signal (with its benchmark and difference)."""
from __future__ import annotations

from typing import Dict, List

from .evidence import write_signal_csv  # noqa: F401  (re-exported for callers)

SENS_LENGTHS = (1, 2, 3, 5, 10, 20)


def flatten_result(r, name: str, family_size: int) -> Dict[str, object]:
    st, c, m, d, p, k, f, du = r.stats_primary, r.coverage, r.missing, r.distribution, r.power, r.cost, r.frequency, r.duration
    row: Dict[str, object] = {
        "hypothesis": r.spec_id, "name": name, "family_size_for_holm": family_size,
        "classification": r.label, "promotable_to_stage2": bool(r.promotable and r.label in ("PASS", "PASS_FRAGILE")),
        "diagnostic_only": not r.promotable, "fragile": r.fragile, "absence_evidence": r.absence,
        "signals_generated": r.counts.get("fired", 0), "pair_lock_suppressed": r.counts.get("pair_lock_blocked", 0), "signals_accepted": r.counts.get("accepted", 0),
        "resolved": r.counts.get("RESOLVED", 0), "missed_entry": r.counts.get("MISSED_ENTRY", 0), "unresolved_entry_gap": r.counts.get("UNRESOLVED_ENTRY_GAP", 0),
        "unresolved_exit_gap": r.counts.get("UNRESOLVED_EXIT_GAP", 0), "unresolved_exit_no_bar": r.counts.get("UNRESOLVED_EXIT_NO_BAR", 0),
        "excluded_boundary": r.counts.get("EXCLUDED_BOUNDARY", 0), "outcome_coverage": c["outcome_coverage"], "benchmark_coverage": c["benchmark_coverage"],
        "n_paired": st.get("n"), "gross_mean_R": d.get("mean"), "gross_median_R": d.get("median"), "gross_sd_R": d.get("sd"), "gross_p05_R": d.get("p05"),
        "gross_p25_R": d.get("p25"), "gross_p75_R": d.get("p75"), "gross_p95_R": d.get("p95"), "gross_min_R": d.get("min"), "gross_max_R": d.get("max"),
        "directional_accuracy": d.get("accuracy"), "mean_favourable_R": d.get("mean_favourable"), "mean_adverse_R": d.get("mean_adverse"), "payoff_ratio": d.get("payoff_ratio"),
        "benchmark_mean_R": r.benchmark_mean, "delta_mean_R": st.get("mean"),
        "delta_ci_low": st.get("ci_low"), "delta_ci_high": st.get("ci_high"), "p_raw": st.get("p_raw"), "p_holm": r.p_holm, "q_bh_descriptive": r.q_bh,
        "p_one_sided_positive": st.get("p_upper"), "block_days_primary": r.block_days, "test_status": st.get("status"), "ess": st.get("ess"),
        "design_effect": st.get("design_effect"), "n_day_clusters": st.get("n_day_clusters"), "bootstrap_se_R": st.get("bootstrap_se"), "iid_se_R": st.get("iid_se"),
        "mde_unadjusted_R_80pct": p.get("mde_unadjusted_R"), "mde_holm_strictest_R_80pct": p.get("mde_holm_strictest_R"),
        "power_at_spread_cost_unadjusted": p.get("power_at_cost_unadjusted"), "power_at_spread_cost_holm_strictest": p.get("power_at_cost_holm_strictest"),
        "power_at_0p10R_unadjusted": p.get("power_at_0p10R_unadjusted"), "power_at_0p10R_holm_strictest": p.get("power_at_0p10R_holm_strictest"),
        "benchmark_mc_se_R": r.mc.get("benchmark_mc_se"), "benchmark_mc_variance_share": r.mc.get("mc_variance_share"), "benchmark_mc_noise_material": r.mc.get("mc_noise_material"),
        "spread_cost_R_0p5x_assumed": k.get("cost_R_0.5x"), "spread_cost_R_1x_assumed": k.get("cost_R_1x"), "spread_cost_R_2x_assumed": k.get("cost_R_2x"),
        "prelim_net_mean_R_0p5x": k.get("net_mean_R_0.5x"), "prelim_net_mean_R_1x": k.get("net_mean_R_1x"), "prelim_net_mean_R_2x": k.get("net_mean_R_2x"),
        "breakeven_multiple_of_1x_spread": k.get("breakeven_multiple_of_1x"),
        "missing_population": m.get("missing_population"), "resolved_without_benchmark": m.get("resolved_no_benchmark"), "scenario_missing_minus1R_mean_d": m.get("scenario_minus1R_mean_d"),
        "scenario_missing_plus1R_mean_d": m.get("scenario_plus1R_mean_d"), "tipping_mean_d_of_missing": m.get("tipping_mean_d"),
        "accepted_per_year": f.get("accepted_per_year"), "resolved_per_year": f.get("resolved_per_year"), "accepted_per_month": f.get("accepted_per_month"),
        "resolved_per_month": f.get("resolved_per_month"), "years_to_500_ess_de_measured": du.get("years_de_measured"), "years_to_500_ess_de_1": du.get("years_de_1"),
        "years_to_500_ess_de_2x": du.get("years_de_2x"),
        "excluding_dst_mismatch_week_delta_mean_R": r.dst_excluded_mean_delta,
    }
    for y, n in (f.get("accepted_by_year") or {}).items():
        row[f"accepted_{y}"] = n
    by = {s["block_days"]: s for s in r.stats_sensitivity}
    for L in sorted(set(SENS_LENGTHS) | {r.block_days, 2 * r.block_days, 3 * r.block_days}):
        s = by.get(L)
        row[f"p_raw_block_{L}"] = s["p_raw"] if s else None
        row[f"ess_block_{L}"] = s["ess"] if s else None
    return row
