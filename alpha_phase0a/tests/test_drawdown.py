import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import drawdown as dd


def _row(pair, entry_t, exit_t, r, entry=1.0, risk=0.01, direction="long"):
    return {"pair": pair, "bar_close_utc": entry_t, "exit_time_latest_utc": exit_t, "r_multiple": r,
            "entry": entry, "risk": risk, "direction": direction}


def test_max_drawdown_basic():
    out = dd.max_drawdown(np.array([0.0, 1.0, 3.0, 0.5, 2.0, -1.0]))
    assert out["max_drawdown_r"] == 4.0  # 3.0 peak -> -1.0 trough


def test_signal_order_and_exit_order_can_disagree():
    # trade A enters first but exits last (a long winner); B enters later, exits first (a loser)
    rows = [_row("EURUSD", "2026-01-05T00:00:00+00:00", "2026-01-07T00:00:00+00:00", 2.0),
            _row("EURUSD", "2026-01-05T06:00:00+00:00", "2026-01-05T12:00:00+00:00", -1.0)]
    sig = dd.signal_ordered(rows)      # +2 then -1 -> peak 2, dd 1
    ext = dd.exit_ordered(rows)        # -1 then +2 -> dd 1 from start 0 -> trough -1
    assert sig["max_drawdown_r"] == 1.0
    assert ext["max_drawdown_r"] == 1.0
    assert sig["final_r"] == ext["final_r"] == 1.0


def test_concurrent_mtm_sees_unrealised_drawdown_that_realised_curves_cannot():
    idx_end = pd.date_range("2026-01-05 01:00", periods=60, freq="h", tz="UTC")
    # price sags to -2R for the long mid-trade, then recovers; final realised R = +1
    prices = np.concatenate([np.full(10, 1.0), np.full(20, 0.98), np.full(30, 1.01)])
    closes = {"EURUSD": pd.Series(prices, index=idx_end)}
    rows = [_row("EURUSD", "2026-01-05T00:00:00+00:00", "2026-01-07T00:00:00+00:00", 1.0, entry=1.0, risk=0.01)]
    mtm = dd.concurrent_mtm(rows, closes)
    assert dd.signal_ordered(rows)["max_drawdown_r"] == 0.0
    assert dd.exit_ordered(rows)["max_drawdown_r"] == 0.0
    assert mtm["max_drawdown_r"] >= 1.9   # ~2R unrealised hole that realised-only curves cannot see
    assert mtm["max_concurrent_positions"] == 1


def test_concurrency_counts_overlapping_positions():
    idx_end = pd.date_range("2026-01-05 01:00", periods=72, freq="h", tz="UTC")
    closes = {"EURUSD": pd.Series(1.0, index=idx_end), "GBPUSD": pd.Series(1.0, index=idx_end)}
    rows = [_row("EURUSD", "2026-01-05T00:00:00+00:00", "2026-01-06T00:00:00+00:00", 0.0),
            _row("GBPUSD", "2026-01-05T12:00:00+00:00", "2026-01-06T12:00:00+00:00", 0.0)]
    assert dd.concurrent_mtm(rows, closes)["max_concurrent_positions"] == 2
