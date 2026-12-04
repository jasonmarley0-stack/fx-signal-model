"""Project Alpha Phase 2 WP12: systematic parity check between the
canonical reproduction's fired signals and the 14 known real recent
signals (performance.json's last 14 records).

For each real signal, finds the H4 bar that was ACTUALLY the latest
CLOSED bar at the real signal's exact timestamp (not an adjacent row --
OANDA's H4 index is the bar's OPEN time, so the latest closed bar as of
time T is the one whose open+4h <= T), and compares the reproduction's
decision for that exact bar against the real signal's recorded fields.
"""
import csv
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_platform as dp  # noqa: E402
from strategies.composite import technical_score  # noqa: E402
from combiner import combine_signal  # noqa: E402

PESTLE_SCORE = 0.0
ALPHA = 1.0


def latest_closed_bar_time(pair: str, at_time: datetime):
    df = dp.query_range(pair, "H4", at_time - timedelta(days=5), at_time)
    closed = df[df.index + timedelta(hours=4) <= at_time]
    if closed.empty:
        return None
    return closed.index[-1]


def main():
    perf_path = Path("/Users/jasonmarley/Documents/ChatGPT/Signal IQ - FX/audit/2026-12-03-independent-strategy-performance/input/performance.json")
    perf = json.loads(perf_path.read_text())
    last14 = perf["signals"][-14:]

    rows = []
    for real in last14:
        pair = real["pair"]
        real_time = datetime.fromisoformat(real["logged_at"])
        bar_time = latest_closed_bar_time(pair, real_time)
        row = {
            "pair": pair, "real_logged_at_utc": real["logged_at"], "real_direction": real["direction"],
            "real_combined_score": real["combined_score"], "real_entry": real["entry"],
            "matched_bar_close_utc": None, "reproduced_direction": None, "reproduced_combined_score": None,
            "reproduced_entry_substitute": None, "direction_match": None, "score_match": None,
            "entry_price_delta": None, "bars_available": bar_time is not None,
        }
        if bar_time is not None:
            df_full = dp.query_range(pair, "H4", bar_time - timedelta(days=30), bar_time + timedelta(hours=4))
            scored = technical_score(df_full)
            if bar_time in scored.index:
                srow = scored.loc[bar_time]
                tech_score, atr_value = float(srow["tech_score"]), float(srow["atr"])
                entry_sub = float(df_full.loc[bar_time, "close"])
                sig = combine_signal(pair=pair, entry=entry_sub, atr_value=atr_value, tech_score=tech_score,
                                     pestle_score=PESTLE_SCORE, alpha=ALPHA)
                row["matched_bar_close_utc"] = str(bar_time + timedelta(hours=4))
                row["reproduced_direction"] = sig.direction
                row["reproduced_combined_score"] = sig.combined_score
                row["reproduced_entry_substitute"] = entry_sub
                row["direction_match"] = sig.direction == real["direction"]
                row["score_match"] = abs(sig.combined_score - real["combined_score"]) < 1e-9
                row["entry_price_delta"] = entry_sub - real["entry"]
        rows.append(row)

    out_path = Path(__file__).resolve().parent.parent / "ALPHA_SIGNAL_PARITY_RESULTS.csv"
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows -> {out_path}", file=sys.stderr)
    for r in rows:
        print(f"{r['pair']:7s} real={r['real_direction']:5s}/{r['real_combined_score']:+.2f} "
              f"repro={str(r['reproduced_direction']):5s}/{r['reproduced_combined_score']} "
              f"dir_match={r['direction_match']} score_match={r['score_match']} "
              f"entry_delta={r['entry_price_delta']}", file=sys.stderr)


if __name__ == "__main__":
    main()
