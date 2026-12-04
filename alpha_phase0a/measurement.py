"""Project Alpha Phase 0B WP2: a reusable trade-measurement module, not a
one-off script for the 14-signal sample. Every later research phase that
needs to score a signal's outcome against candle evidence should import
measure_trade() from here rather than re-deriving this logic.

Fixes ten specific methodological issues identified by management review
of Phase 0A (see ALPHA_PHASE0B_RESEARCH_INTEGRITY_REPORT.md WP2 for the
narrative). Each fix is called out by number in the relevant function's
docstring so the correction is traceable to its requirement.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

S5_GAP_THRESHOLD_SECONDS = 60       # (2) a gap this wide during active hours is a real data gap
CLOSURE_GAP_THRESHOLD_SECONDS = 3600  # (1) a gap at least this wide is classified as a possible closure
FRESHNESS_TOLERANCE_SECONDS = 120    # (9) a horizon price older than this is marked stale, not silently used


def _exit_side_for_direction(direction: str) -> str:
    """A long position EXITS by selling, at the bid; a short EXITS by
    buying back, at the ask -- this is the side used throughout this
    module's barrier/excursion checks (matches the brief's own stated
    convention: "bid prices for long exits, ask prices for short exits")."""
    return "bid" if direction == "long" else "ask"


def _entry_side_for_direction(direction: str) -> str:
    """The OPPOSITE of the exit side: a long position ENTERS by buying,
    at the (higher) ask; a short ENTERS by selling, at the (lower) bid.
    Conflating this with the exit side was an early bug caught by
    test_measurement.py's own entry-side assertion -- kept as two
    distinct functions specifically so that mistake can't silently
    reappear."""
    return "ask" if direction == "long" else "bid"


def _parse(t: str) -> datetime:
    return datetime.fromisoformat(t)


@dataclass
class EvidenceGap:
    from_utc: str
    to_utc: str
    seconds: float
    classification: str  # "likely_closure" | "data_gap"


def find_evidence_gaps(side_bars: list[dict]) -> list[EvidenceGap]:
    """(1)+(2): classifies every gap between consecutive observations,
    never infers sufficiency merely from how many bars exist in total.
    A sparse-but-gapless series and a dense-but-gappy series are not the
    same evidence quality, and this is the only function that decides
    that -- callers must consult it, not count len(bars)."""
    gaps = []
    for i in range(1, len(side_bars)):
        prev_end = _parse(side_bars[i - 1]["end_utc"])
        this_start = _parse(side_bars[i]["start_utc"])
        width = (this_start - prev_end).total_seconds()
        if width <= S5_GAP_THRESHOLD_SECONDS:
            continue
        classification = "likely_closure" if width >= CLOSURE_GAP_THRESHOLD_SECONDS else "data_gap"
        gaps.append(EvidenceGap(prev_end.isoformat(), this_start.isoformat(), width, classification))
    return gaps


def boundary_safe_bars(side_bars: list[dict], entry_time: datetime, horizon_end: datetime) -> dict:
    """(3): conservative entry/deadline boundary handling. A bar is
    IN-HORIZON only if its own open is >= entry_time (never credit price
    action from before the trade existed) AND its close <= horizon_end
    (never credit a touch that might have occurred after the horizon,
    since the OHLC range doesn't tell us when within the bar it happened).
    Boundary-straddling bars are returned separately, not merged in and
    not silently dropped."""
    in_horizon, entry_straddling, deadline_straddling = [], [], []
    for b in sorted(side_bars, key=lambda x: x["start_utc"]):
        start, end = _parse(b["start_utc"]), _parse(b["end_utc"])
        if start < entry_time <= end:
            entry_straddling.append(b)
        elif start < horizon_end < end:
            deadline_straddling.append(b)
        elif start >= entry_time and end <= horizon_end:
            in_horizon.append(b)
    return {"in_horizon": in_horizon, "entry_straddling": entry_straddling, "deadline_straddling": deadline_straddling}


def chronological_first_barrier(signal: dict, side_bars: list[dict], horizon_end: datetime) -> dict:
    """(4)+(10): scans chronologically (not "was level X ever reached
    anywhere") for the FIRST bar where either stop or target is touched,
    preserving same-bar ambiguity (stop takes precedence, matching
    performance_scorer.py's own convention) rather than silently resolving
    it. This is the function WP3's corroboration and any outcome check
    must use -- checking "was the target level ever reached" without
    chronological ordering can agree with a wrong outcome if stop was hit
    first and target only touched later, after the trade would already be
    closed."""
    direction = signal["direction"]
    long = direction == "long"
    stop, target = signal["stop"], signal["target"]
    for b in sorted(side_bars, key=lambda x: x["start_utc"]):
        t = _parse(b["start_utc"])
        if t >= horizon_end:
            break
        hi, lo = b["high"], b["low"]
        hit_stop = (lo <= stop) if long else (hi >= stop)
        hit_target = (hi >= target) if long else (lo <= target)
        if hit_stop and hit_target:
            return {"barrier": "stop", "time_utc": b["start_utc"], "ambiguous_same_bar": True}
        if hit_stop:
            return {"barrier": "stop", "time_utc": b["start_utc"], "ambiguous_same_bar": False}
        if hit_target:
            return {"barrier": "target", "time_utc": b["start_utc"], "ambiguous_same_bar": False}
    return {"barrier": "none_observed", "time_utc": None, "ambiguous_same_bar": False}


def excursions(signal: dict, bars: list[dict], up_to_time: datetime | None, entry_time: datetime) -> dict:
    """(5): computes MFE/MAE restricted to bars with start < up_to_time
    (None = no restriction, i.e. the full horizon). Call this twice --
    once with up_to_time=first_breach_time ("while the trade was open")
    and once with up_to_time=None ("full horizon regardless of breach")
    -- and keep both, never only the full-horizon figure, which silently
    conflates genuine open-trade risk with price action that happened
    after the trade would already have closed."""
    direction = signal["direction"]
    long = direction == "long"
    entry = signal["entry"]
    risk = abs(entry - signal["stop"])
    scoped = [b for b in bars if up_to_time is None or _parse(b["start_utc"]) < up_to_time]
    if not scoped or risk == 0:
        return {"mfe_price_distance": None, "mfe_r_multiple": None, "time_to_mfe_hours": None,
                "mae_price_distance": None, "mae_r_multiple": None, "time_to_mae_hours": None}
    best_fav, best_fav_t = entry, None
    worst_adv, worst_adv_t = entry, None
    for b in scoped:
        t = _parse(b["start_utc"])
        fav = b["high"] if long else b["low"]
        adv = b["low"] if long else b["high"]
        if (long and fav > best_fav) or (not long and fav < best_fav):
            best_fav, best_fav_t = fav, t
        if (long and adv < worst_adv) or (not long and adv > worst_adv):
            worst_adv, worst_adv_t = adv, t
    return {
        "mfe_price_distance": abs(best_fav - entry), "mfe_r_multiple": abs(best_fav - entry) / risk,
        "time_to_mfe_hours": (best_fav_t - entry_time).total_seconds() / 3600 if best_fav_t else None,
        "mae_price_distance": abs(worst_adv - entry), "mae_r_multiple": abs(worst_adv - entry) / risk,
        "time_to_mae_hours": (worst_adv_t - entry_time).total_seconds() / 3600 if worst_adv_t else None,
    }


def executable_entry_estimate(signal: dict, candles: list[dict], entry_time: datetime) -> dict:
    """(7): the stored 'entry' field is an indicative mid price (from the
    H4 bar close production's decision logic reads) -- never what an
    order would actually fill at. Estimates the EXECUTABLE entry from the
    first post-entry bar on the correct side of the spread (ask for a
    long, bid for a short) at or after entry_time, kept explicitly
    separate from the indicative figure rather than replacing it."""
    side = _entry_side_for_direction(signal["direction"])
    side_bars = sorted((c for c in candles if c["side"] == side and _parse(c["start_utc"]) >= entry_time),
                       key=lambda c: c["start_utc"])
    if not side_bars:
        return {"executable_entry_estimate": None, "executable_entry_side": side,
                "indicative_vs_executable_slippage": None}
    first = side_bars[0]
    executable = (first["open"] + first["close"]) / 2
    indicative = signal["entry"]
    return {"executable_entry_estimate": executable, "executable_entry_side": side,
            "indicative_vs_executable_slippage": executable - indicative}


def fixed_horizon_price(side_bars: list[dict], entry_time: datetime, hours: float,
                        tolerance_seconds: float = FRESHNESS_TOLERANCE_SECONDS) -> dict:
    """(8)+(9): the LATEST bar at or BEFORE the horizon instant -- never
    "nearest in either direction," which can pull in a bar slightly after
    the target instant (future information for an "as of this horizon"
    feature). Explicitly reports staleness in seconds and flags it if it
    exceeds tolerance, rather than silently returning a stale value as if
    it were fresh."""
    target_t = entry_time + timedelta(hours=hours)
    candidates = [b for b in side_bars if _parse(b["start_utc"]) <= target_t]
    if not candidates:
        return {"price": None, "staleness_seconds": None, "stale": None}
    latest = max(candidates, key=lambda b: b["start_utc"])
    staleness = (target_t - _parse(latest["start_utc"])).total_seconds()
    return {"price": (latest["high"] + latest["low"]) / 2, "staleness_seconds": staleness,
            "stale": staleness > tolerance_seconds}


def classify_window(signal: dict, candles: list[dict], entry_time: datetime, horizon_end: datetime,
                    now: datetime) -> dict:
    """(1): the single source of truth for pending vs. incomplete-evidence
    vs. market-closure vs. neither-barrier-observed vs. resolved -- never
    inferred ad hoc at the call site."""
    side = _exit_side_for_direction(signal["direction"])
    side_bars = sorted((c for c in candles if c["side"] == side), key=lambda c: c["start_utc"])
    bounded = boundary_safe_bars(side_bars, entry_time, horizon_end)
    in_horizon = bounded["in_horizon"]

    if horizon_end > now:
        return {"window_state": "pending", "detail": f"horizon ends {horizon_end.isoformat()}, after now ({now.isoformat()})"}
    if not in_horizon:
        return {"window_state": "incomplete_evidence", "detail": "no in-horizon observations at all"}

    gaps = find_evidence_gaps(in_horizon)
    closure_gaps = [g for g in gaps if g.classification == "likely_closure"]
    data_gaps = [g for g in gaps if g.classification == "data_gap"]

    first_barrier = chronological_first_barrier(signal, in_horizon, horizon_end)
    if first_barrier["barrier"] != "none_observed":
        return {"window_state": "resolved", "detail": f"{first_barrier['barrier']} touched",
                "closure_gaps": len(closure_gaps), "data_gaps": len(data_gaps)}
    if data_gaps:
        return {"window_state": "incomplete_evidence",
                "detail": f"{len(data_gaps)} unexplained data gap(s) during the window, "
                          "cannot confidently say neither barrier was touched",
                "closure_gaps": len(closure_gaps), "data_gaps": len(data_gaps)}
    if closure_gaps:
        return {"window_state": "neither_barrier_observed_with_closure",
                "detail": f"{len(closure_gaps)} likely market-closure gap(s) present, but no unexplained data gaps",
                "closure_gaps": len(closure_gaps), "data_gaps": len(data_gaps)}
    return {"window_state": "neither_barrier_observed", "detail": "dense, gapless coverage; genuinely unresolved",
            "closure_gaps": 0, "data_gaps": 0}
