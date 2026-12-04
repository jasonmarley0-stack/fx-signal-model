import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import asof_candles as ac


def _candle(open_iso, complete=True, o=1.0, h=1.001, l=0.999, c=1.0005):
    return {"time": open_iso, "complete": complete, "mid": {"o": str(o), "h": str(h), "l": str(l), "c": str(c)}}


def test_candle_open_before_asof_but_close_after_is_excluded(monkeypatch, tmp_path):
    """The exact real bug: a candle opening before the signal but closing
    after it must never be treated as decision-time-eligible, even though
    OANDA reports it as 'complete' (true only at fetch time, not at the
    signal's own decision time)."""
    asof = datetime(2026, 11, 26, 18, 17, 29, tzinfo=timezone.utc)
    response = {"candles": [_candle("2026-11-26T18:00:00.000000000Z")]}  # H4: closes 22:00, after asof
    monkeypatch.setattr(ac, "_client", lambda: None)

    class FakeAPI:
        def request(self, req):
            return response

    monkeypatch.setattr(ac, "_client", lambda: FakeAPI())
    result = ac.fetch_asof_candles("USDJPY", "H4", asof - timedelta(days=1), asof,
                                   asof_time=asof, cache_dir=tmp_path)
    assert len(result["eligible"]) == 0
    assert len(result["excluded_lookahead"]) == 1
    assert result["excluded_lookahead"][0]["close_utc"] == "2026-11-26T22:00:00+00:00"
    assert result["excluded_lookahead"][0]["excluded_reason"] == "close_after_asof_time"


def test_candle_fully_closed_before_asof_is_eligible(monkeypatch, tmp_path):
    asof = datetime(2026, 11, 26, 22, 0, 1, tzinfo=timezone.utc)
    response = {"candles": [_candle("2026-11-26T18:00:00.000000000Z")]}  # closes exactly 22:00, before asof

    class FakeAPI:
        def request(self, req):
            return response

    monkeypatch.setattr(ac, "_client", lambda: FakeAPI())
    result = ac.fetch_asof_candles("USDJPY", "H4", asof - timedelta(days=1), asof,
                                   asof_time=asof, cache_dir=tmp_path)
    assert len(result["eligible"]) == 1
    assert len(result["excluded_lookahead"]) == 0


def test_incomplete_candle_at_fetch_time_is_never_eligible_regardless_of_timing(monkeypatch, tmp_path):
    asof = datetime(2026, 11, 30, 0, 0, 0, tzinfo=timezone.utc)
    response = {"candles": [_candle("2026-11-20T00:00:00.000000000Z", complete=False)]}

    class FakeAPI:
        def request(self, req):
            return response

    monkeypatch.setattr(ac, "_client", lambda: FakeAPI())
    result = ac.fetch_asof_candles("USDJPY", "H4", asof - timedelta(days=30), asof,
                                   asof_time=asof, cache_dir=tmp_path)
    assert result["eligible"] == []
    assert result["excluded_lookahead"] == []  # not a lookahead case, just never complete


def test_future_close_price_cannot_influence_eligible_bars_atr(monkeypatch, tmp_path):
    """End-to-end: feeding a wildly different close into the excluded bar
    must not change the ATR computed from `eligible` alone -- proves future
    information literally cannot reach the feature calculation."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import compute_forensics as cf

    asof = datetime(2026, 11, 26, 18, 17, 29, tzinfo=timezone.utc)
    # 20 fully-closed bars (eligible) + 1 look-ahead bar with an extreme close
    eligible_candles = [_candle((datetime(2026, 11, 1, tzinfo=timezone.utc) + timedelta(hours=4 * i)).strftime(
                                "%Y-%m-%dT%H:%M:%S.000000000Z"), o=1.0, h=1.001, l=0.999, c=1.0)
                        for i in range(20)]
    lookahead_candle = _candle("2026-11-26T18:00:00.000000000Z", o=1.0, h=50.0, l=0.5, c=50.0)  # absurd future spike
    response = {"candles": eligible_candles + [lookahead_candle]}

    class FakeAPI:
        def request(self, req):
            return response

    monkeypatch.setattr(ac, "_client", lambda: FakeAPI())
    result = ac.fetch_asof_candles("USDJPY", "H4", asof - timedelta(days=30), asof,
                                   asof_time=asof, cache_dir=tmp_path)
    assert len(result["excluded_lookahead"]) == 1
    a = cf.atr(result["eligible"], period=14)
    assert a is not None and a < 1.0  # the 50.0 spike never entered this computation
