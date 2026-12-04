# Project Alpha — Phase 2, WP11: Frozen Research Protocol

**This protocol is frozen before any strategy comparison is executed. The designated untouched
evaluation period is not inspected for strategy selection — not descriptively, not for any purpose —
before or after this document is written.**

## Resolving the chronological split issue in the Phase 1 protocol

Phase 1's `ALPHA_RESEARCH_PROTOCOL.md` specified development/validation/untouched periods conceptually
but did not commit to dates. Doing so now exposes the real problem: the 5-year dataset spans
approximately 2021-12-05 to 2026-12-04, and the **most recent ~3 months of that span (2026-09-05 through
2026-12-03) is exactly the window already examined** — the 14-signal sample and the 90-day pilot, both
read, analyzed, and used to motivate hypotheses in Phase 0A/0B/Phase 1. A naive chronological split that
puts the "test" period at the end of the available data — the usual convention — would therefore
designate an **already-contaminated** window as the untouched test period. That is the issue, and it
must not happen.

**Resolution: the untouched test period is not a historical slice at all.** Any historical slice up to
"now" (2026-12-04) carries residual risk of having been glanced at during this extensive exploratory
work, even unintentionally. The only period that can be *certain* to be untouched is data that does not
exist yet — collected prospectively, after every decision in this protocol is frozen. Historical data is
used for development and validation only; a genuine out-of-sample claim requires a prospective holdout.

## Specified windows

| Period | Date range | Purpose | Contamination status |
|---|---|---|---|
| Development | 2021-12-05 → 2024-12-04 (≈3 years) | Hypothesis formation, bug-fixing, feature work | Not examined for this purpose yet; available for free use |
| Validation | 2024-12-05 → 2026-06-04 (≈18 months) | Model/variant selection decisions | May be examined multiple times during selection; not a final-performance claim |
| Embargo (unused) | 2026-06-05 → 2026-09-04 (3 months) | Deliberate buffer — not used for anything | Exists specifically to separate validation from the known-contaminated window below |
| **Known contaminated — excluded from any untouched claim** | 2026-09-05 → 2026-12-04 | The 14-signal sample and 90-day pilot | **Already examined; permanently disqualified as a test period, for this or any future study** |
| **Untouched test (prospective)** | 2026-12-05 onward, collected forward from this protocol's freeze date | The only period eligible for a genuine out-of-sample performance claim | Not yet collected; cannot have been examined |

The embargo period's width (3 months) comfortably exceeds any single trade's maximum holding period
(`MAX_LOOKAHEAD_HOURS=30`, i.e., 30 hours) many times over — it is sized generously, not to the minimum
defensible width, specifically because the thing it is protecting against (the known-contaminated window
immediately following it) is unusually high-risk.

## Warm-up requirements

The canonical strategy's own `compute_decision()` requires ≥60 bars before producing any score (its own
guard: `if len(h4_mid) < 60: return None`). The first 60 H4 bars of the development period (≈10 days) are
therefore warm-up only — no signal is generated or counted from them, consistent with the canonical
implementation's own behavior, not a new requirement invented for this protocol.

## Overlapping-label purging and embargo

Per Lopez de Prado-style purging: any trade whose entry-to-resolution window (up to 30 hours) straddles
a period boundary (development/validation or validation/embargo) is purged from **both** adjacent
periods, not assigned to either — its outcome label depends on price action that falls partly in each
period, which would leak information across the boundary if retained on one side. This applies at both
the development→validation and validation→embargo boundaries.

## Primary performance metrics and uncertainty intervals

- **Primary**: total R, expectancy (mean R per trade), profit factor, directional accuracy (Control C).
- **Uncertainty**: block-bootstrap confidence intervals (resampling by calendar day, not by trade — see
  correlation-aware methodology below), not naive i.i.d. standard errors, which would understate
  uncertainty given correlated concurrent signals.
- **Secondary**: maximum drawdown, holding-duration distribution, cost sensitivity across the real
  observed spread distribution (`ALPHA_HISTORICAL_SPREAD_DISTRIBUTIONS.csv`'s percentile bands, not the
  static snapshot).

## Correlation-aware effective sample methodology

Trades are clustered by calendar date (UTC) across all 7 pairs — concurrent signals on correlated pairs
(shared base/quote currency) on the same day are one cluster, not N independent observations. Effective
sample size is the number of *clusters*, not the number of trades; the previously proposed minimum of
**500 out-of-sample trades** is retained as the nominal target, but the qualification decision (see
below) must also separately check the clustered effective sample size, which will be materially smaller
than 500 and is the more conservative, more honest figure.

## Retained thresholds (explicitly carried forward, not re-derived)

- **Minimum effective sample: 500 out-of-sample trades**, per the standing instruction, unless
  management explicitly approves an alternative — not loosened here.
- **Provisional cost-adjusted profit-factor qualification threshold: 1.30**, alongside positive robust
  expectancy (robust = stable under the parameter-sensitivity and bootstrap checks below, not a single
  point estimate) — retained as-is.

## Cost, slippage, entry-delay, and execution assumptions — frozen before any result is viewed

- **Entry**: WP2A's `executable_entry_estimate()` convention — first eligible candle's real open price on
  the correct entry side, within `MAX_ENTRY_DELAY_SECONDS=60` of the signal timestamp; `missed_entry` if
  none exists, excluded from performance (reported separately as a miss rate, not as a loss or a win).
- **Exit/barrier evaluation**: starts from the simulated entry timestamp (WP2A point 7), chronological
  first-barrier ordering (WP2A point 3/10), same-candle ambiguity reported as indeterminate, not folded
  into a determined outcome (WP2A point 4).
- **Cost**: the real historical spread distribution established in WP5A, reported across at minimum the
  median/p75/p90/p95 bands — never the single static snapshot, and never (per the explicit instruction
  carried into WP14) the 5-day recent sample mistaken for 5-year verified execution evidence. The 5-year
  dataset's own spread/bid-ask evidence (acquired in WP10, S5 where targeted) is the correct basis once
  available; where it is not yet available for a given period, this must be stated as a limitation, not
  silently substituted.
- **Slippage**: the indicative-vs-executable difference already computed by WP2A's entry simulation is
  the slippage estimate; no additional slippage term is layered on top of it (double-counting risk,
  flagged explicitly per WP14's own instruction).

## Benchmark and comparison methodology — frozen

- **Primary benchmark**: Hypothesis E (direction-matched random entry, seeded and reproducible,
  matched to the same direction distribution and timing constraints as the canonical signals under
  test) — isolates whether any measured edge is just favorable drift during the test window.
- **Secondary benchmark**: Hypothesis D (simple trend-following) — establishes whether the canonical
  strategy's complexity earns its keep over the simplest reasonable alternative.
- **Primary measurement**: Control B (corrected chronological measurement). Control A (legacy
  reproduction, preserving its known defects) is retained for diagnostic comparison only — a performance
  claim is never made on Control A alone.
- **Multiple-testing correction**: pre-registered here as a requirement (per Phase 1's protocol); the
  specific correction method is deferred until the actual number of primary comparisons in a given study
  is known, but no single comparison's significance is reported uncorrected once more than one primary
  comparison exists.

## Explicit non-goals

No strategy variant is selected, backtested against the untouched period, or optimised in this
document. This protocol specifies what a later, separately authorised comparison would do.