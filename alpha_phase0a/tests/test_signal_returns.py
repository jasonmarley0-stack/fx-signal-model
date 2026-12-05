import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import signal_returns as sr

NS_H = sr.NS_H


def _market(starts_h, closes=None, pair="EURUSD"):
    """H1 bars starting at the given hour offsets from 2026-01-05 00:00 UTC."""
    base = int(pd.Timestamp("2026-01-05", tz="UTC").value)
    start = np.array([base + int(h * NS_H) for h in starts_h], dtype="int64")
    n = len(start)
    closes = np.array(closes if closes is not None else np.arange(n, dtype=float) + 100.0)
    return sr.Market(pair, start, start + NS_H, closes - 0.1, closes + 0.5, closes - 0.5, closes, pd.DataFrame()), base


def test_horizon_price_is_close_of_last_fully_closed_bar_not_a_bar_straddling_the_instant():
    m, base = _market(range(0, 40))
    t = np.array([base + 2 * NS_H])
    # horizon 4h -> instant base+6h; the bar ending exactly then started at hour 5 (close 105)
    assert m.horizon_price(t, 4)[0] == 105.0


def test_stale_horizon_price_is_unavailable_never_carried_forward():
    # bars exist for hours 0..9 then nothing until hour 60 (a closure-like hole)
    m, base = _market(list(range(0, 10)) + [60, 61])
    t = np.array([base + 4 * NS_H])
    assert np.isnan(m.horizon_price(t, 30)[0])          # instant = hour 34, last bar ended hour 10 -> stale
    assert not np.isnan(m.horizon_price(t, 4)[0])       # instant = hour 8 -> fresh


def test_entry_eligibility_requires_an_open_within_60_seconds():
    m, base = _market([0, 1, 2, 3, 50, 51])
    ok = m.eligible(np.array([base + 2 * NS_H, base + 10 * NS_H]))
    assert list(ok) == [True, False]


def test_ma_cross_uses_only_bars_that_have_closed_by_the_decision_instant():
    closes = np.concatenate([np.linspace(100, 90, 60), [200.0]])     # a huge up-bar is the 61st bar
    m, base = _market(range(61), closes)
    t_before_big_bar_closes = np.array([base + 60 * NS_H])           # the 200 bar starts at h60 and ends h61
    assert m.ma_cross_direction(t_before_big_bar_closes)[0] == -1    # downtrend; the future 200 close must not leak in


def test_risk_distance_matches_combine_signal_stop_distance():
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
    from combiner import combine_signal
    for pair, atr in (("EURUSD", 0.0025), ("USDJPY", 0.12), ("USDCHF", 0.0003)):
        s = combine_signal(pair=pair, entry=1.0, atr_value=atr, tech_score=0.5, pestle_score=0.0, alpha=1.0)
        assert abs(sr.risk_distance(pair, atr) - abs(s.stop_loss_range[1] - 1.0)) < 1e-12


def test_excursions_flag_unexplained_gap():
    m, base = _market(list(range(0, 10)) + list(range(14, 31)))
    out = m.excursions(base, "long", 100.0, 1.0)
    assert out["window_has_unexplained_gap"] is True
