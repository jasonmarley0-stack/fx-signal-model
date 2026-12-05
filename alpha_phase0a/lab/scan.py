"""Hypothesis driver: decision instants -> pure signal functions -> pair-lock -> boundary purge -> Stage 1 measurement."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

import pandas as pd

from . import strategies as st
from .boundaries import SampleWindow
from .daily import TradingCalendar
from .execution_s1 import Outcome, measure
from .pit import MarketData
from .signals import Signal, apply_pair_lock


@dataclass
class HypothesisRun:
    spec_id: str
    fired: List[Signal] = field(default_factory=list)
    accepted: List[Signal] = field(default_factory=list)
    blocked: List[Signal] = field(default_factory=list)
    outcomes: Dict[str, Outcome] = field(default_factory=dict)


def run_hypothesis(spec: dict, md: MarketData, tcal: TradingCalendar, window: SampleWindow, holiday_slots) -> HypothesisRun:
    labels = sorted({pd.Timestamp(l).date() for f in md.daily_data.frames.values() for l in f.index})
    run = HypothesisRun(spec["id"])
    for t in st.decision_instants(spec, labels, tcal):
        if t < window.start or t >= window.end_exclusive:
            continue
        run.fired.extend(st.generate(spec, md.view(t), tcal))
    run.accepted, run.blocked = apply_pair_lock(run.fired)
    for s in run.accepted:
        run.outcomes[s.signal_id] = measure(md, s, holiday_slots, window)
    return run
