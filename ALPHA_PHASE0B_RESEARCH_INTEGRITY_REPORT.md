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