# Project Alpha — Phase 0B: Research Integrity Report

## WP1 — Look-ahead bias: confirmed, fixed, and its actual impact

**Confirmed on real data before writing any fix.** Signal 0 (USDJPY, 2026-11-26T18:17:29.773392Z)'s
last Phase 0A pre-entry H4 bar opens 2026-11-26T18:00:00Z (before the signal) but closes
2026-11-26T22:00:00Z (after it). `fetch_oanda_candles()` (Phase 0A's pre-entry fetcher) includes this bar
because OANDA reports it "complete" **at fetch time** (days later) — that flag says nothing about
whether the bar was closed **at decision time**. Its close price was not knowable when the signal fired,
so Phase 0A's ATR/trend/momentum/volatility-regime for every signal used one bar's worth of future
information.

**Root cause.** Eligibility was implicitly "the API returned it," which conflates two different
questions: "has this candle's window elapsed by now" (fetch-time completeness) and "had this candle's
window elapsed when the decision was made" (decision-time eligibility). Only the second is the correct
test for a pre-entry feature.

**Fix.** New module `alpha_phase0a/asof_candles.py` calls OANDA directly (reusing only the existing
`_client()`/`to_oanda_instrument()` helpers from `src/data/oanda.py` — production code itself is
untouched) and applies the strict rule: a candle is eligible only if `open_utc + granularity_duration <=
asof_time`. Every excluded candle is recorded, never silently dropped — `ALPHA_FEATURE_LOOKAHEAD_AUDIT.csv`
lists exactly which candle was excluded for which signal, with its own open/close timestamps and the
reason. This was run for all 14 signals (`alpha_phase0a/rerun_asof_pre_entry.py`), reusing the same OANDA
practice credentials and request pattern as Phase 0A — no new provider, no production change.

**Result: exactly one look-ahead candle per signal, 14/14.** Every signal's final pre-entry H4 bar was
contaminated, confirming this was systematic (a consequence of signal timing being essentially random
relative to the fixed H4 grid), not an isolated case.

**Recalculated ATR, trend direction, trend strength, momentum, and volatility regime for all 14 signals**
(`alpha_phase0a/recompute_regimes_corrected.py`, reusing Phase 0A's own `atr()`/`trend_direction_strength()`/
`momentum()`/`volatility_regime()` functions unmodified — the fix is entirely in which bars are fed in,
never in the feature formulas). Written to `ALPHA_CORRECTED_MARKET_REGIMES.csv` (Phase 0A's
`ALPHA_RECENT_MARKET_REGIMES.csv` is untouched, per WP2's versioning instruction).

### Before/after comparison (all 14 signals)

| Signal | Pair | ATR before→after | Trend before→after | Regime before→after |
|---|---|---|---|---|
| signal_0_usdjpy | USDJPY | 0.2768→0.3159 | down→**up** | low→low |
| signal_1 | USDJPY | 0.2391→0.2624 | down→**up** | low→low |
| signal_2 | USDJPY | 0.1886→0.1805 | up→up | low→low |
| signal_3 | NZDUSD | 0.0016→0.0016 | down→down | medium→medium |
| signal_4 | USDJPY | 0.2359→0.2202 | up→up | low→low |
| signal_5 | USDJPY | 0.2777→0.2374 | up→up | low→low |
| signal_6 | USDCHF | 0.0023→0.0023 | up→up | medium→medium |
| signal_7 | NZDUSD | 0.0015→0.0016 | down→down | low→**medium** |
| signal_8 | USDJPY | 0.3079→0.2871 | up→up | medium→**low** |
| signal_9 | USDJPY | 0.3651→0.3314 | up→up | medium→medium |
| signal_10 | USDCHF | 0.0024→0.0023 | up→up | medium→medium |
| signal_11 | EURUSD | 0.0023→0.0022 | down→down | medium→medium |
| signal_12 | NZDUSD | 0.0015→0.0015 | down→down | low→low |
| signal_13 | EURUSD | 0.0023→0.0023 | down→down | medium→medium |

**2/14 trend-direction flips, 2/14 volatility-regime flips.**

### This materially overturns part of Phase 0A's WP3 narrative — flagged explicitly, not quietly dropped

Phase 0A's forensics narrative stated: *"The 2 unresolved USDJPY signals were counter-trend and nearly
flat ... weak/counter-trend entries went nowhere rather than losing outright."* That conclusion is
**wrong** for both signals under the corrected, look-ahead-free trend reading: `signal_0_usdjpy` and
`signal_1` are both **up**-trending (aligned with their long direction), not down. The underlying
observation — these two signals were unresolved while trend-aligned signals mostly reached target — still
holds (they remain unresolved after correction), but the proposed *explanation* ("counter-trend, weak
conviction") is not supported once the look-ahead bar is removed. The corrected, honest state is: both
successful (target) and unresolved USDJPY signals in this sample were trend-aligned; trend alignment
alone does not explain which ones resolved. This is consistent with — not contradicted by — Phase 0A's
other caveat that the one stop-loss casualty (`signal_9`) had the *strongest* trend reading of the whole
batch and still lost.

### Regression tests proving future information cannot reach pre-entry features

`alpha_phase0a/tests/test_asof_candles.py` (new, 4 tests): a candle whose open precedes but close follows
`asof_time` is excluded even though the API marks it complete (the exact real bug, reproduced
synthetically); a candle fully closed before `asof_time` is eligible; a candle never complete at fetch
time is excluded for a different, unrelated reason; and an end-to-end test that injects an absurd
synthetic close price (50.0, vs. a real ~1.0 series) into the excluded candle and asserts the computed
ATR is unaffected — proving the exclusion is load-bearing, not cosmetic. All pass:
`pytest alpha_phase0a/tests/ -q` → **15 passed** (4 new + 11 from Phase 0A, unaffected).

A portability bug was also found and fixed while writing these tests: OANDA's raw candle timestamps carry
9-digit (nanosecond) fractional seconds, which Python's `datetime.fromisoformat` only parses natively on
3.11+; the droplet's Python 3.12 handled it silently, but a local Python 3.9 dev environment did not. Fixed
with an explicit truncate-to-microseconds parse (`asof_candles._parse_oanda_time`) rather than relying on
that version difference — confirmed to produce identical results on the droplet (reran unaffected; Python
3.12's own behavior was already correct, this just stops depending on it implicitly).

## WP2 — Historical measurement integrity: a reusable module, not a one-off fix

**`alpha_phase0a/measurement.py` is new, shared infrastructure** — every function is written to be
imported by future research phases (explicitly required: "ensure the corrected measurement methodology
is reusable... rather than being specific to the recent 14 signals"), not re-derived per study. Each of
the ten issues management identified maps to a specific function, cited by number in that function's own
docstring so the correction stays traceable:

1. **Pending / incomplete-evidence / market-closure / neither-barrier-observed, as distinct states**
   (`classify_window`) — a single source of truth, never inferred ad hoc at a call site.
2. **Sufficiency from gap analysis, never candle count** (`find_evidence_gaps`) — classifies every gap
   between consecutive observations as ordinary S5 cadence, a real data gap, or a likely closure, by
   width, not by how many bars exist overall.
3. **Boundary-safe entry/deadline handling** (`boundary_safe_bars`) — a bar is only "in-horizon" if its
   own open is at or after entry and its close is at or before the deadline; boundary-straddling bars are
   split out, never merged in or silently dropped. **This directly explains WP3's root cause** (below):
   the straddling bar WP3 found is exactly the case this function exists to exclude.
4. **Same-candle ambiguity preserved** (`chronological_first_barrier`) — unchanged precedence (stop wins
   a same-bar ambiguity, matching `performance_scorer.py`'s own convention) but now computed only from
   boundary-safe bars.
5. **Full-horizon vs. while-open excursions, kept separate** (`excursions`, called twice per signal) —
   Phase 0A's single MFE/MAE figure conflated genuine open-trade risk with price action that happened
   after the trade would already have closed.
6. **Bid/ask convention, unchanged and now centralized** (`_exit_side_for_direction`) — long exits use
   bid, short exits use ask, exactly as specified, in one place rather than re-asserted per function.
7. **Indicative vs. executable entry price, now separated** (`executable_entry_estimate`) — the stored
   `entry` field is an indicative mid price from the H4 decision bar, never a fill price. A real entry
   side bug was caught while testing this: long entries buy at the **ask**, not the bid (the opposite of
   the exit convention) — an early version of this function reused the exit-side helper for entries and
   a dedicated test (`test_executable_entry_is_separate_from_indicative_and_uses_correct_side`) caught it
   before it reached any output.
8. **Fixed-horizon prices, backward-only** (`fixed_horizon_price`) — Phase 0A picked the *nearest* bar to
   each horizon instant, which could pull in a bar slightly *after* it (future information for an
   "as of this horizon" feature). Now the latest bar at or before the instant, never after.
9. **Explicit freshness tolerance** (same function, `FRESHNESS_TOLERANCE_SECONDS=120`) — every horizon
   price reports its own staleness in seconds and a `stale` flag; a 120s-old value is reported as stale
   rather than silently used as if current.
10. **Chronological first-barrier ordering for corroboration** (`chronological_first_barrier`) — Phase
    0A's corroboration check asked "was the claimed level ever reached anywhere in the window," which can
    agree with a wrong outcome if the other barrier was actually hit first. The corrected check scans
    forward in time and returns the first barrier genuinely touched, in order — this is also exactly what
    surfaces the WP3 finding below, rather than independently.

**18 new tests** (`alpha_phase0a/tests/test_measurement.py`) cover all ten points individually, including
one that directly demonstrates the bug this function set would have missed (many candles with one hidden
gap is not "sufficient evidence" just because the count is large). Full suite: `pytest
alpha_phase0a/tests/ -q` → **33 passed**.

### Re-scored result: `ALPHA_CORRECTED_RECENT_TRADE_FORENSICS.csv`

Running the corrected module against all 14 signals (reusing WP1's as-of-time pre-entry bars) changes the
picture substantially from Phase 0A's forensics:

| window_state | count |
|---|---|
| resolved | 5 |
| incomplete_evidence | 8 |
| pending | 1 |

**Only 5 of 14 signals are genuinely resolved under the corrected methodology — the other 9 "unresolved"
signals from Phase 0A are reclassified, 8 as `incomplete_evidence` (a real, unexplained S5 data gap
somewhere in the window — Phase 0A's raw bar counts, in the thousands, masked this) and 1 as `pending`
(its horizon hadn't elapsed at extraction time, already known from Phase 0A). Phase 0A's forensics
narrative treated all 8 of these as confidently "reached neither barrier" — that confidence was not
earned: a large bar count does not imply gap-free coverage, which is precisely point 2 above.** None of
the 5 `resolved` signals' outcomes changed from Phase 0A's own first-barrier determination.

Full reconciliation against Phase 0A, and which specific hypotheses this invalidates, is in the
Reconciliation section at the end of this report (added after WP4).

## WP4 — Canonical strategy definition: summary

Full detail in `ALPHA_CANONICAL_STRATEGY_REGISTER.md`, `ALPHA_BARRIER_PROVENANCE_REPORT.md`, and
`ALPHA_SEPTEMBER_BACKTEST_REVIEW.md`. Headlines:

- **The four configurations (A1 V1 observer, A2 V2 observer, A3 `live_scanner.py`, A4 pre-9/23
  `streaming_scanner.py`) are registered in full** — exact commits, formulas, weights, cadence, dedup,
  entry/ATR/stop-target construction, horizon, and outcome methodology for each.
- **Barrier distance provenance, fully resolved**: the identical within-pair stop/target distances
  (USDJPY 57 pips, EURUSD 37, USDCHF 92, NZDUSD 159) are exactly `10 × get_spread(pair)` — the spread
  floor binding on all 14 signals, with ATR (confirmed to be computed correctly and varying meaningfully)
  completely overridden once the floor binds. Not cached ATR, not a fixed input, not rounding.
- **A real correction found while building the register, not during a dedicated audit**: `live_scanner.py`
  defines its own local `ALPHA=1.0`, shadowing `combiner.py`'s 0.6 default. Phase 0A's speculation about
  a real alpha difference between the observers and `live_scanner.py` does not hold.
- **This in turn overturned WP1's own attribution**: the 14 signals were generated by `live_scanner.py`
  (A3), not the research observers (A1/A2) as WP1 concluded — the alpha/pestle signature cannot tell them
  apart once A3's own constant is read correctly; direct file-provenance evidence (`signals_log/` vs.
  `decisions_log.jsonl`) settles it. Flagged as an explicit erratum in `ALPHA_PHASE0A_SCORING_PROVENANCE.md`
  rather than silently edited.
- **September 23 backtest**: no backtest script survives; only the summary result
  (n=75, cost-adjusted win_rate=0.56, avg_r=+0.026) is documented, in commit messages and a module
  docstring. Dataset period, parameter grid, and validation methodology are not recoverable. Three
  variables changed in the same deploy (timeframe, pair universe, PESTLE blend) — the result cannot be
  attributed to PESTLE specifically.

## Reconciliation against Phase 0A — invalidated findings, explicitly

| Phase 0A claim | Status | Correction |
|---|---|---|
| Pre-entry ATR/trend/momentum/regime figures for all 14 signals | **Invalidated (WP1)** | Recomputed in `ALPHA_CORRECTED_MARKET_REGIMES.csv`; 2/14 trend-direction flips |
| "The 2 unresolved USDJPY signals were counter-trend" | **Invalidated (WP1)** | Both are actually trend-aligned once the look-ahead bar is removed |
| 8 signals confidently "reached neither barrier" | **Invalidated (WP2)** | Reclassified `incomplete_evidence` — real S5 data gaps existed; confidence was not earned from raw bar counts |
| signal_2's independent replay "did not reproduce" production's target outcome, cause unresolved | **Root cause now established (WP3)** | A precise 6m13s boundary leak in production's M30 outcome scorer, not a data revision or extraction error |
| Relative-barrier-distance-vs-ATR explains NZDUSD's unresolved rate (Phase 0A's own WP3 narrative) | **Reframed, not reversed (WP4)** | The numerator is the spread floor, not an ATR-scaled quantity — the practical effect (wide absolute barrier, hard to reach) stands, but the proposed *mechanism* (ATR-relative R:R design) does not |
| The 14 signals were generated by the V1/V2 research observers | **Invalidated (WP4)** | Generated by `live_scanner.py` (A3) — confirmed via file provenance, not the alpha/pestle signature, which cannot distinguish A1/A2 from A3 |
| A real alpha difference exists between the observers (1.0) and `live_scanner.py` (0.6) | **Invalidated (WP4)** | `live_scanner.py` defines its own local `ALPHA=1.0`; all three configurations are identical on this dimension |

**Everything in this table was corrected by building and testing real code against real data, not by
re-reading documents more carefully** — each correction has a reproducible script and, where applicable,
a regression test.