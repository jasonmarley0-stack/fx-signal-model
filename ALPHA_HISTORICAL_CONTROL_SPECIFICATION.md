# Project Alpha — Phase 1, WP8: Historical Control Specification

**These three controls are specified here, not optimised, selected, or backtested in this phase.** They
define what a later, separately authorised research phase would compare.

## CONTROL A — Legacy reproduction

Reproduces the original deployed signal generation exactly as it ran: the canonical strategy's own
`technical_score()`/`combine_signal()` call (A1/A2/A3's shared `alpha=1.0, pestle_score=0.0` — see
`ALPHA_CANONICAL_STRATEGY_REGISTER.md`), the static spread-floor assumption (`src/spreads.py`'s
2026-09-11 snapshot, unmodified), the same barrier construction, and `performance_scorer.py`'s own
legacy M30-bucket outcome scorer — **including its WP3-confirmed boundary defect** (a touch within the
final bucket can be credited up to ~29m33s after the true deadline). Control A is the baseline every
other control is compared against, including its known flaws, deliberately: it answers "what did the
deployed system actually report," not "what is the best achievable measurement."

## CONTROL B — Corrected measurement

Identical signal generation and identical barriers to Control A — same technical score, same static
spread floor, same stop/target levels. The only change is the outcome measurement layer: WP2/WP2A's
`measurement.py` (chronological first-barrier ordering, boundary-safe entry/deadline handling, gap-aware
window classification distinguishing pending/incomplete/closure/indeterminate/resolved, same-candle
ambiguity as its own state, simulated-entry-timestamp barrier evaluation, breach-bar excursion bounds).
Control B isolates **how much of any later measured performance difference is a measurement artifact
versus a genuine strategy difference** — the central purpose WP2A's own hardening work was for.

## CONTROL C — Directional prediction

Measures signal effectiveness at predefined fixed horizons (the existing 1/4/8/12/24/30-hour set used
throughout this project), entirely independent of stop/target construction. This isolates **directional
predictive skill** from **trade-management mechanics** — a technical score could be directionally
accurate while the current fixed R:R/spread-floor construction manages the resulting trade poorly, or
vice versa; Controls A and B cannot separate those two questions because both are anchored to the barrier
construction. Control C is the only one of the three that is not.

## Why these three, specifically

The strategic objective (set at the top of this phase's authorization) is to distinguish directional
prediction effectiveness, magnitude of favourable movement, trade-management effectiveness, transaction
cost sensitivity, and statistical robustness. No single control answers all five. A vs. B isolates
measurement-layer effects from everything else. B vs. C isolates trade management from pure direction-
calling. Neither substitutes for the other, and neither is informative without the hypotheses in
`ALPHA_RESEARCH_HYPOTHESES.md` (A–G) layered on top in a later phase — those hypotheses vary the *signal
generation* itself (technical-only vs. PESTLE-blended, regime filters, alternative exits); these controls
vary only the *measurement and framing* applied to whichever signal generation is under test.

## Explicit non-goals

- None of A/B/C has been run as a backtest in this phase.
- No parameter in any control is tuned from the 14-signal sample or the 90-day pilot.
- This specification does not authorise implementing, backtesting, or deploying any control.