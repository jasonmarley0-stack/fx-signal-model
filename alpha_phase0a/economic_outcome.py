"""Project Alpha Phase 3 WP15: the single source of truth for turning a
measurement.py window/barrier result into ONE mutually-exclusive economic
outcome category, with a real R-multiple computed wherever evidence
permits -- including, now, a genuine time-exit return for the large
"neither barrier observed" population, which Phase 2 never computed at
all (it only ever reported barrier-touch outcomes).

This exists specifically because Phase 2's own performance report
silently miscounted "resolved" trades by filtering on first_barrier
having a value, rather than on window_state == "resolved" -- which
included two indeterminate_earlier_evidence_gap rows that are explicitly
NOT determined outcomes. Every report in this phase computes its
"resolved"/"determined" population through classify_economic_outcome()
ONLY, never by re-deriving the filter ad hoc at the report call site.
"""
from __future__ import annotations

from dataclasses import dataclass

PIP_SIZE = {"EURUSD": 0.0001, "GBPUSD": 0.0001, "USDJPY": 0.01, "USDCHF": 0.0001,
           "AUDUSD": 0.0001, "USDCAD": 0.0001, "NZDUSD": 0.0001}

# Every category below is mutually exclusive with every other -- a given
# signal maps to exactly one. "Determined" (has a real, meaningful R) vs.
# "not determined" is the single axis every performance calculation must
# check via DETERMINED_CATEGORIES, never via first_barrier or any other
# proxy.
DETERMINED_CATEGORIES = {"target", "stop", "time_exit"}
ALL_CATEGORIES = DETERMINED_CATEGORIES | {
    "unresolved_no_evidence_issue",      # neither_barrier_observed, no closure, no usable exit evidence
    "unresolved_closure",                # neither_barrier_observed_with_closure, no usable exit evidence
    "indeterminate_same_candle_ambiguity",
    "indeterminate_evidence_gap",        # incomplete_evidence or indeterminate_earlier_evidence_gap
    "pending",
}


def to_pips(price_diff: float, pair: str) -> float:
    return price_diff / PIP_SIZE[pair]


@dataclass
class EconomicOutcome:
    category: str
    r_multiple: float | None
    exit_price: float | None
    exit_reason: str


def classify_economic_outcome(window_result: dict, first_barrier_result: dict, signal: dict,
                              time_exit_price: float | None) -> EconomicOutcome:
    """window_result: measurement.classify_window()'s own output.
    first_barrier_result: measurement.chronological_first_barrier()'s own
    output (only meaningful when window_result["window_state"]=="resolved").
    time_exit_price: measurement.fixed_horizon_price() evaluated at the
    30h deadline, or None if no usable evidence exists at that instant --
    the caller is responsible for computing this; this function only
    decides what to do with it.
    """
    ws = window_result["window_state"]

    if ws == "pending":
        return EconomicOutcome("pending", None, None, "horizon not yet elapsed")

    if ws == "resolved":
        barrier = first_barrier_result["barrier"]
        r = 1.0 if barrier == "target" else -1.0  # confirmed symmetric 1:1 R:R throughout this project
        exit_price = signal["target"] if barrier == "target" else signal["stop"]
        return EconomicOutcome(barrier, r, exit_price, f"{barrier} touched, unambiguous")

    if ws in ("neither_barrier_observed", "neither_barrier_observed_with_closure"):
        base_category = "unresolved_no_evidence_issue" if ws == "neither_barrier_observed" else "unresolved_closure"
        if time_exit_price is None:
            return EconomicOutcome(base_category, None, None,
                                   "no barrier touched, and no usable exit evidence at the deadline instant")
        entry, stop = signal["entry"], signal["stop"]
        risk = abs(entry - stop)
        if risk == 0:
            return EconomicOutcome(base_category, None, None, "risk is zero -- cannot compute R")
        direction = 1 if signal["direction"] == "long" else -1
        r = direction * (time_exit_price - entry) / risk
        return EconomicOutcome("time_exit", r, time_exit_price,
                               f"neither barrier touched; time-exit at the 30h deadline ({ws})")

    if ws == "indeterminate_same_candle_ambiguity":
        return EconomicOutcome("indeterminate_same_candle_ambiguity", None, None,
                               "stop and target both fall within one bar -- intrabar order unknown")

    if ws in ("incomplete_evidence", "indeterminate_earlier_evidence_gap"):
        return EconomicOutcome("indeterminate_evidence_gap", None, None,
                               f"unresolved evidence gap ({ws}) -- an unseen earlier barrier cannot be ruled out")

    raise ValueError(f"unrecognized window_state: {ws!r} -- classify_economic_outcome() must handle every "
                     "state classify_window() can return; this is a programming error, not a data issue")
