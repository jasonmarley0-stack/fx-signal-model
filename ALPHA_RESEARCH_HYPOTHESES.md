# Project Alpha — Phase 0A, WP4: Research Hypotheses

**This document defines testable hypotheses for a larger out-of-sample study. It does not select,
recommend, or optimise a winning configuration from the 14-signal sample — that sample is far too small
and was specifically excluded from any selection decision, per the authorization.**

## Grounding: what the 14-signal forensics actually showed (WP3)

Context for why these specific hypotheses are worth testing, not conclusions about which will win:

- All 6 USDJPY signals that reached a barrier were trend-aligned (long against an "up" pre-entry trend),
  but the single stop-loss casualty had the *strongest* trend reading of the entire batch (5.32 ATR
  units) — trend alignment did not predict the outcome in this small sample.
- The 2 unresolved (neither-barrier) USDJPY signals were counter-trend and nearly flat (trend strength
  0.007–0.17 ATR units) — weak/counter-trend entries went nowhere rather than losing outright.
- All 8 unresolved signals across all pairs had ample post-entry observation (4,230–18,027 S5 bars) and
  modest MFE/MAE (mostly well under 1R) — genuinely reached neither barrier, not a data-coverage gap.
- Relative barrier distance varies enormously by pair under the current fixed R:R construction: ~1.6–3.0
  ATR for USDJPY/EURUSD vs. ~9.7–10.8 ATR for NZDUSD. All 3 NZDUSD signals are unresolved; a barrier that
  far away is structurally unlikely to be reached inside a 30-hour window regardless of signal quality.
  This motivates hypothesis F below more than it validates any particular fix.
- Independent S5 bid/ask replay corroborated 5 of 6 production-resolved outcomes exactly; one (a USDJPY
  target call) did not reproduce against independently-fetched data (see
  `ALPHA_HISTORICAL_EXTRACTION_REPORT.md` / `ALPHA_RECENT_TRADE_FORENSICS.csv`,
  `production_outcome_corroborated=False`). This is a measurement-provenance caveat for any study that
  trusts `performance.json`'s own outcome field at face value — an out-of-sample study should
  independently re-score outcomes rather than inherit this field uncritically.

## Hypotheses

**A. Existing deployed technical-only strategy — canonical control.**
`live_scanner.py`'s current configuration (H4 bars, 7 majors, `alpha=1.0`/no PESTLE, spread-floored stop,
validated by the 2026-09-23 n=75 backtest). This is the baseline every other hypothesis is compared
against, not a strategy we are trying to beat by construction.

**B. Original 60/40 technical and PESTLE strategy.**
The pre-2026-09-23 `streaming_scanner.py` configuration: default `combine_signal()` weighting
(`alpha=0.6`), real PESTLE evidence from the Signal Engine, M30 bars, full 28-pair cross matrix. Testable
question: did the cost-aware backtest that justified retiring this configuration (WP1B) generalize, or was
the 28-pair/M30 combination the real cost driver rather than PESTLE itself? This hypothesis isolates that
by keeping the PESTLE blend but could be tested at the majors-only, H4 scope too, as a sub-variant.

**C. Technical strategy with PESTLE as a directional filter (not a weighted contribution).**
Technical score drives entry/sizing as in A; PESTLE only vetoes or confirms direction (e.g., no trade if
PESTLE disagrees beyond some threshold, no blending otherwise). Tests whether PESTLE carries directional
information even if its magnitude isn't reliable enough to blend numerically — a different claim than B.

**D. Simple trend-following benchmark.**
A deliberately naive baseline (e.g., moving-average crossover or N-bar breakout, no PESTLE, no
discretionary thresholds) — establishes whether the existing technical score composite earns its
complexity over the simplest possible trend-following rule.

**E. Direction-matched random-entry benchmark.**
Same direction distribution as whichever strategy is being compared (to control for any underlying
directional drift in the test period), but random entry timing. Distinguishes "the signal has real
timing value" from "price just trended during the test window and any same-direction entry would have
worked."

**F. Technical-only strategy with objectively defined market regime filters.**
Motivated directly by the barrier-distance/volatility finding above: a pre-entry rule (e.g., a minimum or
maximum ATR percentile, or a minimum trend-strength threshold) gating entries, with the filter's
definition fixed *before* looking at outcomes — never fit to this 14-signal sample. Tests whether
regime-aware entry timing reduces the "went nowhere" unresolved-rate seen in this phase's forensics.

**G. Technical-only strategy with alternative volatility-adjusted exit management.**
Motivated by the same finding from a different angle: instead of (or in addition to) filtering entries,
make stop/target distance pair-aware in a way that normalizes relative barrier distance across pairs
(so NZDUSD and USDJPY aren't structurally several times less/more likely to resolve inside the same
horizon purely from ATR-scale differences unrelated to signal quality).

## Explicit non-goals

- No hypothesis above is declared the expected winner.
- No parameter in F or G is tuned from this phase's 14 signals or their outcomes — they are stated as
  testable constructs, to be specified and frozen before a larger out-of-sample backtest, not fit now.
- This document does not authorise building, backtesting, or deploying any of A–G. It defines what a
  later, explicitly authorised research phase would compare.