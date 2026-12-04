import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import measurement as m

T0 = datetime(2026, 1, 1, 0, 0, 0, tzinfo=timezone.utc)


def s5(start, high, low, side="bid"):
    end = start + timedelta(seconds=5)
    mid = (high + low) / 2
    return {"side": side, "start_utc": start.isoformat(), "end_utc": end.isoformat(),
            "open": mid, "high": high, "low": low, "close": mid}


def dense_series(start, n, pair_high=1.0, pair_low=0.999, side="bid"):
    return [s5(start + timedelta(seconds=5 * i), pair_high, pair_low, side) for i in range(n)]


# ---------- (2) sufficiency must come from gap analysis, not candle count ----------

def test_find_evidence_gaps_ignores_normal_s5_cadence():
    bars = dense_series(T0, 20)
    assert m.find_evidence_gaps(bars) == []


def test_find_evidence_gaps_detects_a_data_gap_shorter_than_closure_threshold():
    bars = dense_series(T0, 5) + dense_series(T0 + timedelta(seconds=600), 5)  # 10 min gap
    gaps = m.find_evidence_gaps(bars)
    assert len(gaps) == 1
    assert gaps[0].classification == "data_gap"


def test_find_evidence_gaps_detects_a_likely_closure():
    bars = dense_series(T0, 5) + dense_series(T0 + timedelta(hours=50), 5)  # weekend-scale gap
    gaps = m.find_evidence_gaps(bars)
    assert gaps[0].classification == "likely_closure"


def test_many_candles_with_a_hidden_gap_is_not_silently_sufficient():
    """The exact issue (2) warns about: 1000 candles total but with one
    real gap buried inside must NOT be treated as 'plenty of data'."""
    bars = dense_series(T0, 500) + dense_series(T0 + timedelta(hours=2), 500)
    gaps = m.find_evidence_gaps(bars)
    assert len(bars) == 1000
    assert len(gaps) == 1  # count alone would never reveal this


# ---------- (3) boundary-safe bar handling ----------

def test_bar_straddling_entry_is_excluded_from_in_horizon_not_silently_included():
    entry = T0 + timedelta(seconds=2)  # lands inside the first bar's [T0, T0+5) window
    horizon_end = T0 + timedelta(hours=1)
    bars = dense_series(T0, 3)
    result = m.boundary_safe_bars(bars, entry, horizon_end)
    assert len(result["entry_straddling"]) == 1
    assert all(m._parse(b["start_utc"]) >= entry for b in result["in_horizon"])


def test_bar_straddling_deadline_is_excluded_from_in_horizon():
    horizon_end = T0 + timedelta(seconds=12)  # lands inside a later bar's window
    bars = dense_series(T0, 5)
    result = m.boundary_safe_bars(bars, T0, horizon_end)
    assert len(result["deadline_straddling"]) == 1
    assert all(m._parse(b["end_utc"]) <= horizon_end for b in result["in_horizon"])


# ---------- (4)+(10) chronological first-barrier, same-bar ambiguity ----------

def test_chronological_first_barrier_picks_earlier_touch_not_whichever_level_is_checked_first():
    signal = {"direction": "long", "entry": 1.0, "stop": 0.99, "target": 1.01}
    bars = [s5(T0, 1.005, 0.995),            # touches neither
            s5(T0 + timedelta(seconds=5), 1.005, 0.985),  # touches stop first, chronologically
            s5(T0 + timedelta(seconds=10), 1.02, 1.0)]    # touches target, but later
    result = m.chronological_first_barrier(signal, bars, T0 + timedelta(hours=1))
    assert result["barrier"] == "stop"  # not "target", even though target is also eventually touched


def test_same_bar_ambiguity_defaults_to_stop_and_is_flagged():
    signal = {"direction": "long", "entry": 1.0, "stop": 0.99, "target": 1.01}
    bars = [s5(T0, 1.02, 0.98)]  # spans both levels in one bar
    result = m.chronological_first_barrier(signal, bars, T0 + timedelta(hours=1))
    assert result["barrier"] == "stop"
    assert result["ambiguous_same_bar"] is True


def test_corroboration_must_not_agree_with_target_if_stop_was_actually_first():
    """This is exactly what (10) requires: a naive "was target ever
    reached in the window" check would wrongly agree with a production
    claim of "target" even when stop was touched first."""
    signal = {"direction": "long", "entry": 1.0, "stop": 0.99, "target": 1.01}
    bars = [s5(T0, 1.0, 0.985),                           # hits stop immediately
            s5(T0 + timedelta(seconds=5), 1.02, 1.0)]       # target touched afterward -- too late
    result = m.chronological_first_barrier(signal, bars, T0 + timedelta(hours=1))
    assert result["barrier"] == "stop"  # production claiming "target" here would NOT be corroborated


# ---------- (5) open-trade vs full-horizon excursions ----------

def test_excursion_while_open_excludes_price_action_after_breach():
    signal = {"direction": "long", "entry": 1.0, "stop": 0.99}
    bars = [s5(T0, 1.002, 0.998), s5(T0 + timedelta(seconds=5), 1.05, 1.04)]  # huge move AFTER this point
    breach_time = T0 + timedelta(seconds=5)
    while_open = m.excursions(signal, bars, up_to_time=breach_time, entry_time=T0)
    full_horizon = m.excursions(signal, bars, up_to_time=None, entry_time=T0)
    assert while_open["mfe_price_distance"] < full_horizon["mfe_price_distance"]


# ---------- (7) indicative vs executable entry ----------

def test_executable_entry_is_separate_from_indicative_and_uses_correct_side():
    signal = {"direction": "long", "entry": 1.0}
    candles = [s5(T0, 1.0021, 1.0019, side="ask"), s5(T0, 1.0001, 0.9999, side="bid")]
    result = m.executable_entry_estimate(signal, candles, T0)
    assert result["executable_entry_side"] == "ask"  # long entries buy at ask
    assert result["executable_entry_estimate"] != signal["entry"]
    assert result["indicative_vs_executable_slippage"] is not None


# ---------- (8)+(9) fixed-horizon: backward-only, with freshness ----------

def test_fixed_horizon_price_never_uses_a_bar_after_the_horizon_instant():
    bars = [s5(T0, 1.0, 1.0), s5(T0 + timedelta(hours=1) + timedelta(seconds=30), 2.0, 2.0)]  # a "future" spike
    result = m.fixed_horizon_price(bars, T0, hours=1)
    assert result["price"] == 1.0  # never the 2.0 bar, which starts after the 1h instant


def test_fixed_horizon_price_flags_staleness_beyond_tolerance():
    bars = [s5(T0, 1.0, 1.0)]
    result = m.fixed_horizon_price(bars, T0, hours=1, tolerance_seconds=60)
    assert result["stale"] is True
    assert result["staleness_seconds"] > 60


def test_fixed_horizon_price_no_candidate_returns_none_not_a_guess():
    result = m.fixed_horizon_price([], T0, hours=1)
    assert result["price"] is None


# ---------- (1) window classification ----------

def test_window_pending_when_horizon_not_yet_elapsed():
    signal = {"direction": "long", "entry": 1.0, "stop": 0.99, "target": 1.01}
    result = m.classify_window(signal, [], T0, T0 + timedelta(hours=30), now=T0 + timedelta(hours=5))
    assert result["window_state"] == "pending"


def test_window_incomplete_evidence_when_dense_but_has_a_real_gap():
    signal = {"direction": "long", "entry": 1.0, "stop": 0.99, "target": 1.01}
    bars = dense_series(T0, 50) + dense_series(T0 + timedelta(minutes=30), 50)  # real data gap, no barrier touch
    candles = bars
    result = m.classify_window(signal, candles, T0, T0 + timedelta(hours=1), now=T0 + timedelta(hours=2))
    assert result["window_state"] == "incomplete_evidence"


def test_window_neither_barrier_observed_when_dense_and_gapless():
    signal = {"direction": "long", "entry": 1.0, "stop": 0.99, "target": 1.01}
    bars = dense_series(T0, 50)
    result = m.classify_window(signal, bars, T0, T0 + timedelta(seconds=250), now=T0 + timedelta(hours=1))
    assert result["window_state"] == "neither_barrier_observed"


def test_window_resolved_when_a_barrier_is_touched():
    signal = {"direction": "long", "entry": 1.0, "stop": 0.99, "target": 1.01}
    bars = dense_series(T0, 10, pair_high=1.02, pair_low=1.0)
    result = m.classify_window(signal, bars, T0, T0 + timedelta(seconds=50), now=T0 + timedelta(hours=1))
    assert result["window_state"] == "resolved"
