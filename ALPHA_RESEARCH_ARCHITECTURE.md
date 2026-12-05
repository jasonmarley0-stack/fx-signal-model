# Project Alpha Phase 4 (WP24): Research Architecture

**Status: proposal for Gate E. Nothing below has been built beyond the specification registry (`alpha_phase0a/spec_registry.py`) and the market-descriptive cost script.** The design adds a thin, strategy-independent layer around existing Project Alpha components; it does not redesign the data platform, the measurement logic or any production code.

## 1. Reuse inventory

| Existing component | Reuse | Change needed |
|---|---|---|
| `data_platform.py` (partitioned Parquet, manifests, hash verification, `query_range`) | Direct | Optional bid/ask price component and schema (needs D2); no change to mid partitions |
| `measurement.py` (window classification, `is_within_known_weekly_closure`) | Direct | None |
| `economic_outcome.py` (mutually exclusive outcome categories, centralised eligibility) | Direct | None; new exit types map to existing categories |
| `run_controls_v3.py` `simulate_trade` (60 s entry rule, 120 s freshness, closure-delayed exit, exit timestamps) | Logic reused; wrapped in a generalised executor taking an `ExitRule` | Wrapper, not an edit; the V3 file stays frozen as evidence |
| `signal_returns.py` (`Market`, eligibility, horizon price, signed returns, excursions) | Pattern and tests reused | New daily-bar and point-in-time layers added alongside |
| `block_bootstrap.py` (moving-block means, variance-ratio ESS, paired block difference, ACF), `multiple_testing.py` (Holm, BH) | Direct | None |
| `drawdown.py` (signal-ordered, exit-ordered, concurrent mark-to-market) | Direct | None |
| `periods.py` (period classification, boundary purge) | Reused for window labels | Add the Phase 4 windows (Stage 1-3 window, R0, excluded, prospective) as data |
| `frozen_phase3.py` pattern (constants frozen, committed before results) | Replaced by hashed JSON specifications (`phase4_specs/`) | Already built |
| `canonical_reproduction.py` and A3 source | Frozen comparison control only | None; never edited |
| Phase 2 `run_benchmarks.py` | **Not reused** (benchmark D look-ahead) | Replaced by a benchmark library with point-in-time tests |

## 2. Principles

1. **Strategies are data plus pure signal functions.** A hypothesis is a hashed spec (parameters, formulas, exit vocabulary) and a function from a point-in-time view to signal records. It never touches prices after the decision instant, costs, exits or statistics.
2. **One execution and measurement path for research and observation.** The same executor prices entries, exits, stops and financing for Stage 2, the Stage 4 recorder and the observer adapter.
3. **Point-in-time enforcement by construction and by test.**
4. **Evidence is a by-product.** Every run writes a manifest: spec hash, code commit and hashes, data-manifest hash, seed, evidence class, outputs and their hashes.
5. **Smallest change.** Existing modules and their tests stay as they are.

## 3. Layers

```
phase4_specs/*.json --> spec_registry  (load, validate, hash, render)          [built]
                              |
daily_bars + indicators --> PITView(market, decision_instant)                   [Stage 0]
                              |        (exposes only bars with end <= t)
Strategy.signals(view) --> list[SignalRecord]                                   [Stage 0, 8 pure functions]
                              |
Executor(ExitRule, CostModel, FinancingModel) --> TradeRecord                   [Stage 0, wraps simulate_trade logic]
                              |
BenchmarkLibrary (E_timing, E_placebo_window, E_permutation, E_cross_section)   [Stage 0]
                              |
StageRunner (1, 2, 3) --> StatsEngine (block_bootstrap, multiple_testing, drawdown)
                              |
EvidenceExport (manifest, CSV schemas, hashes)                                  [Stage 0]
```

### 3.1 Interfaces (design sketch, not implemented)

```python
@dataclass(frozen=True)
class SignalRecord:
    spec_id: str; spec_version: str; spec_sha256: str
    pair: str; decision_utc: datetime; direction: int          # +1 long, -1 short
    group_id: str | None                                       # e.g. RS-1 weekly leg set
    features: dict[str, float]                                 # the values the rule used, for audit
    schema_version: str = "1"

class PITView:                                                  # only data with bar_end <= decision_utc
    def h1(self, pair) -> pd.DataFrame: ...
    def daily(self, pair) -> pd.DataFrame: ...                 # NY-day bars up to the decision day
    decision_utc: datetime

class Strategy(Protocol):
    spec: dict
    def signals(self, view: PITView) -> list[SignalRecord]: ...

@dataclass(frozen=True)
class ExitRule:                                                  # closed vocabulary, expressed as data in the spec
    time_exit: TimeExit            # trading_days=N at a clock time, or hours=H after entry
    stop_atr_multiple: float | None
    atr_days: int = 14
```

### 3.2 Point-in-time guard

* `PITView` slices the underlying arrays by `bar_open + 1h <= decision_utc`; there is no public accessor to later bars.
* **Future-perturbation invariance test** (required in Stage 0 for every strategy): compute the signal list at decision t on the real data and on a copy in which every bar after t is replaced by random values; the two signal lists must be identical. This property test is the direct remedy for the look-ahead defect found in the Phase 2 benchmark D.
* Hand-computed formula tests per hypothesis on small synthetic series (e.g. a series built so that z-scores, ATR, percentile ranks and pullback depths are known in closed form).
* Warm-up and missing-bar behaviour tested explicitly (no imputation).

### 3.3 Executor and cost model

* Inputs: `SignalRecord`, `ExitRule`, `CostModel` (spread source and scenario, slippage fraction, latency scenario), `FinancingModel`.
* Outputs: `TradeRecord` with entry and exit instants, executable prices, spread used, financing, gross R, net R, exit type (time, stop, closure-delayed), `missed_entry` or indeterminate status.
* Generalises, by wrapping, the V3 rules (60 s entry tolerance, 120 s freshness, closure-delayed exit within 96 h, no manufactured prices) and adds stops evaluated bar by bar on the executable side, financing, and bid/ask pricing.
* **Parity test:** executing the A3 control and the V3 population through the new executor with A3's own exit rules and the mid-price model must reproduce the V3 economic file (1,897 rows) exactly. This proves the executor's lineage before any Phase 4 result is trusted.

### 3.4 Benchmark library

Pure functions with seeded randomness, each tested for: reproducibility with the seed, point-in-time safety, and agreement with a hand-computed small case. Admissible-window logic for E_placebo_window is a deterministic function tested on DST-change weeks.

### 3.5 Statistics and evidence

* Stage runners call the existing block bootstrap, ESS, Holm and drawdown modules; no new inference code except the paired E-benchmark differences and the fold/leave-one-pair-out/sensitivity reports.
* Every stage report is generated from machine-readable outputs, with the evidence class and spec hash printed on its first line.
* Output directory convention: `alpha_phase0a/output_phase4/<stage>/<spec_id>/`, never overwritten; reruns create a new hashed directory.

## 4. Evaluating a candidate in Observer V3 without per-strategy changes to measurement

**Assumption to confirm (decision D4):** the repository contains the pinned V1/V2 research observers' conventions but no definition of "Observer V3". The proposal assumes Observer V3 is a research observer that logs signals and measures their outcomes with frozen logic. Management should confirm.

Under that assumption:

1. The frozen candidate pipeline emits **`SignalRecord`s** (above) to an append-only JSONL log, one line per signal, carrying the spec SHA-256.
2. The observer measures each record with its **single frozen measurement engine**, configured only by data: the `ExitRule` and cost scenario in the spec's hashed JSON. Entry eligibility, freshness, closure handling, stop evaluation, financing and categorisation are the same code for every strategy.
3. **Closed exit vocabulary**: `time_exit` (N trading days at a clock, or H hours) and `atr_stop`. All eight proposed specifications use only this vocabulary. A strategy needing another exit type is a measurement change for management approval and a new observer version, not an edit hidden in the strategy.
4. **Parity replay:** historical `SignalRecord`s (Stage 2 trades) replayed through the observer adapter on stored data must reproduce the research executor's trade records exactly. Any divergence blocks freeze.
5. **Prospective recording** includes quotes at decision, entry and exit (WP23 grade G4), so costs are observed rather than modelled.
6. The observer adapter is read-only with respect to production: it consumes candle and quote logs and writes only to research outputs. Nothing here changes production scanners, V2 or V3 (Signal IQ) behaviour, and no order is placed.

## 5. Estimates

All figures are engineering estimates (not measured), for one developer, excluding management review time.

| Work item | Effort (person-days) | Notes |
|---|---|---|
| PIT view, daily bars, indicators, tests | 3 | Includes future-perturbation test framework |
| Eight strategy functions with formula tests | 5 | About 0.6 day each |
| Executor, cost model, financing, stops, parity test | 4 | Parity test against V3 is the acceptance criterion |
| Benchmark library | 2 | |
| Stage runners, reports, evidence export | 3 | |
| Platform extension for bid/ask and acquisition runs (if D2) | 3 | Plus unattended runtime for about 1,760 requests |
| Sealed-reserve controls (if D3 elects it) | 1 | |
| Documentation, review fixes | 2 | |
| **Stage 0 total** | **about 23** | About 4-5 calendar weeks for one developer |
| Stage 1 execution and report | 2-3 | Minutes of compute per hypothesis |
| Stage 2 | 3-4 | Depends on cost evidence grade |
| Stage 3 | 3 | |
| Freeze package and observer adapter | 4-6 | Depends on D4 |

| Resource | Estimate |
|---|---|
| Provider requests | about 1,760 (about 960 with larger H1 chunks) over A0-A4, free practice API; plus 1 per day for prospective snapshots |
| Storage | Current store 25 MB; plus about 120 MB acquisition; outputs under 50 MB |
| Compute | One laptop. Stage 1 per hypothesis: signal generation over 7 pairs x about 1,300 days, 100 benchmark draws per signal and 10,000 bootstrap resamples, expected in minutes (Phase 3's WP16-WP18 each ran within a single interactive session). Stages 2-3 multiply by the sensitivity points (about 7 per hypothesis); expected in hours at most. To be measured in Stage 0 |
| Prospective runtime | A recorder process per frozen candidate (at most 2); low CPU, appends one log line per signal |

## 6. What is deliberately not proposed

No new database, no new scheduler, no change to the Parquet layout for mid data, no rewrite of existing measurement modules, no multi-asset generalisation, no parameter-search framework (there must not be one).
