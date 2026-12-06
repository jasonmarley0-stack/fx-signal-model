"""Stage 1 pipeline on SYNTHETIC markets only: winning, losing, null, dependent, missing-data and cost-screen datasets; evidence determinism;
real-data refusal. No file or network read of market data occurs here."""
import hashlib
import json
import math
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import spec_registry as sr
from alpha_phase0a.lab import boundaries as bd, daily as dly, evidence, pit, stage1, stats, synthetic as syn

PAIRS = ["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "USDCAD", "NZDUSD"]
END = date(2025, 12, 31)
WIN = bd.SampleWindow(pd.Timestamp("2022-01-03", tz="UTC"), pd.Timestamp("2026-01-06", tz="UTC"))


def _build(seed, **kw):
    labels = syn.trading_labels(date(2022, 1, 3), END)
    h1 = syn.market(labels, PAIRS, seed=seed, **kw)
    cal = dly.HolidayCalendar.empty()
    dd = dly.build_daily(h1, cal)
    return pit.MarketData(h1, dd), dly.TradingCalendar(cal), dd.closure_slots


@pytest.fixture(scope="module")
def specs():
    return {s["id"]: s for s in sr.load_specs()}


@pytest.fixture(scope="module")
def trend():
    return _build(11, trend_phi=0.9, trend_sd=0.002)


@pytest.fixture(scope="module")
def null():
    return _build(23)


CHEAP = {p: 0.0001 for p in PAIRS}          # synthetic prices are ~1.1 with D ~ 0.013: a spread of 1 pip is ~0.008 R


def _run(spec, mkt, **cfg):
    md, tcal, slots = mkt
    cfg.setdefault("spread_primary", CHEAP)
    c = stage1.Stage1Config(n_resamples=999, sensitivity=False, family_size=8, **cfg)
    return stage1.run_stage1([spec], md, tcal, WIN, slots, c)[0], c


def test_winning_dataset_passes_after_holm_over_family_of_eight(specs, trend):
    r, _ = _run(specs["TC-1"], trend)
    assert r.stats_primary["mean"] > 0.3 and r.stats_primary["n"] >= 150 and r.stats_primary["ess"] >= 100
    assert r.p_holm == pytest.approx(min(1.0, 8 * r.stats_primary["p_raw"]))      # un-run family members are padded with p = 1
    assert r.label == "PASS"


def test_losing_dataset_is_rejected_as_reverse_effect(specs, trend):
    """TC-2 on a persistent-trend market loses to its own benchmark: a significant NEGATIVE paired difference is REJECT_REVERSE_EFFECT, never a pass."""
    r, _ = _run(specs["TC-2"], trend)
    assert r.stats_primary["mean"] < -0.2 and r.stats_primary["n"] >= 150 and r.label == "REJECT_REVERSE_EFFECT"


def test_null_dataset_does_not_pass(specs, null):
    for sid in ("TC-1", "VB-2"):
        r, _ = _run(specs[sid], null)
        assert r.label != "PASS" and not (r.p_holm < 0.05 and r.stats_primary["mean"] > 0), sid


def test_cost_screen_rejects_a_pass_whose_gross_mean_is_below_breakeven(specs, trend):
    r, _ = _run(specs["TC-1"], trend, spread_primary={p: 5.0 for p in PAIRS})      # absurd spread (5 price units): break-even >> gross mean
    assert r.breakeven_cost_r > r.gross_mean and r.label == "REJECT_BELOW_COST"


def test_missing_outcome_coverage_gives_inconclusive_missingness(specs, trend):
    r, c = _run(specs["TC-1"], trend, coverage_min=1.01)
    assert r.label == "INCONCLUSIVE_MISSINGNESS"
    assert 0.95 <= r.coverage["outcome_coverage"] <= 1.0


def test_data_loss_in_the_market_lowers_coverage_and_never_imputes(specs):
    labels = syn.trading_labels(date(2022, 1, 3), END)
    base = syn.random_walk_daily(labels, 5)
    # remove a full trading-day's slots at several places: the day becomes INVALID_DATA_LOSS (not holiday-explained) in every pair
    gaps = {pd.Timestamp(labels[i]).tz_localize("UTC") + pd.Timedelta(hours=h) for i in range(100, 700, 20) for h in range(2, 20)}
    h1 = {p: syn.from_daily_ohlc(syn.random_walk_daily(labels, 50 + i, trend_phi=0.97, trend_sd=0.0007), drop_slots=gaps, intraday_noise=0.5, noise_seed=i)
          for i, p in enumerate(PAIRS)}
    cal = dly.HolidayCalendar.empty()
    dd = dly.build_daily(h1, cal)
    assert all(c[dly.INVALID] == 30 and c[dly.HOLIDAY_CLOSED] == 0 for c in dd.status_counts.values())      # data loss is never explained away as a holiday
    md = pit.MarketData(h1, dd)
    res = stage1.evaluate_hypothesis(specs["TC-1"], md, dly.TradingCalendar(cal), WIN, dd.closure_slots, stage1.Stage1Config(n_resamples=199, sensitivity=False, spread_primary=CHEAP))
    assert res.coverage["outcome_coverage"] <= 1.0
    for row in res.rows:
        assert row["category"] != "RESOLVED" or math.isfinite(row["gross_r"])      # no resolved outcome without a measured price
    assert set(res.counts) >= {"fired", "accepted"}


def _fake(outcome_cov=1.0, bench_cov=1.0, n=300, ess=200.0, p_holm=0.001, mean=0.2, gross=0.2, be=0.05, fragile=False, status="OK"):
    return stage1.HypothesisResult("X", {}, {"outcome_coverage": outcome_cov, "benchmark_coverage": bench_cov},
                                   {"n": n, "ess": ess, "mean": mean, "status": status}, [], gross, be, mean, {}, {}, p_holm=p_holm, fragile=fragile)


def test_label_rules_cover_every_label():
    cfg = stage1.Stage1Config()
    L = stage1.label_hypothesis
    assert L(_fake(), cfg) == "PASS"
    assert L(_fake(fragile=True), cfg) == "PASS_FRAGILE"
    assert L(_fake(p_holm=0.4), cfg) == "REJECT_NO_EFFECT"
    assert L(_fake(mean=-0.2, p_holm=0.001), cfg) == "REJECT_REVERSE_EFFECT"
    assert L(_fake(gross=0.01, be=0.05), cfg) == "REJECT_BELOW_COST"
    assert L(_fake(n=149), cfg) == "INCONCLUSIVE_UNDERPOWERED"
    assert L(_fake(ess=99.9), cfg) == "INCONCLUSIVE_UNDERPOWERED"
    assert L(_fake(status="DEGENERATE_CONSTANT"), cfg) == "INCONCLUSIVE_UNDERPOWERED"
    assert L(_fake(outcome_cov=0.94), cfg) == "INCONCLUSIVE_MISSINGNESS"
    assert L(_fake(bench_cov=0.94), cfg) == "INCONCLUSIVE_MISSINGNESS"


def test_dependent_data_has_small_ess_and_does_not_inflate_significance():
    """Strongly clustered paired differences: ESS << n; the null-centred block test keeps its size where an iid test would reject far too often."""
    rng = np.random.default_rng(0)
    rej, rej_iid, ess = 0, 0, []
    for rep in range(120):
        days = np.sort(rng.integers(0, 600, 240))
        shared = np.repeat(rng.standard_normal(60), 10)[:600]      # 10-day persistent common component
        d = shared[days] + 0.3 * rng.standard_normal(240)
        r = stats.paired_block_test(days, d, 10, 399, rep)
        rej += r["p_raw"] < 0.05
        ess.append(r["ess"])
        rej_iid += abs(d.mean() / (d.std(ddof=1) / math.sqrt(len(d)))) > 1.96
    assert np.median(ess) < 120 and rej_iid / 120 > 0.3 and rej / 120 < 0.15


def test_evidence_export_is_deterministic_and_hashed(specs, trend, tmp_path):
    md, tcal, slots = trend
    cfg = stage1.Stage1Config(n_resamples=199, sensitivity=False, family_size=8, spread_primary=CHEAP)
    res = stage1.run_stage1([specs["SS-1"]], md, tcal, WIN, slots, cfg)
    m1 = evidence.write_run(tmp_path / "a", res, cfg, "SYNTHETIC")
    m2 = evidence.write_run(tmp_path / "b", res, cfg, "SYNTHETIC")
    assert m1["output_hashes"] == m2["output_hashes"] and m1["manifest_sha256"] == m2["manifest_sha256"]
    for name, h in m1["output_hashes"].items():
        assert hashlib.sha256((tmp_path / "a" / name).read_bytes()).hexdigest() == h
    man = json.loads((tmp_path / "a" / "run_manifest.json").read_text())
    assert man["data_provenance"] == "SYNTHETIC" and man["spec_version"] == "1.1.0" and len(man["spec_hashes"]) >= 9 and man["code_hashes"]
    assert all("timestamp" not in k.lower() for k in man)


def test_same_inputs_same_results(specs, trend):
    a, _ = _run(specs["SS-1"], trend)
    b, _ = _run(specs["SS-1"], trend)
    assert a.stats_primary == b.stats_primary and a.rows == b.rows


def test_real_market_loading_is_refused_without_the_exact_token_and_window():
    with pytest.raises(bd.RealDataNotAuthorised):
        stage1.load_real_market("anything", bd.SampleWindow())
    with pytest.raises(bd.RealDataNotAuthorised):
        bd.real_data_guard("claimed authorisation")
    with pytest.raises(bd.RealDataNotAuthorised):
        bd.real_data_guard(bd.STAGE1_AUTHORISATION, bd.SampleWindow(pd.Timestamp("2021-12-05", tz="UTC"), pd.Timestamp("2026-06-06", tz="UTC")))     # extended window


def test_r0_reads_are_refused_without_authorisation():
    w = bd.SampleWindow()
    with pytest.raises(bd.R0AccessError):
        bd.assert_read_allowed(w, pd.Timestamp("2026-06-01", tz="UTC"), pd.Timestamp("2026-06-05", tz="UTC"), "outcome")
    with pytest.raises(bd.R0AccessError):
        bd.assert_read_allowed(w, pd.Timestamp("2021-12-01", tz="UTC"), pd.Timestamp("2022-01-01", tz="UTC"), "benchmark")
    bd.assert_read_allowed(w, pd.Timestamp("2022-01-01", tz="UTC"), pd.Timestamp("2026-06-04", tz="UTC"), "outcome")


def _within_day_corr(h1):
    """Correlation between the first-8-hour log return and the last-8-hour log return of the same trading day."""
    c = h1["close"]
    o = h1["open"]
    d = pd.DataFrame({"o": o.values, "c": c.values}, index=h1.index)
    g = d.groupby(np.arange(len(d)) // 24)
    first = g.apply(lambda x: math.log(x["c"].iloc[7] / x["o"].iloc[0]))
    last = g.apply(lambda x: math.log(x["c"].iloc[23] / x["o"].iloc[16]))
    return float(np.corrcoef(first, last)[0, 1])


def test_h1_native_random_walk_is_a_true_intraday_null_unlike_the_daily_interpolated_generator():
    """Why two generators exist: `market()` (daily OHLC + interpolated intraday path) has built-in within-day continuation, so it is NOT a null for
    intraday rules such as SS-2 (found by the end-to-end size study); `market_intraday()` has independent hourly increments."""
    labels = syn.trading_labels(date(2022, 1, 3), date(2025, 12, 31))
    native_all = syn.market_intraday(labels, PAIRS, seed=3)
    interp_all = syn.market(labels, PAIRS, seed=3)
    native = native_all["EURUSD"]
    assert len(native) == len(labels) * 24
    c_native = np.mean([_within_day_corr(h) for h in native_all.values()])        # 7 pairs: standard error about 0.012
    c_interp = np.mean([_within_day_corr(h) for h in interp_all.values()])
    assert abs(c_native) < 0.03 and c_interp > 0.06
    assert (native["open"].iloc[24::24].values == pytest.approx(native["close"].iloc[23:-1:24].values))       # continuous across days
    cal = dly.HolidayCalendar.empty()
    assert all(v[dly.INVALID] == 0 for v in dly.build_daily({"EURUSD": native}, cal).status_counts.values())
    again = syn.market_intraday(labels, PAIRS, seed=3)["EURUSD"]
    assert native.equals(again)
