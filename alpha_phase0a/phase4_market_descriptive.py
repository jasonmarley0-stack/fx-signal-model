"""Project Alpha Phase 4 (WP23): market-descriptive cost-to-risk arithmetic. NO signal, return or strategy is computed.

Inputs: stored H1 mid candles (to build NY-day bars and ATR14) and ALPHA_HISTORICAL_SPREAD_DISTRIBUTIONS.csv (5-day observed
spreads) and src/spreads.py (static snapshot). Output: for each pair, the one-full-spread round-trip cost expressed in R,
where R = 2.0 x median ATR14 of NY-day bars (the CSC risk unit). Disclosure: the full stored range (2021-12-05..2026-12-03,
including the Phase 1 embargo window) is used because ATR is an unconditional market statistic.
"""
from __future__ import annotations

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "src"))
import data_platform as dp  # noqa: E402
from spreads import SPREADS  # noqa: E402

PAIRS = ["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "USDCAD", "NZDUSD"]


def main() -> pd.DataFrame:
    sp = pd.read_csv(REPO / "ALPHA_HISTORICAL_SPREAD_DISTRIBUTIONS.csv").set_index("pair")
    rows = []
    for p in PAIRS:
        h = dp.query_range(p, "H1", pd.Timestamp("2021-12-05", tz="UTC"), pd.Timestamp("2026-12-04", tz="UTC"))
        ny = h.index.tz_convert("America/New_York")
        day = pd.to_datetime((ny + pd.Timedelta(hours=7)).date)      # 17:00 New York starts the next trading day
        h = h.assign(day=day)
        d = h.groupby("day").agg(h=("high", "max"), l=("low", "min"), c=("close", "last"), n=("open", "size"))
        d = d[(d.index.dayofweek < 5) & (d["n"] >= 12)]
        pc = d["c"].shift(1)
        tr = np.maximum(d["h"] - d["l"], np.maximum((d["h"] - pc).abs(), (d["l"] - pc).abs()))
        atr = tr.rolling(14).mean().dropna()
        r_unit = 2.0 * float(atr.median())
        rows.append({"pair": p, "valid_trading_days": int(len(d)), "median_atr14_price": float(atr.median()), "R_unit_price": r_unit,
                     "cost_R_observed_p50": float(sp.loc[p, "median"]) / r_unit, "cost_R_observed_p95": float(sp.loc[p, "p95"]) / r_unit,
                     "cost_R_static_snapshot": SPREADS[p] / r_unit})
    out = pd.DataFrame(rows)
    (HERE / "output_phase4").mkdir(exist_ok=True)
    out.to_csv(HERE / "output_phase4" / "cost_to_risk_arithmetic.csv", index=False)
    return out


if __name__ == "__main__":
    print(main().round(5).to_string(index=False))
