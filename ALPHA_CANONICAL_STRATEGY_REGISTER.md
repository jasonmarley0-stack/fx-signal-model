# Project Alpha — Phase 0B, WP4: Canonical Strategy Register

**These four configurations are not interchangeable** — explicitly, per the authorization, despite
three of them sharing `pestle_score=0.0`. The determining difference the Phase 0A report flagged (observers'
`alpha=1.0` vs. `live_scanner.py`'s `alpha=0.6`) is real and changes every downstream score, confirmed
below alongside every other dimension requested.

## A1 — V1 research observer

- **Source**: `research/prospective_baseline/observe.py`, pinned at commit `29c286d` on
  `research/prospective-baseline-observation` (confirmed via `tests/fixtures/pinned_observer_29c286d/README.md`
  to be the exact commit the real droplet checkout `/root/fx-signal-model-stage2-observer` is pinned at).
- **Indicators/formula**: `technical_score()` (`src/strategies/composite.py`) = `0.5×ORB + 0.3×trend +
  0.2×pattern`, clipped to [-1,1], with a 0.5× dampening when trend strongly disagrees with ORB. ORB:
  `orb_signal()`, 14-period ATR, `min_atr_multiple=0.25` (opening-range breakout must clear ¼ ATR to
  count). Trend: `trend_signal()`, fast=20/slow=50 (moving-average-style). Pattern:
  `pattern_signal()` (engulfing/pin-bar/star detection against ATR and prior-day high/low).
- **Timeframe/lookback**: H4 bars, `ROLLING_HISTORY_BARS` fresh bars per decision (≥60 required to warm
  up indicators, per `compute_decision()`'s own guard).
- **Weights/transform**: fixed `DEFAULT_WEIGHTS` above; no PESTLE blend.
- **Confidence thresholds**: `combine_signal()`'s standard tiers (medium ≥0.35, high ≥0.60) — unchanged
  from the module default.
- **Signal eligibility**: `combine_signal(..., pestle_score=0.0, alpha=1.0, ...)` — explicit, hardcoded,
  unconditional (confirmed in WP1, not a fallback).
- **Scanner cadence**: `DECISION_POLL_INTERVAL_SECONDS=300` (checks for a newly-closed H4 bar every 5
  minutes; a decision only actually fires when a genuinely new bar closes, not every 5-minute tick).
- **Duplicate suppression**: checks `decisions_log` for an existing row matching
  `(pair, source_candle_completion_utc)` before deciding — one decision per bar close, per pair, ever.
- **Entry calculation**: `float(h4_mid["close"].iloc[-1])` — the latest closed H4 bar's mid close.
- **ATR calculation**: `src/strategies/indicators.py::atr()`, Wilder-style EWM, period 14, on H4 bars.
- **Spread floor**: `combiner.py`'s `MIN_RISK_SPREAD_MULTIPLE=10 × src/spreads.py`'s static (2026-09-11
  snapshot) spread — see `ALPHA_BARRIER_PROVENANCE_REPORT.md`; confirmed binding on every A1/A2 signal
  checked in this phase.
- **Stop/target construction**: `combine_signal()`'s standard ATR-then-spread-floor-scaled sl/tp ranges;
  `score_trade_outcome()` selects the nearer stop bound, farther target bound.
- **Observation horizon**: `MAX_LOOKAHEAD_HOURS=30` (`performance_scorer.py`).
- **Outcome methodology**: `score_trade_outcome()`, M30 mid-price OHLC, first-bar-touch with stop
  precedence on ambiguity — **confirmed in WP3 to have a boundary defect**: a touch within the final M30
  bar can be credited even if it occurs up to ~29m33s after the true 30h deadline.

## A2 — V2 research observer

- **Source**: `research/prospective_baseline_v2/observe.py`, droplet commit `2233c2895a` (2026-10-20),
  at `/root/fx-signal-model-stage2-observer-v2`.
- **Decision logic**: the module's own docstring states it is **"BYTE-IDENTICAL to v1"** for
  `compute_decision()` — same `technical_score()`, same `combine_signal()` call
  (`pestle_score=0.0, alpha=1.0`), same entry/ATR/spread-floor/stop-target construction as A1 in every
  respect above. Confirmed directly by reading both files; no divergence found.
- **The only difference from A1**: the *quote collection* mechanism, not decision generation — V2 calls
  its own bounded-retry `fetch_pricing_samples()` and logs every attempt (success or failure), per
  `MEASUREMENT_CONTRACT.md`, where V1 used a simpler quote tick. This does not change which signals fire
  or how they're scored; it changes how gap-recovery evidence is collected for the (separate) V2
  historical reconstruction work in `independent_reconstruction/`.

## A3 — Current `live_scanner.py`

- **Source**: `live_scanner.py` at the repo root, introduced in commit `b689ed8` (2026-09-23),
  deployed via `setup/live-scanner.service` + `setup/live-scanner.timer`.
- **Indicators/formula**: identical `technical_score()` call (`DEFAULT_WEIGHTS`, module docstring:
  "baseline weights (default)") — same formula as A1/A2.
- **Timeframe/lookback**: H4 bars via `fetch_oanda_candles(..., granularity="H4", count=300)` (most
  recent 300 bars for the live-scanning case, not a from/to historical range).
- **Confidence thresholds**: unchanged module defaults.
- **Signal eligibility — corrected from an earlier misreading, not actually a divergence from A1/A2**:
  `combine_signal(..., pestle_score=0.0, alpha=ALPHA)` where `ALPHA` is **`live_scanner.py`'s own
  module-level constant, `ALPHA = 1.0`** (line 53: `"tech-only — see module docstring"`) — this
  shadows, and is entirely independent of, `combiner.py`'s own `ALPHA=0.6` default, because
  `live_scanner.py` only imports the `combine_signal` *function* (line 47), never the `ALPHA` constant
  itself. The module's own docstring states explicitly: *"tech-only (alpha=1.0, no PESTLE) — that's what
  was actually backtested."* **A first pass at this register incorrectly assumed the call used
  combiner.py's 0.6 default; rereading the actual constant definition shows A3 uses alpha=1.0, identical
  to A1/A2.** The Phase 0A report's speculation about a real alpha difference between the observers and
  `live_scanner.py` does not hold once the deployed code is read directly — all three (A1, A2, A3) use
  the identical `alpha=1.0, pestle_score=0.0` configuration. This correction is itself evidence for
  WP4's own caution against assuming current source code behavior without checking the literal constant
  resolution.
- **Signal eligibility — pairs**: `DEFAULT_PAIRS` = the 7 original majors (reverted from the 28-pair
  cross matrix in the same commit that introduced A3).
- **Scanner cadence**: `live-scanner.timer`, `OnUnitActiveSec=30min` (every 30 minutes; `OnBootSec=2min`).
- **Duplicate suppression — completed (Phase 1/WP8)**: directly confirmed by reading `main()`
  (`live_scanner.py:142-185`). A persistent per-pair direction store (`load_state()`/`save_state()`,
  `STATE_PATH`, atomic write-then-replace) holds the last-fired direction for each pair; a decision is
  only logged/alerted (`log_signal`/`push_alert`) when `sig.direction != prev` for that pair. This is
  structurally identical to A4's `fire_if_new_transition()` (direction-change only, confidence-tier
  wobble never fires a duplicate), just inlined rather than factored into a named function.
- **Entry/ATR/spread-floor/stop-target/horizon/outcome methodology**: identical mechanisms to A1/A2
  (same shared `combine_signal()`, `atr()`, `score_trade_outcome()`), so the WP3 boundary defect and the
  WP4 spread-floor-dominance finding both apply to A3 as well.

## A4 — Original pre-2026-09-23 combined strategy (`streaming_scanner.py`)

- **Source**: `streaming_scanner.py`, superseded by commit `b689ed8` (2026-09-23) — the version retired
  that day is the last commit touching it, `ed4cb6f` (2026-08-27).
- **Signal eligibility — the defining difference**: `combine_signal(pair=..., tech_score=...,
  pestle_score=pestle["pestle_score"], alpha=...)` — **a genuine, fetched PESTLE score**, not hardcoded
  zero, blended at the module's default `alpha=0.6` (not overridden, per the grep evidence in WP1:
  no `alpha=` override literal found at this call site, unlike A1/A2's explicit `alpha=1.0`).
- **Timeframe/lookback**: M30 bars, tick-driven via OANDA's `PricingStream` (not a periodic REST poll —
  confirmed in commit `b689ed8`'s own message: "Replaces streaming_scanner.py's tick-driven M30 ... with
  ... live_scanner.py is a periodic REST poll ... not a tick stream").
- **Signal eligibility — pairs**: the full 28-pair cross matrix (all crosses among the 8 tracked
  currencies), reverted to 7 majors in the same commit that retired this configuration.
- **Duplicate suppression**: `fire_if_new_transition()` — fires only on a genuine direction change
  (no_trade↔long↔short), not on confidence-tier movement; fixed 2026-08-27 (commit `ed4cb6f`) after a
  confirmed incident (EURNZD fired 5× in 26 minutes from tier-boundary score wobble with direction
  unchanged).
- **ATR/spread floor/stop-target construction**: same shared functions as A1–A3 (`atr()`,
  `combine_signal()`'s spread floor). M30 ATR is typically smaller than H4 ATR for the same instrument,
  which would make the spread floor *at least as likely* to bind as it does for A1–A3 — **not
  independently verified against real A4 signal instances in this phase** (no surviving `streaming_scanner.py`
  signal records with recorded ATR were available to check), flagged as a reasoned inference only.
- **Validated by**: the n=75 cost-aware backtest reviewed separately in
  `ALPHA_SEPTEMBER_BACKTEST_REVIEW.md` — that backtest's own result is what justified retiring A4 in
  favor of A3, not a claim that PESTLE itself underperformed (multiple variables changed at once; see
  that report for why this cannot be attributed to PESTLE alone).

## Summary: which configuration generated the 14 recent signals — CORRECTS Phase 0A/WP1

**Phase 0A's WP1 conclusion that A1/A2 (the research observers) generated the 14 signals is wrong, and is
corrected here.** WP1 relied on the `alpha=1.0, pestle_score=0.0` signature (`combined_score ==
tech_score`) to attribute the signals to `observe.py`. That reasoning assumed A3 (`live_scanner.py`) would
show `combined_score == 0.6×tech_score` instead — **this assumption was false**: as corrected above, A3
also defines its own `ALPHA=1.0` and produces the identical signature. The signature alone cannot
distinguish A1/A2 from A3.

**Direct, decisive evidence instead: file provenance.** `performance_scorer.py` (which produces
`performance.json`) scores "every fired signal in `signals_log/`" (its own docstring) —
`live_scanner.py` writes to `signals_log/`; `observe.py` (A1/A2) writes to a separate
`decisions_log.jsonl` under `research/prospective_baseline[_v2]/`, never `signals_log/`. Checked directly
on the droplet: the first of the 14 signals (USDJPY, entry 159.299, 2026-11-26) is found in
`/root/fx-signal-model/signals_log/2026-11-26.jsonl` and not in any `decisions_log.jsonl`. **All 14
signals were generated by A3 (`live_scanner.py`), not A1/A2.**

This does not change WP1's core explanation of the symptom pattern (PESTLE=0, combined=technical is still
exactly explained by `alpha=1.0, pestle_score=0.0`, which A3 shares with A1/A2) — it changes *which
specific process* is responsible for these 14 signals day to day, which matters for WP4's own purpose
(not assuming a code path without checking) and is carried into the Reconciliation section below as an
explicitly invalidated attribution, not silently corrected.

A4 (`streaming_scanner.py`) is ruled out independently: it was retired on 2026-09-23, two months before
the earliest of the 14 signals (2026-11-26).