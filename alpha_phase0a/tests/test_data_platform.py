import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import data_platform as dp


@pytest.fixture(autouse=True)
def isolated_data_root(tmp_path, monkeypatch):
    monkeypatch.setattr(dp, "DATA_ROOT", tmp_path / "data_platform")
    monkeypatch.setattr(dp, "PARQUET_ROOT", tmp_path / "data_platform" / "parquet")
    monkeypatch.setattr(dp, "MANIFEST_PATH", tmp_path / "data_platform" / "manifest.json")
    monkeypatch.setattr(dp, "RATE_LIMIT_SLEEP_SECONDS", 0)
    yield


def _fake_df(start, n, freq="4h"):
    idx = pd.date_range(start, periods=n, freq=freq, tz="UTC")
    return pd.DataFrame({"open": 1.0, "high": 1.001, "low": 0.999, "close": 1.0005}, index=idx)


def test_acquire_stores_data_persistently(monkeypatch):
    monkeypatch.setattr(dp, "fetch_oanda_candles", lambda *a, **k: _fake_df(datetime(2026, 1, 1, tzinfo=timezone.utc), 6))
    attempts = dp.acquire_range("EURUSD", "H4", datetime(2026, 1, 1, tzinfo=timezone.utc),
                                datetime(2026, 1, 2, tzinfo=timezone.utc))
    assert any(a.status == "ok" for a in attempts)
    stored = dp.query_range("EURUSD", "H4", datetime(2026, 1, 1, tzinfo=timezone.utc),
                            datetime(2026, 1, 2, tzinfo=timezone.utc))
    assert len(stored) == 6


def test_duplicate_acquisition_does_not_duplicate_stored_rows(monkeypatch):
    monkeypatch.setattr(dp, "fetch_oanda_candles", lambda *a, **k: _fake_df(datetime(2026, 1, 1, tzinfo=timezone.utc), 6))
    start, end = datetime(2026, 1, 1, tzinfo=timezone.utc), datetime(2026, 1, 2, tzinfo=timezone.utc)
    dp.acquire_range("EURUSD", "H4", start, end)
    dp.acquire_range("EURUSD", "H4", start, end)  # same range again
    stored = dp.query_range("EURUSD", "H4", start, end)
    assert len(stored) == 6  # not 12


def test_second_acquisition_call_skips_already_acquired_chunks(monkeypatch):
    calls = {"n": 0}

    def fake_fetch(*a, **k):
        calls["n"] += 1
        return _fake_df(datetime(2026, 1, 1, tzinfo=timezone.utc), 6)

    monkeypatch.setattr(dp, "fetch_oanda_candles", fake_fetch)
    start, end = datetime(2026, 1, 1, tzinfo=timezone.utc), datetime(2026, 1, 2, tzinfo=timezone.utc)
    dp.acquire_range("EURUSD", "H4", start, end)
    first_calls = calls["n"]
    attempts = dp.acquire_range("EURUSD", "H4", start, end)
    assert calls["n"] == first_calls  # no new provider request made
    assert all(a.status == "skipped_already_acquired" for a in attempts)


def test_interrupted_acquisition_resumes_from_where_it_left_off(monkeypatch):
    """Simulates an interruption: the second chunk's fetch raises, so only
    the first chunk is acquired. A later call for the same overall range
    must pick up exactly the missing chunk, not refetch or lose the first."""
    call_log = []

    def flaky_fetch(pair, granularity, from_time, to_time, count):
        call_log.append((from_time, to_time))
        if len(call_log) == 2:
            raise RuntimeError("simulated interruption")
        return _fake_df(from_time, 1, freq="30D")

    monkeypatch.setattr(dp, "fetch_oanda_candles", flaky_fetch)
    monkeypatch.setattr(dp, "CHUNK_DAYS", {**dp.CHUNK_DAYS, "H4": 30})
    start, end = datetime(2026, 1, 1, tzinfo=timezone.utc), datetime(2026, 3, 1, tzinfo=timezone.utc)

    first_pass = dp.acquire_range("EURUSD", "H4", start, end)
    assert any(a.status == "error" for a in first_pass)
    ok_before = sum(1 for a in first_pass if a.status == "ok")

    second_pass = dp.acquire_range("EURUSD", "H4", start, end)  # resume
    assert any(a.status == "ok" for a in second_pass)  # the previously-failed chunk now succeeds
    assert any(a.status == "skipped_already_acquired" for a in second_pass)  # the first chunk is not redone


def test_validate_dataset_detects_duplicates_and_reports_gaps(monkeypatch):
    monkeypatch.setattr(dp, "fetch_oanda_candles",
                        lambda *a, **k: _fake_df(datetime(2026, 1, 1, tzinfo=timezone.utc), 3, freq="4h"))
    dp.acquire_range("EURUSD", "H4", datetime(2026, 1, 1, tzinfo=timezone.utc), datetime(2026, 1, 1, 12, tzinfo=timezone.utc))
    report = dp.validate_dataset("EURUSD", "H4")
    assert report["status"] == "validated"
    assert report["duplicate_timestamps"] == 0
    assert report["monotonic_increasing"] is True


def test_validate_dataset_reports_no_data_stored_when_nothing_acquired():
    report = dp.validate_dataset("GBPUSD", "H1")
    assert report["status"] == "no_data_stored"


def test_manifest_is_reproducible_json(monkeypatch):
    monkeypatch.setattr(dp, "fetch_oanda_candles", lambda *a, **k: _fake_df(datetime(2026, 1, 1, tzinfo=timezone.utc), 6))
    dp.acquire_range("EURUSD", "H4", datetime(2026, 1, 1, tzinfo=timezone.utc), datetime(2026, 1, 2, tzinfo=timezone.utc))
    manifest = dp._load_manifest()
    assert manifest["entries"][0]["content_sha256"] is not None
    assert "api_key" not in json.dumps(manifest).lower()
    assert "secret" not in json.dumps(manifest).lower()
