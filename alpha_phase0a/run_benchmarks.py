"""Project Alpha Phase 2 WP13: benchmark comparisons for Control C.

E (direction-matched random entry): for each real signal, a seeded random
entry at a DIFFERENT, randomly chosen H4 bar close on the SAME pair with
the SAME direction distribution -- isolates whether the real signals'
timing carries information beyond "this pair tended to move this way
during the window."

D (simple trend-following): a naive 20/50 H1-bar moving-average
crossover direction (no PESTLE, no discretionary thresholds, no ORB/
pattern components) at the same bar-close instants as the real signals,
for direct comparison against the canonical strategy's own directional
accuracy -- not a different sample.

Both use the SAME fixed-horizon measurement as Control C
(measurement.fixed_horizon_price), for a fair, like-for-like comparison.
"""
from __future__ import annotations

import csv
import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_platform as dp  # noqa: E402
import measurement as meas  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
DEVELOPMENT_VALIDATION_END = datetime(2026, 6, 5, tzinfo=timezone.utc)
HORIZONS_HOURS = [4, 8, 12, 24, 30]
SEED = 20261204


def _accuracy_at_horizons(pair: str, entry_time: datetime, direction: str, entry_price: float, now: datetime) -> dict:
    horizon_end = entry_time + timedelta(hours=30)
    if horizon_end > now:
        return {}
    window_df = dp.query_range(pair, "H1", entry_time, horizon_end + timedelta(hours=2))
    if window_df.empty:
        return {}
    side = "bid" if direction == "long" else "ask"
    candles = [{"side": side, "start_utc": t.isoformat(), "end_utc": (t + timedelta(hours=1)).isoformat(),
               "open": float(r["open"]), "high": float(r["high"]), "low": float(r["low"]), "close": float(r["close"])}
              for t, r in window_df.iterrows()]
    out = {}
    for h in HORIZONS_HOURS:
        r = meas.fixed_horizon_price(candles, entry_time, h)
        if r["price"] is None:
            out[f"correct_at_{h}h"] = None
            continue
        out[f"correct_at_{h}h"] = (r["price"] > entry_price) if direction == "long" else (r["price"] < entry_price)
    return out


def benchmark_e(real_signals: list[dict], now: datetime, rng: random.Random) -> list[dict]:
    """Direction-matched random entry: same pair+direction, a random H4
    bar-close timestamp drawn from the same pair's available history."""
    rows = []
    bars_by_pair: dict[str, list] = {}
    for s in real_signals:
        pair = s["pair"]
        if pair not in bars_by_pair:
            df = dp.query_range(pair, "H4", datetime(2021, 12, 4, tzinfo=timezone.utc), now)
            bars_by_pair[pair] = list(df.index)
        candidates = [t for t in bars_by_pair[pair] if t + timedelta(hours=34) <= now]
        if not candidates:
            continue
        rand_bar = rng.choice(candidates)
        entry_time = rand_bar + timedelta(hours=4)
        df_entry = dp.query_range(pair, "H4", rand_bar, entry_time)
        if df_entry.empty:
            continue
        entry_price = float(df_entry.iloc[0]["close"])
        acc = _accuracy_at_horizons(pair, entry_time, s["direction"], entry_price, now)
        if acc:
            rows.append({"pair": pair, "direction": s["direction"], "entry_time_utc": str(entry_time), **acc})
    return rows


def benchmark_d(real_signals: list[dict], now: datetime) -> list[dict]:
    """Simple 20/50 H1 moving-average crossover, evaluated at the SAME
    bar-close instants as the real signals (not a different sample)."""
    rows = []
    ma_cache: dict[str, object] = {}
    for s in real_signals:
        pair = s["pair"]
        entry_time = datetime.fromisoformat(s["bar_close_utc"])
        if pair not in ma_cache:
            df = dp.query_range(pair, "H1", entry_time - timedelta(days=400), now)
            ma_cache[pair] = df
        df = ma_cache[pair]
        hist = df[df.index <= entry_time]
        if len(hist) < 50:
            continue
        ma20, ma50 = hist["close"].tail(20).mean(), hist["close"].tail(50).mean()
        direction = "long" if ma20 > ma50 else "short"
        entry_price = float(hist.iloc[-1]["close"])
        acc = _accuracy_at_horizons(pair, entry_time, direction, entry_price, now)
        if acc:
            rows.append({"pair": pair, "direction": direction, "entry_time_utc": str(entry_time), **acc})
    return rows


def main():
    now = datetime.now(timezone.utc)
    all_signals = list(csv.DictReader(open(REPO_ROOT / "alpha_phase0a" / "output_wp12" / "reproduced_signals.csv")))
    authorized = [s for s in all_signals if datetime.fromisoformat(s["bar_close_utc"]) < DEVELOPMENT_VALIDATION_END]
    rng = random.Random(SEED)

    e_rows = benchmark_e(authorized, now, rng)
    d_rows = benchmark_d(authorized, now)
    print(f"Benchmark E (random, direction-matched): {len(e_rows)} scored", file=sys.stderr)
    print(f"Benchmark D (trend-following MA20/50): {len(d_rows)} scored", file=sys.stderr)

    out_path = REPO_ROOT / "alpha_phase0a" / "output_wp13" / "benchmarks.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    import json
    for h in HORIZONS_HOURS:
        e_vals = [r[f"correct_at_{h}h"] for r in e_rows if r.get(f"correct_at_{h}h") is not None]
        d_vals = [r[f"correct_at_{h}h"] for r in d_rows if r.get(f"correct_at_{h}h") is not None]
        e_acc = sum(e_vals) / len(e_vals) if e_vals else None
        d_acc = sum(d_vals) / len(d_vals) if d_vals else None
        print(f"{h}h: E(random)={e_acc:.1%} (n={len(e_vals)})  D(trend)={d_acc:.1%} (n={len(d_vals)})"
              if e_vals and d_vals else f"{h}h: insufficient data", file=sys.stderr)
    out_path.write_text(json.dumps({"benchmark_e": e_rows, "benchmark_d": d_rows}, indent=2, default=str))
    print(f"wrote {out_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
