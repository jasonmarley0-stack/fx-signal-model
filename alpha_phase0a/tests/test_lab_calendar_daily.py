"""Stage 0 lab: clock, DST, closure, daily-bar completeness and trading-calendar tests (synthetic data only)."""
from datetime import date

import numpy as np
import pandas as pd
import pytest

from alpha_phase0a.lab import calendar_ny as cal
from alpha_phase0a.lab import daily as dly
from alpha_phase0a.lab import synthetic as syn
from alpha_phase0a.lab.signals import dst_mismatch

U = lambda s: pd.Timestamp(s, tz="UTC")
PAIRS = ["EURUSD", "GBPUSD", "USDJPY"]


def _market(first=date(2022, 12, 12), last=date(2023, 1, 20), drop=None, pairs=PAIRS):
    labels = syn.trading_labels(first, last)
    base = {p: syn.from_daily_ohlc(syn.random_walk_daily(labels, 100 + i)) for i, p in enumerate(pairs)}
    drop = drop or {}
    return {p: (h.drop(index=[t for t in drop.get(p, []) if t in h.index]) if drop.get(p) else h) for p, h in base.items()}


def _slots(label, ks):
    st = cal.day_start_utc(label)
    return [st + pd.Timedelta(hours=k) for k in ks]


# ---- clocks -------------------------------------------------------------------------------------------------------------------
def test_local_times_convert_with_dst_hand_values():
    assert cal.local_to_utc(date(2022, 1, 4), "17:00", cal.NY) == U("2022-01-04 22:00")      # EST = UTC-5
    assert cal.local_to_utc(date(2022, 7, 5), "17:00", cal.NY) == U("2022-07-05 21:00")      # EDT = UTC-4
    assert cal.local_to_utc(date(2022, 7, 5), "08:00", cal.LON) == U("2022-07-05 07:00")     # BST = UTC+1
    assert cal.local_to_utc(date(2022, 1, 5), "08:00", cal.LON) == U("2022-01-05 08:00")


def test_nonexistent_local_time_raises_not_shifted():
    with pytest.raises(Exception):
        cal.local_to_utc(date(2022, 3, 13), "02:30", cal.NY)       # spring-forward gap
    with pytest.raises(Exception):
        cal.local_to_utc(date(2022, 11, 6), "01:30", cal.NY)       # ambiguous fall-back hour


def test_trading_day_is_24_hours_around_us_dst_changes():
    # Monday label after the spring-forward Sunday (2022-03-13) and after the fall-back Sunday (2022-11-06)
    for label in (date(2022, 3, 14), date(2022, 11, 7), date(2022, 3, 11), date(2022, 11, 4)):
        assert cal.day_end_utc(label) - cal.day_start_utc(label) == pd.Timedelta(hours=24), label
    assert cal.day_start_utc(date(2022, 3, 14)) == U("2022-03-13 21:00")                      # Sunday 17:00 EDT
    assert cal.day_start_utc(date(2022, 3, 11)) == U("2022-03-10 22:00")                      # Thursday 17:00 EST


def test_label_assignment_at_the_17h_boundary_both_sides_of_dst():
    idx = pd.DatetimeIndex([U("2022-03-14 20:00"), U("2022-03-14 21:00"), U("2022-01-04 21:00"), U("2022-01-04 22:00")])
    labs = [d.date() for d in cal.labels_of_bar_opens(idx)]
    assert labs == [date(2022, 3, 14), date(2022, 3, 15), date(2022, 1, 4), date(2022, 1, 5)]


def test_weekly_closure_boundaries_hand_values():
    assert not cal.in_weekly_closure(U("2022-01-07 21:00"))      # Fri 16:00 EST: open
    assert cal.in_weekly_closure(U("2022-01-07 22:00"))          # Fri 17:00 EST: closed
    assert cal.in_weekly_closure(U("2022-01-09 21:00"))          # Sun 16:00 EST: closed
    assert not cal.in_weekly_closure(U("2022-01-09 22:00"))      # Sun 17:00 EST: open
    assert not cal.in_weekly_closure(U("2022-07-08 20:00")) and cal.in_weekly_closure(U("2022-07-08 21:00"))   # summer: 21:00 UTC = 17:00 EDT


@pytest.mark.parametrize("ts,expected", [("2022-03-16 12:00", True), ("2022-03-30 12:00", False), ("2022-11-02 12:00", True),
                                          ("2022-11-08 12:00", False), ("2022-07-05 12:00", False), ("2022-01-05 12:00", False),
                                          ("2022-03-11 12:00", False), ("2022-03-14 12:00", True), ("2022-10-28 12:00", False), ("2022-10-31 12:00", True)])
def test_london_new_york_mismatch_weeks(ts, expected):
    assert dst_mismatch(U(ts)) is expected


def test_expected_slots_are_24_consecutive_hours():
    s = cal.expected_slots(date(2022, 3, 14))
    assert len(s) == 24 and all(b - a == pd.Timedelta(hours=1) for a, b in zip(s, s[1:])) and s[0] == U("2022-03-13 21:00")


# ---- daily-bar completeness ---------------------------------------------------------------------------------------------------
def test_complete_days_reproduce_the_supplied_daily_ohlc_exactly():
    labels = syn.trading_labels(date(2022, 1, 3), date(2022, 2, 25))
    src = syn.random_walk_daily(labels, 7)
    dd = dly.build_daily({"EURUSD": syn.from_daily_ohlc(src, intraday_noise=0.5, noise_seed=3)}, dly.HolidayCalendar.empty())
    f = dd.frames["EURUSD"]
    assert set(f["status"]) == {dly.COMPLETE} and (f["n_bars"] == 24).all()
    np.testing.assert_allclose(f[["open", "high", "low", "close"]].to_numpy(), src.to_numpy(), atol=1e-12)


def test_twelve_bars_do_not_make_an_unexplained_day_valid():
    lab = date(2023, 1, 5)
    drop = {"EURUSD": _slots(lab, range(12, 24))}                      # 12 bars remain, no holiday, no all-pair absence
    dd = dly.build_daily(_market(drop=drop), dly.HolidayCalendar.empty())
    row = dd.frames["EURUSD"].loc[pd.Timestamp(lab)]
    assert row["n_bars"] == 12 and row["status"] == dly.INVALID and np.isnan(row["close"])
    assert dd.frames["GBPUSD"].loc[pd.Timestamp(lab), "status"] == dly.COMPLETE


def test_market_wide_short_gap_is_unexplained_even_when_all_pairs_agree():
    lab = date(2023, 1, 5)
    drop = {p: _slots(lab, [9, 10]) for p in PAIRS}                    # 2 slots absent in every pair: not a >= 6 h closure
    dd = dly.build_daily(_market(drop=drop), dly.HolidayCalendar("t", frozenset({lab}), frozenset()))
    assert all(dd.frames[p].loc[pd.Timestamp(lab), "status"] == dly.INVALID for p in PAIRS)


def test_listed_holiday_with_all_pair_absence_is_shortened_and_uses_remaining_bars():
    lab = date(2022, 12, 26)
    drop = {p: _slots(lab, range(0, 10)) for p in PAIRS}              # first 10 slots absent everywhere
    h1 = _market(drop=drop)
    dd = dly.build_daily(h1, dly.HolidayCalendar("t", frozenset({lab}), frozenset()))
    f = dd.frames["EURUSD"]
    row = f.loc[pd.Timestamp(lab)]
    assert row["status"] == dly.HOLIDAY_SHORTENED and row["n_bars"] == 14
    first_bar = h1["EURUSD"].loc[cal.day_start_utc(lab) + pd.Timedelta(hours=10)]
    assert row["open"] == first_bar["open"]                           # open = first PRESENT bar
    assert set(dd.closure_slots) == set(_slots(lab, range(0, 10)))   # affirmative closure evidence exposed


def test_same_gap_on_an_unlisted_label_is_invalid_data_loss():
    lab = date(2022, 12, 26)
    drop = {p: _slots(lab, range(0, 10)) for p in PAIRS}
    dd = dly.build_daily(_market(drop=drop), dly.HolidayCalendar.empty())
    assert dd.frames["EURUSD"].loc[pd.Timestamp(lab), "status"] == dly.INVALID and not dd.closure_slots


def test_holiday_with_extra_pair_specific_gap_invalidates_only_that_pair():
    lab = date(2022, 12, 26)
    drop = {p: _slots(lab, range(0, 10)) for p in PAIRS}
    drop["GBPUSD"] = drop["GBPUSD"] + _slots(lab, [15])               # one more, unexplained, missing slot
    dd = dly.build_daily(_market(drop=drop), dly.HolidayCalendar("t", frozenset({lab}), frozenset()))
    assert dd.frames["GBPUSD"].loc[pd.Timestamp(lab), "status"] == dly.INVALID
    assert dd.frames["EURUSD"].loc[pd.Timestamp(lab), "status"] == dly.HOLIDAY_SHORTENED


def test_closure_run_shorter_than_six_hours_is_not_holiday_evidence():
    lab = date(2022, 12, 26)
    drop = {p: _slots(lab, range(0, 5)) for p in PAIRS}               # 5-hour run on a listed label
    dd = dly.build_daily(_market(drop=drop), dly.HolidayCalendar("t", frozenset({lab}), frozenset()))
    assert dd.frames["EURUSD"].loc[pd.Timestamp(lab), "status"] == dly.INVALID


def test_whole_day_closure_is_omitted_from_the_index_and_listed_closed_all_day():
    lab = date(2022, 12, 26)
    drop = {p: _slots(lab, range(24)) for p in PAIRS}
    calendar = dly.HolidayCalendar("t", frozenset({lab}), frozenset({lab}))
    dd = dly.build_daily(_market(drop=drop), calendar)
    assert pd.Timestamp(lab) not in dd.frames["EURUSD"].index and dd.status_counts["EURUSD"][dly.HOLIDAY_CLOSED] == 1
    # unlisted whole-day absence is data loss and stays in the index as a NaN row
    dd2 = dly.build_daily(_market(drop=drop), dly.HolidayCalendar.empty())
    assert dd2.frames["EURUSD"].loc[pd.Timestamp(lab), "status"] == dly.INVALID


def test_classify_pair_day_unit():
    assert dly.classify_pair_day(frozenset(), frozenset(), False) == dly.COMPLETE
    assert dly.classify_pair_day(frozenset({1}), frozenset({1}), False) == dly.INVALID
    assert dly.classify_pair_day(frozenset(range(24)), frozenset(range(24)), True) == dly.HOLIDAY_CLOSED
    assert dly.explained_closure_slots(frozenset({0, 1, 2, 3, 4, 5, 9, 10}), 6) == frozenset(range(6))


def test_bar_open_must_be_hour_aligned_and_frame_sorted():
    h = _market()["EURUSD"]
    bad = h.copy()
    bad.index = bad.index + pd.Timedelta(minutes=30)
    with pytest.raises(ValueError):
        dly.normalise_h1(bad)
    with pytest.raises(ValueError):
        dly.normalise_h1(h.iloc[::-1])


# ---- trading calendar and the versioned holiday calendar --------------------------------------------------------------------
def test_trading_day_arithmetic_skips_weekends_and_closed_labels():
    t = dly.TradingCalendar(dly.HolidayCalendar("t", frozenset(), frozenset({date(2022, 12, 26)})))
    assert t.add_trading_days(date(2022, 1, 6), 5) == date(2022, 1, 13)           # Thursday + 5 trading days = next Thursday
    assert t.add_trading_days(date(2022, 1, 6), 10) == date(2022, 1, 20)
    assert t.add_trading_days(date(2022, 1, 7), 5) == date(2022, 1, 14)           # Friday + 5 = next Friday
    assert t.add_trading_days(date(2022, 12, 22), 3) == date(2022, 12, 28)        # Fri 23, Mon 26 closed -> Tue 27 is #2? 23,27,28
    assert not t.is_trading_label(date(2022, 12, 26)) and not t.is_trading_label(date(2022, 1, 8))


def test_versioned_holiday_calendar_file_is_consistent():
    c = dly.HolidayCalendar.load()
    assert len(c.listed) == 7 and len(c.closed_all_day) == 4 and c.min_closure_run_hours == 6
    assert max(c.listed) <= date(2026, 6, 4) and min(c.listed) >= date(2021, 12, 6)       # derived only inside the sample window
    assert c.closed_all_day <= c.listed
