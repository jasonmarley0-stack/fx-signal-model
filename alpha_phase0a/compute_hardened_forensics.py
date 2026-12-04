"""Project Alpha Phase 0B WP2A driver: produces
ALPHA_CORRECTED_RECENT_TRADE_FORENSICS_V2.csv using the hardened
measurement.py. Never overwrites the V1 (WP2) output -- versioned,
separate file, plus a reconciliation of which classifications changed.

Per WP2A point 7, barrier evaluation starts from the SIMULATED entry
timestamp (executable_entry_estimate()'s result), not the raw signal
timestamp -- this is the one orchestration change beyond simply calling
the new function names.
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
    signal_time = datetime.fromisoformat(signal["logged_at"])
    now = datetime.now(timezone.utc)

    pre_entry_bars = corrected_pre["pre_entry_bars_h4_asof"]
    pre = cf.analyze_pre_entry(pre_entry_bars, signal_time)

    # (WP2A #6/#7): simulate the actual fill; barrier evaluation uses THIS
    # timestamp, never the raw signal timestamp.
    entry_sim = meas.executable_entry_estimate(signal, candles, signal_time)
    if entry_sim["missed_entry"]:
        return {
            "signal_file": signal_file, "logged_at_utc": signal["logged_at"], "pair": signal["pair"],
            "direction": signal["direction"], "production_outcome": signal.get("outcome"),
            "missed_entry": True, "window_state": "missed_entry",
            "window_detail": "no eligible entry-side candle within MAX_ENTRY_DELAY_SECONDS",
        }
    effective_entry_time = datetime.fromisoformat(entry_sim["simulated_entry_time_utc"])
    horizon_end = signal_time + timedelta(hours=POST_ENTRY_HORIZON_HOURS)  # horizon is anchored to the SIGNAL, not the fill

    window = meas.classify_window(signal, candles, effective_entry_time, horizon_end, now)

    side = meas._exit_side_for_direction(signal["direction"])
    side_bars = sorted((c for c in candles if c["side"] == side), key=lambda c: c["start_utc"])
    bounded = meas.boundary_safe_bars(side_bars, effective_entry_time, horizon_end)
    in_horizon = bounded["in_horizon"]

    first_barrier = meas.chronological_first_barrier(signal, in_horizon, horizon_end)
    breach_time = datetime.fromisoformat(first_barrier["time_utc"]) if first_barrier["time_utc"] else None

    open_trade = meas.excursions(signal, in_horizon, up_to_time=breach_time, entry_time=effective_entry_time,
                                 breach_bar_time=breach_time)
    full_horizon = meas.excursions(signal, in_horizon, up_to_time=None, entry_time=effective_entry_time)

    horizon_prices = {}
    for h in FIXED_HORIZONS_HOURS:
        r = meas.fixed_horizon_price(in_horizon, effective_entry_time, h)
        horizon_prices[f"price_at_{h}h"] = r["price"]
        horizon_prices[f"price_at_{h}h_stale"] = r["stale"]

    relative_stop_distance = abs(signal["entry"] - signal["stop"]) / pre["pre_entry_atr_h4"] if pre["pre_entry_atr_h4"] else None
    relative_target_distance = abs(signal["target"] - signal["entry"]) / pre["pre_entry_atr_h4"] if pre["pre_entry_atr_h4"] else None

    return {
        "signal_file": signal_file, "logged_at_utc": signal["logged_at"], "pair": signal["pair"],
        "direction": signal["direction"], "indicative_entry": signal["entry"], "stop": signal["stop"],
        "target": signal["target"], "production_outcome": signal.get("outcome"),
        "missed_entry": False,
        "executable_entry_price": entry_sim["executable_entry_price"],
        "simulated_entry_time_utc": entry_sim["simulated_entry_time_utc"],
        "indicative_vs_executable_slippage": entry_sim["indicative_vs_executable_slippage"],
        "relative_stop_distance_atr": relative_stop_distance, "relative_target_distance_atr": relative_target_distance,
        "pre_entry_atr_h4_asof": pre["pre_entry_atr_h4"], "trend_direction_asof": pre["trend_direction"],
        "window_state": window["window_state"], "window_detail": window["detail"],
        "unexplained_gaps": window.get("unexplained_gaps"), "closure_gaps": window.get("closure_gaps"),
        "first_barrier_chronological": first_barrier["barrier"],
        "first_barrier_time_utc": first_barrier["time_utc"],
        "first_barrier_ambiguous_same_bar": first_barrier["ambiguous_same_bar"],
        "mfe_r_while_open": open_trade["mfe_r_multiple"], "mae_r_while_open": open_trade["mae_r_multiple"],
        "breach_bar_bound_r": json.dumps(open_trade["breach_bar_bound_r"]) if open_trade["breach_bar_bound_r"] else None,
        "mfe_r_full_horizon": full_horizon["mfe_r_multiple"], "mae_r_full_horizon": full_horizon["mae_r_multiple"],
        **horizon_prices,
    }


def main():
    v1_rows = {r["signal_file"]: r for r in csv.DictReader(open(REPO_ROOT / "ALPHA_CORRECTED_RECENT_TRADE_FORENSICS.csv"))}
    v2_rows = [build_row(p.name) for p in sorted(ORIGINAL_DIR.glob("signal_*.json"))]

    out_path = REPO_ROOT / "ALPHA_CORRECTED_RECENT_TRADE_FORENSICS_V2.csv"
    fieldnames = sorted({k for r in v2_rows for k in r.keys()})
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(v2_rows)
    print(f"wrote {len(v2_rows)} rows -> {out_path}", file=sys.stderr)

    print("\n=== V1 -> V2 window_state reconciliation ===", file=sys.stderr)
    changed = 0
    for r2 in v2_rows:
        r1 = v1_rows.get(r2["signal_file"], {})
        v1_state, v2_state = r1.get("window_state"), r2["window_state"]
        marker = " **CHANGED**" if v1_state != v2_state else ""
        if v1_state != v2_state:
            changed += 1
        print(f"{r2['signal_file']:22s} v1={v1_state!s:40s} v2={v2_state!s:40s}{marker}", file=sys.stderr)
    print(f"\n{changed}/{len(v2_rows)} window_state classifications changed between V1 and V2", file=sys.stderr)


if __name__ == "__main__":
    main()
