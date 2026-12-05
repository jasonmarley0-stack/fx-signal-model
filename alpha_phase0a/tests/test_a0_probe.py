"""A0 probe tests: all provider traffic is mocked; no network, no credentials, no oandapyV20."""
import a0_probe as p


def _candle(t, bid, ask, mid=None, complete=True):
    c = {"time": t, "complete": complete, "bid": {"o": str(bid)}, "ask": {"o": str(ask)}}
    c["mid"] = {"o": str((bid + ask) / 2 if mid is None else mid)}
    return c


def test_plan_is_exactly_14_requests_bid_ask_mid_practice_h1():
    reqs = p.plan_requests()
    assert len(reqs) == 14 == p.MAX_REQUESTS and len({(r.pair, r.start) for r in reqs}) == 14
    assert all(r.params["price"] == "BAM" and r.params["granularity"] == "H1" for r in reqs)
    assert {r.pair for r in reqs} == set(p.PAIRS) and p.ENVIRONMENT == "practice"
    assert min(r.start for r in reqs) >= "2021-12-05" and max(r.end for r in reqs) < "2026-06-05"      # inside the authorised sample window


def test_no_credentials_means_zero_requests_and_a_blocker_result():
    calls = []
    res = p.run_probe({}, fetch=lambda r, t: calls.append(r) or {})
    assert res["status"] == p.BLOCKED_NO_CREDENTIALS and res["requests_made"] == 0 and calls == []


def test_live_environment_is_refused_even_with_a_key():
    calls = []
    res = p.run_probe({"OANDA_API_KEY": "k", "OANDA_ENVIRONMENT": "live"}, fetch=lambda r, t: calls.append(r) or {})
    assert res["status"] == p.REFUSED_LIVE and calls == []


def test_dry_run_makes_no_requests():
    calls = []
    res = p.run_probe({"OANDA_API_KEY": "k"}, fetch=lambda r, t: calls.append(r) or {}, dry_run=True)
    assert res["status"] == "DRY_RUN" and calls == [] and len(res["responses"]) == 14


def test_full_run_records_each_response_and_never_exceeds_14():
    calls = []

    def fetch(r, t):
        calls.append(r)
        return {"candles": [_candle("2021-12-06T00:00:00Z", 1.1300, 1.1302), _candle("2021-12-06T01:00:00Z", 1.1301, 1.1303)]}

    res = p.run_probe({"OANDA_API_KEY": "secret-token"}, fetch=fetch)
    assert len(calls) == res["requests_made"] == 14 and res["status"] == "COMPLETE_BID_ASK_AVAILABLE"
    assert all(x["classification"] == "BID_ASK_AVAILABLE" and abs(x["median_open_spread"] - 0.0002) < 1e-9 for x in res["responses"])
    assert "secret-token" not in str(res)


def test_provider_errors_and_partial_data_are_recorded_verbatim_without_the_token():
    def fetch(r, t):
        if r.pair == "EURUSD":
            raise RuntimeError(f"V20Error 400 for token {t}: bid/ask history unavailable")
        if r.pair == "GBPUSD":
            return {"candles": [{"time": "2021-12-06T00:00:00Z", "complete": True, "mid": {"o": "1.3"}}]}
        return {"candles": []}

    res = p.run_probe({"OANDA_API_KEY": "tok123"}, fetch=fetch)
    by = {(x["pair"], x["label"]): x for x in res["responses"]}
    assert by[("EURUSD", "oldest_window_start")]["classification"] == "REQUEST_FAILED" and "tok123" not in str(res)
    assert by[("GBPUSD", "oldest_window_start")]["classification"] == "NO_BID_ASK"
    assert by[("USDJPY", "oldest_window_start")]["classification"] == "NO_DATA"
    assert res["status"] == "COMPLETE_WITH_GAPS_OR_ERRORS" and res["requests_made"] == 14


def test_summary_detects_crossed_quotes_and_mid_inconsistency():
    s = p.summarise_candles([_candle("t", 1.2, 1.1), _candle("t2", 1.1, 1.2, mid=1.2), _candle("t3", 1.1, 1.2, complete=False)])
    assert s["crossed_quotes"] == 1 and s["complete_candles"] == 2 and abs(s["max_abs_mid_minus_bidask_mid"] - 0.05) < 1e-9
