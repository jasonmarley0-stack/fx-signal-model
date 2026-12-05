"""Stage 0 lab: the four primary benchmark methodologies with hand-computed fixtures, determinism, strata, coverage and future-data invariance."""
from datetime import date

import numpy as np
import pandas as pd
import pytest

import spec_registry as sr
from alpha_phase0a.lab import benchmarks as bm
from alpha_phase0a.lab import boundaries as bd
from alpha_phase0a.lab import calendar_ny as cal
from alpha_phase0a.lab import daily as dly
from alpha_phase0a.lab import pit
from alpha_phase0a.lab import strategies as st
from alpha_phase0a.lab import synthetic as syn
from alpha_phase0a.lab.signals import Signal

U = lambda s: pd.Timestamp(s, tz="UTC")
TCAL = dly.TradingCalendar(dly.HolidayCalendar.empty())
SPECS = {s["id"]: s for s in sr.load_specs()}


def table(pair, labels, r_long, half=None, unit=0.02):
    labels = list(labels)
    return bm.CandidateTable(pair, 5, pd.DatetimeIndex([cal.day_end_utc(l) for l in labels]), np.array(labels, dtype=object),
                             np.array([bm.half_year(l) for l in labels] if half is None else half), np.asarray(r_long, dtype=float), np.full(len(labels), unit))


def signal(pair="EURUSD", label=date(2022, 3, 7), direction=1, diag=None, horizon=5):
    dec = cal.day_end_utc(label)
    return Signal("TC-1", pair, direction, label, dec, dec + pd.Timedelta(minutes=60), dec + pd.Timedelta(days=7), 0.01, horizon, False, diag or {})


# ---- E_timing -----------------------------------------------------------------------------------------------------------------------
def test_e_timing_constant_pool_gives_exactly_the_signed_constant():
    labels = [d.date() for d in pd.bdate_range("2022-01-03", "2022-06-24")]
    t = table("EURUSD", labels, np.full(len(labels), 0.3))
    b = bm.e_timing(signal(direction=1), t)
    assert b.e == pytest.approx(0.3) and b.draw_var == pytest.approx(0.0) and b.k == 100 and b.status == "OK"
    assert bm.e_timing(signal(direction=-1), t).e == pytest.approx(-0.3)


def test_e_timing_uses_same_half_year_only_excludes_own_day_and_is_seeded_per_signal():
    labels = [d.date() for d in pd.bdate_range("2022-01-03", "2022-12-30")]
    r = np.array([1.0 if l.month <= 6 else -5.0 for l in labels])
    r[[i for i, l in enumerate(labels) if l == date(2022, 3, 7)]] = 1000.0               # the signal's own day carries a sentinel
    t = table("EURUSD", labels, r)
    b = bm.e_timing(signal(label=date(2022, 3, 7)), t)
    assert b.e == pytest.approx(1.0)                                                       # no H2 value (-5) and no sentinel (1000) can leak in
    h2 = bm.e_timing(signal(label=date(2022, 9, 7)), t)
    assert h2.e == pytest.approx(-5.0)
    # determinism: same signal id -> identical draws; different id -> different draws
    rng_r = np.random.default_rng(1).standard_normal(len(labels))
    t2 = table("EURUSD", labels, rng_r)
    s1, s2 = signal(label=date(2022, 3, 7)), signal(label=date(2022, 3, 8))
    assert bm.e_timing(s1, t2).e == bm.e_timing(s1, t2).e and bm.e_timing(s1, t2).e != bm.e_timing(s2, t2).e
    mask = (t2.half == bm.half_year(s1.label)) & (t2.label != s1.label)
    rng = np.random.default_rng([bm.BENCH_SEED, __import__("zlib").crc32(s1.signal_id.encode())])
    expected = rng_r[mask][rng.integers(0, mask.sum(), size=100)].mean()
    assert bm.e_timing(s1, t2).e == pytest.approx(expected)                                # the documented seeding rule, reproduced independently


def test_e_timing_small_pool_has_no_benchmark():
    labels = [d.date() for d in pd.bdate_range("2022-01-03", "2022-01-21")]               # 15 days < 20
    b = bm.e_timing(signal(label=date(2022, 1, 10)), table("EURUSD", labels, np.ones(len(labels))))
    assert b.status == "POOL_TOO_SMALL" and np.isnan(b.e)


# ---- E_placebo_window -----------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("entry_slot,expected", [(10, [1, 2, 3, 4, 5, 15, 16, 17, 18]), (11, [1, 2, 3, 4, 5, 6, 16, 17, 18])])
def test_placebo_admissible_windows_in_normal_and_mismatch_weeks(entry_slot, expected):
    got = bm.placebo_start_slots(entry_slot, 5)
    assert got == expected and len(got) == 9
    for i in got:
        assert i >= 1 and i + 5 <= 23 and (i + 5 <= entry_slot or i >= entry_slot + 5)       # never touches 16:00-18:00 NY, never overlaps the test window


def test_placebo_slots_match_the_london_hour_list_of_the_gate_e_text():
    """Gate E text: start hours 23:00, 00:00, 01:00, 02:00, 03:00, 13:00, 14:00, 15:00, 16:00 London (a normal week, NY = London - 5h)."""
    lab = date(2022, 1, 11)
    start = cal.day_start_utc(lab)
    london = [(start + pd.Timedelta(hours=i)).tz_convert(cal.LON).strftime("%H:%M") for i in bm.placebo_start_slots(10, 5)]
    assert london == ["23:00", "00:00", "01:00", "02:00", "03:00", "13:00", "14:00", "15:00", "16:00"]


def _ss1_signal(lab, direction=1, atr=0.01):
    ent = cal.local_to_utc(lab, "08:00", cal.LON)
    return Signal("SS-1", "EURUSD", direction, lab, ent, ent, cal.local_to_utc(lab, "13:00", cal.LON), atr, None)


def _md_step(lab, step_slot, size=0.001):
    day0 = cal.day_start_utc(lab)
    h1 = syn.from_price_fn(day0 - pd.Timedelta(days=2), day0 + pd.Timedelta(days=3), lambda t: 1.1 + (size if t >= day0 + pd.Timedelta(hours=step_slot) else 0.0))
    return pit.MarketData({"EURUSD": h1}, dly.build_daily({"EURUSD": h1}, dly.HolidayCalendar.empty()))


def test_placebo_value_hand_computed_for_a_single_price_step():
    """Price steps +0.001 at slot 3 (between open_2 and open_3).  Windows [i, i+5] straddle the step iff i < 3 <= i+5 -> i in {1, 2} within the 9 admissible
    windows; D = 0.02: e = (2 x 0.001 / 0.02) / 9 = 0.011111 for a long.  A step inside the test window (slot 12) contributes to no placebo window: e = 0."""
    lab = date(2022, 1, 11)
    s = _ss1_signal(lab)
    b = bm.e_placebo_window(s, _md_step(lab, 3))
    assert b.e == pytest.approx(2 * 0.001 / 0.02 / 9) and b.draw_var == 0.0 and b.n_pool == 9
    assert bm.e_placebo_window(s, _md_step(lab, 12)).e == pytest.approx(0.0, abs=1e-12)
    assert bm.e_placebo_window(_ss1_signal(lab, direction=-1), _md_step(lab, 3)).e == pytest.approx(-2 * 0.001 / 0.02 / 9)


def test_placebo_drops_windows_with_missing_prices_and_requires_half():
    lab = date(2022, 1, 11)
    md = _md_step(lab, 3)
    day0 = cal.day_start_utc(lab)
    h1 = md._h1["EURUSD"]
    keep = h1.drop(index=[day0 + pd.Timedelta(hours=1)])                                   # kills the window starting at slot 1 (needs open_1)
    md2 = pit.MarketData({"EURUSD": keep}, dly.build_daily({"EURUSD": keep}, dly.HolidayCalendar.empty()))
    b = bm.e_placebo_window(_ss1_signal(lab), md2)
    assert b.n_pool == 8 and b.status == "OK" and b.e == pytest.approx(0.001 / 0.02 / 8)    # only the i=2 window straddles the step now
    many = h1.drop(index=[day0 + pd.Timedelta(hours=k) for k in (1, 2, 3, 4, 15)])
    md3 = pit.MarketData({"EURUSD": many}, dly.build_daily({"EURUSD": many}, dly.HolidayCalendar.empty()))
    assert bm.e_placebo_window(_ss1_signal(lab), md3).status == "WINDOWS_TOO_FEW"


# ---- E_permutation -------------------------------------------------------------------------------------------------------------------------
def _ss2(pair, label, direction, k=0):
    ent = cal.local_to_utc(label, "14:00", cal.LON) + pd.Timedelta(seconds=k)
    return Signal("SS-2", pair, direction, label, ent - pd.Timedelta(hours=1), ent, ent + pd.Timedelta(hours=6), 0.01, None)


def test_permutation_preserves_the_direction_multiset_exactly():
    labs = [date(2022, 1, 3) + pd.Timedelta(days=i).to_pytimedelta() for i in range(0, 10)]
    dirs = [1, 1, -1, -1, 1, 1, 1, -1, 1, -1]
    items = [(_ss2("EURUSD", l, d), 1.0 * d) for l, d in zip(labs, dirs)]                  # r_long = 1 for every signal, so gross = direction
    out = bm.e_permutation(items)
    assert len(out) == 10 and all(b.status == "OK" and b.n_pool == 10 and b.k == 200 for b in out.values())
    assert sum(b.e for b in out.values()) == pytest.approx(sum(dirs))                       # each permutation preserves sum(directions) exactly
    assert all(abs(b.e - np.mean(dirs)) < 0.35 for b in out.values())                      # and each e is near the stratum mean (6 long, 4 short -> 0.2)


def test_permutation_strata_are_pair_by_half_year_and_small_strata_have_no_benchmark():
    items = [(_ss2("EURUSD", date(2022, 1, 3) + pd.Timedelta(days=i).to_pytimedelta(), 1), 0.5) for i in range(6)]            # H1 2022, 6 signals
    items += [(_ss2("EURUSD", date(2022, 8, 1) + pd.Timedelta(days=i).to_pytimedelta(), -1), 0.7) for i in range(3)]          # H2 2022, 3 signals (< 5)
    items += [(_ss2("GBPUSD", date(2022, 1, 3) + pd.Timedelta(days=i).to_pytimedelta(), 1), 0.2) for i in range(5)]
    out = bm.e_permutation(items)
    eur_h1 = [out[s.signal_id] for s, _ in items[:6]]
    assert all(b.e == pytest.approx(0.5) and b.draw_var == pytest.approx(0.0) for b in eur_h1)                                   # all long -> permutation changes nothing
    assert all(out[s.signal_id].status == "STRATUM_TOO_SMALL" and np.isnan(out[s.signal_id].e) for s, _ in items[6:9])
    assert all(out[s.signal_id].e == pytest.approx(0.2) for s, _ in items[9:])


# ---- E_cross_section --------------------------------------------------------------------------------------------------------------------------
def _tables(values, label=date(2022, 3, 7)):
    return {p: table(p, [label], [v]) for p, v in values.items()}


def test_cross_section_usd_relative_reading_hand_computed():
    """Other six pairs' long-pair R: base pairs +3, quote pairs -3.  A USD-relative 'buy the foreign currency' leg earns +3 on a base pair and +3 on a
    quote pair (short USDxxx) -> every candidate is +3 -> e = 3 exactly.  The literal pair-sign reading mixes +3 and -3."""
    vals = {"EURUSD": 9.9, "GBPUSD": 3.0, "AUDUSD": 3.0, "NZDUSD": 3.0, "USDJPY": -3.0, "USDCHF": -3.0, "USDCAD": -3.0}
    s = signal(pair="EURUSD", direction=1, diag={"ccy_side": 1.0})
    b = bm.e_cross_section(s, _tables(vals), "usd_relative")
    assert b.e == pytest.approx(3.0) and b.draw_var == pytest.approx(0.0) and b.n_pool == 6 and b.status == "OK"
    lit = bm.e_cross_section(s, _tables(vals), "pair_sign")
    assert lit.draw_var > 0 and -3.0 <= lit.e <= 3.0 and lit.e != pytest.approx(3.0)
    sell = signal(pair="USDJPY", direction=1, diag={"ccy_side": -1.0})                    # sell JPY vs USD = long USDJPY; USD-relative direction is -1 on the foreign ccy
    assert bm.e_cross_section(sell, _tables(dict(vals, EURUSD=3.0)), "usd_relative").e == pytest.approx(-3.0)      # own pair (USDJPY) excluded


def test_cross_section_needs_three_resolved_other_pairs_and_excludes_own_pair():
    vals = {"EURUSD": 100.0, "GBPUSD": 1.0, "AUDUSD": 1.0}
    b = bm.e_cross_section(signal(diag={"ccy_side": 1.0}), _tables(vals))
    assert b.status == "CROSS_TOO_FEW" and np.isnan(b.e) and b.n_pool == 2
    vals["NZDUSD"] = 1.0
    ok = bm.e_cross_section(signal(diag={"ccy_side": 1.0}), _tables(vals))
    assert ok.status == "OK" and ok.e == pytest.approx(1.0)                                 # EURUSD's own 100 never enters


# ---- measurement on real-structure synthetic data + future invariance -------------------------------------------------------------------------
@pytest.fixture(scope="module")
def mkt():
    labels = syn.trading_labels(date(2022, 1, 3), date(2022, 12, 30))
    pairs = ["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "USDCAD", "NZDUSD"]
    h1 = syn.market(labels, pairs, seed=5, ar1=0.1)
    return h1, pit.MarketData(h1, dly.build_daily(h1, dly.HolidayCalendar.empty()))


def _garble(h1, cut, seed=3):
    rng = np.random.default_rng(seed)
    out = {}
    for p, df in h1.items():
        df = df.copy()
        m = df.index >= cut
        n = int(m.sum())
        px = 1.0 + rng.random(n)
        df.loc[m, ["open", "high", "low", "close"]] = np.column_stack([px, px + 0.1, px - 0.1, px])
        out[p] = df
    return out


def test_candidate_table_values_equal_direct_measurement(mkt):
    h1, md = mkt
    win = bd.SampleWindow(U("2022-01-03"), U("2023-01-10"))
    t = bm.build_candidates(md, TCAL, win, "EURUSD", 5, frozenset())
    assert len(t) > 150 and np.isfinite(t.r_long).all() and (t.unit > 0).all()
    from alpha_phase0a.lab import execution_s1 as ex
    L = t.label[40]
    f = md.daily_data.frames["EURUSD"]
    i = list(f.index.date).index(L)
    tr = st.true_range(f["high"].to_numpy(), f["low"].to_numpy(), f["close"].to_numpy())
    atr = float(np.mean(tr[i - 13:i + 1]))
    o = ex.measure_raw(md, "EURUSD", 1, cal.day_end_utc(L) + pd.Timedelta(minutes=60), cal.local_to_utc(TCAL.add_trading_days(L, 5), "18:00", cal.NY), 2 * atr, frozenset())
    assert t.r_long[40] == pytest.approx(o.gross_r) and t.unit[40] == pytest.approx(2 * atr)


def test_e_timing_ignores_data_after_its_half_year_pool_but_not_inside_it(mkt):
    h1, md = mkt
    win = bd.SampleWindow(U("2022-01-03"), U("2023-01-10"))
    sig_ = signal(label=date(2022, 3, 8))
    base = bm.e_timing(sig_, bm.build_candidates(md, TCAL, win, "EURUSD", 5, frozenset()))
    cut_after = U("2022-07-20")                                         # after the H1 pool + horizon + 96 h look-ahead
    md_b = pit.MarketData(_garble(h1, cut_after), dly.build_daily(_garble(h1, cut_after), dly.HolidayCalendar.empty()))
    assert bm.e_timing(sig_, bm.build_candidates(md_b, TCAL, win, "EURUSD", 5, frozenset())).e == base.e
    cut_inside = U("2022-04-20")
    md_c = pit.MarketData(_garble(h1, cut_inside), dly.build_daily(_garble(h1, cut_inside), dly.HolidayCalendar.empty()))
    assert bm.e_timing(sig_, bm.build_candidates(md_c, TCAL, win, "EURUSD", 5, frozenset())).e != base.e          # non-vacuous


def test_placebo_depends_only_on_its_own_trading_day(mkt):
    h1, md = mkt
    lab = date(2022, 5, 10)
    s = _ss1_signal(lab)
    base = bm.e_placebo_window(s, md)
    cut = cal.day_end_utc(lab) + pd.Timedelta(hours=1)
    md_b = pit.MarketData(_garble(h1, cut), dly.build_daily(_garble(h1, cut), dly.HolidayCalendar.empty()))
    assert bm.e_placebo_window(s, md_b).e == base.e
    cut2 = cal.day_start_utc(lab) + pd.Timedelta(hours=5)
    md_c = pit.MarketData(_garble(h1, cut2), dly.build_daily(_garble(h1, cut2), dly.HolidayCalendar.empty()))
    assert bm.e_placebo_window(s, md_c).e != base.e


def test_cross_section_depends_only_on_the_decision_date_and_horizon(mkt):
    h1, md = mkt
    win = bd.SampleWindow(U("2022-01-03"), U("2023-01-10"))
    lab = date(2022, 5, 9)
    s = signal(label=lab, diag={"ccy_side": 1.0})
    tabs = {p: bm.build_candidates(md, TCAL, win, p, 5, frozenset()) for p in md.pairs}
    base = bm.e_cross_section(s, tabs)
    cut = cal.day_end_utc(lab) + pd.Timedelta(days=14)
    garbled = _garble(h1, cut)
    md_b = pit.MarketData(garbled, dly.build_daily(garbled, dly.HolidayCalendar.empty()))
    tabs_b = {p: bm.build_candidates(md_b, TCAL, win, p, 5, frozenset()) for p in md_b.pairs}
    assert bm.e_cross_section(s, tabs_b).e == base.e and base.status == "OK"
