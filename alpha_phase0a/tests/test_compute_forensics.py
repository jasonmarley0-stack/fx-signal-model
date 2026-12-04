import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import compute_forensics as cf


def bar(o, h, l, c):
    return {"open": o, "high": h, "low": l, "close": c}


def test_atr_needs_period_plus_one_bars():
    bars = [bar(1, 1.01, 0.99, 1.0) for _ in range(10)]
    assert cf.atr(bars, period=14) is None  # not enough bars
    bars15 = [bar(1, 1.01, 0.99, 1.0) for _ in range(15)]
    assert cf.atr(bars15, period=14) is not None


def test_atr_true_range_uses_prior_close():
    bars = [bar(1.0, 1.0, 1.0, 1.0)] * 14 + [bar(1.0, 1.05, 0.98, 1.0)]
    # TR for the last bar = max(h-l, |h-pc|, |l-pc|) = max(0.07, 0.05, 0.02) = 0.07
    a = cf.atr(bars, period=14)
    assert abs(a - 0.07 / 14) < 1e-9 or a == 0.07  # single nonzero TR averaged over 14


def test_trend_direction_up_and_down():
    up_bars = [bar(1 + i * 0.001, 1 + i * 0.001, 1 + i * 0.001, 1 + i * 0.001) for i in range(25)]
    direction, strength = cf.trend_direction_strength(up_bars)
    assert direction == "up"
    down_bars = list(reversed(up_bars))
    direction2, _ = cf.trend_direction_strength(down_bars)
    assert direction2 == "down"


def test_trend_insufficient_data():
    assert cf.trend_direction_strength([bar(1, 1, 1, 1)] * 5) == ("insufficient_data", None)


def test_session_for_hour_boundaries():
    assert cf.session_for_hour(0) == "Asia"
    assert cf.session_for_hour(8) == "London"
    assert cf.session_for_hour(13) == "NY"


def _s5(pair, side, t, h, l):
    return {"pair": pair, "side": side, "start_utc": t, "end_utc": t, "high": h, "low": l,
            "open": (h + l) / 2, "close": (h + l) / 2}


def test_corroboration_confirms_a_real_target_touch():
    signal = {"direction": "long", "target": 1.10, "stop": 1.08, "outcome": "target"}
    candles = [_s5("EURUSD", "bid", "t1", 1.099, 1.095), _s5("EURUSD", "ask", "t1", 1.101, 1.097),
               _s5("EURUSD", "bid", "t2", 1.102, 1.100), _s5("EURUSD", "ask", "t2", 1.104, 1.100)]
    result = cf.corroborate_production_outcome(signal, candles)
    assert result["production_outcome_corroborated"] is True


def test_corroboration_flags_an_unreproduced_target():
    signal = {"direction": "long", "target": 1.20, "stop": 1.08, "outcome": "target"}
    candles = [_s5("EURUSD", "bid", "t1", 1.099, 1.095), _s5("EURUSD", "ask", "t1", 1.101, 1.097)]
    result = cf.corroborate_production_outcome(signal, candles)
    assert result["production_outcome_corroborated"] is False
    assert "NOT independently reproduced" in result["corroboration_note"]


def test_corroboration_not_applicable_when_unresolved():
    signal = {"direction": "long", "target": 1.20, "stop": 1.08, "outcome": "unresolved"}
    result = cf.corroborate_production_outcome(signal, [])
    assert result["production_outcome_corroborated"] is None


def test_same_bar_ambiguity_is_flagged_not_silently_resolved():
    signal = {"direction": "long", "entry": 1.10, "stop": 1.08, "target": 1.12,
              "logged_at": "2026-01-01T00:00:00+00:00"}
    # one bid bar whose range spans BOTH stop and target
    candles = [_s5("EURUSD", "bid", "2026-01-01T00:00:00+00:00", 1.13, 1.07)]
    result = cf.analyze_post_entry(signal, candles)
    assert result["breach_ambiguous_same_bar"] is True
    assert result["first_barrier_breach"] == "stop"  # conservative precedence


def test_neither_barrier_reached_is_labeled_exploratory_not_insufficient_evidence():
    signal = {"direction": "long", "entry": 1.10, "stop": 1.08, "target": 1.20,
              "logged_at": "2026-01-01T00:00:00+00:00"}
    candles = [_s5("EURUSD", "bid", "2026-01-01T00:00:00+00:00", 1.101, 1.099)]
    result = cf.analyze_post_entry(signal, candles)
    assert result["evidence_classification"] == "exploratory_neither_barrier_reached"
    assert result["first_barrier_breach"] == "none_observed"


def test_no_evidence_at_all_is_a_different_label_than_neither_barrier_reached():
    signal = {"direction": "long", "entry": 1.10, "stop": 1.08, "target": 1.20,
              "logged_at": "2026-01-01T00:00:00+00:00"}
    result = cf.analyze_post_entry(signal, [])
    assert result["evidence_classification"] == "exploratory_insufficient_evidence"
