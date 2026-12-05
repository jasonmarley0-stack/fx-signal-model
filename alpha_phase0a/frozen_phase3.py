"""Project Alpha Phase 3 (Gate D): constants frozen BEFORE any WP16/WP17/WP18 result was computed.

See ALPHA_PHASE3_FROZEN_COMPARISONS.md for the rationale of every value. Nothing here may be edited after the
WP16-18 analyses are run; the evidence manifest records the commit and SHA-256 of both files.
"""
from __future__ import annotations

HORIZONS_HOURS = (4, 8, 12, 24, 30)
PRIMARY_HORIZON_HOURS = 30
PRIMARY_UNIT = "R"                    # initial-risk units: risk = max(1.5*ATR, 10*static spread), as combine_signal() sets the stop
FRESHNESS_TOLERANCE_SECONDS = 120
MAX_ENTRY_DELAY_SECONDS = 60
MAX_WINDOW_HOURS = 30

BOOTSTRAP_BLOCK_DAYS = 5
BOOTSTRAP_SENSITIVITY_BLOCK_DAYS = (1, 2, 3, 5, 10, 20)
BOOTSTRAP_RESAMPLES = 10000
SEED = 20261205
CI_LEVEL = 0.95
ALPHA = 0.05

BENCHMARK_E_DRAWS_PER_SIGNAL = 100
BENCHMARK_D_FAST_BARS, BENCHMARK_D_SLOW_BARS = 20, 50   # H1 closes with bar END <= decision instant

COST_PRIMARY = "observed_p50"          # 5-day observed spread distribution median (limitation: 5-day sample)
COST_SENSITIVITY = ("observed_p75", "observed_p90", "observed_p95", "static_snapshot")

# WP16: the six primary comparisons (Holm-corrected as one family)
WP16_PRIMARY_FAMILY = (
    "A3_dev_mean_R30_vs_0", "A3_val_mean_R30_vs_0",
    "A3_minus_E_dev_R30", "A3_minus_E_val_R30",
    "A3_minus_D_dev_R30", "A3_minus_D_val_R30",
)

# WP17
WP17_MIN_TRADES_PER_LEVEL = 30
WP17_MIN_DAY_CLUSTERS_PER_LEVEL = 15
WP17_DIMENSIONS = ("pair", "direction", "tech_score_magnitude", "session_slot", "volatility_regime",
                   "trend_strength", "trend_alignment_20bar", "momentum_6bar", "spread_to_atr",
                   "day_of_week", "calendar_year")
WP17_DESCRIPTIVE_ONLY_DIMENSIONS = ("calendar_year",)   # levels differ between periods; cannot be confirmed out of sample
WP17_TERCILE_PERCENTILES = (100 / 3, 200 / 3)           # cut points from DEVELOPMENT fired-signal feature values only
WP17_VOL_LOOKBACK_BARS = 250
WP17_TREND_ALIGNMENT_BARS = 20
WP17_MOMENTUM_BARS = 6

# WP18
WP18_VARIANTS = {
    "full_canonical": {"orb": 0.5, "trend": 0.3, "pattern": 0.2},
    "orb_only": {"orb": 1.0, "trend": 0.0, "pattern": 0.0},
    "trend_only": {"orb": 0.0, "trend": 1.0, "pattern": 0.0},
    "pattern_only": {"orb": 0.0, "trend": 0.0, "pattern": 1.0},
    "loo_zero_no_orb": {"orb": 0.0, "trend": 0.3, "pattern": 0.2},
    "loo_zero_no_trend": {"orb": 0.5, "trend": 0.0, "pattern": 0.2},
    "loo_zero_no_pattern": {"orb": 0.5, "trend": 0.3, "pattern": 0.0},
    "loo_renorm_no_orb": {"orb": 0.0, "trend": 0.6, "pattern": 0.4},
    "loo_renorm_no_trend": {"orb": 0.5 / 0.7, "trend": 0.0, "pattern": 0.2 / 0.7},
    "loo_renorm_no_pattern": {"orb": 0.5 / 0.8, "trend": 0.3 / 0.8, "pattern": 0.0},
}
WP18_MIN_SIGNALS_TO_TEST = 30
WP18_CREDIBLE_CANDIDATE_RULE = ("dev mean R30 > 0 with Holm-adjusted p < 0.05 across tested variants AND "
                                "variant-minus-full difference > 0 with Holm-adjusted p < 0.05; only such a variant "
                                "is then evaluated, once, on VALIDATION evidence")
WP18_DIAGNOSTIC_FORWARD_HOURS = 30

# Retained qualification thresholds (thresholds, never optimisation targets)
QUALIFICATION = {"min_effective_out_of_sample_trades": 500, "min_cost_adjusted_profit_factor": 1.30,
                 "requires_positive_robust_expectancy": True}
