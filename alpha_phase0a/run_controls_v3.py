"""Project Alpha Phase 3 WP15 (Gate D reconciliation): final economic population.

Relative to run_controls_v2.py (the WP15 checkpoint, preserved unmodified), this
applies two FROZEN rules that v2 did not enforce, and adds exit timestamps:

  1. Frozen entry-eligibility rule (ALPHA_FROZEN_RESEARCH_PROTOCOL.md, "Entry"):
     a signal needs a real H1 open within MAX_ENTRY_DELAY_SECONDS (60s) of the
     decision instant. None -> `missed_entry`, excluded from performance and
     reported as a miss rate. v2 simulated every signal as filled regardless.
  2. Frozen freshness rule (measurement.FRESHNESS_TOLERANCE_SECONDS=120): a
     deadline price older than the tolerance is NOT the deadline-instant price.
     v2 ignored the `stale` flag and used the last pre-closure close (up to ~48h
     old) as the 30h exit. Here, when the deadline falls inside a known weekly
     closure, the position cannot be closed at the deadline; the exit is the
     first real traded open after the deadline (closure-delayed exit), carrying
     the real reopening gap. If no such observation exists the outcome stays
     unresolved -- no price is ever manufactured.

Every horizon price (Control C fields) now also obeys the freshness rule.
Barrier outcomes carry exit timestamps (touch-bar start = earliest possible,
touch-bar end = latest possible) so exit-ordered and concurrent drawdown can be
computed. Entry price remains the flagged H4-close substitute (see WP15 #12).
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
from run_controls_v2 import _signal_dict, _mid_candles, MAX_LOOKAHEAD_HOURS, HORIZONS_HOURS  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
POST_DEADLINE_LOOKAHEAD_HOURS = 96  # how far past the deadline to look for a reopening observation


def _parse(t: str) -> datetime:
    return datetime.fromisoformat(t)


def simulate_trade(pair: str, sig: dict, entry_time: datetime, now: datetime, preloaded=None) -> dict:
    """Frozen-rule economic simulation of ONE trade given a pair, a signal dict
    {direction, entry, stop, target} and the decision instant. Reused by the
    entry-delay sensitivity runs so every scenario obeys identical rules."""
    horizon_end = entry_time + timedelta(hours=MAX_LOOKAHEAD_HOURS)
    risk = abs(sig["entry"] - sig["stop"])
    window_df = dp.query_range(pair, "H1", entry_time, horizon_end + timedelta(hours=POST_DEADLINE_LOOKAHEAD_HOURS))
    side = "bid" if sig["direction"] == "long" else "ask"
    all_candles = _mid_candles(window_df, side) if not window_df.empty else []

    # Rule 1: frozen entry-eligibility (a real open within 60s of the decision instant).
    entry_est = meas.executable_entry_estimate(
        {**sig}, [{**c, "side": meas._entry_side_for_direction(sig["direction"])} for c in all_candles], entry_time)
    if entry_est["missed_entry"]:
        return {"category": "missed_entry", "r_multiple": None,
                "exit_reason": "no real open within 60s of the decision instant (market closed)"}
    first_open = entry_est["executable_entry_price"]

    candles = [c for c in all_candles if _parse(c["start_utc"]) < horizon_end]
    window = meas.classify_window(sig, candles, entry_time, horizon_end, now)
    in_horizon = meas.boundary_safe_bars(candles, entry_time, horizon_end)["in_horizon"]
    fb = meas.chronological_first_barrier(sig, in_horizon, horizon_end)

    te = meas.fixed_horizon_price(in_horizon, entry_time, MAX_LOOKAHEAD_HOURS)
    time_exit_price, time_exit_kind, exit_start, exit_end = None, None, None, None
    if te["price"] is not None and not te["stale"]:
        time_exit_price, time_exit_kind = te["price"], "deadline_fresh"
        exit_start = exit_end = horizon_end
    elif window["window_state"] == "neither_barrier_observed_with_closure":
        after = [c for c in all_candles if _parse(c["start_utc"]) >= horizon_end]
        if after:
            first = min(after, key=lambda c: c["start_utc"])
            time_exit_price, time_exit_kind = first["open"], "closure_delayed"
            exit_start = exit_end = _parse(first["start_utc"])

    outcome = eo.classify_economic_outcome(window, fb, sig, time_exit_price)
    if outcome.category in ("target", "stop"):
        exit_start = _parse(fb["time_utc"])
        exit_end = exit_start + timedelta(hours=1)
        time_exit_kind = "barrier"
    elif outcome.category != "time_exit":
        exit_start = exit_end = None
        time_exit_kind = None

    fields = {}
    for h in HORIZONS_HOURS:
        r = meas.fixed_horizon_price(in_horizon, entry_time, h)
        if r["price"] is None or r["stale"]:
            fields.update({f"price_at_{h}h": None, f"correct_at_{h}h": None, f"pips_at_{h}h": None,
                           f"r_at_{h}h": None})
            continue
        signed = (r["price"] - sig["entry"]) * (1 if sig["direction"] == "long" else -1)
        fields.update({f"price_at_{h}h": r["price"], f"correct_at_{h}h": signed > 0,
                       f"pips_at_{h}h": eo.to_pips(signed, pair), f"r_at_{h}h": signed / risk if risk else None})

    return {"window_state": window["window_state"], "first_barrier": fb["barrier"],
            "first_barrier_start_utc": fb["time_utc"],
            "category": outcome.category, "r_multiple": outcome.r_multiple, "exit_price": outcome.exit_price,
            "exit_reason": outcome.exit_reason, "time_exit_kind": time_exit_kind,
            "exit_time_earliest_utc": exit_start.isoformat() if exit_start else None,
            "exit_time_latest_utc": exit_end.isoformat() if exit_end else None,
            "hold_hours_latest": (exit_end - entry_time).total_seconds() / 3600 if exit_end else None,
            "exit_delay_hours": (exit_end - horizon_end).total_seconds() / 3600
            if (exit_end and time_exit_kind == "closure_delayed") else 0.0 if exit_end else None,
            "executable_open_at_decision": first_open, **fields}


def process_signal(s: dict, now: datetime) -> dict:
    pair = s["pair"]
    entry_time = _parse(s["bar_close_utc"]).astimezone(timezone.utc)
    horizon_end = entry_time + timedelta(hours=MAX_LOOKAHEAD_HOURS)
    period = periods.classify_period(entry_time, horizon_end)
    base = {"pair": pair, "bar_close_utc": s["bar_close_utc"], "direction": s["direction"], "period": period,
            "atr": float(s["atr"]), "tech_score": float(s["tech_score"])}
    if period in ("excluded_beyond_validation", "purged_boundary_straddle"):
        return {**base, "category": period, "r_multiple": None}
    if horizon_end > now:
        return {**base, "category": "pending", "r_multiple": None}

    sig = _signal_dict(s)
    risk = abs(sig["entry"] - sig["stop"])
    base.update({"entry": sig["entry"], "stop": sig["stop"], "target": sig["target"], "risk": risk,
                 "risk_pips": eo.to_pips(risk, pair)})
    return {**base, **simulate_trade(pair, sig, entry_time, now)}


def main():
    now = datetime.now(timezone.utc)
    all_signals = list(csv.DictReader(open(REPO_ROOT / "alpha_phase0a" / "output_wp12" / "reproduced_signals.csv")))
    rows = [process_signal(s, now) for s in all_signals]
    out_path = REPO_ROOT / "ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS_V3.csv"
    fieldnames = sorted({k for r in rows for k in r})
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print("period:", Counter(r["period"] for r in rows), file=sys.stderr)
    print("category:", Counter(r["category"] for r in rows), file=sys.stderr)
    print("time_exit_kind:", Counter(r.get("time_exit_kind") for r in rows), file=sys.stderr)
    print(f"wrote {len(rows)} rows -> {out_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
