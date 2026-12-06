"""Evidence segments and the access guard for portfolio studies (generalises lab/boundaries.py).

Segments are calendar-month ranges with an explicit role. A segment is readable only after authorise() is called with the approved specification hash; a
RESERVED segment additionally allows exactly one confirmatory read. Any month that falls in no segment is unreadable. Frames are checked with
assert_no_unauthorised(); read() returns only authorised rows and reports how many rows were withheld.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Sequence, Tuple

import pandas as pd

ROLES = ("LITERATURE_EXPOSED", "POST_PUBLICATION_DEVELOPMENT", "CONFIRMATORY", "RESERVED_FINAL")


class SegmentAccessError(RuntimeError):
    """Raised on any attempt to read data outside the authorised segments."""


@dataclass(frozen=True)
class Segment:
    name: str
    start: str          # 'YYYY-MM' inclusive
    end: str            # 'YYYY-MM' inclusive
    role: str
    note: str = ""

    def __post_init__(self):
        if self.role not in ROLES:
            raise ValueError(f"unknown role {self.role!r}")
        if pd.Period(self.start, "M") > pd.Period(self.end, "M"):
            raise ValueError("segment start after end")

    def contains(self, period: pd.Period) -> bool:
        return pd.Period(self.start, "M") <= period <= pd.Period(self.end, "M")


@dataclass(frozen=True)
class SegmentPlan:
    segments: Tuple[Segment, ...]

    def __post_init__(self):
        segs = sorted(self.segments, key=lambda s: pd.Period(s.start, "M"))
        for a, b in zip(segs, segs[1:]):
            if pd.Period(a.end, "M") >= pd.Period(b.start, "M"):
                raise ValueError(f"segments {a.name} and {b.name} overlap")
        if len({s.name for s in segs}) != len(segs):
            raise ValueError("duplicate segment names")
        object.__setattr__(self, "segments", tuple(segs))

    def locate(self, period: pd.Period):
        for s in self.segments:
            if s.contains(period):
                return s
        return None

    def get(self, name: str) -> Segment:
        for s in self.segments:
            if s.name == name:
                return s
        raise KeyError(name)


class SegmentGuard:
    def __init__(self, plan: SegmentPlan, approved_spec_hash: str):
        if not approved_spec_hash:
            raise SegmentAccessError("no approved specification hash: no segment can be authorised")
        self.plan = plan
        self._hash = approved_spec_hash
        self._authorised: Dict[str, bool] = {}
        self._reserved_used: Dict[str, bool] = {}

    def authorise(self, name: str, spec_hash: str, confirm_once: bool = False) -> None:
        seg = self.plan.get(name)
        if spec_hash != self._hash:
            raise SegmentAccessError("specification hash does not match the approved frozen specification")
        if seg.role == "RESERVED_FINAL":
            if not confirm_once:
                raise SegmentAccessError(f"{name} is reserved: authorise with confirm_once=True (one confirmatory read only)")
            if self._reserved_used.get(name):
                raise SegmentAccessError(f"{name} has already been read once")
            self._reserved_used[name] = True
        self._authorised[name] = True

    def is_authorised(self, period: pd.Period) -> bool:
        seg = self.plan.locate(period)
        return bool(seg and self._authorised.get(seg.name))

    def assert_no_unauthorised(self, frame) -> None:
        bad = [p for p in pd.PeriodIndex(frame.index, freq="M") if not self.is_authorised(p)]
        if bad:
            raise SegmentAccessError(f"{len(bad)} month(s) outside authorised segments, first {bad[0]}")

    def read(self, frame):
        idx = pd.PeriodIndex(frame.index, freq="M")
        keep = [self.is_authorised(p) for p in idx]
        out = frame.loc[keep]
        return out, int(len(frame) - len(out))
