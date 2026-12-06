# Project Alpha — Minimum Engineering Requirements for Codex

> **Revision 2026-12-06:** the twelve source-review findings and the corrective requirements are reconciled in `ALPHA_CODEX_ASSIGNMENT_R02_PORTFOLIO_LAB.md` (E1–E12), which supersedes §2 items 1–2 and 6 and the known-limitations paragraph below. This document is otherwise unchanged.

2026-12-06. This document lists the least engineering that the approved research needs, what has already been built (for independent review), and what is conditional on management gates. **No item beyond §1 is authorised.** Nothing here changes production code, V2/V3 (Signal IQ) behaviour, Observer, credentials or any frozen Gate document.

## 1. Already built for R02's authorised preparation (review requested)
Package `alpha_phase0a/portfolio_lab/` and tests `alpha_phase0a/tests/test_portfolio_lab.py` (34 tests, synthetic data only; full suite 341 passed). It reuses `lab.stats.paired_block_test`, `multiple_testing.holm` and the repository's governance patterns, and has no code path that loads files or contacts a provider.

| Module | Responsibility | Independent-review focus |
|---|---|---|
| `segments.py` | Non-overlapping segment plan; guard requiring an approved spec hash; reserved segment readable once | Can any code path read a month outside an authorised segment? Is "once" enforced across processes (it is in-memory only: **known gap**) |
| `series.py` | Licence ledger, total-return enforcement, monthly-index validation, currency conversion | Edge cases: partial months, leap handling, NaN policy, return ≤ −100% |
| `rules.py` | V1_MA10 and V2_SIGN12 | Re-derive the signals independently from the specification text; the "includes the current month" convention in V1 |
| `simulator.py` | Monthly weights, rebalancing, turnover against drifted weights, spread and fund charges, lag | Timing convention (signal at t applied to t+1+lag); first-month entry cost is not charged (stated, symmetric across comparators); window start excludes warm-up |
| `attribution.py` | Exact allocation / exposure / timing decomposition | Algebraic identity; definition of the exposure-matched blend |
| `inference.py` | Paired circular block bootstrap, excess-return bound, drawdown and Sharpe intervals, Holm | Index sharing across paired series; percentile versus null-centred p-value; bootstrap limits for drawdown |
| `power.py` | Closed-form and Monte-Carlo scenario power | Normal approximations; Jobson–Korkie-type variance formula |
| `study.py` | Variant runner, classification, guarded entry point | Classification boundaries match specification §8 |
| `metrics.py`, `fixtures.py` | Metrics (Sharpe and information ratio distinct), synthetic worlds | Known-value tests |

**Known limitations to review rather than fix silently:** reserved-read state is process-local; concentration checks (leave-one-episode-out and asset-class) are specified but not yet implemented in `study.py`; the stress runs use point estimates only; the first-month entry cost is not charged.

## 2. Minimum next engineering, only after management approves the R02 specification and data boundaries
1. **Concentration module**: leave-one-episode-out and leave-one-asset-class-out evaluations exactly as in specification §8 criterion 6, with tests on constructed series where one episode supplies all the benefit.
2. **Persistent segment-access ledger**: append-only file recording each authorisation and reserved read with spec hash and time, so "once" survives restarts.
3. **Acquisition runner (separate from lab code)**: downloads only named, approved files into a quarantine directory, records URL, time, size, SHA-256 and licence entry, and never overwrites raw files.
4. **Series builders**: a declared bond total-return construction with validation against an independent series; month-end versus monthly-average yield handling; FX conversion for the secondary GBP view.
5. **Evidence export**: manifest with specification hash, code commit, data hashes, seed, outputs and their hashes, reusing `lab.evidence`; deterministic reruns.
6. **Independent re-implementation** of rules, simulator and classification by a second developer or model, with exact agreement tests on the synthetic fixtures (required before any real result is trusted).

## 3. Conditional items (not authorised; listed so approval can be given or withheld deliberately)
* Daily-data extension for next-day execution (needs daily total-return data).
* Programme-wide trial ledger as code (currently a document/process).
* Observer shadow-tracking adapter for monthly portfolio records (blocked on the independent Observer assessment and measurement contract).
* Multi-asset futures simulator (roll, margin, contract specifications) — only if Stream C is funded.
* Capital, tax and wrapper cost model driven by verified schedules — only if an overlay passes its gate.

## 4. Review checklist for Codex
- [ ] Reproduce the 341-test result in a clean environment (Python 3.9, numpy 2.0.2, pandas 2.3.3).
- [ ] Confirm no code path imports a network or file-loading library for market data.
- [ ] Recompute the signal definitions and attribution identity independently.
- [ ] Check `SegmentGuard` negative tests actually fail when the guard is removed (mutation check).
- [ ] Review the power module's approximations against a brute-force simulation.
- [ ] Confirm determinism: identical seed gives identical outputs across runs.
- [ ] Confirm no existing Gate document or manifest was modified (`git diff` of hashed files empty).

## 5. What I deliberately did not build
No strategy optimisation, no parameter search, no data loader, no backtest on real data, no wrapper tax engine, no dashboard, no Observer code.
