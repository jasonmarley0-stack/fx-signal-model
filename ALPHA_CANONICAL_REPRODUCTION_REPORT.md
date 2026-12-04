# Project Alpha — Phase 2, WP12: Canonical Strategy Reproduction

**Canonical reproduction is cleanly established. No blocker — proceeding to WP13/WP14 is warranted.**

## What was reproduced

`alpha_phase0a/canonical_reproduction.py` applies the exact canonical source — `technical_score()` with
its `DEFAULT_WEIGHTS` (`src/strategies/composite.py`), `combine_signal()` with A3's own local
`ALPHA=1.0` and `pestle_score=0.0` (confirmed in `ALPHA_CANONICAL_STRATEGY_REGISTER.md`), the static
spread floor (`src/spreads.py`, unmodified), and A3's own direction-change-only duplicate suppression —
bar-by-bar across the real, acquired 5-year H4 history for all 7 majors (WP10).

**This is explicitly a reproduction of today's deployed strategy applied to historical data, not a claim
that this configuration ran five years ago.** A3 was deployed 2026-09-23; the reproduction is a
counterfactual ("what would this exact configuration have produced, had it existed, on this historical
data") used to generate a large, otherwise-unavailable historical signal series for the controls that
follow.

## One necessary, explicitly flagged substitution

A3's real entry price comes from `fetch_current_price()` — a live tick at the moment `live_scanner.py`
actually polled, which can be up to ~30 minutes after the deciding H4 bar's own close (the scanner's own
poll cadence). No historical tick-by-tick series exists for arbitrary past moments at the granularity
acquired. The reproduction uses the deciding bar's own close price instead, and never silently treats
this as equivalent to the real fill mechanism.

**No historical PESTLE evidence was fabricated** — `pestle_score=0.0` is exactly what A3 actually used,
confirmed in WP1, not a historical gap papered over.

## Parity against the 14 known real signals — 14/14 exact

`alpha_phase0a/wp12_parity_check.py` matches each of the 14 real signals to the H4 bar that was actually
the latest *closed* bar at the real signal's exact timestamp (OANDA's H4 index is bar-open time, so this
requires `open + 4h <= real_timestamp`, not the nearest row by eye), then compares the reproduction's
decision for that exact bar against the real signal.

| Metric | Result |
|---|---|
| Direction match | **14/14** |
| Combined score match (exact) | **14/14** |
| Entry price delta | 0.00003 to 0.097 (USDJPY), consistently small, fully explained below |

**Direction and combined score — the two fields that actually determine whether and which signal fires —
match exactly for every one of the 14 real signals**, confirming `technical_score()`/`combine_signal()`
are being driven by the correct historical bar in every case. The small entry-price deltas are fully
explained by the flagged substitution above (H4 close vs. a live tick fetched up to ~30 minutes later);
no other discrepancy source was found. Full detail: `ALPHA_SIGNAL_PARITY_RESULTS.csv`.

## No material, unexplained discrepancy found

Per the explicit instruction ("do not proceed to performance interpretation if material reproduction
discrepancies remain unexplained") — there is no unexplained discrepancy in direction, score, or
eligibility. The only discrepancy (entry price) is both material-enough-to-report and fully, specifically
explained, not glossed over. Proceeding to WP13/WP14 is therefore warranted.

## Resulting historical signal series

3,792 fired (direction-change) signals across 2021-12-04 → 2026-12-04, all 7 pairs — comfortably above
the 500-trade minimum effective-sample target even before correlation clustering. Per WP11's frozen
protocol, WP13's controls run on the **authorised development evidence only**: 3,442 of these signals
fall within the Development+Validation window (2021-12-05 → 2026-06-04); the remaining 350 fall in the
embargo or known-contaminated window and are excluded from the controls, not used for any performance
claim in this phase.

## Reproduction

```
python3 alpha_phase0a/canonical_reproduction.py --start 2021-12-04 --end 2026-12-04 \
  --out alpha_phase0a/output_wp12/reproduced_signals.csv
python3 alpha_phase0a/wp12_parity_check.py
```