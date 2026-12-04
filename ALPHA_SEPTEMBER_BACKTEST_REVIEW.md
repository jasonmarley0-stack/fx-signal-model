# Project Alpha — Phase 0B, WP4: Review of the September 23 Backtest

## What survives, and what does not

**No backtest script survives in the repository for the specific "cost-aware grid search" that produced
the n=75 figures.** `src/backtest.py` (the only general-purpose backtester in the repo) has been
unchanged since the initial commit (`bf1ad0b`) — it uses Dukascopy OHLC data, has no cost/spread
modeling at all (its own docstring: "Simple vectorised backtester... This is a simplification for a
first-pass sanity check, not the final execution model"), and cannot be the tool that produced a
"cost-adjusted win_rate" figure. `NEXT_STEPS.md`, the file every relevant commit message cites, is dated
2026-08-26 — three weeks **before** the backtest it's cited for, so it cannot contain that backtest's
own write-up either. Searching the full repository found no other candidate script.

**What does survive** is the result, quoted consistently across two independent sources: commit
`b689ed8`'s message ("n=75 backtested: cost-adjusted win_rate=0.56, avg_r=+0.026 — the first
configuration in this project to survive real transaction costs") and `live_scanner.py`'s own module
docstring ("baseline did: n=75, cost-adjusted win_rate=0.56, avg_r=+0.026... tech-only (alpha=1.0, no
PESTLE) — that's what was actually backtested").

## Dataset

**Not recoverable.** Neither source states the historical period, instrument set actually tested, or
bar count underlying "n=75" (75 trades, not necessarily 75 bars — the distinction matters for sample-size
assessment and is itself ambiguous here). No data file, cache, or script artifact tying this figure to a
specific date range was found.

## Cost assumptions

**Partially recoverable by inference, not directly documented.** The commit explicitly frames this as
testing "the spread-floored stop from combiner.py (2026-09-13)" — i.e., the cost model almost certainly
used exactly `src/spreads.py`'s static spread snapshot (dated 2026-09-11, per its own docstring) and
`MIN_RISK_SPREAD_MULTIPLE=10`, since that mechanism is what got shipped as a direct consequence of this
backtest. This is a reasoned inference from what the backtest's own result was used to justify, not a
directly observed cost-model specification.

## Parameter selection process

**Not recoverable in detail.** `live_scanner.py`'s docstring states "the reweighted variant did NOT hold
up on majors+H4; baseline did" — confirming at least two weight configurations were compared (the
`strategies.composite` defaults vs. some "reweighted variant," unspecified) before baseline was chosen.
No grid, parameter range, or selection criterion beyond "cost-adjusted win_rate/avg_r" survives.

## Validation methodology

**Not recoverable.** No evidence of a train/test split, walk-forward structure, or out-of-sample holdout
for this specific n=75 result. This phase's own research protocol work (Phase 1, not yet started) is
motivated in part by this exact gap.

## Caution: do not attribute the outcome to PESTLE alone

**Three variables changed simultaneously in the single commit (`b689ed8`) this backtest justified**:

1. Bar timeframe: M30 (tick-driven) → H4 (periodic poll).
2. Pair universe: 28-pair cross matrix → 7 majors.
3. Scoring: real PESTLE blend (default alpha=0.6) → tech-only (alpha=1.0).

The n=75 result establishes that *this specific combination* survived realistic costs where the prior
configuration did not. **It does not establish which of the three changes (or their interaction) was
responsible**, and in particular does not establish that PESTLE itself was a negative contributor — the
28-pair-to-majors change alone was independently justified in the same commit message on pure
spread/risk-ratio grounds ("structurally cost-unviable regardless of signal quality... checked against
822 real live-fired signals"), a reason that has nothing to do with PESTLE. Any future research comparing
hypothesis B (original 60/40 PESTLE blend) against A (current tech-only) must hold timeframe and pair
universe constant to isolate PESTLE's actual effect — exactly as `ALPHA_RESEARCH_HYPOTHESES.md`'s
hypothesis B already frames it, now with this caveat made explicit rather than assumed.