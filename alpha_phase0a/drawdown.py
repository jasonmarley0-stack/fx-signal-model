"""Project Alpha Phase 3 Gate D (reconciliation point 5): three distinct drawdown definitions.

 * signal-ordered : trades sorted by ENTRY time, cumulative R added at entry. Mixes in the P&L of trades
                    that have not closed yet, so it is an ordering convention, not an equity curve.
 * exit-ordered   : trades sorted by EXIT time (latest possible exit instant), cumulative REALISED R. This is the
                    realised equity curve of a book that takes every signal at 1R risk.
 * concurrent MTM : hourly mark-to-market equity of the whole concurrent book: realised R of closed trades plus the
                    open (unrealised) R of every open trade valued at the latest H1 close. Peak-to-trough on this
                    curve is the drawdown a live account holding every signal would actually have experienced
                    (at hourly resolution).
All three are in R (1R = each trade's own initial risk); none assumes position-size scaling or netting across pairs.
"""
from __future__ import annotations

from datetime import datetime

import numpy as np
import pandas as pd


def max_drawdown(path: np.ndarray) -> dict:
    """path includes the starting value. Returns depth (R) and the index range of the worst peak-to-trough."""
    if len(path) == 0:
        return {"max_drawdown_r": 0.0, "peak_index": None, "trough_index": None}
    peaks = np.maximum.accumulate(path)
    dd = peaks - path
    trough = int(np.argmax(dd))
    peak = int(np.argmax(path[: trough + 1])) if trough >= 0 else 0
    return {"max_drawdown_r": float(dd[trough]), "peak_index": peak, "trough_index": trough}


def _dt(s: str) -> datetime:
    return datetime.fromisoformat(s)


def signal_ordered(rows: list[dict]) -> dict:
    ordered = sorted((r for r in rows if r.get("r_multiple") not in (None, "")),
                     key=lambda r: (r["bar_close_utc"], r["pair"]))
    path = np.concatenate([[0.0], np.cumsum([float(r["r_multiple"]) for r in ordered])])
    return {"n": len(ordered), "final_r": float(path[-1]), **max_drawdown(path)}


def exit_ordered(rows: list[dict], exit_field: str = "exit_time_latest_utc") -> dict:
    ordered = sorted((r for r in rows if r.get("r_multiple") not in (None, "") and r.get(exit_field)),
                     key=lambda r: (r[exit_field], r["pair"]))
    path = np.concatenate([[0.0], np.cumsum([float(r["r_multiple"]) for r in ordered])])
    return {"n": len(ordered), "final_r": float(path[-1]), "exit_field": exit_field, **max_drawdown(path)}


def concurrent_mtm(rows: list[dict], close_by_end: dict[str, pd.Series], exit_field: str = "exit_time_latest_utc") -> dict:
    """close_by_end[pair]: Series of H1 closes indexed by the bar's END timestamp (UTC)."""
    pos = [r for r in rows if r.get("r_multiple") not in (None, "") and r.get(exit_field)]
    if not pos:
        return {"n": 0, "max_drawdown_r": 0.0}
    entries = [pd.Timestamp(_dt(r["bar_close_utc"])).tz_convert("UTC") for r in pos]
    exits = [pd.Timestamp(_dt(r[exit_field])).tz_convert("UTC") for r in pos]
    t0, t1 = min(entries).floor("h"), max(exits).ceil("h")
    grid = pd.date_range(t0, t1, freq="h", tz="UTC")
    T = len(grid)
    equity = np.zeros(T)
    open_count = np.zeros(T + 1)
    realised_tail = np.zeros(T + 1)
    cache = {pair: s.reindex(grid, method="ffill") for pair, s in close_by_end.items()}
    for r, e, x in zip(pos, entries, exits):
        ei, xi = int(grid.get_indexer([e.floor("h")], method="pad")[0]), int(grid.get_indexer([x.ceil("h")], method="backfill")[0])
        xi = max(xi, ei)
        entry, risk = float(r["entry"]), float(r["risk"])
        sign = 1.0 if r["direction"] == "long" else -1.0
        prices = cache[r["pair"]].to_numpy()[ei + 1: xi]
        if len(prices):
            equity[ei + 1: xi] += np.nan_to_num(sign * (prices - entry) / risk, nan=0.0)
        realised_tail[xi] += float(r["r_multiple"])
        open_count[ei] += 1
        open_count[xi] -= 1
    equity += np.cumsum(realised_tail[:T])
    conc = np.cumsum(open_count[:T])
    dd = max_drawdown(np.concatenate([[0.0], equity]))
    return {"n": len(pos), "final_r": float(equity[-1]), **dd,
            "peak_time": str(grid[dd["peak_index"] - 1]) if dd["peak_index"] else None,
            "trough_time": str(grid[dd["trough_index"] - 1]) if dd["trough_index"] else None,
            "max_concurrent_positions": int(conc.max()), "mean_concurrent_when_open": float(conc[conc > 0].mean()),
            "p95_concurrent_positions": float(np.percentile(conc, 95)), "hours_with_open_positions": int((conc > 0).sum())}
