import json
import sys
from datetime import datetime, timedelta, timezone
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
    monkeypatch.setattr(dp, "CONFLICTS_PATH", tmp_path / "data_platform" / "conflicts.json")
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
    assert manifest["entries"][0]["fetched_content_sha256"] is not None
    assert manifest["entries"][0]["stored_content_sha256"] is not None
    assert "api_key" not in json.dumps(manifest).lower()
    assert "secret" not in json.dumps(manifest).lower()


# ==================== WP9 adversarial/hardening regression tests ====================

def test_atomic_write_leaves_original_file_untouched_if_the_write_fails(monkeypatch):
    """(#1): simulates a crash DURING the write -- to_parquet on the temp
    file raises. The original (already-successfully-written) file must
    be completely unaffected, never partially overwritten."""
    monkeypatch.setattr(dp, "fetch_oanda_candles", lambda *a, **k: _fake_df(datetime(2026, 1, 1, tzinfo=timezone.utc), 6))
    start, end = datetime(2026, 1, 1, tzinfo=timezone.utc), datetime(2026, 1, 2, tzinfo=timezone.utc)
    dp.acquire_range("EURUSD", "H4", start, end)
    path = dp._parquet_path("EURUSD", "H4", "2026-01")
    original_bytes = path.read_bytes()

    def failing_to_parquet(self, target):
        raise OSError("simulated crash mid-write")

    monkeypatch.setattr(pd.DataFrame, "to_parquet", failing_to_parquet)
    try:
        dp._atomic_write_parquet(pd.read_parquet(path), path)
    except OSError:
        pass
    assert path.read_bytes() == original_bytes  # untouched despite the failed write attempt


def test_corrupted_partition_is_detected_not_silently_trusted(monkeypatch, tmp_path):
    """(#2): a partition that's unreadable (corrupted on disk) must cause
    _verify_partition to return False, not be silently accepted as 'ok'."""
    monkeypatch.setattr(dp, "fetch_oanda_candles", lambda *a, **k: _fake_df(datetime(2026, 1, 1, tzinfo=timezone.utc), 6))
    start, end = datetime(2026, 1, 1, tzinfo=timezone.utc), datetime(2026, 1, 2, tzinfo=timezone.utc)
    path = dp._parquet_path("EURUSD", "H4", "2026-01")
    path.write_bytes(b"not a real parquet file")  # corrupt it before acquisition even tries
    df = _fake_df(datetime(2026, 1, 1, tzinfo=timezone.utc), 6)
    assert dp._verify_partition("EURUSD", "H4", df) is False


def test_conflicting_duplicate_is_preserved_not_silently_overwritten(monkeypatch):
    """(#5): the same timestamp fetched twice with DIFFERENT OHLC values
    (a genuine provider inconsistency, not a true duplicate) must be
    logged in conflicts.json, never silently discarded."""
    t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
    monkeypatch.setattr(dp, "fetch_oanda_candles", lambda *a, **k: _fake_df(t0, 3))
    dp.acquire_range("EURUSD", "H4", t0, t0 + timedelta(hours=12))

    conflicting_df = _fake_df(t0, 3)
    conflicting_df["close"] = 9.9999  # same timestamps, deliberately different value
    monkeypatch.setattr(dp, "fetch_oanda_candles", lambda *a, **k: conflicting_df)
    manifest = dp._load_manifest()
    manifest["entries"] = []  # force re-acquisition of the same chunk to trigger the conflict path
    dp._save_manifest(manifest)
    dp.acquire_range("EURUSD", "H4", t0, t0 + timedelta(hours=12))

    conflicts = dp._load_conflicts()
    assert len(conflicts) == 3
    assert conflicts[0]["existing"]["close"] != conflicts[0]["new"]["close"]


def test_identical_duplicate_is_not_reported_as_a_conflict(monkeypatch):
    """Companion to the above: re-fetching the EXACT same values must not
    produce a false-positive conflict entry."""
    t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
    monkeypatch.setattr(dp, "fetch_oanda_candles", lambda *a, **k: _fake_df(t0, 3))
    dp.acquire_range("EURUSD", "H4", t0, t0 + timedelta(hours=12))
    manifest = dp._load_manifest()
    manifest["entries"] = []
    dp._save_manifest(manifest)
    dp.acquire_range("EURUSD", "H4", t0, t0 + timedelta(hours=12))  # identical data, re-fetched
    assert dp._load_conflicts() == []


def test_incomplete_candle_with_invalid_price_is_dropped_and_flagged():
    """(#6): a row with a NaN/zero/inverted price must be dropped from
    what's stored, with the reason recorded in validation issues --
    never stored as-is, never silently dropped without a trace."""
    df = _fake_df(datetime(2026, 1, 1, tzinfo=timezone.utc), 3)
    df.iloc[1, df.columns.get_loc("high")] = -1.0  # invalid: negative price
    result = dp.validate_raw_candles(df, "EURUSD", "H4", datetime(2026, 1, 1, tzinfo=timezone.utc),
                                     datetime(2026, 1, 1, 12, tzinfo=timezone.utc))
    assert len(result["valid_df"]) == 2
    assert any("invalid price" in i for i in result["issues"])


def test_missing_leading_and_trailing_observations_are_detected():
    """(#3): the provider returns data that starts well after the
    requested start and ends well before the requested end -- both must
    be reported, not just gaps between bars that happen to exist."""
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    end = datetime(2026, 1, 3, tzinfo=timezone.utc)
    df = _fake_df(start + timedelta(hours=12), 2)  # starts 12h late, ends well before `end`
    result = dp.detect_boundary_gaps(df, "H4", start, end)
    assert result["leading_gap_seconds"] is not None and result["leading_gap_seconds"] > 0
    assert result["trailing_gap_seconds"] is not None and result["trailing_gap_seconds"] > 0


def test_completely_missing_response_is_a_full_leading_gap():
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    end = datetime(2026, 1, 2, tzinfo=timezone.utc)
    result = dp.detect_boundary_gaps(pd.DataFrame(columns=["open", "high", "low", "close"]), "H4", start, end)
    assert result["leading_gap_seconds"] == (end - start).total_seconds()


def test_unsorted_provider_response_is_flagged_before_sorting():
    """(#4): if the provider ever returned rows out of order, that fact
    must be recorded, not silently fixed by .sort_index() with no trace."""
    t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
    df = _fake_df(t0, 3)
    df = df.iloc[::-1]  # reverse -- simulates an out-of-order response
    result = dp.validate_raw_candles(df, "EURUSD", "H4", t0, t0 + timedelta(hours=12))
    assert any("not already sorted" in i for i in result["issues"])
    assert result["valid_df"].index.is_monotonic_increasing  # still correctly sorted in the end


def test_session_aware_gap_classification_distinguishes_weekend_from_unexplained(monkeypatch):
    """(#7): validate_dataset's gap classification must use the same
    session-based logic as measurement.py, not duration alone."""
    saturday = datetime(2026, 1, 3, 10, 0, 0, tzinfo=timezone.utc)
    assert saturday.strftime("%A") == "Saturday"
    tuesday = datetime(2026, 1, 6, 10, 0, 0, tzinfo=timezone.utc)
    assert tuesday.strftime("%A") == "Tuesday"

    # Two separate acquisitions, each landing in a distinct narrow window, so
    # both end up stored in the same month's partition with a real gap
    # between them -- a single acquire_range call across both would only
    # invoke the mocked fetch once (one chunk), never exercising both branches.
    monkeypatch.setattr(dp, "fetch_oanda_candles", lambda *a, **k: _fake_df(saturday - timedelta(hours=2), 1))
    dp.acquire_range("EURUSD", "H4", saturday - timedelta(hours=3), saturday - timedelta(hours=1))
    monkeypatch.setattr(dp, "fetch_oanda_candles", lambda *a, **k: _fake_df(saturday + timedelta(hours=15), 1))
    dp.acquire_range("EURUSD", "H4", saturday + timedelta(hours=14), saturday + timedelta(hours=16))

    report = dp.validate_dataset("EURUSD", "H4")
    assert any(g["classification"] == "weekend_closure" for g in report["gap_detail"])


def test_query_range_dedups_even_if_duplicate_timestamps_exist_on_disk():
    """Defensive dedup on READ, not just on write -- caught during Phase 2
    WP12 smoke testing when a cross-month overlap produced duplicate rows."""
    idx = pd.date_range(datetime(2026, 1, 30, 22, 0, tzinfo=timezone.utc), periods=4, freq="4h")
    df = pd.DataFrame({"open": 1.0, "high": 1.001, "low": 0.999, "close": 1.0005}, index=idx)
    path1 = dp._parquet_path("EURUSD", "H4", "2026-01")
    path2 = dp._parquet_path("EURUSD", "H4", "2026-02")
    dp._atomic_write_parquet(df, path1)
    dp._atomic_write_parquet(df, path2)  # deliberately wrong -- same rows written to both months
    result = dp.query_range("EURUSD", "H4", datetime(2026, 1, 1, tzinfo=timezone.utc),
                            datetime(2026, 3, 1, tzinfo=timezone.utc))
    assert not result.index.duplicated().any()
    assert len(result) == 4  # not 8


def test_query_range_includes_next_month_when_end_is_early_in_that_month_and_start_is_late_in_the_day():
    """Phase 3 regression: the month cursor kept start's time-of-day, so a query starting at 21:00
    and ending 05:00 on the 1st of the next month skipped that next month's partition entirely
    (cursor landed on the 1st at 21:00 > end), silently turning real bars into an evidence gap."""
    jul = pd.DataFrame({"open": 1.0, "high": 1.001, "low": 0.999, "close": 1.0005},
                       index=pd.date_range(datetime(2025, 7, 31, 20, tzinfo=timezone.utc), periods=4, freq="1h"))
    aug = pd.DataFrame({"open": 1.0, "high": 1.001, "low": 0.999, "close": 1.0005},
                       index=pd.date_range(datetime(2025, 8, 1, 0, tzinfo=timezone.utc), periods=6, freq="1h"))
    dp._atomic_write_parquet(jul, dp._parquet_path("EURUSD", "H1", "2025-07"))
    dp._atomic_write_parquet(aug, dp._parquet_path("EURUSD", "H1", "2025-08"))
    got = dp.query_range("EURUSD", "H1", datetime(2025, 7, 30, 21, tzinfo=timezone.utc),
                         datetime(2025, 8, 1, 5, tzinfo=timezone.utc))
    assert len(got) == 4 + 5  # all of July's rows, plus August's 00:00-04:00
