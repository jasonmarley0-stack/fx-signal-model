"""Project Alpha Phase 0B WP1: recompute ATR/trend/momentum/volatility-regime
for all 14 signals using the strict as-of-time pre-entry bars
(output_corrected/), and produce a before/after comparison against Phase
0A's original (look-ahead-contaminated) figures. Reuses
compute_forensics.py's own atr()/trend_direction_strength()/momentum()/
volatility_regime()/session_for_hour() unmodified -- the fix is entirely
in which bars are fed in, never in the feature formulas themselves.

Writes ALPHA_CORRECTED_MARKET_REGIMES.csv (new, versioned output -- Phase
0A's ALPHA_RECENT_MARKET_REGIMES.csv is left untouched) plus a before/after
comparison table printed to stdout for the WP1 report.
"""
import csv
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compute_forensics as cf  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
ORIGINAL_DIR = Path(__file__).resolve().parent / "output"
CORRECTED_DIR = Path(__file__).resolve().parent / "output_corrected"


def main():
    comparison_rows = []
    regime_rows = []
    for path in sorted(CORRECTED_DIR.glob("signal_*.json")):
        corrected_bundle = json.loads(path.read_text())
        signal = corrected_bundle["signal"]
        entry_time = datetime.fromisoformat(signal["logged_at"])
        corrected_bars = corrected_bundle["pre_entry_bars_h4_asof"]

        original_bundle = json.loads((ORIGINAL_DIR / path.name).read_text())
        original_bars = original_bundle["pre_entry_bars_h4"]

        before = cf.analyze_pre_entry(original_bars, entry_time)
        after = cf.analyze_pre_entry(corrected_bars, entry_time)

        comparison_rows.append({
            "signal_file": path.name, "pair": signal["pair"], "logged_at_utc": signal["logged_at"],
            "bars_before": before["pre_entry_bar_count"], "bars_after": after["pre_entry_bar_count"],
            "atr_before": before["pre_entry_atr_h4"], "atr_after": after["pre_entry_atr_h4"],
            "trend_direction_before": before["trend_direction"], "trend_direction_after": after["trend_direction"],
            "trend_strength_before": before["trend_strength_atr_units"], "trend_strength_after": after["trend_strength_atr_units"],
            "momentum_before": before["momentum_5bar_pct"], "momentum_after": after["momentum_5bar_pct"],
            "regime_before": before["volatility_regime"], "regime_after": after["volatility_regime"],
            "direction_flipped": before["trend_direction"] != after["trend_direction"],
            "regime_flipped": before["volatility_regime"] != after["volatility_regime"],
        })
        regime_rows.append({
            "signal_file": path.name, "logged_at_utc": signal["logged_at"], "pair": signal["pair"],
            "direction": signal["direction"], "entry": signal["entry"], "stop": signal["stop"],
            "target": signal["target"], "production_outcome": signal.get("outcome"),
            **after,
            "lookahead_candles_excluded": len(corrected_bundle["pre_entry_bars_h4_excluded_lookahead"]),
            "feature_basis": "strict_asof_time",
        })

    out_regimes = REPO_ROOT / "ALPHA_CORRECTED_MARKET_REGIMES.csv"
    with open(out_regimes, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(regime_rows[0].keys()))
        w.writeheader()
        w.writerows(regime_rows)
    print(f"wrote {len(regime_rows)} rows -> {out_regimes}", file=sys.stderr)

    flips_direction = sum(1 for r in comparison_rows if r["direction_flipped"])
    flips_regime = sum(1 for r in comparison_rows if r["regime_flipped"])
    print(f"\nBEFORE/AFTER SUMMARY: {flips_direction}/14 trend_direction flips, "
          f"{flips_regime}/14 volatility_regime flips when the look-ahead bar is removed\n", file=sys.stderr)
    for r in comparison_rows:
        print(f"{r['signal_file']:22s} {r['pair']:7s} bars {r['bars_before']}->{r['bars_after']} "
              f"atr {r['atr_before']:.4f}->{r['atr_after']:.4f} "
              f"trend {r['trend_direction_before']}->{r['trend_direction_after']}"
              f"{' **FLIP**' if r['direction_flipped'] else ''} "
              f"regime {r['regime_before']}->{r['regime_after']}"
              f"{' **FLIP**' if r['regime_flipped'] else ''}", file=sys.stderr)

    comp_path = Path(__file__).resolve().parent / "output_corrected" / "_before_after_comparison.json"
    comp_path.write_text(json.dumps(comparison_rows, indent=2, default=str))


if __name__ == "__main__":
    main()
