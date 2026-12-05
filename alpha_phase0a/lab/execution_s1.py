"""Stage 1 stop-free fixed-horizon measurement with closure-evidence rules (amendments 5, 6, 8).

Gross R = direction * (exit_mid_open - entry_mid_open) / D, D = 2.0 x ATR14 (nominal price risk anchored at the entry mid).
Spread, slippage, financing and stops are Stage 2 and are NOT applied here (interfaces only, see costs_interface.py).

Outcome categories (mutually exclusive, every accepted signal gets exactly one):
  RESOLVED                 entry and exit prices obtained (exit scheduled, or closure-delayed with affirmative evidence);
  MISSED_ENTRY             no real bar within 60 s of the entry target AND the target is affirmatively inside a market closure;
  UNRESOLVED_ENTRY_GAP     no real entry bar and no closure evidence (data loss);
  UNRESOLVED_EXIT_GAP      no fresh exit bar and no closure evidence, or an unexplained missing hour between the exit target and the first later bar;
  UNRESOLVED_EXIT_NO_BAR   closure-explained exit with no real traded bar within 96 h (data end);
  EXCLUDED_BOUNDARY        decision-to-lookahead interval not inside the sample window (purged, never measured).
Closure evidence: the weekly closure (Fri 17:00 - Sun 17:00 New York) or an all-pair-absent run of >= 6 h on a calendar-listed label.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np
import pandas as pd

from . import calendar_ny as cal
from .boundaries import LOOKAHEAD_HOURS, SampleWindow
from .pit import MarketData
from .signals import Signal

ENTRY_TOLERANCE_S = 60
EXIT_FRESHNESS_S = 120
HOUR = pd.Timedelta(hours=1)

RESOLVED, MISSED_ENTRY, UNRES_ENTRY, UNRES_EXIT, UNRES_EXIT_NOBAR, EXCLUDED = (
    "RESOLVED", "MISSED_ENTRY", "UNRESOLVED_ENTRY_GAP", "UNRESOLVED_EXIT_GAP", "UNRESOLVED_EXIT_NO_BAR", "EXCLUDED_BOUNDARY")
UNRESOLVED = (UNRES_ENTRY, UNRES_EXIT, UNRES_EXIT_NOBAR)


@dataclass(frozen=True)
class Outcome:
    signal_id: str
    category: str
    gross_r: float                 # NaN unless RESOLVED
    entry_px: float = float("nan")
    exit_px: float = float("nan")
    entry_bar: Optional[pd.Timestamp] = None
    exit_bar: Optional[pd.Timestamp] = None
    exit_type: str = ""            # 'scheduled' | 'closure_delayed'
    exit_delay_hours: float = 0.0


def closure_explains(slot: pd.Timestamp, holiday_slots) -> bool:
    return cal.in_weekly_closure(slot) or slot in holiday_slots


def measure_raw(md: MarketData, pair: str, direction: int, entry_target: pd.Timestamp, exit_target: pd.Timestamp, risk_unit: float,
                holiday_slots, sid: str = "") -> Outcome:
    ok, entry_px, entry_bar = md.h1_open_at(pair, entry_target, ENTRY_TOLERANCE_S)
    if not ok:
        return Outcome(sid, MISSED_ENTRY if closure_explains(entry_target, holiday_slots) else UNRES_ENTRY, float("nan"))
    fresh, exit_px, exit_bar = md.h1_open_at(pair, exit_target, EXIT_FRESHNESS_S)
    exit_type = "scheduled"
    if not fresh:
        if not closure_explains(exit_target, holiday_slots):
            return Outcome(sid, UNRES_EXIT, float("nan"), entry_px, entry_bar=entry_bar)
        found, exit_px, exit_bar = md.first_open_after(pair, exit_target, LOOKAHEAD_HOURS)
        if not found:
            return Outcome(sid, UNRES_EXIT_NOBAR, float("nan"), entry_px, entry_bar=entry_bar)
        t = exit_target.floor("h") if exit_target.minute or exit_target.second else exit_target
        while t < exit_bar:                                 # every expected hour up to the reopen must be closure-explained
            if not closure_explains(t, holiday_slots):
                return Outcome(sid, UNRES_EXIT, float("nan"), entry_px, entry_bar=entry_bar)
            t += HOUR
        exit_type = "closure_delayed"
    r = direction * (exit_px - entry_px) / risk_unit
    return Outcome(sid, RESOLVED, float(r), entry_px, exit_px, entry_bar, exit_bar, exit_type, float((exit_bar - exit_target) / HOUR))


def measure(md: MarketData, sig: Signal, holiday_slots, window: SampleWindow) -> Outcome:
    if not window.signal_inside(sig.decision_utc, sig.exit_target_utc):
        return Outcome(sig.signal_id, EXCLUDED, float("nan"))
    return measure_raw(md, sig.pair, sig.direction, sig.entry_target_utc, sig.exit_target_utc, sig.risk_unit, holiday_slots, sig.signal_id)
