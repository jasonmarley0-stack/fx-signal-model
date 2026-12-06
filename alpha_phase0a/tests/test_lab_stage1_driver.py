"""The Stage 1 historical driver and the reviewed guard change. No real market data is read: the loader is monkey-patched to SYNTHETIC H1."""
import json
from datetime import date

import pandas as pd
import pytest

from alpha_phase0a.lab import boundaries as bd, real_data as rd, run_stage1_historical as drv, stage1, synthetic as syn

TOKEN = bd.STAGE1_AUTHORISATION
WIN = bd.SampleWindow()


def _fake_loader(authorisation, window):
    bd.real_data_guard(authorisation, window)                      # the real guard is still applied
    h1 = syn.market_intraday(syn.trading_labels(date(2022, 1, 3), date(2022, 9, 30)), rd.PAIRS, seed=5)
    return h1, {p: rd.fingerprint(df) for p, df in h1.items()}


@pytest.fixture
def fast(monkeypatch):
    monkeypatch.setattr(stage1, "load_real_market", _fake_loader)
    orig = drv.build_config

    def small(proto):
        c = orig(proto)
        c.n_resamples = 300
        c.sensitivity = False
        return c
    monkeypatch.setattr(drv, "build_config", small)


# ---- guard --------------------------------------------------------------------------------------------------------------------------------
def test_guard_accepts_only_the_exact_token_and_window():
    bd.real_data_guard(TOKEN, WIN)
    for bad_tok in (None, "", "anything", TOKEN + "x"):
        with pytest.raises(bd.RealDataNotAuthorised):
            bd.real_data_guard(bad_tok, WIN)
    s, e = bd.APPROVED_START, bd.APPROVED_END_EXCLUSIVE
    for w in (None, bd.SampleWindow(s - pd.Timedelta(days=1), e), bd.SampleWindow(s + pd.Timedelta(days=1), e), bd.SampleWindow(s, e + pd.Timedelta(hours=1)),
              bd.SampleWindow(s, e + pd.Timedelta(days=90)), bd.SampleWindow(e, e + pd.Timedelta(days=90))):
        with pytest.raises(bd.RealDataNotAuthorised):
            bd.real_data_guard(TOKEN, w)


def test_approved_window_constants_match_the_protocol():
    w = json.loads(drv.PROTOCOL.read_text())["window"]
    assert pd.Timestamp(w["start_utc"]) == bd.APPROVED_START and pd.Timestamp(w["end_exclusive_utc"]) == bd.APPROVED_END_EXCLUSIVE
    assert WIN.start == bd.APPROVED_START and WIN.end_exclusive == bd.APPROVED_END_EXCLUSIVE


def test_real_loader_refuses_without_token(tmp_path):
    with pytest.raises(bd.RealDataNotAuthorised):
        rd.load_stage1_market("nope", WIN, root=tmp_path)


# ---- frozen-artefact verification ---------------------------------------------------------------------------------------------------------
def test_frozen_artefacts_verify():
    assert len(drv.verify_frozen()["sha256"]) == 26


def test_tampered_frozen_manifest_aborts(tmp_path, monkeypatch):
    fr = json.loads(drv.FROZEN.read_text())
    k = next(iter(fr["sha256"]))
    fr["sha256"][k] = "0" * 64
    p = tmp_path / "frozen.json"
    p.write_text(json.dumps(fr))
    monkeypatch.setattr(drv, "FROZEN", p)
    with pytest.raises(SystemExit) as e:
        drv.verify_frozen()
    assert k in str(e.value)


def test_driver_has_no_frozen_dependency_drift():
    """The driver and guard are NOT in the frozen set (they are the reviewed enabling change); every strategy/benchmark/statistics file is."""
    fr = json.loads(drv.FROZEN.read_text())["sha256"]
    for must in ("strategies", "benchmarks", "stats", "stage1", "stage1_report", "daily", "scan", "signals", "execution_s1"):
        assert f"alpha_phase0a/lab/{must}.py" in fr
    assert "alpha_phase0a/lab/boundaries.py" not in fr and "alpha_phase0a/lab/run_stage1_historical.py" not in fr


# ---- end-to-end on synthetic data -----------------------------------------------------------------------------------------------------------
def test_run_is_deterministic_and_reproducible(fast, tmp_path):
    m1 = drv.run(tmp_path / "a")
    m2 = drv.run(tmp_path / "b")
    assert m1["output_hashes"] == m2["output_hashes"]
    assert set(m1["output_hashes"]) >= {"ALPHA_STAGE1_HYPOTHESIS_RESULTS.csv", "ALPHA_STAGE1_SIGNAL_AND_BENCHMARK_EVIDENCE.csv", "stage1_results.json"}
    assert m1["frozen_files_verified"] == 26 and m1["seeds"] == {"primary": 20261206, "benchmark": 20261207}
    res = json.loads((tmp_path / "a" / "stage1_results.json").read_text())
    assert set(res) == set(drv.ORDER)


def test_second_run_into_non_empty_directory_is_refused(fast, tmp_path):
    drv.run(tmp_path / "a")
    with pytest.raises(SystemExit):
        drv.run(tmp_path / "a")


def test_run_without_authorisation_writes_nothing(fast, tmp_path):
    with pytest.raises(bd.RealDataNotAuthorised):
        drv.run(tmp_path / "a", authorisation="wrong")
    assert not (tmp_path / "a").exists()
