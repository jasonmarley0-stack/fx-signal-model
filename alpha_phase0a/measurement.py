"""Project Alpha Phase 0B WP2/WP2A: reusable trade-measurement module.
Every later research phase that needs to score a signal's outcome against
candle evidence should import from here rather than re-deriving this logic.

WP2A hardens WP2's original ten fixes against ten further issues an
independent review raised before this module is used for historical
backtesting. Each WP2A fix is called out by number in the relevant
function's docstring, same convention as WP2.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

S5_GAP_THRESHOLD_SECONDS = 60
# (WP2A #9): an S5 bucket is only ever emitted by OANDA when a tick occurred
# in that 5s window -- a single missing bucket during a genuinely quiet
# moment is NOT evidence loss, it is the market not trading. This threshold
# is an engineering judgment about how long a major pair can plausibly go
# with zero ticks during its own active session before "quiet" becomes a
# more honest description than "actively observed" -- it is NOT tuned
# against any profitability outcome, and it cannot fully distinguish
# "genuinely no new price" from "retrieval loss" without independent
# volume/tick-count evidence, which this feed does not reliably expose.
# Treat every classification below as a best-effort heuristic label, not a
# proven fact, and never silently fabricate a price for a gap either way.

FRESHNESS_TOLERANCE_SECONDS = 120
# (WP2A #9): same caveat -- a value older than this is flagged stale, but
# "stale" here means "not necessarily representative of a fresher price we
# don't have," not "wrong." Not tuned against outcome.

MAX_ENTRY_DELAY_SECONDS = 60
# (WP2A #6): how long after the signal timestamp a real fill is still
# considered plausible. Beyond this, the signal could not realistically
# have been executed and should be classified a missed entry rather than
# simulated at a price discovered arbitrarily far after the decision.


def _exit_side_for_direction(direction: str) -> str:
    """A long position EXITS by selling, at the bid; a short EXITS by
    buying back, at the ask (the brief's own stated convention)."""
    return "bid" if direction == "long" else "ask"


def _entry_side_for_direction(direction: str) -> str:
    """The OPPOSITE of the exit side: a long ENTERS at the ask, a short at
    the bid. Kept as a separate function specifically because an earlier
    version of this module conflated the two -- caught by its own test."""
    return "ask" if direction == "long" else "bid"


def _parse(t: str) -> datetime:
    return datetime.fromisoformat(t)


@dataclass
class EvidenceGap:
    from_utc: str
    to_utc: str
    seconds: float
    classification: str  # "weekend_closure" | "unexplained_gap"
    boundary: str = "internal"  # "leading" | "internal" | "trailing"


def is_within_known_weekly_closure(start: datetime, end: datetime) -> bool:
    """(WP2A #1): duration alone cannot establish market closure -- this
    checks the gap against the one piece of affirmative, independently
    supported session information available without a full market
    calendar (Phase 1/WP5's job): the standard FX weekly closure,
    Friday 21:00 UTC to Sunday 21:00 UTC. This is a documented heuristic,
    not a verified holiday/calendar feed -- a gap that overlaps this
    window is labeled "weekend_closure"; a gap that does NOT, no matter
    how wide, is labeled "unexplained_gap" and must not be treated as
    affirmatively explained. A real calendar feed (holidays, early closes)
    should replace/supplement this once WP5 delivers one."""
    cursor = start
    while cursor <= end:
        wd = cursor.weekday()  # Monday=0 .. Sunday=6
        if wd == 4 and cursor.hour >= 21:  # Friday from 21:00
            window_end = cursor.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=2, hours=21)
            if start < window_end and end > cursor.replace(hour=21, minute=0, second=0, microsecond=0):
                return True
        if wd == 6 and cursor.hour < 21:  # Saturday all day + Sunday before 21:00 (Saturday wd=5 too)
            pass
        if wd == 5:  # Saturday -- always within the closure
            return True
        cursor += timedelta(hours=1)
    return False


def find_evidence_gaps(side_bars: list[dict], entry_time: datetime | None = None,
                       horizon_end: datetime | None = None) -> list[EvidenceGap]:
    """(WP2A #1)+(WP2A #2): classifies every gap -- leading (entry to the
    first observation), internal (between consecutive observations), and
    trailing (the last observation to the horizon end) -- never internal
    gaps only. A sparse-but-gapless series and a dense series with a
    leading or trailing hole are not the same evidence quality, and a
    caller that only checks internal gaps would miss exactly the case
    where the barrier-touch evidence itself is incomplete."""
    bars = sorted(side_bars, key=lambda x: x["start_utc"])
    gaps: list[EvidenceGap] = []

    def classify(a: datetime, b: datetime) -> str:
        return "weekend_closure" if is_within_known_weekly_closure(a, b) else "unexplained_gap"

    if entry_time is not None and bars:
        first_start = _parse(bars[0]["start_utc"])
        width = (first_start - entry_time).total_seconds()
        if width > S5_GAP_THRESHOLD_SECONDS:
            gaps.append(EvidenceGap(entry_time.isoformat(), first_start.isoformat(), width,
                                    classify(entry_time, first_start), "leading"))
    for i in range(1, len(bars)):
        prev_end = _parse(bars[i - 1]["end_utc"])
        this_start = _parse(bars[i]["start_utc"])
        width = (this_start - prev_end).total_seconds()
        if width > S5_GAP_THRESHOLD_SECONDS:
            gaps.append(EvidenceGap(prev_end.isoformat(), this_start.isoformat(), width,
                                    classify(prev_end, this_start), "internal"))
    if horizon_end is not None and bars:
        last_end = _parse(bars[-1]["end_utc"])
        width = (horizon_end - last_end).total_seconds()
        if width > S5_GAP_THRESHOLD_SECONDS:
            gaps.append(EvidenceGap(last_end.isoformat(), horizon_end.isoformat(), width,
                                    classify(last_end, horizon_end), "trailing"))
    return gaps


def boundary_safe_bars(side_bars: list[dict], entry_time: datetime, horizon_end: datetime) -> dict:
    """Conservative entry/deadline boundary handling, unchanged from WP2: a
    bar is IN-HORIZON only if its own open is >= entry_time and its close
    <= horizon_end. Boundary-straddling bars are returned separately."""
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
    """Scans chronologically for the FIRST bar where either stop or target
    is touched, preserving same-bar ambiguity (stop precedence, matching
    performance_scorer.py's convention) rather than resolving it silently.
    Unchanged from WP2 -- WP2A's corrections live in classify_window(),
    which now treats this function's output more cautiously rather than
    changing how the scan itself works."""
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


def excursions(signal: dict, bars: list[dict], up_to_time: datetime | None, entry_time: datetime,
              breach_bar_time: datetime | None = None) -> dict:
    """(WP2A #8): computes MFE/MAE restricted to bars with start < up_to_time
    (None = full horizon). If `breach_bar_time` is given, that bar's own
    high/low is excluded from the point-estimate running best/worst and
    reported separately as `breach_bar_bound` -- within the single bar
    where a barrier was touched, intrabar ordering cannot be established
    from OHLC alone, so the favorable/adverse extreme in that same bar
    must not be presented as a precisely-timed excursion. Bars strictly
    before the breach bar remain point estimates; they are unambiguous
    because the trade was uncontroversially still open throughout them."""
    direction = signal["direction"]
    long = direction == "long"
    entry = signal["entry"]
    risk = abs(entry - signal["stop"])
    scoped = [b for b in bars if up_to_time is None or _parse(b["start_utc"]) < up_to_time]
    result = {"mfe_price_distance": None, "mfe_r_multiple": None, "time_to_mfe_hours": None,
              "mae_price_distance": None, "mae_r_multiple": None, "time_to_mae_hours": None,
              "breach_bar_bound_r": None}
    if not scoped or risk == 0:
        return result

    point_bars = [b for b in scoped if breach_bar_time is None or _parse(b["start_utc"]) != breach_bar_time]
    breach_bars = [b for b in scoped if breach_bar_time is not None and _parse(b["start_utc"]) == breach_bar_time]

    best_fav, best_fav_t = entry, None
    worst_adv, worst_adv_t = entry, None
    for b in point_bars:
        t = _parse(b["start_utc"])
        fav = b["high"] if long else b["low"]
        adv = b["low"] if long else b["high"]
        if (long and fav > best_fav) or (not long and fav < best_fav):
            best_fav, best_fav_t = fav, t
        if (long and adv < worst_adv) or (not long and adv > worst_adv):
            worst_adv, worst_adv_t = adv, t
    if best_fav_t:
        result["mfe_price_distance"] = abs(best_fav - entry)
        result["mfe_r_multiple"] = abs(best_fav - entry) / risk
        result["time_to_mfe_hours"] = (best_fav_t - entry_time).total_seconds() / 3600
    if worst_adv_t:
        result["mae_price_distance"] = abs(worst_adv - entry)
        result["mae_r_multiple"] = abs(worst_adv - entry) / risk
        result["time_to_mae_hours"] = (worst_adv_t - entry_time).total_seconds() / 3600

    if breach_bars:
        b = breach_bars[0]
        bound_fav = b["high"] if long else b["low"]
        bound_adv = b["low"] if long else b["high"]
        result["breach_bar_bound_r"] = {
            "favorable_r": abs(bound_fav - entry) / risk, "adverse_r": abs(bound_adv - entry) / risk,
            "note": "intrabar ordering unknown within the breach bar itself -- reported as a bound, not a timed point",
        }
    return result


def executable_entry_estimate(signal: dict, candles: list[dict], signal_time: datetime,
                              max_delay_seconds: float = MAX_ENTRY_DELAY_SECONDS) -> dict:
    """(WP2A #6): the stored 'entry' field is an indicative mid price, not
    a fill price. Replaces the earlier open/close-average synthetic value
    with the first eligible candle's OPEN -- a real quoted price, not a
    constructed one -- on the correct entry side (ask for long, bid for
    short), at or after `signal_time`. If no such candle exists within
    `max_delay_seconds`, this is a missed entry: no price is fabricated,
    and the signal should not be simulated as filled at all."""
    side = _entry_side_for_direction(signal["direction"])
    side_bars = sorted((c for c in candles if c["side"] == side and _parse(c["start_utc"]) >= signal_time),
                       key=lambda c: c["start_utc"])
    if not side_bars:
        return {"executable_entry_price": None, "executable_entry_side": side,
                "simulated_entry_time_utc": None, "missed_entry": True,
                "indicative_vs_executable_slippage": None}
    first = side_bars[0]
    delay = (_parse(first["start_utc"]) - signal_time).total_seconds()
    if delay > max_delay_seconds:
        return {"executable_entry_price": None, "executable_entry_side": side,
                "simulated_entry_time_utc": None, "missed_entry": True,
                "indicative_vs_executable_slippage": None}
    executable = first["open"]
    indicative = signal["entry"]
    return {"executable_entry_price": executable, "executable_entry_side": side,
            "simulated_entry_time_utc": first["start_utc"], "missed_entry": False,
            "indicative_vs_executable_slippage": executable - indicative}


def fixed_horizon_price(side_bars: list[dict], entry_time: datetime, hours: float,
                        tolerance_seconds: float = FRESHNESS_TOLERANCE_SECONDS) -> dict:
    """(WP2A #5): a bar is only a valid observation AT the horizon instant
    if it has fully CLOSED by then (end_utc <= target instant) -- using a
    bar whose open merely precedes the instant (WP2's own original WP1
    look-ahead bug, recurring in a different function) can still pull in
    information from after it. The reported price is the bar's own CLOSE
    (a real traded/quoted value at a known instant), never a synthetic
    high/low average, which is not a price anyone could have observed."""
    target_t = entry_time + timedelta(hours=hours)
    candidates = [b for b in side_bars if _parse(b["end_utc"]) <= target_t]
    if not candidates:
        return {"price": None, "staleness_seconds": None, "stale": None, "price_semantics": "close"}
    latest = max(candidates, key=lambda b: b["end_utc"])
    staleness = (target_t - _parse(latest["end_utc"])).total_seconds()
    return {"price": latest["close"], "staleness_seconds": staleness,
            "stale": staleness > tolerance_seconds, "price_semantics": "close"}


def classify_window(signal: dict, candles: list[dict], signal_time: datetime, horizon_end: datetime,
                    now: datetime) -> dict:
    """(WP2A #3)+(WP2A #4): the single source of truth for window state.
    Hardened beyond WP2's version in two ways: (a) a later observed
    barrier is no longer "resolved" if an earlier UNEXPLAINED evidence gap
    exists before it -- an unseen stop touch during that gap could have
    closed the trade first, so the state becomes indeterminate rather than
    confidently resolved; a weekend-closure gap does not block resolution,
    since no trading occurred in it by definition; (b) same-candle
    stop/target ambiguity is its own distinct, non-resolved state, never
    folded into "resolved".

    Per (WP2A #7), `signal_time` here should be the actual SIMULATED entry
    timestamp (executable_entry_estimate()'s result), not the raw signal
    timestamp -- the caller is responsible for passing the right one;
    barrier evaluation must start from when the trade could actually have
    been filled, not when the signal merely fired."""
    side = _exit_side_for_direction(signal["direction"])
    side_bars = sorted((c for c in candles if c["side"] == side), key=lambda c: c["start_utc"])
    bounded = boundary_safe_bars(side_bars, signal_time, horizon_end)
    in_horizon = bounded["in_horizon"]

    if horizon_end > now:
        return {"window_state": "pending", "detail": f"horizon ends {horizon_end.isoformat()}, after now ({now.isoformat()})"}
    if not in_horizon:
        # (Phase 3 WP15 #3): a completely empty window was always called
        # "incomplete_evidence" before this fix, even when the entire
        # entry-to-deadline span is itself affirmatively explained by the
        # known weekly closure (e.g. a signal firing right at Friday close,
        # whose full 30h+ horizon falls inside the weekend) -- caught when
        # 38 real, fully-matured historical signals were being silently
        # dropped upstream rather than classified at all. An unexplained
        # empty window (a genuine data/retrieval gap) is still
        # "incomplete_evidence"; a closure-explained one gets its own,
        # affirmative state, exactly mirroring the non-empty case below.
        if is_within_known_weekly_closure(signal_time, horizon_end):
            return {"window_state": "neither_barrier_observed_with_closure",
                    "detail": "no observations at all, but the full entry-to-deadline span is a weekly closure",
                    "unexplained_gaps": 0, "closure_gaps": 1}
        return {"window_state": "incomplete_evidence", "detail": "no in-horizon observations at all, "
                "and the span is not explained by the known weekly closure",
                "unexplained_gaps": 1, "closure_gaps": 0}

    gaps = find_evidence_gaps(in_horizon, entry_time=signal_time, horizon_end=horizon_end)
    unexplained = [g for g in gaps if g.classification == "unexplained_gap"]
    closure = [g for g in gaps if g.classification == "weekend_closure"]

    first_barrier = chronological_first_barrier(signal, in_horizon, horizon_end)

    if first_barrier["barrier"] != "none_observed":
        breach_t = _parse(first_barrier["time_utc"])
        earlier_unexplained = [g for g in unexplained if _parse(g.to_utc) <= breach_t]
        if earlier_unexplained:
            return {"window_state": "indeterminate_earlier_evidence_gap",
                    "detail": f"{first_barrier['barrier']} observed at {first_barrier['time_utc']}, but "
                              f"{len(earlier_unexplained)} unexplained gap(s) occurred before it -- an unseen "
                              "barrier touch during that gap cannot be ruled out",
                    "unexplained_gaps": len(unexplained), "closure_gaps": len(closure)}
        if first_barrier["ambiguous_same_bar"]:
            return {"window_state": "indeterminate_same_candle_ambiguity",
                    "detail": "stop and target both fall within the same bar's range -- conservative "
                              "stop-first precedence applied for simulation, but this is not a determined outcome",
                    "unexplained_gaps": len(unexplained), "closure_gaps": len(closure)}
        return {"window_state": "resolved", "detail": f"{first_barrier['barrier']} touched, unambiguously",
                "unexplained_gaps": len(unexplained), "closure_gaps": len(closure)}

    if unexplained:
        return {"window_state": "incomplete_evidence",
                "detail": f"{len(unexplained)} unexplained evidence gap(s); cannot confidently say neither "
                          "barrier was touched",
                "unexplained_gaps": len(unexplained), "closure_gaps": len(closure)}
    if closure:
        return {"window_state": "neither_barrier_observed_with_closure",
                "detail": f"{len(closure)} weekend-closure gap(s) present, no unexplained gaps",
                "unexplained_gaps": 0, "closure_gaps": len(closure)}
    return {"window_state": "neither_barrier_observed", "detail": "dense, gapless coverage; genuinely unresolved",
            "unexplained_gaps": 0, "closure_gaps": 0}
