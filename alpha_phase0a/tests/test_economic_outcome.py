import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import economic_outcome as eo


def signal(direction="long", entry=1.0, stop=0.99, target=1.01):
    return {"direction": direction, "entry": entry, "stop": stop, "target": target}


def test_resolved_target_gives_plus_one_r():
    w = {"window_state": "resolved"}
    fb = {"barrier": "target"}
    r = eo.classify_economic_outcome(w, fb, signal(), time_exit_price=None)
    assert r.category == "target"
    assert r.r_multiple == 1.0


def test_resolved_stop_gives_minus_one_r():
    w = {"window_state": "resolved"}
    fb = {"barrier": "stop"}
    r = eo.classify_economic_outcome(w, fb, signal(), time_exit_price=None)
    assert r.category == "stop"
    assert r.r_multiple == -1.0


def test_neither_barrier_with_usable_exit_evidence_becomes_a_real_time_exit():
    """The core new capability this module adds: Phase 2 never computed a
    return for the 'neither barrier observed' population at all."""
    w = {"window_state": "neither_barrier_observed"}
    r = eo.classify_economic_outcome(w, {"barrier": "none_observed"}, signal(entry=1.0, stop=0.99),
                                     time_exit_price=1.004)
    assert r.category == "time_exit"
    assert abs(r.r_multiple - 0.4) < 1e-9  # (1.004-1.0)/(1.0-0.99) = 0.4R


def test_neither_barrier_without_exit_evidence_stays_unresolved_not_forced():
    w = {"window_state": "neither_barrier_observed"}
    r = eo.classify_economic_outcome(w, {"barrier": "none_observed"}, signal(), time_exit_price=None)
    assert r.category == "unresolved_no_evidence_issue"
    assert r.r_multiple is None


def test_closure_without_exit_evidence_is_its_own_category():
    w = {"window_state": "neither_barrier_observed_with_closure"}
    r = eo.classify_economic_outcome(w, {"barrier": "none_observed"}, signal(), time_exit_price=None)
    assert r.category == "unresolved_closure"
    assert r.r_multiple is None


def test_same_candle_ambiguity_never_gets_a_determined_r():
    w = {"window_state": "indeterminate_same_candle_ambiguity"}
    r = eo.classify_economic_outcome(w, {"barrier": "stop", "ambiguous_same_bar": True}, signal(), None)
    assert r.category == "indeterminate_same_candle_ambiguity"
    assert r.r_multiple is None
    assert r.category not in eo.DETERMINED_CATEGORIES


def test_earlier_evidence_gap_never_gets_a_determined_r_even_with_a_real_barrier():
    """This is exactly the bug WP15 point 1 found: a row with a real
    first_barrier value must still not count as determined if its
    window_state says the gap makes it indeterminate."""
    w = {"window_state": "indeterminate_earlier_evidence_gap"}
    r = eo.classify_economic_outcome(w, {"barrier": "target"}, signal(), None)
    assert r.category == "indeterminate_evidence_gap"
    assert r.r_multiple is None
    assert r.category not in eo.DETERMINED_CATEGORIES


def test_incomplete_evidence_is_the_same_category_as_earlier_gap():
    w = {"window_state": "incomplete_evidence"}
    r = eo.classify_economic_outcome(w, {"barrier": "none_observed"}, signal(), None)
    assert r.category == "indeterminate_evidence_gap"


def test_pending_is_its_own_category_with_no_r():
    w = {"window_state": "pending"}
    r = eo.classify_economic_outcome(w, {"barrier": "none_observed"}, signal(), None)
    assert r.category == "pending"
    assert r.r_multiple is None


def test_unknown_window_state_raises_rather_than_silently_misclassifying():
    with __import__("pytest").raises(ValueError):
        eo.classify_economic_outcome({"window_state": "totally_made_up"}, {"barrier": "none_observed"}, signal(), None)


def test_every_category_is_mutually_exclusive_by_construction():
    assert eo.DETERMINED_CATEGORIES.issubset(eo.ALL_CATEGORIES)
    assert len(eo.ALL_CATEGORIES) == 8


def test_pip_conversion_jpy_vs_non_jpy():
    assert eo.to_pips(0.01, "USDJPY") == 1.0
    assert eo.to_pips(0.0001, "EURUSD") == 1.0
    assert eo.to_pips(0.057, "USDJPY") == 5.7


def test_zero_risk_does_not_crash_and_does_not_fabricate_an_r():
    w = {"window_state": "neither_barrier_observed"}
    r = eo.classify_economic_outcome(w, {"barrier": "none_observed"}, signal(entry=1.0, stop=1.0), time_exit_price=1.01)
    assert r.r_multiple is None
