"""Project Alpha Phase 0B WP2 driver: produces ALPHA_CORRECTED_RECENT_TRADE_FORENSICS.csv
for all 14 signals using measurement.py's reusable, corrected methodology.
Phase 0A's ALPHA_RECENT_TRADE_FORENSICS.csv is left untouched -- this is a
versioned, separate output, never an overwrite.

Pre-entry features come from WP1's as-of-time-corrected bundles
(output_corrected/); post-entry evidence is WP2's own corrected
window/barrier/excursion/entry logic (measurement.py) applied to the
original (unaffected by the look-ahead fix, since that was pre-entry-only)
S5 post-entry candles in output/.
"""
import csv
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import measurement as meas  # noqa: E402
import compute_forensics as cf  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
ORIGINAL_DIR = Path(__file__).resolve().parent / "output"
CORRECTED_PRE_ENTRY_DIR = Path(__file__).resolve().parent / "output_corrected"
POST_ENTRY_HORIZON_HOURS = 30
FIXED_HORIZONS_HOURS = [1, 4, 8, 12, 24, 30]


def build_row(signal_file: str) -> dict:
    original = json.loads((ORIGINAL_DIR / signal_file).read_text())
    corrected_pre = json.loads((CORRECTED_PRE_ENTRY_DIR / signal_file).read_text())
    signal = original["signal"]
    candles = original["post_entry_candles_s5"]
    entry_time = datetime.fromisoformat(signal["logged_at"])
    horizon_end = entry_time + timedelta(hours=POST_ENTRY_HORIZON_HOURS)
    now = datetime.now(timezone.utc)

    pre_entry_bars = corrected_pre["pre_entry_bars_h4_asof"]
    pre = cf.analyze_pre_entry(pre_entry_bars, entry_time)

    window = meas.classify_window(signal, candles, entry_time, horizon_end, now)

    side = meas._exit_side_for_direction(signal["direction"])
    side_bars = sorted((c for c in candles if c["side"] == side), key=lambda c: c["start_utc"])
    bounded = meas.boundary_safe_bars(side_bars, entry_time, horizon_end)
    in_horizon = bounded["in_horizon"]

    first_barrier = meas.chronological_first_barrier(signal, in_horizon, horizon_end)
    breach_time = datetime.fromisoformat(first_barrier["time_utc"]) if first_barrier["time_utc"] else None

    open_trade_excursions = meas.excursions(signal, in_horizon, up_to_time=breach_time, entry_time=entry_time)
    full_horizon_excursions = meas.excursions(signal, in_horizon, up_to_time=None, entry_time=entry_time)

    entry_est = meas.executable_entry_estimate(signal, candles, entry_time)

    horizon_prices = {}
    for h in FIXED_HORIZONS_HOURS:
        r = meas.fixed_horizon_price(in_horizon, entry_time, h)
        horizon_prices[f"price_at_{h}h"] = r["price"]
        horizon_prices[f"price_at_{h}h_stale"] = r["stale"]

    relative_stop_distance = abs(signal["entry"] - signal["stop"]) / pre["pre_entry_atr_h4"] if pre["pre_entry_atr_h4"] else None
    relative_target_distance = abs(signal["target"] - signal["entry"]) / pre["pre_entry_atr_h4"] if pre["pre_entry_atr_h4"] else None

    row = {
        "signal_file": signal_file, "logged_at_utc": signal["logged_at"], "pair": signal["pair"],
        "direction": signal["direction"], "indicative_entry": signal["entry"], "stop": signal["stop"],
        "target": signal["target"], "production_outcome": signal.get("outcome"),
        "relative_stop_distance_atr": relative_stop_distance, "relative_target_distance_atr": relative_target_distance,
        "pre_entry_atr_h4_asof": pre["pre_entry_atr_h4"], "trend_direction_asof": pre["trend_direction"],
        "trend_strength_asof": pre["trend_strength_atr_units"], "momentum_5bar_asof": pre["momentum_5bar_pct"],
        "volatility_regime_asof": pre["volatility_regime"],
        "window_state": window["window_state"], "window_detail": window["detail"],
        "closure_gaps": window.get("closure_gaps"), "data_gaps": window.get("data_gaps"),
        "entry_straddling_bars_excluded": len(bounded["entry_straddling"]),
        "deadline_straddling_bars_excluded": len(bounded["deadline_straddling"]),
        "first_barrier_chronological": first_barrier["barrier"],
        "first_barrier_time_utc": first_barrier["time_utc"],
        "first_barrier_ambiguous_same_bar": first_barrier["ambiguous_same_bar"],
        "mfe_r_while_open": open_trade_excursions["mfe_r_multiple"],
        "mae_r_while_open": open_trade_excursions["mae_r_multiple"],
        "time_to_mfe_hours_while_open": open_trade_excursions["time_to_mfe_hours"],
        "time_to_mae_hours_while_open": open_trade_excursions["time_to_mae_hours"],
        "mfe_r_full_horizon": full_horizon_excursions["mfe_r_multiple"],
        "mae_r_full_horizon": full_horizon_excursions["mae_r_multiple"],
        "executable_entry_estimate": entry_est["executable_entry_estimate"],
        "executable_entry_side": entry_est["executable_entry_side"],
        "indicative_vs_executable_slippage": entry_est["indicative_vs_executable_slippage"],
        **horizon_prices,
    }
    return row


def main():
    rows = [build_row(p.name) for p in sorted(ORIGINAL_DIR.glob("signal_*.json"))]
    out_path = REPO_ROOT / "ALPHA_CORRECTED_RECENT_TRADE_FORENSICS.csv"
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows -> {out_path}", file=sys.stderr)
    for r in rows:
        print(f"{r['signal_file']:22s} {r['pair']:7s} window={r['window_state']:35s} "
              f"first_barrier={r['first_barrier_chronological']:10s} prod_outcome={r['production_outcome']}",
              file=sys.stderr)


if __name__ == "__main__":
    main()
