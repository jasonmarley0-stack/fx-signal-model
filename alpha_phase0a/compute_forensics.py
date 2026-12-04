"""Project Alpha Phase 0A WP3: trade forensics and market regimes from the
WP2 extraction bundles. Reads alpha_phase0a/output/signal_*.json, writes
ALPHA_RECENT_TRADE_FORENSICS.csv and ALPHA_RECENT_MARKET_REGIMES.csv.

No formal, verified measurement contract exists for this strategy (unlike
V2's research_gap_evidence.py) -- every row here is explicitly labeled
"exploratory" per the brief's own instruction, not presented as an
authoritative outcome determination. Same-candle ambiguity (a bar whose
high/low spans both stop and target) is preserved and flagged, never
silently resolved by assumption.

Convention: long exits use the bid side, short exits use the ask side
(per the brief). Stop takes precedence over target on an ambiguous bar
(matches performance_scorer.py's own convention).
"""
from __future__ import annotations

import csv
import json
import statistics
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

OUTPUT_DIR = Path(__file__).resolve().parent / "output"
FIXED_HORIZONS_HOURS = [1, 4, 8, 12, 24, 30]
SESSION_BOUNDARIES_UTC = [  # (start_hour, end_hour, name) -- standard FX session convention, UTC
    (0, 7, "Asia"), (7, 8, "Asia/London overlap"), (8, 12, "London"),
    (12, 13, "London/NY overlap"), (13, 17, "NY"), (17, 21, "NY/late"), (21, 24, "Asia (early)"),
]


def session_for_hour(hour: int) -> str:
    for start, end, name in SESSION_BOUNDARIES_UTC:
        if start <= hour < end:
            return name
    return "unknown"


def atr(bars: list[dict], period: int = 14) -> float | None:
    """Standard True Range average over the last `period` bars."""
    if len(bars) < period + 1:
        return None
    trs = []
    for i in range(1, len(bars)):
        h, l, pc = bars[i]["high"], bars[i]["low"], bars[i - 1]["close"]
        trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    return statistics.fmean(trs[-period:])


def trend_direction_strength(bars: list[dict], lookback: int = 20) -> tuple[str, float | None]:
    """Simple close-vs-N-bars-ago direction, strength normalized by ATR so
    it's comparable across pairs/volatility regimes."""
    if len(bars) < lookback + 1:
        return "insufficient_data", None
    delta = bars[-1]["close"] - bars[-1 - lookback]["close"]
    a = atr(bars)
    direction = "up" if delta > 0 else ("down" if delta < 0 else "flat")
    strength = abs(delta) / a if a else None
    return direction, strength


def momentum(bars: list[dict], lookback: int = 5) -> float | None:
    """Simple rate of change over the last `lookback` bars, as a fraction."""
    if len(bars) < lookback + 1:
        return None
    prev = bars[-1 - lookback]["close"]
    if prev == 0:
        return None
    return (bars[-1]["close"] - prev) / prev


def volatility_regime(bars: list[dict], current_atr: float | None) -> str:
    """Percentile rank of the CURRENT 14-bar ATR against the ATR computed
    at every point across the pre-entry window -- a relative regime label,
    not an absolute threshold (meaningful across different pairs)."""
    if current_atr is None or len(bars) < 30:
        return "insufficient_data"
    history = []
    for end in range(15, len(bars)):
        a = atr(bars[:end])
        if a is not None:
            history.append(a)
    if not history:
        return "insufficient_data"
    rank = sum(1 for a in history if a <= current_atr) / len(history)
    if rank >= 0.75:
        return "high"
    if rank <= 0.25:
        return "low"
    return "medium"


def side_for_direction(direction: str) -> str:
    return "bid" if direction == "long" else "ask"


def corroborate_production_outcome(signal: dict, candles: list[dict]) -> dict:
    """Independently checks whether production's own stop/target outcome
    (computed by performance_scorer.py's score_trade_outcome() from M30
    MID-price OHLC) is reproducible against this phase's independently
    fetched S5 bid/ask data, using the matching MID price at every common
    S5 timestamp (apples-to-apples against production's own "price":"M"
    convention) -- never silently assumed to agree."""
    outcome = signal.get("outcome")
    if outcome not in ("target", "stop"):
        return {"production_outcome_corroborated": None, "corroboration_note": "not applicable (not resolved)"}
    long = signal["direction"] == "long"
    bid = {c["start_utc"]: c for c in candles if c["side"] == "bid"}
    ask = {c["start_utc"]: c for c in candles if c["side"] == "ask"}
    common = sorted(set(bid) & set(ask))
    if not common:
        return {"production_outcome_corroborated": None, "corroboration_note": "no common bid/ask timestamps"}
    level = signal["target"] if outcome == "target" else signal["stop"]
    if outcome == "target":
        extreme = max((bid[t]["high"] + ask[t]["high"]) / 2 for t in common) if long else \
                  min((bid[t]["high"] + ask[t]["high"]) / 2 for t in common)
        reached = extreme >= level if long else extreme <= level
    else:
        extreme = min((bid[t]["low"] + ask[t]["low"]) / 2 for t in common) if long else \
                  max((bid[t]["low"] + ask[t]["low"]) / 2 for t in common)
        reached = extreme <= level if long else extreme >= level
    gap = abs(level - extreme)
    return {
        "production_outcome_corroborated": reached,
        "corroboration_note": (f"independently confirmed ({outcome} level {level:.4f}, best S5-mid {extreme:.4f})"
                               if reached else
                               f"NOT independently reproduced: best S5-mid {extreme:.4f} fell {gap:.4f} short of "
                               f"the {outcome} level {level:.4f} production recorded"),
    }


def analyze_post_entry(signal: dict, candles: list[dict]) -> dict:
    direction = signal["direction"]
    entry = signal["entry"]
    stop, target = signal["stop"], signal["target"]
    side = side_for_direction(direction)
    long = direction == "long"

    side_bars = sorted((c for c in candles if c["side"] == side), key=lambda c: c["start_utc"])
    entry_time = datetime.fromisoformat(signal["logged_at"])

    result = {
        "post_entry_side_bar_count": len(side_bars),
        "mfe_price_distance": None, "mfe_r_multiple": None, "time_to_mfe_hours": None,
        "mae_price_distance": None, "mae_r_multiple": None, "time_to_mae_hours": None,
        "first_barrier_breach": "none_observed", "time_to_first_breach_hours": None,
        "breach_ambiguous_same_bar": False,
        "evidence_classification": "exploratory",
    }
    risk = abs(entry - stop)
    if not side_bars or risk == 0:
        result["evidence_classification"] = "exploratory_insufficient_evidence"
        for h in FIXED_HORIZONS_HOURS:
            result[f"price_at_{h}h"] = None
        return result

    best_favorable = entry  # running best (highest for long, lowest for short)
    best_favorable_time = None
    worst_adverse = entry
    worst_adverse_time = None
    breach_found = False

    for bar in side_bars:
        t = datetime.fromisoformat(bar["start_utc"])
        hi, lo = bar["high"], bar["low"]
        fav_candidate = hi if long else lo
        adv_candidate = lo if long else hi
        if (long and fav_candidate > best_favorable) or (not long and fav_candidate < best_favorable):
            best_favorable, best_favorable_time = fav_candidate, t
        if (long and adv_candidate < worst_adverse) or (not long and adv_candidate > worst_adverse):
            worst_adverse, worst_adverse_time = adv_candidate, t

        if not breach_found:
            hit_stop = (lo <= stop) if long else (hi >= stop)
            hit_target = (hi >= target) if long else (lo <= target)
            if hit_stop and hit_target:
                result["first_barrier_breach"] = "stop"  # conservative precedence, same convention as performance_scorer.py
                result["breach_ambiguous_same_bar"] = True
                result["time_to_first_breach_hours"] = (t - entry_time).total_seconds() / 3600
                breach_found = True
            elif hit_stop:
                result["first_barrier_breach"] = "stop"
                result["time_to_first_breach_hours"] = (t - entry_time).total_seconds() / 3600
                breach_found = True
            elif hit_target:
                result["first_barrier_breach"] = "target"
                result["time_to_first_breach_hours"] = (t - entry_time).total_seconds() / 3600
                breach_found = True

    result["mfe_price_distance"] = abs(best_favorable - entry)
    result["mfe_r_multiple"] = result["mfe_price_distance"] / risk
    result["time_to_mfe_hours"] = (best_favorable_time - entry_time).total_seconds() / 3600 if best_favorable_time else None
    result["mae_price_distance"] = abs(worst_adverse - entry)
    result["mae_r_multiple"] = result["mae_price_distance"] / risk
    result["time_to_mae_hours"] = (worst_adverse_time - entry_time).total_seconds() / 3600 if worst_adverse_time else None
    if not breach_found:
        result["evidence_classification"] = "exploratory_neither_barrier_reached"

    for h in FIXED_HORIZONS_HOURS:
        target_t = entry_time + timedelta(hours=h)
        candidates = [c for c in side_bars if abs((datetime.fromisoformat(c["start_utc"]) - target_t).total_seconds()) <= 150]
        if candidates:
            closest = min(candidates, key=lambda c: abs((datetime.fromisoformat(c["start_utc"]) - target_t).total_seconds()))
            result[f"price_at_{h}h"] = (closest["high"] + closest["low"]) / 2
        else:
            result[f"price_at_{h}h"] = None
    return result


def analyze_pre_entry(pre_bars: list[dict], entry_time: datetime) -> dict:
    a = atr(pre_bars)
    direction, strength = trend_direction_strength(pre_bars)
    mom = momentum(pre_bars)
    regime = volatility_regime(pre_bars, a)
    return {
        "pre_entry_atr_h4": a,
        "trend_direction": direction,
        "trend_strength_atr_units": strength,
        "momentum_5bar_pct": mom,
        "volatility_regime": regime,
        "trading_session_utc": session_for_hour(entry_time.hour),
        "pre_entry_bar_count": len(pre_bars),
    }


def main():
    forensics_rows = []
    regime_rows = []
    for path in sorted(OUTPUT_DIR.glob("signal_*.json")):
        bundle = json.loads(path.read_text())
        signal = bundle["signal"]
        entry_time = datetime.fromisoformat(signal["logged_at"])
        pre = analyze_pre_entry(bundle["pre_entry_bars_h4"], entry_time)
        post = analyze_post_entry(signal, bundle["post_entry_candles_s5"])
        post.update(corroborate_production_outcome(signal, bundle["post_entry_candles_s5"]))

        relative_stop_distance = abs(signal["entry"] - signal["stop"]) / pre["pre_entry_atr_h4"] if pre["pre_entry_atr_h4"] else None
        relative_target_distance = abs(signal["target"] - signal["entry"]) / pre["pre_entry_atr_h4"] if pre["pre_entry_atr_h4"] else None

        base_row = {
            "signal_file": path.name, "logged_at_utc": signal["logged_at"], "pair": signal["pair"],
            "direction": signal["direction"], "entry": signal["entry"], "stop": signal["stop"],
            "target": signal["target"], "production_outcome": signal.get("outcome"),
            "production_exit_price": signal.get("exit_price"), "production_r_multiple": signal.get("r_multiple"),
            "relative_stop_distance_atr": relative_stop_distance,
            "relative_target_distance_atr": relative_target_distance,
        }
        forensics_rows.append({**base_row, **post})
        regime_rows.append({**base_row, **pre})

    forensics_fields = list(forensics_rows[0].keys()) if forensics_rows else []
    with open(Path(__file__).resolve().parent.parent / "ALPHA_RECENT_TRADE_FORENSICS.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=forensics_fields)
        w.writeheader()
        w.writerows(forensics_rows)

    regime_fields = list(regime_rows[0].keys()) if regime_rows else []
    with open(Path(__file__).resolve().parent.parent / "ALPHA_RECENT_MARKET_REGIMES.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=regime_fields)
        w.writeheader()
        w.writerows(regime_rows)

    print(f"wrote {len(forensics_rows)} forensics rows, {len(regime_rows)} regime rows", file=sys.stderr)


if __name__ == "__main__":
    main()
