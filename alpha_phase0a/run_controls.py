"""Project Alpha Phase 2 WP13: Controls A, B, C on the authorised
development+validation evidence only (per ALPHA_FROZEN_RESEARCH_PROTOCOL.md
-- signals with bar_close_utc >= 2026-06-05 are excluded here).

Data-availability note, stated once rather than buried: the 5-year
acquisition is MID-price OHLC (fetch_oanda_candles's own "price":"M"),
not historical bid/ask -- no historical tick/bid-ask series exists at
this scale in this project. Controls B and C therefore use mid price for
both entry and exit (the same H1 bar series treated as both "bid" and
"ask" sides so measurement.py's existing, unmodified functions apply
without a parallel reimplementation). This is a defensible, explicitly
documented convention given the evidence that actually exists -- NOT a
claim that real historical bid/ask was used, and spread cost is applied
only as a SEPARATE sensitivity overlay (see
ALPHA_HISTORICAL_PERFORMANCE_REPORT.md), never baked into the core mid-
price mechanic, and never by treating WP5A's 5-day recent spread sample
as five-year verified execution evidence.
"""
from __future__ import annotations

import ast
import csv
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_platform as dp  # noqa: E402
import measurement as meas  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
DEVELOPMENT_VALIDATION_END = datetime(2026, 6, 5, tzinfo=timezone.utc)  # per the frozen protocol
HORIZONS_HOURS = [4, 8, 12, 24, 30]
MAX_LOOKAHEAD_HOURS = 30


def _mid_candles(df, side_label: str) -> list[dict]:
    """Converts an H1 mid-OHLC DataFrame into measurement.py's expected
    candle shape, labeling every row with the SAME side so entry/exit use
    mid price throughout (see module docstring)."""
    out = []
    for t, row in df.iterrows():
        end = t + timedelta(hours=1)
        out.append({"side": side_label, "start_utc": t.isoformat(), "end_utc": end.isoformat(),
                    "open": float(row["open"]), "high": float(row["high"]),
                    "low": float(row["low"]), "close": float(row["close"])})
    return out


def _signal_dict(row: dict) -> dict:
    """Builds the stop/target exactly as score_trade_outcome() selects
    them: nearer bound for stop, farther bound for target."""
    direction = row["direction"]
    long = direction == "long"
    sl = ast.literal_eval(row["stop_loss_range"]) if isinstance(row["stop_loss_range"], str) else row["stop_loss_range"]
    tp = ast.literal_eval(row["take_profit_range"]) if isinstance(row["take_profit_range"], str) else row["take_profit_range"]
    stop = sl[1] if long else sl[0]
    target = tp[1] if long else tp[0]
    return {"direction": direction, "entry": float(row["entry_price_substitute"]), "stop": stop, "target": target}


def control_b_and_c(signals: list[dict], now: datetime) -> tuple[list[dict], list[dict]]:
    b_rows, c_rows = [], []
    for s in signals:
        pair = s["pair"]
        entry_time = datetime.fromisoformat(s["bar_close_utc"])  # entry simulated at the bar's close (mid-price convention)
        horizon_end = entry_time + timedelta(hours=MAX_LOOKAHEAD_HOURS)
        if horizon_end > now:
            continue  # not yet resolvable -- excluded, not guessed

        window_df = dp.query_range(pair, "H1", entry_time, horizon_end + timedelta(hours=2))
        if window_df.empty:
            continue
        sig = _signal_dict(s)
        # measurement.py expects a bid/ask split; the mid-price convention
        # (see module docstring) labels the single mid series with
        # whichever side _exit_side_for_direction would use, so the
        # existing, unmodified functions apply directly.
        side = "bid" if sig["direction"] == "long" else "ask"
        mid_as_exit_side = _mid_candles(window_df, side)

        window = meas.classify_window(sig, mid_as_exit_side, entry_time, horizon_end, now)
        bounded = meas.boundary_safe_bars(mid_as_exit_side, entry_time, horizon_end)
        in_horizon = bounded["in_horizon"]
        first_barrier = meas.chronological_first_barrier(sig, in_horizon, horizon_end)

        b_rows.append({
            "pair": pair, "bar_close_utc": s["bar_close_utc"], "direction": sig["direction"],
            "entry": sig["entry"], "stop": sig["stop"], "target": sig["target"],
            "window_state": window["window_state"], "first_barrier": first_barrier["barrier"],
            "first_barrier_time_utc": first_barrier["time_utc"],
            "ambiguous_same_bar": first_barrier["ambiguous_same_bar"],
        })

        # Control C: directional accuracy at fixed horizons, independent of barrier construction
        c_row = {"pair": pair, "bar_close_utc": s["bar_close_utc"], "direction": sig["direction"], "entry": sig["entry"]}
        for h in HORIZONS_HOURS:
            r = meas.fixed_horizon_price(in_horizon, entry_time, h)
            if r["price"] is None:
                c_row[f"price_at_{h}h"] = None
                c_row[f"correct_at_{h}h"] = None
                continue
            moved_favorably = (r["price"] > sig["entry"]) if sig["direction"] == "long" else (r["price"] < sig["entry"])
            c_row[f"price_at_{h}h"] = r["price"]
            c_row[f"correct_at_{h}h"] = moved_favorably
            c_row[f"pips_at_{h}h"] = (r["price"] - sig["entry"]) * (1 if sig["direction"] == "long" else -1)
        c_rows.append(c_row)
    return b_rows, c_rows


def main():
    now = datetime.now(timezone.utc)
    all_signals = list(csv.DictReader(open(REPO_ROOT / "alpha_phase0a" / "output_wp12" / "reproduced_signals.csv")))
    authorized = [s for s in all_signals if datetime.fromisoformat(s["bar_close_utc"]) < DEVELOPMENT_VALIDATION_END]
    print(f"{len(authorized)} of {len(all_signals)} signals are within the authorised development+validation window",
          file=sys.stderr)

    b_rows, c_rows = control_b_and_c(authorized, now)
    print(f"Control B: {len(b_rows)} scored", file=sys.stderr)
    print(f"Control C: {len(c_rows)} scored", file=sys.stderr)

    with open(REPO_ROOT / "ALPHA_CONTROL_B_RESULTS.csv", "w", newline="") as f:
        if b_rows:
            w = csv.DictWriter(f, fieldnames=list(b_rows[0].keys()))
            w.writeheader()
            w.writerows(b_rows)
    with open(REPO_ROOT / "ALPHA_CONTROL_C_RESULTS.csv", "w", newline="") as f:
        if c_rows:
            w = csv.DictWriter(f, fieldnames=list(c_rows[0].keys()))
            w.writeheader()
            w.writerows(c_rows)
    print("wrote ALPHA_CONTROL_B_RESULTS.csv and ALPHA_CONTROL_C_RESULTS.csv", file=sys.stderr)


if __name__ == "__main__":
    main()
