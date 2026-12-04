# Project Alpha — Phase 1, WP8: Research Protocol

**This protocol is proposed for subsequent, separately authorised research phases. Nothing here is
executed, backtested, or used to select a strategy in this phase.**

## The 14 signals and the 90-day pilot are development evidence, not untouched validation

Both have already been read, analyzed, and used to motivate hypotheses and controls in this project
(`ALPHA_RESEARCH_HYPOTHESES.md`, `ALPHA_HISTORICAL_CONTROL_SPECIFICATION.md`). Any later study that
evaluates a strategy variant against this same data is not performing out-of-sample validation — it is
re-examining development evidence. A genuine untouched test period must be data no one has looked at for
this purpose yet, specified and frozen *before* any variant is run against it.

## Chronological periods

Three non-overlapping, chronologically ordered periods, specified before any backtest runs:

1. **Development** — includes the 14-signal sample and the 90-day pilot window (2026-09-05 onward,
   already examined). Used for hypothesis formation, feature/control specification, and bug-fixing —
   never for a final performance claim.
2. **Validation** — a period immediately following development, used for model/parameter selection
   decisions (e.g., choosing between hypothesis variants). May be looked at multiple times during
   selection; results from it are not a claim of out-of-sample performance.
3. **Untouched test** — a period specified in advance and not examined, even descriptively, until a
   single, final run after every other decision is frozen. Violating this (peeking, rerunning after
   seeing results, adjusting anything) invalidates it as a test period.

## Walk-forward evaluation

Given FX regime non-stationarity (and this project's own finding that the strategy's configuration
itself changed materially on 2026-09-23), a single static train/test split is not appropriate. Walk-
forward structure: repeatedly extend the development window forward in time, re-evaluating (not
re-optimising) the frozen configuration on each successive out-of-sample slice, never sliding the test
window backward or cherry-picking which slice to report.

## Overlapping trades and correlated signals

Multiple concurrent signals on correlated pairs (e.g., EURUSD and GBPUSD moving together on a USD
driver) are not independent observations for statistical purposes. The protocol must either (a) cluster
standard errors / use a block-bootstrap by date rather than treating each trade as i.i.d., or (b) cap
concurrent correlated exposure explicitly and report both gross (all signals) and net (deduplicated
correlated-cluster) performance. Given at this phase's scope only 7 majors are in-strategy and several
already share base/quote currencies, correlation treatment is not optional.

## Transaction cost modelling

Per `ALPHA_STATIC_VS_OBSERVED_SPREAD_ANALYSIS.md`, the current static spread assumption is 2.3x–10.6x
the real observed median and exceeds the 99th percentile for 6 of 7 pairs — any cost model inherited
from the current configuration without adjustment will materially misstate real trading cost. A future
backtest should use the historical spread *distribution* established in this phase (or an updated,
similarly-sourced one), not a single static value, and should report sensitivity across at least the
median/p75/p90/p95 bands rather than one point estimate.

## Execution assumptions

Per Control B / WP2A: entry should be simulated at the executable price (first eligible candle's open on
the correct entry side, within a bounded maximum delay) with explicit missed-entry handling, never the
indicative signal price. Barrier evaluation starts from that simulated entry timestamp. Same-candle
stop/target ambiguity must be reported as indeterminate, not silently resolved to a chosen convention,
in any final performance claim (a conservative convention may still be *simulated* for Control A/B
comparison purposes, but the ambiguous trades should also be reportable as excluded/bounded).

## Benchmark construction

Hypotheses D (trend-following) and E (direction-matched random entry) in `ALPHA_RESEARCH_HYPOTHESES.md`
serve this role; E in particular controls for the possibility that any measured edge is just "the test
period trended and any same-direction entry would have worked."

## Multiple-testing controls

Seven hypotheses (A–G) plus three controls (A/B/C) plus a walk-forward structure multiplies the number
of comparisons made against the same underlying data considerably. A later phase must pre-register which
comparisons are primary (decided before seeing results) versus exploratory, and apply a correction (e.g.,
Benjamini-Hochberg or a Bonferroni-style adjustment sized to the actual number of primary comparisons) 
before reporting any single comparison's significance. Reporting the single best-performing
hypothesis/parameter combination out of many tried, without this correction, is the single most likely
way this research could produce a false positive.

## Parameter sensitivity

Any parameter introduced by a hypothesis (e.g., F's regime-filter threshold, G's volatility-adjusted exit
width) must be reported across a *range*, not a single chosen value, with the range itself specified
before seeing results on the test period. A result that only holds for one specific parameter value and
degrades sharply nearby is a strong signal of overfitting to the development/validation data.

## Regime analysis

Per the barrier-provenance and spread-provenance findings, performance should be reported separately by
at least: (a) the pre-/post-2026-09-23 strategy-configuration boundary (WP1B) — these are genuinely
different strategies, not a continuous series; (b) the relative-barrier-distance/volatility regime found
in WP3/WP4 (a pair whose current spread-floor-derived barrier is many ATR-multiples wide behaves
differently from one where it is close to 1–2 ATR); (c) trading session, using the existing session
classification already in `measurement.py`.

## Minimum effective sample requirements

Given the correlated-signal and multiple-testing issues above, a nominal trade count is not sufficient —
the *effective* sample size (after correlation clustering) is what should be checked against any stated
minimum before a result is treated as informative. No specific minimum is fixed here; it should be
derived from the actual clustering structure observed once a real backtest is run, not guessed in
advance.

## Reproducibility

Every control/hypothesis run must record: exact code commit, exact data manifest (per WP6's content-
fingerprinted, versioned Parquet storage), exact parameter values, and exact period boundaries — the
same discipline already applied throughout Phase 0A/0B/Phase 1's own deliverables (SHA-256 manifests,
reproducible commands in every report).

## Prospective validation criteria

Before any hypothesis variant is considered for even a discussion of production use, it must have: (1)
survived the untouched test period exactly once, without re-running after seeing the result; (2) passed
the multiple-testing-corrected significance threshold set in advance; (3) shown parameter-sensitivity
stability (not a knife-edge result); (4) been evaluated under Control B's corrected measurement, not
Control A's known-flawed legacy scorer; (5) reported cost sensitivity across the real spread distribution,
not the static snapshot alone. This is a gate, not a target to work backward from.