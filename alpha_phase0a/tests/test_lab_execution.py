"""Stage 0 lab: stop-free measurement, closure evidence, outcome categories, pair-lock, boundary purge and the R0 / real-data guards."""
from datetime import date

import numpy as np
import pandas as pd
import pytest

from alpha_phase0a.lab import boundaries as bd
from alpha_phase0a.lab import calendar_ny as cal
from alpha_phase0a.lab import daily as dly
from alpha_phase0a.lab import execution_s1 as ex
from alpha_phase0a.lab import pit
from alpha_phase0a.lab import synthetic as syn
from alpha_phase0a.lab.signals import Signal, apply_pair_lock

U = lambda s: pd.Timestamp(s, tz="UTC")
T0 = U("2022-01-03 00:00")
WIN = bd.SampleWindow(U("2021-12-05"), U("2026-06-05"))


def linear_px(t):
    """Open of the bar at t = 1.1 + 0.0001 x (hours since Mon 2022-01-03 00:00 UTC): a deterministic, hand-checkable price path."""
    return 1.1 + 0.0001 * ((t - T0) / pd.Timedelta(hours=1))


def md_for(start="2022-01-03", end="2022-02-28", drop=(), truncate_after=None):
    h1 = syn.from_price_fn(U(start), U(end), linear_px)
    if drop:
        h1 = h1.drop(index=[U(x) for x in drop])
    if truncate_after:
        h1 = h1[h1.index <= U(truncate_after)]
    h1s = {"EURUSD": h1}
    return pit.MarketData(h1s, dly.build_daily(h1s, dly.HolidayCalendar.empty()))


def sig(entry, exit_, direction=1, atr=0.01, pair="EURUSD", decision=None, label=date(2022, 1, 11), horizon=5):
    e, x = U(entry), U(exit_)
    return Signal("TC-1", pair, direction, label, U(decision) if decision else e - pd.Timedelta(minutes=60), e, x, atr, horizon)


# ---- resolved trades: hand-computed R ---------------------------------------------------------------------------------------------
def test_resolved_long_and_short_gross_r_hand_values():
    md = md_for()
    s = sig("2022-01-11 23:00", "2022-01-18 23:00")          # 215 h and 383 h after Monday 00:00 -> 1.1215 and 1.1383
    o = ex.measure(md, s, frozenset(), WIN)
    assert o.category == ex.RESOLVED and o.exit_type == "scheduled" and o.exit_delay_hours == 0
    assert o.entry_px == pytest.approx(1.1215) and o.exit_px == pytest.approx(1.1383)
    assert o.gross_r == pytest.approx((1.1383 - 1.1215) / 0.02)                         # D = 2 x 0.01 -> 0.84
    assert o.gross_r == pytest.approx(0.84)
    short = ex.measure(md, sig("2022-01-11 23:00", "2022-01-18 23:00", direction=-1), frozenset(), WIN)
    assert short.gross_r == pytest.approx(-0.84)
    assert ex.measure(md, sig("2022-01-11 23:00", "2022-01-18 23:00", atr=0.02), frozenset(), WIN).gross_r == pytest.approx(0.42)


def test_entry_tolerance_is_60_seconds_and_exit_freshness_120():
    md = md_for()
    t = U("2022-01-11 23:00")
    assert md.h1_open_at("EURUSD", t + pd.Timedelta(seconds=60), 60)[0]
    assert not md.h1_open_at("EURUSD", t + pd.Timedelta(seconds=61), 60)[0]
    assert md.h1_open_at("EURUSD", t - pd.Timedelta(seconds=120), 120)[0] and not md.h1_open_at("EURUSD", t - pd.Timedelta(seconds=121), 120)[0]


# ---- closure evidence: weekly closure ---------------------------------------------------------------------------------------------
def test_missed_entry_requires_affirmative_closure_evidence():
    md = md_for(drop=["2022-01-12 15:00"])
    closure = ex.measure(md, sig("2022-01-14 23:00", "2022-01-19 23:00"), frozenset(), WIN)           # Fri 18:00 EST: weekly closure
    assert closure.category == ex.MISSED_ENTRY
    gap = ex.measure(md, sig("2022-01-12 15:00", "2022-01-19 23:00"), frozenset(), WIN)                # Wednesday 10:00 EST, bar deleted: data loss
    assert gap.category == ex.UNRES_ENTRY and np.isnan(gap.gross_r)
    assert ex.UNRES_ENTRY in ex.UNRESOLVED and ex.MISSED_ENTRY not in ex.UNRESOLVED


def test_closure_delayed_exit_uses_first_real_open_with_every_hour_explained():
    md = md_for()
    s = sig("2022-01-10 23:00", "2022-01-14 23:00")           # exit target Friday 18:00 EST = inside the weekly closure
    o = ex.measure(md, s, frozenset(), WIN)
    assert o.category == ex.RESOLVED and o.exit_type == "closure_delayed"
    assert o.exit_bar == U("2022-01-16 22:00") and o.exit_delay_hours == pytest.approx(47.0)          # Sunday 17:00 EST reopen
    assert o.exit_px == pytest.approx(linear_px(U("2022-01-16 22:00"))) and o.entry_px == pytest.approx(linear_px(U("2022-01-10 23:00")))


def test_exit_gap_without_closure_evidence_is_unresolved_not_delayed():
    md = md_for(drop=["2022-01-18 23:00"])
    o = ex.measure(md, sig("2022-01-11 23:00", "2022-01-18 23:00"), frozenset(), WIN)                  # Tuesday: market open, bar missing
    assert o.category == ex.UNRES_EXIT and np.isnan(o.gross_r)


def test_unexplained_missing_hour_between_target_and_reopen_blocks_delayed_exit():
    md = md_for(drop=["2022-01-16 22:00"])                     # the real Sunday reopen bar is missing: first bar after is 23:00 but 22:00 is not closure
    o = ex.measure(md, sig("2022-01-10 23:00", "2022-01-14 23:00"), frozenset(), WIN)
    assert o.category == ex.UNRES_EXIT


def test_closure_exit_with_no_later_real_bar_within_96h_is_unresolved_no_bar():
    md = md_for(truncate_after="2022-01-14 21:00")
    o = ex.measure(md, sig("2022-01-10 23:00", "2022-01-14 23:00"), frozenset(), WIN)
    assert o.category == ex.UNRES_EXIT_NOBAR
    md2 = md_for()
    far = ex.measure_raw(md2, "EURUSD", 1, U("2022-01-10 23:00"), U("2022-01-14 23:00"), 0.02, frozenset())
    assert far.category == ex.RESOLVED
    md3 = md_for(drop=[str(t) for t in pd.date_range("2022-01-16 22:00", "2022-01-21 00:00", freq="1h", tz="UTC")])
    assert ex.measure_raw(md3, "EURUSD", 1, U("2022-01-10 23:00"), U("2022-01-14 23:00"), 0.02, frozenset()).category in (ex.UNRES_EXIT_NOBAR, ex.UNRES_EXIT)


# ---- closure evidence: holiday closure (all-pair absence) ----------------------------------------------------------------------------
def test_holiday_closure_slots_count_as_evidence_and_unlisted_gaps_do_not():
    gap = pd.date_range("2022-01-12 12:00", "2022-01-12 20:00", freq="1h", tz="UTC")          # 9-hour hole on a Wednesday
    md = md_for(drop=[str(t) for t in gap])
    s = sig("2022-01-11 23:00", "2022-01-12 14:00")
    assert ex.measure(md, s, frozenset(), WIN).category == ex.UNRES_EXIT                        # no evidence
    o = ex.measure(md, s, frozenset(gap), WIN)                                                  # affirmative evidence supplied
    assert o.category == ex.RESOLVED and o.exit_type == "closure_delayed" and o.exit_bar == U("2022-01-12 21:00") and o.exit_delay_hours == 7
    entry_gap = ex.measure(md, sig("2022-01-12 14:00", "2022-01-19 23:00"), frozenset(gap), WIN)
    assert entry_gap.category == ex.MISSED_ENTRY


# ---- boundaries, purging and guards -----------------------------------------------------------------------------------------------------
def test_signal_window_boundaries_are_inclusive_start_exclusive_end_with_96h_lookahead():
    w = bd.SampleWindow(U("2022-01-01"), U("2022-03-01"))
    assert w.signal_inside(U("2022-01-01 00:00"), U("2022-01-10"))
    assert not w.signal_inside(U("2021-12-31 23:59"), U("2022-01-10"))
    last_ok = U("2022-03-01") - pd.Timedelta(hours=96) - pd.Timedelta(nanoseconds=1)
    assert w.signal_inside(U("2022-02-20"), last_ok) and not w.signal_inside(U("2022-02-20"), last_ok + pd.Timedelta(nanoseconds=1))
    md = md_for()
    s = sig("2022-01-11 23:00", "2022-01-18 23:00")
    out = ex.measure(md, s, frozenset(), bd.SampleWindow(U("2022-01-01"), U("2022-01-20")))        # 96 h look-ahead crosses the window end
    assert out.category == ex.EXCLUDED and np.isnan(out.gross_r)


def test_r0_read_guard_blocks_crossing_without_authorisation():
    w = bd.SampleWindow()
    bd.assert_read_allowed(w, U("2022-01-01"), U("2026-06-04 23:00"), "outcome")
    with pytest.raises(bd.R0AccessError):
        bd.assert_read_allowed(w, U("2026-06-01"), U("2026-06-05"), "outcome")
    with pytest.raises(bd.R0AccessError):
        bd.assert_read_allowed(w, U("2021-12-01"), U("2022-01-05"), "cost calibration")
    bd.assert_read_allowed(w, U("2026-06-01"), U("2026-06-10"), "R0 look", bd.R0Authorisation("TC-1", "management", "Gate-X"))
    assert w.start == U("2021-12-05") and w.end_exclusive == U("2026-06-05")


def test_real_market_data_execution_is_refused_in_stage_0():
    with pytest.raises(bd.RealDataNotAuthorised):
        bd.real_data_guard()
    with pytest.raises(bd.RealDataNotAuthorised):
        bd.real_data_guard("any claimed authorisation string")


# ---- pair-lock ---------------------------------------------------------------------------------------------------------------------------
def mon(label, h, pair="EURUSD", direction=1, n=5):
    tc = dly.TradingCalendar(dly.HolidayCalendar.empty())
    dec = cal.day_end_utc(label)
    return Signal("TC-1", pair, direction, label, dec, dec + pd.Timedelta(minutes=60), cal.local_to_utc(tc.add_trading_days(label, n), "18:00", cal.NY), 0.01, n)


def test_pair_lock_blocks_overlap_allows_exact_boundary_and_other_pairs():
    a = mon(date(2022, 1, 3), 0)               # Monday; nominal exit next Monday 18:00 NY
    b = mon(date(2022, 1, 6), 0)               # Thursday, overlaps
    c = mon(date(2022, 1, 10), 0)              # next Monday: entry == a's nominal exit -> allowed
    d = mon(date(2022, 1, 4), 0, pair="GBPUSD")
    acc, blk = apply_pair_lock([c, b, d, a])    # deliberately unordered input
    assert [s.signal_id for s in acc] == [a.signal_id, d.signal_id, c.signal_id] or {s.signal_id for s in acc} == {a.signal_id, c.signal_id, d.signal_id}
    assert [s.signal_id for s in blk] == [b.signal_id]
    assert a.exit_target_utc == c.entry_target_utc


def test_pair_lock_is_independent_of_outcomes_and_blocked_signals_do_not_extend_the_lock():
    a, b, c = mon(date(2022, 1, 3), 0), mon(date(2022, 1, 5), 0), mon(date(2022, 1, 10), 0)
    acc, blk = apply_pair_lock([a, b, c])
    assert [s.label for s in acc] == [a.label, c.label] and [s.label for s in blk] == [b.label]       # b blocked; c unaffected by b's later exit
    assert apply_pair_lock([c, b, a]) == (acc, blk)                                                   # order of arrival is irrelevant
    # a missed entry (no price) would still have locked the pair: the lock never looks at outcomes
    md = md_for()
    assert ex.measure(md, a, frozenset(), WIN) is not None


def test_overlapping_trades_do_not_double_count_a_pair_in_a_scan():
    a, b = mon(date(2022, 1, 3), 0), mon(date(2022, 1, 4), 0, direction=-1)
    acc, blk = apply_pair_lock([a, b])
    assert len(acc) == 1 and len(blk) == 1 and acc[0].direction == 1
