"""Project Alpha Phase 2 WP12: historical reproduction of the canonical
deployed A3 (live_scanner.py) strategy.

Uses the EXACT canonical source -- technical_score() with its DEFAULT_WEIGHTS
(src/strategies/composite.py), combine_signal() with live_scanner.py's own
local ALPHA=1.0 and pestle_score=0.0 (confirmed in
ALPHA_CANONICAL_STRATEGY_REGISTER.md), the static spread floor
(src/spreads.py, unmodified), and live_scanner.py's own direction-change-
only duplicate suppression -- applied bar-by-bar over acquired historical
H4 data from WP10's data_platform.

This is explicitly a REPRODUCTION of today's strategy applied to
historical data, never a claim that this configuration was actually
running five years ago (it was not -- A3 was deployed 2026-09-23). One
necessary, flagged substitution: live_scanner.py's real entry price comes
from fetch_current_price() (a live tick at decision time); no historical
tick-by-tick price series exists for arbitrary past moments at this
project's acquired granularity, so this reproduction uses the deciding
H4 bar's own close as the entry price, and reports the resulting
indicative-vs-real-entry discrepancy wherever a known real signal exists
to compare against (the 14-signal parity check).

Never fabricates historical PESTLE evidence -- pestle_score=0.0 is exactly
what A3 actually used, not a historical gap being papered over.
"""
from __future__ import annotations

import csv
import json
import sys
from datetime import timedelta
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from strategies.composite import technical_score  # noqa: E402
from combiner import combine_signal  # noqa: E402
import data_platform as dp  # noqa: E402

ALPHA = 1.0           # live_scanner.py's own local constant, confirmed, not combiner.py's 0.6 default
PESTLE_SCORE = 0.0     # what A3 actually used -- never fabricated
WARMUP_BARS = 60       # live_scanner.py's own guard: len(df) < 60 -> skip


def reproduce_pair(pair: str, start, end) -> list[dict]:
    """Returns every bar-close decision across [start, end), with a
    `fired` flag marking exactly the signals live_scanner.py's own
    direction-change-only dedup would have logged."""
    df = dp.query_range(pair, "H4", start, end)
    if df.empty:
        return []
    scored = technical_score(df)  # the exact canonical function, unmodified

    results = []
    last_fired_direction = None
    for i in range(WARMUP_BARS, len(scored)):
        row = scored.iloc[i]
        bar_time = scored.index[i]
        tech_score, atr_value = float(row["tech_score"]), float(row["atr"])
        if tech_score != tech_score or atr_value != atr_value or atr_value == 0:  # NaN guard, matches observe.py's own
            continue
        entry_price_substitute = float(df.loc[bar_time, "close"])  # flagged substitution -- see module docstring

        sig = combine_signal(pair=pair, entry=entry_price_substitute, atr_value=atr_value,
                             tech_score=tech_score, pestle_score=PESTLE_SCORE, alpha=ALPHA)

        # performance_scorer.py's own docstring: "every fired (non-no_trade)
        # signal in signals_log/" gets scored -- a transition INTO no_trade
        # is a real direction change that live_scanner.py would log, but it
        # is never a tradeable signal (combine_signal() gives it
        # stop=target=entry, zero risk/reward) and production's own
        # pipeline excludes it before scoring. Excluding it here too was
        # missed in the first pass and caught by an implausible ~15% win
        # rate across the whole historical sample -- a no_trade "signal"
        # trivially registers as an immediate stop-hit once risk=0,
        # which was silently inflating the apparent loss rate.
        fired = (last_fired_direction is not None and sig.direction != last_fired_direction
                and sig.direction != "no_trade")
        last_fired_direction = sig.direction

        results.append({
            # bar_time (scored.index[i]) is OANDA's own H4 bar OPEN time,
            # not its close -- confirmed directly and fixed here after it
            # caused a real, caught bug downstream (run_controls.py had
            # treated an earlier "bar_close_utc" field holding this same
            # open time as the actual decision instant, producing a
            # spurious 0.0% directional "accuracy" at the 4h horizon,
            # since that effectively asked for the price at the SAME
            # instant as entry_price_substitute itself). Both the true
            # open and the true close are stored now, explicitly labeled,
            # so this cannot silently recur.
            "pair": pair, "bar_open_utc": str(bar_time), "bar_close_utc": str(bar_time + timedelta(hours=4)),
            "tech_score": tech_score, "atr": atr_value,
            "entry_price_substitute": entry_price_substitute, "direction": sig.direction,
            "confidence": sig.confidence, "combined_score": sig.combined_score,
            "stop_loss_range": list(sig.stop_loss_range), "take_profit_range": list(sig.take_profit_range),
            "fired": fired,
        })
    return results


def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--pairs", nargs="+", default=["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "USDCAD", "NZDUSD"])
    p.add_argument("--start", required=True)
    p.add_argument("--end", required=True)
    p.add_argument("--out", required=True)
    args = p.parse_args()

    from datetime import datetime, timezone
    start = datetime.fromisoformat(args.start).replace(tzinfo=timezone.utc)
    end = datetime.fromisoformat(args.end).replace(tzinfo=timezone.utc)

    all_fired = []
    for pair in args.pairs:
        decisions = reproduce_pair(pair, start, end)
        fired = [d for d in decisions if d["fired"]]
        all_fired.extend(fired)
        print(f"{pair}: {len(decisions)} bar-close decisions, {len(fired)} fired (direction-change) signals",
              file=sys.stderr)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", newline="") as f:
        if all_fired:
            w = csv.DictWriter(f, fieldnames=list(all_fired[0].keys()))
            w.writeheader()
            w.writerows(all_fired)
    print(f"wrote {len(all_fired)} fired signals -> {out_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
