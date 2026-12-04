"""Project Alpha Phase 0B WP5A: analyze the spread sample pulled by
wp5a_spread_research.py into ALPHA_HISTORICAL_SPREAD_DISTRIBUTIONS.csv
and the static-vs-observed comparison. Descriptive only.
"""
import csv
import json
import statistics
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import measurement as meas  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(__file__).resolve().parent / "output_wp5a"
PAIRS = ["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "USDCAD", "NZDUSD"]

sys.path.insert(0, str(REPO_ROOT / "src"))
from spreads import SPREADS, get_spread  # noqa: E402

ATR_FLOOR_MULTIPLE = 1.5
SPREAD_FLOOR_MULTIPLE = 10


def percentile(sorted_vals, p):
    if not sorted_vals:
        return None
    k = (len(sorted_vals) - 1) * p / 100
    f, c = int(k), min(int(k) + 1, len(sorted_vals) - 1)
    if f == c:
        return sorted_vals[f]
    return sorted_vals[f] + (sorted_vals[c] - sorted_vals[f]) * (k - f)


def session_for(t: datetime) -> str:
    return meas_session(t)


def meas_session(t: datetime) -> str:
    from compute_forensics import session_for_hour
    return session_for_hour(t.hour)


def is_rollover_window(t: datetime) -> bool:
    """21:00-23:00 UTC -- the daily NY-close/Asia-open rollover window
    repeatedly implicated in this project's own evidence gaps (signal_2,
    signal_11's earlier-gap finding)."""
    return 21 <= t.hour < 23


def main():
    rows_out = []
    static_vs_observed = []
    floor_binding_summary = []

    for pair in PAIRS:
        d = json.loads((DATA_DIR / f"{pair}_spreads.json").read_text())
        spreads = sorted(r["spread"] for r in d["rows"])
        if not spreads:
            continue
        by_session: dict[str, list[float]] = {}
        rollover_spreads = []
        for r in d["rows"]:
            t = datetime.fromisoformat(r["time_utc"])
            by_session.setdefault(meas_session(t), []).append(r["spread"])
            if is_rollover_window(t):
                rollover_spreads.append(r["spread"])

        static_spread = get_spread(pair)
        observed_median = statistics.median(spreads)
        rows_out.append({
            "pair": pair, "n_observations": len(spreads),
            "median": observed_median, "mean": statistics.fmean(spreads),
            "p75": percentile(spreads, 75), "p90": percentile(spreads, 90),
            "p95": percentile(spreads, 95), "p99": percentile(spreads, 99),
            "max_observed": spreads[-1],
            "static_configured_spread": static_spread,
            "static_vs_observed_median_ratio": static_spread / observed_median if observed_median else None,
            "rollover_median": statistics.median(rollover_spreads) if rollover_spreads else None,
            "rollover_n": len(rollover_spreads),
            "sample_start_utc": d["sample_start_utc"], "sample_end_utc": d["sample_end_utc"],
        })
        for session, vals in by_session.items():
            static_vs_observed.append({
                "pair": pair, "session": session, "n": len(vals),
                "median_spread": statistics.median(vals), "mean_spread": statistics.fmean(vals),
            })

    out_path = REPO_ROOT / "ALPHA_HISTORICAL_SPREAD_DISTRIBUTIONS.csv"
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()))
        w.writeheader()
        w.writerows(rows_out)
    print(f"wrote {len(rows_out)} pair-level rows -> {out_path}", file=sys.stderr)

    by_session_path = REPO_ROOT / "alpha_phase0a" / "output_wp5a" / "_by_session.csv"
    with open(by_session_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(static_vs_observed[0].keys()))
        w.writeheader()
        w.writerows(static_vs_observed)
    print(f"wrote by-session breakdown -> {by_session_path}", file=sys.stderr)

    # Spread at the 14 signal timestamps, where evidence permits (nearest observed spread within 60s)
    perf_path = Path("/Users/jasonmarley/Documents/ChatGPT/Signal IQ - FX/audit/2026-12-03-independent-strategy-performance/input/performance.json")
    signal_spreads = []
    if perf_path.exists():
        perf = json.loads(perf_path.read_text())
        for s in perf["signals"][-14:]:
            pair = s["pair"]
            data_path = DATA_DIR / f"{pair}_spreads.json"
            if not data_path.exists():
                signal_spreads.append({"pair": pair, "logged_at_utc": s["logged_at"], "spread_at_signal": None,
                                       "note": "signal time outside WP5A's 5-day sample window"})
                continue
            d = json.loads(data_path.read_text())
            sig_t = datetime.fromisoformat(s["logged_at"])
            candidates = [r for r in d["rows"] if abs((datetime.fromisoformat(r["time_utc"]) - sig_t).total_seconds()) <= 60]
            if candidates:
                closest = min(candidates, key=lambda r: abs((datetime.fromisoformat(r["time_utc"]) - sig_t).total_seconds()))
                signal_spreads.append({"pair": pair, "logged_at_utc": s["logged_at"],
                                       "spread_at_signal": closest["spread"], "note": "matched within 60s"})
            else:
                signal_spreads.append({"pair": pair, "logged_at_utc": s["logged_at"], "spread_at_signal": None,
                                       "note": "signal time outside WP5A's 5-day sample window"})
    print("\n=== spread at the 14 signal timestamps (where evidence permits) ===", file=sys.stderr)
    for r in signal_spreads:
        print(r, file=sys.stderr)

    # Floor-binding frequency: for each observed spread, is 10*spread > 1.5*ATR?
    # Using the pre-entry ATR already computed for the 14 signals (ALPHA_CORRECTED_MARKET_REGIMES.csv)
    # as a representative ATR per pair, applied against the full observed spread distribution.
    regimes_path = REPO_ROOT / "ALPHA_CORRECTED_MARKET_REGIMES.csv"
    atr_by_pair: dict[str, list[float]] = {}
    if regimes_path.exists():
        for row in csv.DictReader(open(regimes_path)):
            if row.get("pre_entry_atr_h4"):
                atr_by_pair.setdefault(row["pair"], []).append(float(row["pre_entry_atr_h4"]))

    print("\n=== floor-binding frequency (10x observed spread > 1.5x representative ATR) ===", file=sys.stderr)
    for row in rows_out:
        pair = row["pair"]
        atrs = atr_by_pair.get(pair, [])
        if not atrs:
            continue
        rep_atr = statistics.fmean(atrs)
        d = json.loads((DATA_DIR / f"{pair}_spreads.json").read_text())
        spreads_list = [r["spread"] for r in d["rows"]]
        binding = sum(1 for s in spreads_list if SPREAD_FLOOR_MULTIPLE * s > ATR_FLOOR_MULTIPLE * rep_atr)
        pct = 100 * binding / len(spreads_list)
        print(f"{pair}: representative ATR={rep_atr:.6f}, floor binds in {binding}/{len(spreads_list)} "
              f"({pct:.1f}%) of observed spread samples", file=sys.stderr)


if __name__ == "__main__":
    main()
