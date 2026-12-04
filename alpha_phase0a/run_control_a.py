"""Project Alpha Phase 2 WP13: Control A (legacy reproduction).

Runs performance_scorer.py's own, UNMODIFIED score_trade_outcome() --
including its WP3-confirmed M30-bucket boundary defect, preserved
deliberately for diagnostic comparison, never patched -- against a
seeded, reproducible random sample of the authorised development+
validation signals.

Scope note, stated once rather than buried: running this on all ~3,300
authorised signals would require one targeted M30 acquisition per
signal (each window is bounded, <=30h, so one request per signal) --
resource-feasible but not completed in this pass; a seeded sample of
SAMPLE_SIZE signals is used instead, explicitly flagged as a scope
limitation in ALPHA_HISTORICAL_PERFORMANCE_REPORT.md, not silently
presented as the full set.
"""
from __future__ import annotations

import ast
import csv
import random
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from performance_scorer import score_trade_outcome, MAX_LOOKAHEAD_HOURS  # noqa: E402
from data.oanda import fetch_oanda_candles  # noqa: E402
import data_platform as dp  # noqa: E402

SAMPLE_SIZE = 300
SEED = 20261204  # today's date at the time this phase ran -- fixed, documented, reproducible
DEVELOPMENT_VALIDATION_END = datetime(2026, 6, 5, tzinfo=timezone.utc)


def main():
    now = datetime.now(timezone.utc)
    all_signals = list(csv.DictReader(open(REPO_ROOT / "alpha_phase0a" / "output_wp12" / "reproduced_signals.csv")))
    authorized = [s for s in all_signals if datetime.fromisoformat(s["bar_close_utc"]) < DEVELOPMENT_VALIDATION_END
                 and datetime.fromisoformat(s["bar_close_utc"]) + timedelta(hours=MAX_LOOKAHEAD_HOURS) <= now]

    rng = random.Random(SEED)
    sample = rng.sample(authorized, min(SAMPLE_SIZE, len(authorized)))
    print(f"sampled {len(sample)} of {len(authorized)} authorised, resolvable signals (seed={SEED})", file=sys.stderr)

    rows = []
    for i, s in enumerate(sample):
        pair = s["pair"]
        entry_time = datetime.fromisoformat(s["bar_close_utc"])
        sl = ast.literal_eval(s["stop_loss_range"])
        tp = ast.literal_eval(s["take_profit_range"])
        legacy_signal = {
            "pair": pair, "direction": s["direction"], "entry": float(s["entry_price_substitute"]),
            "stop_loss_range": sl, "take_profit_range": tp, "logged_at": s["bar_close_utc"],
        }
        try:
            result = score_trade_outcome(legacy_signal)  # the real, unmodified production function -- live fetch, no cache
            time.sleep(0.5)  # rate-limit-aware pacing, same convention as data_platform.py
            rows.append({"pair": pair, "bar_close_utc": s["bar_close_utc"], "direction": s["direction"],
                        "entry": legacy_signal["entry"], **result, "error": None})
        except Exception as exc:
            rows.append({"pair": pair, "bar_close_utc": s["bar_close_utc"], "direction": s["direction"],
                        "entry": legacy_signal["entry"], "stop": None, "target": None, "outcome": None,
                        "exit_price": None, "r_multiple": None, "error": str(exc)})
        if (i + 1) % 50 == 0:
            print(f"  {i+1}/{len(sample)} scored", file=sys.stderr)

    out_path = REPO_ROOT / "ALPHA_CONTROL_A_RESULTS.csv"
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    errors = sum(1 for r in rows if r["error"])
    print(f"wrote {len(rows)} rows ({errors} errors) -> {out_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
