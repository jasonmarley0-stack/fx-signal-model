"""Sample-window boundaries, purging and the R0 access guard (amendment 9).

Stage 1-3 sample window: 2021-12-05 .. 2026-06-04 inclusive = [2021-12-05 00:00 UTC, 2026-06-05 00:00 UTC). The historical reserve R0 starts at the
exclusive end. A signal is eligible only if its decision, entry, nominal exit AND the 96-hour closure-delayed look-ahead, and every benchmark window
attached to it, lie inside the window. Any read of data at or beyond the end raises R0AccessError unless the caller holds an explicit authorisation."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import pandas as pd

LOOKAHEAD_HOURS = 96


class R0AccessError(PermissionError):
    pass


class RealDataNotAuthorised(PermissionError):
    pass


@dataclass(frozen=True)
class SampleWindow:
    start: pd.Timestamp = pd.Timestamp("2021-12-05", tz="UTC")
    end_exclusive: pd.Timestamp = pd.Timestamp("2026-06-05", tz="UTC")

    def contains_interval(self, t0: pd.Timestamp, t1: pd.Timestamp) -> bool:
        return self.start <= t0 and t1 < self.end_exclusive

    def signal_inside(self, decision: pd.Timestamp, exit_target: pd.Timestamp) -> bool:
        """Decision through nominal-exit-plus-96h lookahead must be inside the window."""
        return self.contains_interval(decision, exit_target + pd.Timedelta(hours=LOOKAHEAD_HOURS))


@dataclass(frozen=True)
class R0Authorisation:
    """Explicit, named authorisation for the single non-gating R0 look (never constructed by Stage 0 code)."""
    candidate_id: str
    approved_by: str
    reference: str


def assert_read_allowed(window: SampleWindow, t0: pd.Timestamp, t1: pd.Timestamp, purpose: str, auth: Optional[R0Authorisation] = None) -> None:
    """Gate for any read of outcome, benchmark or cost-calibration data: refuses ranges that cross into R0 or before the sample start."""
    if t0 < window.start:
        raise R0AccessError(f"{purpose}: read starts {t0} before the sample window start {window.start}")
    if t1 >= window.end_exclusive and auth is None:
        raise R0AccessError(f"{purpose}: read ends {t1} at/after {window.end_exclusive} (historical reserve R0) without explicit authorisation")


STAGE1_AUTHORISATION = "GATE-F-CONDITIONAL-ACCEPTANCE-2026-12-06/STAGE1-SINGLE-HISTORICAL-SCREEN"
APPROVED_START = pd.Timestamp("2021-12-05 00:00", tz="UTC")
APPROVED_END_EXCLUSIVE = pd.Timestamp("2026-06-05 00:00", tz="UTC")


def real_data_guard(authorisation: Optional[str] = None, window: Optional[SampleWindow] = None) -> None:
    """Execution of the Phase 4 hypotheses on real market data is refused unless BOTH hold: the caller presents the exact Stage 1 authorisation token
    recorded by management at Gate F acceptance, and the requested window is exactly [2021-12-05 00:00 UTC, 2026-06-05 00:00 UTC). Any other window
    (R0, the excluded period, prospective data, or a shifted/extended range) is refused. The token names one authorised screen; it grants no
    Stage 2, acquisition, candidate-selection or reserve access."""
    if authorisation != STAGE1_AUTHORISATION:
        raise RealDataNotAuthorised("Execution of Phase 4 hypotheses on real market data requires the Gate F Stage 1 authorisation token.")
    if window is None or window.start != APPROVED_START or window.end_exclusive != APPROVED_END_EXCLUSIVE:
        raise RealDataNotAuthorised(f"Authorised window is exactly [{APPROVED_START}, {APPROVED_END_EXCLUSIVE}); requested {window}.")
