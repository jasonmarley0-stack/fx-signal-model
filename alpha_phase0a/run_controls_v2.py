"""Project Alpha Phase 3 WP15: corrected, reconciled economic baseline.

Fixes, relative to Phase 2's run_controls.py (all numbered to WP15):

  #1 "resolved" is decided ONLY by economic_outcome.classify_economic_outcome(),
     never by first_barrier having a value -- the exact bug that silently
     included 2 indeterminate rows in Phase 2's "523 resolved".
  #3 an empty window_df is no longer silently skipped -- it is passed
     through to classify_window() (now itself fixed, see measurement.py),
     which correctly classifies a closure-explained empty window rather
     than dropping it from the report entirely.
  #4 Control C's pip fields use economic_outcome.to_pips() (pair-specific
     pip size), not a raw signed price difference.
  #5+#6+#7 every signal gets a real, mutually-exclusive economic category,
     including a genuine time-exit R for the "neither barrier" population
     (Phase 2 never computed this at all).
  #8 development/validation separated via periods.classify_period(), with
     boundary-straddling trades purged from both, reported as their own
     category rather than silently merged into either side.

Writes ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS.csv -- versioned,
alongside (never overwriting) Phase 2's ALPHA_CONTROL_B_RESULTS.csv /
ALPHA_CONTROL_C_RESULTS.csv.
"""
from __future__ import annotations

import csv
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_platform as dp  # noqa: E402
import measurement as meas  # noqa: E402
import economic_outcome as eo  # noqa: E402
import periods  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
MAX_LOOKAHEAD_HOURS = 30
HORIZONS_HOURS = [4, 8, 12, 24, 30]


def _signal_dict(row: dict) -> dict:
    import ast
    direction = row["direction"]
    long = direction == "long"
    sl = ast.literal_eval(row["stop_loss_range"])
    tp = ast.literal_eval(row["take_profit_range"])
    stop = sl[1] if long else sl[0]
    target = tp[1] if long else tp[0]
    return {"direction": direction, "entry": float(row["entry_price_substitute"]), "stop": stop, "target": target}


def _mid_candles(df, side_label: str) -> list[dict]:
    out = []
    for t, row in df.iterrows():
        end = t + timedelta(hours=1)
        out.append({"side": side_label, "start_utc": t.isoformat(), "end_utc": end.isoformat(),
                    "open": float(row["open"]), "high": float(row["high"]),
                    "low": float(row["low"]), "close": float(row["close"])})
    return out


def process_signal(s: dict, now: datetime) -> dict:
    pair = s["pair"]
    entry_time = datetime.fromisoformat(s["bar_close_utc"])
    horizon_end = entry_time + timedelta(hours=MAX_LOOKAHEAD_HOURS)
    period = periods.classify_period(entry_time, horizon_end)

    base = {"pair": pair, "bar_close_utc": s["bar_close_utc"], "direction": s["direction"], "period": period}
    if period == "excluded_beyond_validation":
        return {**base, "category": "excluded_beyond_validation", "r_multiple": None}
    if period == "purged_boundary_straddle":
        return {**base, "category": "purged_boundary_straddle", "r_multiple": None}
    if horizon_end > now:
        return {**base, "category": "pending", "r_multiple": None}

    sig = _signal_dict(s)
    side = "bid" if sig["direction"] == "long" else "ask"
    # #3: query the window regardless of whether it turns out empty --
    # never skip before classification has a chance to run.
    window_df = dp.query_range(pair, "H1", entry_time, horizon_end + timedelta(hours=2))
    candles = _mid_candles(window_df, side) if not window_df.empty else []

    window = meas.classify_window(sig, candles, entry_time, horizon_end, now)
    bounded = meas.boundary_safe_bars(candles, entry_time, horizon_end)
    in_horizon = bounded["in_horizon"]
    first_barrier = meas.chronological_first_barrier(sig, in_horizon, horizon_end)

    time_exit = meas.fixed_horizon_price(in_horizon, entry_time, MAX_LOOKAHEAD_HOURS)
    time_exit_price = time_exit["price"]

    outcome = eo.classify_economic_outcome(window, first_barrier, sig, time_exit_price)

    # Control C: directional accuracy + pip/ATR-normalized returns at fixed horizons (#4)
    horizon_fields = {}
    for h in HORIZONS_HOURS:
        r = meas.fixed_horizon_price(in_horizon, entry_time, h)
        if r["price"] is None:
            horizon_fields[f"price_at_{h}h"] = None
            horizon_fields[f"correct_at_{h}h"] = None
            horizon_fields[f"pips_at_{h}h"] = None
            continue
        signed = (r["price"] - sig["entry"]) * (1 if sig["direction"] == "long" else -1)
        horizon_fields[f"price_at_{h}h"] = r["price"]
        horizon_fields[f"correct_at_{h}h"] = signed > 0
        horizon_fields[f"pips_at_{h}h"] = eo.to_pips(signed, pair)  # #4: real pips, not raw price diff

    return {
        **base, "entry": sig["entry"], "stop": sig["stop"], "target": sig["target"],
        "window_state": window["window_state"], "first_barrier": first_barrier["barrier"],
        "category": outcome.category, "r_multiple": outcome.r_multiple, "exit_price": outcome.exit_price,
        "exit_reason": outcome.exit_reason, **horizon_fields,
    }


def main():
    now = datetime.now(timezone.utc)
    all_signals = list(csv.DictReader(open(REPO_ROOT / "alpha_phase0a" / "output_wp12" / "reproduced_signals.csv")))
    print(f"processing all {len(all_signals)} fired signals (corrected count, no_trade already excluded)",
          file=sys.stderr)

    rows = [process_signal(s, now) for s in all_signals]

    out_path = REPO_ROOT / "ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS.csv"
    fieldnames = sorted({k for r in rows for k in r.keys()})
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    from collections import Counter
    print("period:", Counter(r["period"] for r in rows), file=sys.stderr)
    print("category:", Counter(r["category"] for r in rows), file=sys.stderr)
    print(f"wrote {len(rows)} rows -> {out_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
