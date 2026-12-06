# Project Alpha — Research Architecture for a Multi-Asset Platform (WP32)

**File name note.** The requested name `ALPHA_RESEARCH_ARCHITECTURE.md` is already a committed Gate E document (Phase 4 WP24) whose SHA-256 is recorded in `ALPHA_SPECIFICATION_MANIFEST.md`; overwriting it would break that evidence manifest, so this assessment is filed under a new name and the original is untouched.

Desk assessment (2026-12-06) based on reading the module docstrings and function lists in `alpha_phase0a/` and `alpha_phase0a/lab/`, not on a code audit. I did not run new tests for this document. Observer V3 is not touched; it stays the prospective evidence and measurement capability, and its future requirements are listed in §5 as inputs for management, not as changes.

## 1. What exists, and how far it generalises
| Capability | Where | FX-specific? | Reuse for a multi-asset programme |
|---|---|---|---|
| **Evidence integrity**: deterministic run manifests (no wall-clock, canonical JSON, code and spec hashes), byte-identical outputs checked by test | `lab/evidence.py`, `make_manifest.py`, `build_stage0_package.py` (deterministic archive from a git commit) | No | **Direct** |
| **Pre-registration**: versioned, hashed, schema-validated specifications; superseded versions kept | `spec_registry.py`, `phase4_specs/`, frozen protocol documents | Content is FX/trade-based; mechanism is generic | **Direct** (new schema for portfolio studies) |
| **Access guard for held-out data**: sample window, reserve R0, `R0AccessError`, authorisation object; loader reads only the authorised window through a Parquet row filter and fingerprints it | `lab/boundaries.py`, `lab/real_data.py` | Window constants and H1 loader are FX | **Generalise** (parameterise window and loader; keep the idea) |
| **Point-in-time views**: a strategy sees the market only through `PITView(as_of)`; reading later data raises `PITViolation` | `lab/pit.py` | Bar semantics (H1 open+1h, NY-closed daily bars) are FX | **Generalise** (as-of semantics per series; add data vintages for macro series) |
| **Dependence-aware inference**: null-centred paired circular moving-block bootstrap, ratio estimator, block-length sensitivity, fragility flag, Holm and BH | `lab/stats.py`, `block_bootstrap.py`, `multiple_testing.py` | Calendar-day axis and horizon-based block rule are tied to hourly trades | **Adapter**: run on monthly increments with 6/12/24-month blocks; keep the null-centring |
| **Reporting of power and uncertainty**: MDE, ESS, power, design effect, fragility | `lab/stage1_report.py`, `tools/wp29_arithmetic.py` | Mostly generic maths | **Direct** (add portfolio years-for-power) |
| **Drawdown definitions** (three distinct ones) | `drawdown.py` | Defined on trade sequences | **Adapter** (portfolio equity curves) |
| **Benchmarks through the same path as signals** | `lab/benchmarks.py` | Four FX trade benchmarks | **Principle reusable; passive-portfolio benchmark is new** |
| **Historical data store**: month-partitioned Parquet, manifest, hashing, atomic writes, validation, conflict log, resumable chunks | `data_platform.py`, `data_platform/` (seven USD pairs, H1) | Provider client (OANDA), candle schema, weekly-closure logic are FX | **Generalise the store and manifest; replace provider adapters** |
| **Trade measurement and barriers** | `measurement.py`, `lab/execution_s1.py` | Yes (ATR-R, stops, closures) | Not reusable for portfolio studies |
| **Intraday signal scan, session calendars, strategies** | `lab/scan.py`, `lab/calendar_ny.py`, `lab/daily.py`, `lab/strategies.py`, `lab/signals.py` | Yes | Not reusable (except for intraday index work) |
| **Cost interfaces** | `lab/costs_interface.py` | Definitions only; FX financing rule (policy-rate differential + 1%) | Interface idea reusable; never implemented |
| **Governance**: gate sequence A–G, decision registers, tamper-abort, reproduction guides, 24 test files | repository root documents, `tests/` | No | **Direct** |

**Do not assume the FX-specific architecture is universal.** Roughly: the *evidence, governance and statistics* layers generalise; the *measurement, signal and calendar* layers do not. A multi-asset programme should be built around two evaluators sharing one evidence layer.

## 2. Target shape (conceptual, to be built only as needed)
```
Governance & evidence layer (reused)      specs · hashes · manifests · access guards · trial ledger · gates
        │
Data layer (generalised)                  provider adapters → raw store (Parquet + manifest + licence ledger) → validated series
        │
Point-in-time layer (generalised)         as-of views · data vintages · calendar/session abstraction per market
        │
        ├── Trade-based evaluator (exists, FX)         events → trades → paired benchmark inference, ESS ≥ 500, PF, expectancy
        └── Portfolio evaluator (new)                  weights → returns → benchmark-relative, drawdown, deflated Sharpe, power in years
        │
Reporting layer (reused)                  power/MDE/ESS · uncertainty · exported CSV/MD evidence
```
Two evaluators matter because management's instruction that the 500-trade rule not be applied mechanically to portfolio rebalancing needs a distinct, explicit standard (`ALPHA_COMMERCIAL_ARCHITECTURE_COMPARISON.md` §4), while trade-based standards stay unchanged.

**Programme-wide trial ledger (new, small, important).** With many opportunities under study, multiple-testing control must span the programme, not each study. Every tested hypothesis, parameter set and discarded variant is recorded with date and outcome; the deflated Sharpe and minimum-backtest-length checks use the ledger's count.

## 3. Additional capabilities required, prioritised by the research they enable
Only P1 is justified now. P2 and later are conditional and should not be built before the research that needs them reports ("avoid speculative engineering").

| Priority | Capability | Enables (register IDs) | Rough effort [A] | Condition |
|---|---|---|---|---|
| **P1a** | Licence-and-provenance ledger for every series (source, terms, retrieval date, hash, adjustments) | R02, R42 and everything later | 1–2 days | Needed before any data is used |
| **P1b** | Monthly total-return series loader and validator (gaps, splices, currency, price vs total return) | R02, R42, R43 | 2 days | Authorisation for free data |
| **P1c** | Passive benchmark and monthly portfolio simulator (weights, rebalancing, cash, fees, spread and tax-wrapper switches, cost-doubling) | R02, R42–R46 | 3–4 days | As above |
| **P1d** | Portfolio inference layer: adapter to `paired_block_test` for monthly increments, drawdown differences, deflated Sharpe and minimum backtest length, power in years | R02, R01 | 3–4 days | As above |
| **P1e** | Portfolio pre-registration schema and generalised held-out-segment guard; trial ledger | R02 and all later portfolio studies | 1–2 days | As above |
| **P2a** | Futures continuous-contract builder (roll rules, back-adjustment, contract specifications) | R01, R04, R05, R10, R20 | 1–2 weeks | R02 reports and futures access decided |
| **P2b** | Retail cost and financing models as data-driven configuration (CFD funding, futures commissions, ETF fees, spreads by market and time) | R01, R07, R20 | 3–5 days | A desk model first (no data) |
| **P2c** | Multi-currency handling (crosses, forward points, carry accounting) | R07, R08 | 1 week | R07 passes desk arithmetic |
| **P3** | Multi-market intraday store with exchange calendars and a quote/spread store | R20, deferred A0–A2 | 2–3 weeks | R20 passes desk arithmetic and data is authorised |
| **P4** | Macro data vintages, options data layer, crypto exchange data with survivorship handling, text/sentiment pipeline | R27, R28, R38, R35, R34 | Each 1–3 weeks | Only after literature stage re-grades the row to E2 or above |

Total for P1: about 10–14 working days [A], consistent with the gate estimate in the earlier investment decision.

## 4. Principles for the build
1. **Reuse before rewrite**: the evidence, statistics and governance layers already passed independent review at Gates D–F; do not fork them.
2. **Generalise by parameter, not by abstraction**: pass window, calendar and bar semantics as parameters before inventing a framework.
3. **Provider adapters are replaceable, stores and manifests are not**: each source adds an adapter and a licence-ledger entry.
4. **No hidden state**: no wall-clock, no network in evaluators; every run is reproducible from hashes (existing rule).
5. **Tests first for guards**: the access guard, point-in-time and window logic must have negative tests (reading forbidden data must fail).

## 5. Project Observer V3: requirements that Alpha would drive (no change authorised or proposed now)
| Requirement | Driven by | Status |
|---|---|---|
| Shadow-portfolio tracking: what the overlay would hold versus realised price/NAV tracking and costs (implementation verification, evidence class 3) | R02, R01 | Define after R02 gate; documentation only |
| Spread and quote capture at the execution venue by time of day | R20, R07 financing/cost realism, deferred A0–A2 | Remains deferred |
| Position and cost reconciliation for ETF or futures implementation | R01 | Conditional |
| Anything for the FX universe | none | No change |

## 6. Limits
Assessment from docstrings and function lists; effort figures are my estimates; I have not checked whether the Parquet manifest format or `PITView` can be parameterised without breaking the existing 24 test files, which is the first thing to verify when P1 is authorised.
