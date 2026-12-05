"""Signal record, DST-mismatch flag and the pair-lock rule shared by every strategy."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Dict, List, Optional, Tuple

import pandas as pd

from . import calendar_ny as cal


@dataclass(frozen=True)
class Signal:
    strategy: str
    pair: str
    direction: int                      # +1 long the pair, -1 short the pair
    label: date                         # NY trading-day label of the decision
    decision_utc: pd.Timestamp
    entry_target_utc: pd.Timestamp
    exit_target_utc: pd.Timestamp       # NOMINAL exit instant (pair-lock runs to here)
    atr14: float
    horizon_trading_days: Optional[int]  # None for intraday holds
    dst_mismatch_week: bool = False
    diagnostics: Dict[str, float] = field(default_factory=dict)

    @property
    def risk_unit(self) -> float:
        """R unit D = 2.0 x ATR14 (nominal price distance anchored at the entry mid, CSC 1.1.0 section risk)."""
        return 2.0 * self.atr14

    @property
    def signal_id(self) -> str:
        return f"{self.strategy}|{self.pair}|{self.decision_utc.isoformat()}|{self.direction:+d}"


def dst_mismatch(ts: pd.Timestamp) -> bool:
    """True when London and New York are not exactly 5 hours apart (US/UK daylight-saving mismatch weeks)."""
    ny = ts.tz_convert(cal.NY).utcoffset()
    lon = ts.tz_convert(cal.LON).utcoffset()
    return (lon - ny) != pd.Timedelta(hours=5)


def apply_pair_lock(signals: List[Signal]) -> Tuple[List[Signal], List[Signal]]:
    """A pair accepts a new signal only if no earlier ACCEPTED signal of that pair has a nominal exit after the new entry instant.
    The lock depends only on signals and the nominal schedule, never on later outcomes (missed entries, stops, data gaps)."""
    accepted: List[Signal] = []
    blocked: List[Signal] = []
    last_exit: Dict[str, pd.Timestamp] = {}
    for s in sorted(signals, key=lambda x: (x.decision_utc, x.pair, x.direction)):
        le = last_exit.get(s.pair)
        if le is not None and le > s.entry_target_utc:
            blocked.append(s)
        else:
            accepted.append(s)
            last_exit[s.pair] = s.exit_target_utc
    return accepted, blocked
