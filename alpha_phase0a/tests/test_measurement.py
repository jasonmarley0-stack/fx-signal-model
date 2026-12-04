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
    assert gaps[0].classification == "unexplained_gap"


def test_find_evidence_gaps_detects_a_likely_closure():
    bars = dense_series(T0, 5) + dense_series(T0 + timedelta(hours=50), 5)  # weekend-scale gap
    gaps = m.find_evidence_gaps(bars)
    assert gaps[0].classification == "weekend_closure"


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
    assert result["executable_entry_price"] != signal["entry"]
    assert result["indicative_vs_executable_slippage"] is not None
    assert result["missed_entry"] is False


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


# ==================== WP2A adversarial regression tests ====================

# ---------- (1) duration alone cannot establish closure ----------

def test_a_wide_gap_on_a_tuesday_is_unexplained_not_closure():
    """2026-01-06 is a Tuesday. A multi-hour gap mid-week has no
    affirmative closure evidence and must not be called closure just
    because it is wide."""
    tuesday = datetime(2026, 1, 6, 10, 0, 0, tzinfo=timezone.utc)
    assert tuesday.strftime("%A") == "Tuesday"
    bars = dense_series(tuesday, 5) + dense_series(tuesday + timedelta(hours=5), 5)
    gaps = m.find_evidence_gaps(bars)
    assert gaps[0].classification == "unexplained_gap"


def test_a_gap_fully_inside_saturday_is_weekend_closure():
    saturday = datetime(2026, 1, 3, 10, 0, 0, tzinfo=timezone.utc)
    assert saturday.strftime("%A") == "Saturday"
    bars = dense_series(saturday, 5) + dense_series(saturday + timedelta(hours=3), 5)
    gaps = m.find_evidence_gaps(bars)
    assert gaps[0].classification == "weekend_closure"


# ---------- (2) leading/trailing gaps, not just internal ----------

def test_leading_gap_between_entry_and_first_bar_is_detected():
    entry = T0
    bars = dense_series(T0 + timedelta(minutes=10), 5)  # nothing observed for the first 10 minutes
    gaps = m.find_evidence_gaps(bars, entry_time=entry, horizon_end=T0 + timedelta(hours=1))
    leading = [g for g in gaps if g.boundary == "leading"]
    assert len(leading) == 1
    assert leading[0].seconds >= 590


def test_trailing_gap_between_last_bar_and_horizon_is_detected():
    bars = dense_series(T0, 5)
    horizon_end = T0 + timedelta(hours=1)
    gaps = m.find_evidence_gaps(bars, entry_time=T0, horizon_end=horizon_end)
    trailing = [g for g in gaps if g.boundary == "trailing"]
    assert len(trailing) == 1


# ---------- (3) an earlier unexplained gap blocks confident resolution ----------

def test_later_target_touch_is_indeterminate_if_an_earlier_unexplained_gap_exists():
    """Tuesday, so the gap cannot be explained as weekend closure. A stop
    touch could have happened, unseen, during that gap, before the target
    bar that was actually observed -- this must not be reported as a
    clean 'resolved: target'."""
    tuesday = datetime(2026, 1, 6, 10, 0, 0, tzinfo=timezone.utc)
    signal = {"direction": "long", "entry": 1.0, "stop": 0.99, "target": 1.01}
    early_quiet = dense_series(tuesday, 3, pair_high=1.002, pair_low=0.999)  # no touch, then a real gap
    later_target_touch = dense_series(tuesday + timedelta(hours=2), 3, pair_high=1.02, pair_low=1.0)
    bars = early_quiet + later_target_touch
    result = m.classify_window(signal, bars, tuesday, tuesday + timedelta(hours=3), now=tuesday + timedelta(hours=4))
    assert result["window_state"] == "indeterminate_earlier_evidence_gap"


def test_barrier_touch_preceded_only_by_weekend_closure_is_still_resolved():
    """The gap here IS fully explained (Saturday) -- resolution should
    not be blocked by an affirmatively-closed market."""
    friday_evening = datetime(2026, 1, 2, 22, 0, 0, tzinfo=timezone.utc)
    assert friday_evening.strftime("%A") == "Friday"
    signal = {"direction": "long", "entry": 1.0, "stop": 0.99, "target": 1.01}
    before_closure = dense_series(friday_evening, 3, pair_high=1.002, pair_low=0.999)
    after_closure_touch = dense_series(friday_evening + timedelta(hours=50), 3, pair_high=1.02, pair_low=1.0)
    bars = before_closure + after_closure_touch
    result = m.classify_window(signal, bars, friday_evening, friday_evening + timedelta(hours=51),
                               now=friday_evening + timedelta(hours=52))
    assert result["window_state"] == "resolved"


# ---------- (4) same-candle ambiguity is its own state, never "resolved" ----------

def test_same_candle_ambiguity_is_not_reported_as_resolved():
    signal = {"direction": "long", "entry": 1.0, "stop": 0.99, "target": 1.01}
    bars = [s5(T0, 1.02, 0.98)]  # spans both stop and target in one bar
    result = m.classify_window(signal, bars, T0, T0 + timedelta(hours=1), now=T0 + timedelta(hours=2))
    assert result["window_state"] == "indeterminate_same_candle_ambiguity"
    assert result["window_state"] != "resolved"


# ---------- (5) fixed-horizon price must use a fully-closed bar and report close, not a synthetic average ----------

def test_fixed_horizon_price_excludes_a_bar_not_yet_closed_by_the_instant():
    # bar starts well before the 1h instant but doesn't CLOSE until after it
    bars = [{"side": "bid", "start_utc": (T0 + timedelta(minutes=58)).isoformat(),
            "end_utc": (T0 + timedelta(hours=1, minutes=2)).isoformat(),
            "open": 1.0, "high": 1.5, "low": 0.5, "close": 1.3}]
    result = m.fixed_horizon_price(bars, T0, hours=1)
    assert result["price"] is None  # this bar's close happens after the horizon instant -- not usable


def test_fixed_horizon_price_reports_close_not_high_low_average():
    bars = [s5(T0, 1.0, 1.0)]  # closes at T0+5s
    bars[0]["close"] = 1.0007  # distinct from (high+low)/2 == 1.0
    result = m.fixed_horizon_price(bars, T0, hours=10 / 3600, tolerance_seconds=60)  # instant = T0+10s, after the bar closes
    assert result["price"] == 1.0007
    assert result["price_semantics"] == "close"


# ---------- (6) executable entry: missed-entry handling, real observed price ----------

def test_missed_entry_when_no_eligible_candle_within_max_delay():
    signal = {"direction": "long", "entry": 1.0}
    candles = [s5(T0 + timedelta(seconds=120), 1.002, 1.001, side="ask")]  # 120s late, default max delay is 60s
    result = m.executable_entry_estimate(signal, candles, T0)
    assert result["missed_entry"] is True
    assert result["executable_entry_price"] is None


def test_executable_entry_uses_open_not_a_synthetic_average():
    signal = {"direction": "long", "entry": 1.0}
    candles = [{"side": "ask", "start_utc": T0.isoformat(), "end_utc": (T0 + timedelta(seconds=5)).isoformat(),
               "open": 1.0011, "high": 1.0015, "low": 1.0010, "close": 1.0013}]
    result = m.executable_entry_estimate(signal, candles, T0)
    assert result["executable_entry_price"] == 1.0011  # the open, not (open+close)/2 or any other blend


# ---------- (8) breach-bar excursion bound, not a precise point estimate ----------

def test_breach_bar_excursion_is_reported_as_a_bound_not_a_timed_point():
    signal = {"direction": "long", "entry": 1.0, "stop": 0.99}
    breach_t = T0 + timedelta(seconds=10)
    bars = [s5(T0, 1.001, 0.999), s5(breach_t, 1.03, 0.97)]  # the breach bar has a huge range
    result = m.excursions(signal, bars, up_to_time=None, entry_time=T0, breach_bar_time=breach_t)
    assert result["breach_bar_bound_r"] is not None
    assert result["breach_bar_bound_r"]["favorable_r"] > 0
    assert result["breach_bar_bound_r"]["adverse_r"] > 0
    # the breach bar's own extreme must not have become the point-estimate MFE
    assert result["mfe_r_multiple"] is None or result["mfe_r_multiple"] < result["breach_bar_bound_r"]["favorable_r"]



def test_empty_window_fully_inside_weekend_closure_is_not_incomplete_evidence():
    """(Phase 3 WP15 #3): a signal firing right at Friday close whose
    entire 30h+ horizon falls inside the weekend had no bars at all, and
    was previously always called 'incomplete_evidence' -- even though the
    full span is affirmatively explained by the known weekly closure.
    Caught when 38 real, fully-matured historical signals were being
    silently dropped upstream instead of classified."""
    friday_close = datetime(2026, 1, 2, 22, 0, 0, tzinfo=timezone.utc)
    assert friday_close.strftime("%A") == "Friday"
    signal = {"direction": "long", "entry": 1.0, "stop": 0.99, "target": 1.01}
    horizon_end = friday_close + timedelta(hours=30)  # lands Sunday 04:00, still within the weekly closure
    result = m.classify_window(signal, [], friday_close, horizon_end, now=horizon_end + timedelta(hours=1))
    assert result["window_state"] == "neither_barrier_observed_with_closure"


def test_empty_window_not_explained_by_closure_is_still_incomplete_evidence():
    tuesday = datetime(2026, 1, 6, 10, 0, 0, tzinfo=timezone.utc)
    assert tuesday.strftime("%A") == "Tuesday"
    signal = {"direction": "long", "entry": 1.0, "stop": 0.99, "target": 1.01}
    horizon_end = tuesday + timedelta(hours=30)
    result = m.classify_window(signal, [], tuesday, horizon_end, now=horizon_end + timedelta(hours=1))
    assert result["window_state"] == "incomplete_evidence"
