"""Stage 2 cost / financing / stop interfaces (definitions only; deliberately not implemented in Stage 0).

CSC 1.1.0 primary assumptions that an implementation must honour:
  * executable prices: long entry/short exit at mid + s/2, short entry/long exit at mid - s/2 (spread charged once, in the prices);
  * R unit D stays the nominal 2.0 x ATR14 anchored at the entry mid; the executable entry-to-stop distance is D + s/2 (reported, not the unit);
  * primary slippage = 0.5 x spread adverse on every market fill; gap excess beyond the stop level is measured separately;
  * financing = (policy-rate differential + 1% p.a. markup) on every position, Wednesday roll counted as 3 days (to be verified per provider).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Protocol

import pandas as pd


@dataclass(frozen=True)
class SpreadQuote:
    pair: str
    time: pd.Timestamp
    spread: float
    evidence_grade: str     # 'OBSERVED_BID_ASK' | 'MODELLED_SNAPSHOT' | 'MODELLED_SESSION_MEDIAN'


class SpreadModel(Protocol):
    def spread_at(self, pair: str, t: pd.Timestamp) -> SpreadQuote: ...


class FinancingModel(Protocol):
    def daily_cost_price_units(self, pair: str, direction: int, roll_time: pd.Timestamp) -> float: ...


class StopRule(Protocol):
    def stop_level(self, direction: int, entry_mid: float, atr14: float, spread: float) -> float: ...


class NotImplementedStage2(NotImplementedError):
    pass


def net_r(*args, **kwargs) -> Optional[float]:
    raise NotImplementedStage2("Stage 2 net-R measurement is out of scope for Stage 0 (Gate F); interfaces only.")
