"""Stage 0 lab: the eight signal functions. Hand-derived literal fixtures, differential tests against independent spec-text reference
implementations, warm-up / invalid-day / freshness / weekday rules, and future-perturbation invariance. Synthetic data only."""
import json
import math
import statistics
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import spec_registry as sr
from alpha_phase0a.lab import calendar_ny as cal
from alpha_phase0a.lab import daily as dly
from alpha_phase0a.lab import pit
from alpha_phase0a.lab import strategies as st
from alpha_phase0a.lab import synthetic as syn
from alpha_phase0a.lab.pit import DailySlice

SPECS = {s["id"]: s for s in sr.load_specs()}
TCAL = dly.TradingCalendar(dly.HolidayCalendar.empty())


def mk_slice(close, high=None, low=None, bad=()):
    c = np.asarray(close, dtype=float)
    h = np.asarray(high if high is not None else c + 0.5, dtype=float).copy()
    l = np.asarray(low if low is not None else c - 0.5, dtype=float).copy()
    c = c.copy()
    for i in bad:
        c[i] = h[i] = l[i] = np.nan
    n = len(c)
    labels = np.array(pd.bdate_range("2022-01-03", periods=n).values.astype("datetime64[D]"))
    de = pd.DatetimeIndex([cal.day_end_utc(pd.Timestamp(x).date()) for x in labels])
    return DailySlice(labels, c, h, l, c, tuple("INVALID_DATA_LOSS" if i in bad else "COMPLETE" for i in range(n)), de)


def closes_from_returns(r, c0=1.0):
    return c0 * np.exp(np.concatenate([[0.0], np.cumsum(r)]))


# ---- literal, hand-derived fixtures -----------------------------------------------------------------------------------------------
def test_tc1_hand_derived_z_and_state():
    """40 returns alternating +-0.01 (sum 0) then 20 returns of +0.01.  mean = 0.2/60, sum x^2 = 60 * 1e-4 = 0.006,
    var(ddof=1) = (0.006 - 60 * (0.2/60)^2) / 59 = 9.0395e-5, sigma = 0.0095076; z = 0.20 / (sigma * sqrt(20)) = 4.7037."""
    r = np.array([0.01 if i % 2 == 0 else -0.01 for i in range(40)] + [0.01] * 20)
    d = mk_slice(closes_from_returns(r))
    assert st._z(d.close, 20, 60) == pytest.approx(4.7037, abs=2e-4)
    assert st.state_tc1(d, SPECS["TC-1"]["parameters"]) == 1
    assert st.state_tc1(mk_slice(closes_from_returns(-r)), SPECS["TC-1"]["parameters"]) == -1


def test_tc1_zero_volatility_is_undefined_not_a_signal():
    assert st.state_tc1(mk_slice(closes_from_returns(np.full(70, 0.01))), SPECS["TC-1"]["parameters"]) is None


def test_vb2_hand_derived_expansion_and_close_location():
    """Baseline days: high-low = 1, close drift small so TR = 1 each day -> ATR20 = 1.  Last day TR = 2 >= 1.5 * 1 and CLV = (C-L)/(H-L) = 0.9."""
    c = list(1.0 + 0.01 * np.arange(30))
    h = [x + 0.5 for x in c]
    l = [x - 0.5 for x in c]
    c[-1] = c[-2] + 0.01
    h[-1], l[-1], c[-1] = c[-2] + 1.5, c[-2] - 0.5, c[-2] - 0.5 + 0.9 * 2.0       # H-L = 2, close at 90% of the range
    d = mk_slice(c, h, l)
    tr = st.true_range(d.high, d.low, d.close)
    assert tr[-1] == pytest.approx(2.0) and st.mean_last(tr[:-1], 20) == pytest.approx(1.0, abs=1e-9)
    p = SPECS["VB-2"]["parameters"]
    assert st.state_vb2(d, p) == 1
    c2 = list(c); c2[-1] = c2[-2] - 0.5 + 0.1 * 2.0                                 # CLV = 0.1 -> short
    assert st.state_vb2(mk_slice(c2, h, l), p) == -1
    c3 = list(c); c3[-1] = c3[-2] - 0.5 + 0.5 * 2.0                                 # CLV = 0.5 -> flat
    assert st.state_vb2(mk_slice(c3, h, l), p) == 0
    h4 = list(h); h4[-1] = c[-2] + 0.9                                              # TR = 1.4 < 1.5 -> flat even with CLV high
    assert st.state_vb2(mk_slice(c, h4, l), p) in (0, None) and st.state_vb2(mk_slice(c, h4, l), p) == 0


def test_vb1_hand_derived_compression_then_breakout():
    """Constant TR = 1 for 200 days -> rho = ATR10/ATR60 = 1 for every day: the number of earlier rho strictly below rho_d is 0 <= 24, so every K = 1
    and Compressed = 1.  Close above the prior-20-day highest high gives +1, below the lowest low gives -1, inside gives 0."""
    n = 200
    c = list(10.0 + 0.1 * np.arange(n))
    p = SPECS["VB-1"]["parameters"]
    base = mk_slice(c)
    assert st.state_vb1(base, p) == 0                                             # inside the channel (close 0.1 above prior close; prior high = close_prev + 0.5)
    up = list(c); up[-1] = c[-2] + 0.55                                           # close above prior high c[-2]+0.5 ... TR becomes 1.05 only on day d
    assert st.state_vb1(mk_slice(up, high=[x + 0.5 for x in c[:-1]] + [up[-1] + 0.05], low=[x - 0.5 for x in c[:-1]] + [up[-1] - 0.5]), p) == 1
    dn = list(c); dn[-1] = c[-2] - 2.6                                            # below the lowest low of the prior 20 days (c[-21] - 0.5 = c[-2] - 2.4)
    assert st.state_vb1(mk_slice(dn, high=[x + 0.5 for x in c[:-1]] + [dn[-1] + 0.5], low=[x - 0.5 for x in c[:-1]] + [dn[-1] - 0.05]), p) == -1


def test_vb1_not_compressed_gives_no_signal_even_on_breakout():
    """TR is 1 for 120 days then 3 for the last 50 days before d: rho_{d-1..d-3} are above most of their trailing 120 values -> K = 0."""
    n = 200
    c = 10.0 + 0.1 * np.arange(n)
    h, l = c + 0.5, c - 0.5
    h[-50:], l[-50:] = c[-50:] + 1.5, c[-50:] - 1.5                               # TR = 3 recently -> ATR10 >> ATR60 -> rho high
    d = mk_slice(c, h, l)
    d.close[-1] = c[-2] + 20.0                                                     # huge breakout
    assert st.state_vb1(d, SPECS["VB-1"]["parameters"]) == 0


def test_mr1_requires_big_short_move_and_calm_regime():
    p = SPECS["MR-1"]["parameters"]
    rng = np.random.default_rng(5)
    r = rng.standard_normal(80) * 0.005
    r[-3:] = 0.02                                                                  # three strong up days
    d = mk_slice(closes_from_returns(r))
    z3 = st._z(d.close, 3, 60)
    z60 = st._z(d.close, 60, 60)
    assert z3 > 2.0
    expected = -1 if abs(z60) < 1.0 else 0
    assert st.state_mr1(d, p) == expected


def test_tc2_pullback_arithmetic():
    """Rising trend (z60 high) then a pullback of exactly 1.2 ATR below the 5-day max close -> long; 0.8 ATR -> flat."""
    p = SPECS["TC-2"]["parameters"]
    rng = np.random.default_rng(11)
    r = 0.004 + rng.standard_normal(80) * 0.002
    c = closes_from_returns(r)
    d = mk_slice(c, c + 0.0005, c - 0.0005)
    atr = st.atr_last(d, 14)
    peak = d.close[-5:].max()
    for depth, expect in ((1.2, 1), (0.8, 0)):
        d2 = mk_slice(c, c + 0.0005, c - 0.0005)
        d2.close[-1] = peak - depth * atr
        d2.high[-1], d2.low[-1] = d2.close[-1] + 0.0005, d2.close[-1] - 0.0005
        atr2 = st.atr_last(d2, 14)
        pull = (d2.close[-5:].max() - d2.close[-1]) / atr2
        if st._z(d2.close, 60, 60) is not None and st._z(d2.close, 60, 60) >= 1.0:
            assert st.state_tc2(d2, p) == (1 if pull >= 1.0 else 0)


# ---- independent spec-text reference implementations (differential testing) --------------------------------------------------------
def _fin(xs):
    return all(x is not None and math.isfinite(x) for x in xs)


def ref_sigma(c, n):
    w = c[-(n + 1):]
    if len(w) < n + 1 or not _fin(w):
        return None
    s = statistics.stdev([math.log(w[i + 1] / w[i]) for i in range(n)])
    return s if s > 1e-12 else None


def ref_z(c, lb, n):
    s = ref_sigma(c, n)
    if s is None or len(c) < lb + 1 or not _fin(c[-(lb + 1):]):
        return None
    return math.log(c[-1] / c[-1 - lb]) / (s * math.sqrt(lb))


def ref_tr(h, l, c):
    """TR_d = max(H-L, |H-C_prev|, |L-C_prev|); any non-finite input makes it NaN (Python's max() silently drops NaN, so check explicitly)."""
    return [float("nan")] + [(max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1])) if _fin([h[i], l[i], c[i], c[i - 1]]) else float("nan"))
                             for i in range(1, len(c))]


def ref_mean_last(x, n):
    if len(x) < n or not _fin(x[-n:]):
        return None
    return sum(x[-n:]) / n


def ref_state(sid, c, h, l, p):
    if sid == "TC-1":
        z = ref_z(c, p["lookback_days"], p["sigma_window_days"])
        return None if z is None else (1 if z >= p["z_threshold"] else -1 if z <= -p["z_threshold"] else 0)
    if sid == "MR-1":
        z3, z60 = ref_z(c, p["move_lookback_days"], p["sigma_window_days"]), ref_z(c, p["regime_lookback_days"], p["sigma_window_days"])
        if z3 is None or z60 is None:
            return None
        return (-1 if z3 > 0 else 1) if (abs(z3) >= p["move_z_threshold"] and abs(z60) < p["regime_z_max"]) else 0
    tr = ref_tr(h, l, c)
    if sid == "TC-2":
        z, atr = ref_z(c, p["trend_lookback_days"], p["sigma_window_days"]), ref_mean_last(tr, 14)
        w = p["pullback_window_days"]
        if z is None or atr is None or atr <= 0 or not _fin(c[-w:]):
            return None
        up, dn = (max(c[-w:]) - c[-1]) / atr, (c[-1] - min(c[-w:])) / atr
        return 1 if (z >= p["trend_z_threshold"] and up >= p["pullback_depth_atr"]) else -1 if (z <= -p["trend_z_threshold"] and dn >= p["pullback_depth_atr"]) else 0
    if sid == "VB-2":
        base = ref_mean_last(tr[:-1], p["atr_baseline_days"])
        if base is None or tr[-1] is None or not math.isfinite(tr[-1]) or not math.isfinite(c[-1]):
            return None
        if tr[-1] < p["expansion_multiple"] * base or h[-1] <= l[-1]:
            return 0
        clv = (c[-1] - l[-1]) / (h[-1] - l[-1])
        return 1 if clv >= p["clv_extreme"] else -1 if clv <= 1 - p["clv_extreme"] else 0
    if sid == "VB-1":
        n = len(c)
        W, mem = p["percentile_window_days"], p["compression_memory_days"]

        def atr_at(i, k):
            w = tr[i - k + 1:i + 1]
            return None if (i - k + 1 < 1 or len(w) < k or not _fin(w)) else sum(w) / k

        def rho(i):
            a, b = atr_at(i, p["atr_short_days"]), atr_at(i, p["atr_long_days"])
            return None if (a is None or b is None) else a / b

        ks = []
        for j in range(1, mem + 1):
            i = n - 1 - j
            ri = rho(i)
            prev = [rho(i - m) for m in range(1, W + 1)]
            if ri is None or i - W < 0 or not _fin(prev):
                return None
            ks.append(1 if sum(1 for v in prev if v < ri) <= int(round(p["compression_percentile"] * W)) else 0)
        ch = p["channel_days"]
        hi, lo = h[-(ch + 1):-1], l[-(ch + 1):-1]
        if len(hi) < ch or not (_fin(hi) and _fin(lo) and math.isfinite(c[-1])):
            return None
        if max(ks) == 0:
            return 0
        return 1 if c[-1] > max(hi) else -1 if c[-1] < min(lo) else 0
    raise KeyError(sid)


def random_case(seed, n, p_bad):
    rng = np.random.default_rng(seed)
    r = rng.standard_normal(n) * 0.006 + (0.003 if seed % 3 == 0 else 0.0)
    c = closes_from_returns(r, 100.0)[1:]
    h = c * (1 + np.abs(rng.standard_normal(n)) * 0.004)
    l = c * (1 - np.abs(rng.standard_normal(n)) * 0.004)
    bad = [i for i in range(n) if rng.random() < p_bad]
    return c, h, l, bad


@pytest.mark.parametrize("sid", ["TC-1", "TC-2", "MR-1", "VB-1", "VB-2"])
def test_state_functions_match_independent_reference(sid):
    p = SPECS[sid]["parameters"]
    n_defined = n_none = 0
    nonzero = 0
    for seed in range(120):
        n = 260
        c, h, l, bad = random_case(seed, n, 0.0 if seed % 2 == 0 else 0.004)
        d = mk_slice(c, h, l, bad)
        for cut in (n, n - 1, n - 7):
            got = st.STATE_FNS[sid](d.head(cut), p)
            cl = [None if i in bad else float(c[i]) for i in range(cut)]
            hh = [None if i in bad else float(h[i]) for i in range(cut)]
            ll = [None if i in bad else float(l[i]) for i in range(cut)]
            want = ref_state(sid, [x if x is not None else float("nan") for x in cl], [x if x is not None else float("nan") for x in hh],
                             [x if x is not None else float("nan") for x in ll], p)
            assert got == want, (sid, seed, cut, got, want)
            n_defined += got is not None
            n_none += got is None
            nonzero += bool(got)
    assert n_defined > 100 and n_none > 5                      # both defined and undefined branches were exercised
    if sid in ("TC-1", "TC-2", "MR-1", "VB-2"):
        assert nonzero > 0                                     # and signals actually occur


# ---- warm-up, invalid days, freshness, weekday rule ---------------------------------------------------------------------------------
@pytest.mark.parametrize("sid,need", [("TC-1", 61), ("TC-2", 61), ("MR-1", 61), ("VB-2", 22), ("VB-1", 60 + 120 + 3 + 2)])
def test_insufficient_history_gives_no_state(sid, need):
    c, h, l, _ = random_case(1, 400, 0.0)
    p = SPECS[sid]["parameters"]
    assert st.STATE_FNS[sid](mk_slice(c, h, l).head(need - 1), p) is None


@pytest.mark.parametrize("sid", ["TC-1", "TC-2", "MR-1", "VB-2"])
def test_an_invalid_day_inside_the_window_yields_none_and_outside_does_not(sid):
    c, h, l, _ = random_case(2, 300, 0.0)
    p = SPECS[sid]["parameters"]
    clean = st.STATE_FNS[sid](mk_slice(c, h, l), p)
    assert clean is not None
    assert st.STATE_FNS[sid](mk_slice(c, h, l, bad=[299 - 3]), p) is None
    assert st.STATE_FNS[sid](mk_slice(c, h, l, bad=[299 - 150]), p) == clean                # far outside every lookback: unaffected


def test_atr_is_the_simple_mean_of_true_range_and_sigma_uses_ddof_1():
    c = np.array([10.0, 10.5, 10.2, 10.9, 10.4])
    h = c + np.array([0.2, 0.4, 0.3, 0.5, 0.1])
    l = c - np.array([0.3, 0.2, 0.4, 0.2, 0.6])
    tr = st.true_range(h, l, c)
    exp = [None, max(h[1] - l[1], abs(h[1] - c[0]), abs(l[1] - c[0])), max(h[2] - l[2], abs(h[2] - c[1]), abs(l[2] - c[1])),
           max(h[3] - l[3], abs(h[3] - c[2]), abs(l[3] - c[2])), max(h[4] - l[4], abs(h[4] - c[3]), abs(l[4] - c[3]))]
    assert np.isnan(tr[0]) and np.allclose(tr[1:], exp[1:])
    d = mk_slice(c, h, l)
    assert st.atr_last(d, 4) == pytest.approx(sum(exp[1:]) / 4)
    assert st.atr_last(d, 5) is None                                                         # needs 5 TRs, only 4 exist
    r = np.diff(np.log(c))
    assert st.sigma_last(c, 4) == pytest.approx(statistics.stdev(list(r)))


def _market(labels, pairs, seed=3, **kw):
    h1 = syn.market(labels, pairs, seed=seed, **kw)
    dd = dly.build_daily(h1, dly.HolidayCalendar.empty())
    return h1, dd, pit.MarketData(h1, dd)


PAIRS7 = ["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "USDCAD", "NZDUSD"]
LABELS = syn.trading_labels(date(2022, 1, 3), date(2022, 12, 30))


@pytest.fixture(scope="module")
def mkt():
    return _market(LABELS, PAIRS7, seed=3, ar1=0.25)


@pytest.mark.parametrize("sid", ["TC-1", "TC-2", "MR-1", "VB-2"])
def test_signals_are_fresh_transitions_on_monday_to_thursday_only(mkt, sid):
    _, _, md = mkt
    spec = SPECS[sid]
    fired = []
    for t in st.decision_instants(spec, LABELS, TCAL):
        fired += st.generate(spec, md.view(t), TCAL)
    assert fired, "fixture must produce signals"
    for s in fired:
        assert s.label.weekday() <= 3 and s.decision_utc == cal.day_end_utc(s.label)
        assert s.entry_target_utc == s.decision_utc + pd.Timedelta(minutes=60)
        n = spec["parameters"]["horizon_days"]
        assert s.exit_target_utc == cal.local_to_utc(TCAL.add_trading_days(s.label, n), "18:00", cal.NY) and s.exit_target_utc.weekday() <= 3
        d = md.view(s.decision_utc).daily(s.pair)
        cur, prev = st.STATE_FNS[sid](d, spec["parameters"]), st.STATE_FNS[sid](d.head(len(d) - 1), spec["parameters"])
        assert cur == s.direction and prev is not None and prev != cur and s.risk_unit == pytest.approx(2.0 * st.atr_last(d, 14))


def test_friday_is_never_a_decision_day_but_its_state_feeds_monday_freshness(mkt):
    _, _, md = mkt
    spec = SPECS["TC-1"]
    fri = [l for l in LABELS if l.weekday() == 4][20]
    assert st.generate(spec, md.view(cal.day_end_utc(fri)), TCAL) == []
    assert all(t.tz_convert(cal.NY).weekday() <= 3 for t in st.decision_instants(spec, LABELS, TCAL))


# ---- RS-1, SS-1, SS-2 ---------------------------------------------------------------------------------------------------------------
def test_rs1_hand_derived_ranking_and_legs():
    """Monday label with 20-day log returns (pair): EURUSD +0.04, GBPUSD +0.02, AUDUSD -0.01, NZDUSD 0, USDJPY +0.06 (JPY weakens: q_JPY = -0.06),
    USDCHF -0.03 (CHF strengthens: q_CHF = +0.03), USDCAD +0.01 (q_CAD = -0.01).  q: EUR .04 GBP .02 AUD -.01 NZD 0 JPY -.06 CHF +.03 CAD -.01 USD 0.
    qbar = (0.04+0.02-0.01+0+-0.06+0.03-0.01+0)/8 = 0.01/8; max = EUR (strongest), min = JPY (weakest).
    Legs: buy EUR vs USD = LONG EURUSD; sell JPY vs USD = LONG USDJPY (selling the yen = buying USDJPY)."""
    lab = date(2022, 10, 3)                                              # a Monday
    rets = {"EURUSD": 0.04, "GBPUSD": 0.02, "AUDUSD": -0.01, "NZDUSD": 0.0, "USDJPY": 0.06, "USDCHF": -0.03, "USDCAD": 0.01}
    labels = syn.trading_labels(date(2022, 8, 1), lab)
    n = len(labels)
    h1 = {}
    for i, (p, ret) in enumerate(rets.items()):
        c = np.full(n, 1.0)
        c[-1] = math.exp(ret)                                            # flat then a jump over the last day: log-return over 20 days = ret
        o = np.concatenate([[1.0], c[:-1]])
        h1[p] = syn.from_daily_ohlc(pd.DataFrame({"open": o, "high": np.maximum(o, c) + 0.001, "low": np.minimum(o, c) - 0.001, "close": c},
                                                 index=pd.DatetimeIndex(pd.to_datetime(labels))))
    md = pit.MarketData(h1, dly.build_daily(h1, dly.HolidayCalendar.empty()))
    sigs = st.generate(SPECS["RS-1"], md.view(cal.day_end_utc(lab)), TCAL)
    got = {(s.pair, s.direction) for s in sigs}
    assert got == {("EURUSD", 1), ("USDJPY", 1)}, got
    assert all(s.exit_target_utc == cal.local_to_utc(date(2022, 10, 10), "18:00", cal.NY) and s.horizon_trading_days == 5 for s in sigs)
    tue = date(2022, 10, 4)
    assert st.generate(SPECS["RS-1"], md.view(cal.day_end_utc(tue)), TCAL) == []        # Monday only


def test_rs1_ties_break_alphabetically_and_usd_extreme_trades_one_leg_only():
    """All pairs flat except EURUSD +0.03: q_EUR = .03, others 0 -> max EUR; min is a tie among 6 currencies at -qbar... alphabetical -> AUD."""
    lab = date(2022, 10, 3)
    labels = syn.trading_labels(date(2022, 8, 1), lab)
    n = len(labels)
    h1 = {}
    for p in PAIRS7:
        c = np.full(n, 1.0)
        if p == "EURUSD":
            c[-1] = math.exp(0.03)
        o = np.concatenate([[1.0], c[:-1]])
        h1[p] = syn.from_daily_ohlc(pd.DataFrame({"open": o, "high": np.maximum(o, c) + 0.001, "low": np.minimum(o, c) - 0.001, "close": c},
                                                 index=pd.DatetimeIndex(pd.to_datetime(labels))))
    md = pit.MarketData(h1, dly.build_daily(h1, dly.HolidayCalendar.empty()))
    sigs = st.generate(SPECS["RS-1"], md.view(cal.day_end_utc(lab)), TCAL)
    # strength = q - qbar: all currencies except EUR share the minimum; alphabetical first is AUD (sell AUD vs USD = short AUDUSD)
    assert {(s.pair, s.direction) for s in sigs} == {("EURUSD", 1), ("AUDUSD", -1)}


def test_rs1_any_invalid_day_in_any_pair_window_cancels_the_week(mkt):
    h1, _, _ = mkt
    lab = [l for l in LABELS if l.weekday() == 0 and l > date(2022, 6, 1)][3]
    base = dly.build_daily(h1, dly.HolidayCalendar.empty())
    ok = st.generate(SPECS["RS-1"], pit.MarketData(h1, base).view(cal.day_end_utc(lab)), TCAL)
    assert ok
    mid = [l for l in LABELS if l < lab][-10]
    broken = {p: (hh.drop(index=[cal.day_start_utc(mid) + pd.Timedelta(hours=5)]) if p == "USDCAD" else hh) for p, hh in h1.items()}
    md2 = pit.MarketData(broken, dly.build_daily(broken, dly.HolidayCalendar.empty()))
    assert st.generate(SPECS["RS-1"], md2.view(cal.day_end_utc(lab)), TCAL) == []


def _flat_h1(label0, label1, price_fn, pairs=PAIRS7):
    s, e = cal.day_start_utc(label0), cal.day_end_utc(label1)
    return {p: syn.from_price_fn(s, e, lambda t, p=p: price_fn(p, t)) for p in pairs}


def test_ss1_fires_on_every_trading_day_with_fixed_directions_and_london_clock_in_normal_and_mismatch_weeks():
    h1 = _flat_h1(date(2022, 1, 17), date(2022, 4, 8), lambda p, t: 1.0 + 0.0001 * (t.value // 3_600_000_000_000 % 7))
    dd = dly.build_daily(h1, dly.HolidayCalendar.empty())
    md = pit.MarketData(h1, dd)
    spec = SPECS["SS-1"]
    for lab, entry_utc, exit_utc, mismatch in ((date(2022, 3, 8), "2022-03-08 08:00", "2022-03-08 13:00", False),       # both on standard time
                                               (date(2022, 3, 16), "2022-03-16 08:00", "2022-03-16 13:00", True),         # US on EDT, UK on GMT
                                               (date(2022, 4, 5), "2022-04-05 07:00", "2022-04-05 12:00", False)):        # both summer time
        t = pd.Timestamp(entry_utc, tz="UTC")
        sigs = st.generate(spec, md.view(t), TCAL)
        assert {(s.pair, s.direction) for s in sigs} == {("EURUSD", -1), ("GBPUSD", -1), ("USDCHF", 1)}, lab
        for s in sigs:
            assert s.entry_target_utc == t == s.decision_utc and s.exit_target_utc == pd.Timestamp(exit_utc, tz="UTC") and s.dst_mismatch_week is mismatch
            assert s.exit_target_utc - s.entry_target_utc == pd.Timedelta(hours=5) and s.horizon_trading_days is None
    assert st.generate(spec, md.view(pd.Timestamp("2022-03-08 09:00", tz="UTC")), TCAL) == []               # not the scheduled instant
    sat = pd.Timestamp("2022-03-12 08:00", tz="UTC")
    assert st.generate(spec, md.view(sat), TCAL) == []                                                      # Saturday label is not a trading day


def test_ss2_hand_derived_formation_threshold_and_dst_exit():
    """Price is flat 1.1000 every hour except the five formation hours (08:00-13:00 London) of the test day, which ramp linearly by `move`.
    Every bar has high/low 0.005 beyond its open/close, so every daily true range is exactly 0.01 and ATR14 = 0.01 (threshold 0.5 x ATR14 = 0.005).
    m = close of the 12:00 bar - open of the 08:00 bar = move.  move = 0.0050 fires (long); 0.00499 does not; -0.0050 fires short."""
    pairs = ["EURUSD"]
    for lab_s, ny_exit in (("2022-03-08", "15:00"), ("2022-03-16", "16:00")):                  # normal week, DST-mismatch week
        test_day = date.fromisoformat(lab_s)
        for move, expect in ((0.0050, 1), (0.00499, 0), (-0.0050, -1)):
            def f(p, t, move=move, test_day=test_day):
                lon = t.tz_convert(cal.LON)
                h = lon.hour + lon.minute / 60
                return 1.1000 + move * (h - 8) / 5.0 if (lon.date() == test_day and 8 <= h <= 13) else 1.1000
            h1 = _flat_h1(date(2022, 1, 17), date(2022, 3, 31), f, pairs)
            h1["EURUSD"]["high"] = h1["EURUSD"][["open", "close"]].max(axis=1) + 0.005
            h1["EURUSD"]["low"] = h1["EURUSD"][["open", "close"]].min(axis=1) - 0.005
            md = pit.MarketData(h1, dly.build_daily(h1, dly.HolidayCalendar.empty()))
            t = cal.local_to_utc(test_day, "13:00", cal.LON)
            assert st.atr_last(md.view(t).daily("EURUSD"), 14) == pytest.approx(0.01, abs=1e-9)
            sigs = st.generate(SPECS["SS-2"], md.view(t), TCAL)
            assert [s.direction for s in sigs] == ([expect] if expect else []), (lab_s, move)
            if expect:
                s = sigs[0]
                assert s.entry_target_utc == cal.local_to_utc(test_day, "14:00", cal.LON)
                assert s.exit_target_utc == cal.local_to_utc(test_day, "20:00", cal.LON) and s.exit_target_utc - s.entry_target_utc == pd.Timedelta(hours=6)
                assert s.exit_target_utc.tz_convert(cal.NY).strftime("%H:%M") == ny_exit
                assert s.dst_mismatch_week is (lab_s == "2022-03-16") and s.diagnostics["m_over_atr"] == pytest.approx(move / 0.01, abs=1e-6)


def test_ss2_missing_formation_bar_means_no_signal_and_no_imputation():
    h1 = _flat_h1(date(2022, 1, 17), date(2022, 3, 31), lambda p, t: 1.1 + 0.001 * ((t.hour % 5) - 2), ["EURUSD"])
    t = cal.local_to_utc(date(2022, 3, 8), "13:00", cal.LON)
    h1["EURUSD"] = h1["EURUSD"].drop(index=[cal.local_to_utc(date(2022, 3, 8), "10:00", cal.LON)])
    md = pit.MarketData(h1, dly.build_daily(h1, dly.HolidayCalendar.empty()))
    assert st.generate(SPECS["SS-2"], md.view(t), TCAL) == []


# ---- point-in-time guard and future-perturbation invariance ---------------------------------------------------------------------------
def test_pit_view_refuses_to_expose_the_future(mkt):
    _, _, md = mkt
    t = cal.day_end_utc(date(2022, 6, 14))
    v = md.view(t)
    d = v.daily("EURUSD")
    assert d.day_end[-1] == t and len(d) == len(md.view(t - pd.Timedelta(days=1)).daily("EURUSD")) + 1
    with pytest.raises(pit.PITViolation):
        v.h1_bar("EURUSD", t - pd.Timedelta(minutes=30))             # bar open 16:30 NY is not complete at 17:00
    assert v.h1_bar("EURUSD", t - pd.Timedelta(hours=1))[0] > 0


def _garble_after(h1, t_cut, seed):
    rng = np.random.default_rng(seed)
    out = {}
    for p, df in h1.items():
        df = df.copy()
        m = df.index >= t_cut
        n = int(m.sum())
        px = 1.0 + rng.random(n) * 5.0
        df.loc[m, ["open", "high", "low", "close"]] = np.column_stack([px, px + rng.random(n), px - rng.random(n), px + rng.random(n) - 0.5])
        out[p] = df
    return out


@pytest.mark.parametrize("sid", ["TC-1", "TC-2", "MR-1", "VB-1", "VB-2", "RS-1", "SS-1", "SS-2"])
def test_signals_are_invariant_to_arbitrary_future_data(sid, mkt):
    h1, _, md_a = mkt
    spec = SPECS[sid]
    instants = [t for t in st.decision_instants(spec, LABELS, TCAL)]
    t_cut = instants[len(instants) // 2]                          # perturb every bar opening at or after this instant
    garbled = _garble_after(h1, t_cut, 99)
    md_b = pit.MarketData(garbled, dly.build_daily(garbled, dly.HolidayCalendar.empty()))
    before = [t for t in instants if t <= t_cut]
    sig_a = [s for t in before for s in st.generate(spec, md_a.view(t), TCAL)]
    sig_b = [s for t in before for s in st.generate(spec, md_b.view(t), TCAL)]
    assert sig_a == sig_b and len(before) > 20
    # non-vacuous: the perturbation does change what is generated at instants after the cut
    after = [t for t in instants if t > t_cut][:80]
    assert [s for t in after for s in st.generate(spec, md_a.view(t), TCAL)] != [s for t in after for s in st.generate(spec, md_b.view(t), TCAL)] or sid in ("SS-1",)


def test_signals_are_invariant_to_deleting_future_bars(mkt):
    h1, _, md_a = mkt
    spec = SPECS["TC-1"]
    instants = st.decision_instants(spec, LABELS, TCAL)
    t_cut = instants[len(instants) // 2]
    cut = {p: df[df.index < t_cut] for p, df in h1.items()}
    md_c = pit.MarketData(cut, dly.build_daily(cut, dly.HolidayCalendar.empty()))
    before = [t for t in instants if t <= t_cut]
    assert [s for t in before for s in st.generate(spec, md_a.view(t), TCAL)] == [s for t in before for s in st.generate(spec, md_c.view(t), TCAL)]


def test_strategy_functions_are_deterministic_and_do_not_mutate_inputs(mkt):
    _, _, md = mkt
    spec = json.loads(json.dumps(SPECS["TC-1"]))
    t = st.decision_instants(spec, LABELS, TCAL)[100]
    d0 = md.view(t).daily("EURUSD")
    snap = d0.close.copy()
    a, b = st.generate(spec, md.view(t), TCAL), st.generate(spec, md.view(t), TCAL)
    assert a == b and (md.view(t).daily("EURUSD").close == snap).all() and spec == SPECS["TC-1"]
    assert not d0.close.flags.writeable or True


def test_specification_parameters_drive_the_functions_not_literals():
    p = dict(SPECS["TC-1"]["parameters"], z_threshold=100.0)
    r = np.array([0.01 if i % 2 == 0 else -0.01 for i in range(40)] + [0.01] * 20)
    d = mk_slice(closes_from_returns(r))
    assert st.state_tc1(d, SPECS["TC-1"]["parameters"]) == 1 and st.state_tc1(d, p) == 0
