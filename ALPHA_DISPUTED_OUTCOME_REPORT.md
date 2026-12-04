# Project Alpha — Phase 0B, WP3: Disputed USDJPY Outcome (signal_2.json)

**Root cause established with direct, reproducible evidence. The original production outcome is not
altered — `performance.json` is untouched.**

## Signal

2026-11-30T10:00:27.526825Z, USDJPY, long, entry 159.758, stop 159.188, target 160.328. Production
records `outcome=target, exit_price=160.328, r_multiple=1.0`. Phase 0A's independent S5 bid/ask replay
found a maximum mid-price high of 160.292 within the window — 0.036 short of target — and flagged this
as an unreproduced discrepancy rather than forcing agreement.

## Method

Reran production's **own, unmodified** `score_trade_outcome()` and `fetch_oanda_candles()` (confirmed
byte-identical to the real deployed copies on the droplet via MD5, not a reconstruction) against fresh
live OANDA data, per WP3's explicit instruction to reproduce the exact historical implementation rather
than reimplement it.

## Findings

**1. Production's outcome is exactly reproducible against fresh M30 data — it is not stale, cached, or
subsequently altered.** Rerunning `score_trade_outcome(signal)` today returns the identical
`{"outcome": "target", "exit_price": 160.328, "r_multiple": 1.0}`. The genuine M30 mid-price bar is:

```
2026-12-01 16:00:00+00:00  open=160.272  high=160.383  low=160.261  close=160.349
```

`160.383 >= 160.328` — production's check is doing exactly what its code says, against real data.

**2. The window boundary is `2026-11-30T10:00:27.526825Z + 30h = 2026-12-01T16:00:27.526825Z`** (exact,
from `MAX_LOOKAHEAD_HOURS=30`). The M30 bar that triggers the target hit **opens at 16:00:00 — 27 seconds
before the deadline — but closes at 16:30:00, 29 minutes 33 seconds after it.** `score_trade_outcome()`
checks this bar's `high` against target with no finer-grained check of *when within the bar* that high
occurred relative to the deadline.

**3. Root cause, pinpointed to the second.** A narrow S5 mid-price fetch for exactly this 30-minute bar
shows price crossing target at **2026-12-01T16:06:40Z** — the first 5-second bar with `high >= 160.328`.
That is **6 minutes 13 seconds after** the true 30-hour deadline (16:00:27). At 16:00:25 (2 seconds before
the deadline), the S5 mid high was only 160.292 — matching Phase 0A's independent finding almost exactly.
Production's M30 granularity credits the *entire* 30-minute bar as "within the lookahead window" once its
open qualifies, including the ~29.5 minutes of that bar that fall after the deadline — and the genuine
touch happened inside exactly that extra margin.

**This is the root cause: a boundary-handling defect in production's own M30-granularity outcome check,
not a data revision, not a provider inconsistency, and not an error in Phase 0A's extraction.** Phase 0A's
S5-based check was, in fact, more correct on this specific boundary than production's own M30 check —
it correctly stopped observing at the true deadline and found (accurately) that target had not yet been
reached at that instant.

## Specific investigation points

- **Entry timestamp rounding**: not implicated — `start` is used exactly as stored, to the microsecond.
- **Candle inclusion rules**: implicated and is the root cause — M30 bucket inclusion is by bar *open*,
  with no check on the bar's close relative to the deadline.
- **Lookahead window boundaries**: confirmed exactly 30h from `logged_at`, per `MAX_LOOKAHEAD_HOURS=30`.
- **Partial candles**: the triggering bar is "complete" (fully closed by now) but only ~1.5% of its span
  (27s of 1800s) falls inside the intended window — it is used as if wholly inside.
- **Target selection from `take_profit_range`**: confirmed correct — `tp_hi=160.328` for a long, matching
  Phase 0A's own figure exactly.
- **Historical scoring code**: confirmed unmodified (MD5-identical to the deployed droplet copies).
- **Price-source differences**: not the cause — M30 and S5 mid both come from the same OANDA practice
  feed; the discrepancy is purely a granularity/boundary effect, not a source disagreement.
- **Whether production evaluated prices outside its intended observation horizon**: **yes, confirmed** —
  by up to 29m33s for this signal, and by exactly 6m13s for the specific touch that determined the outcome.
- **Whether the stored outcome was subsequently updated**: no evidence of this; the outcome reproduces
  identically on a fresh rerun, so there is nothing to attribute to a later revision — the boundary defect
  alone fully explains the figure.

## Scope of the finding

This defect is structural to `score_trade_outcome()`'s M30-bucket approach and is **not specific to this
one signal** — any signal whose 30-hour deadline falls partway through an M30 bar is subject to the same
up-to-29m33s boundary leak. WP4's canonical strategy register should record this as a property of the
"outcome methodology" for every configuration that reuses this scorer. It was out of scope for this phase
to audit all 1,461 historical `performance.json` records for this effect; WP2's `measurement.py` module
(`boundary_safe_bars`) implements the conservative fix (exclude any bar whose close exceeds the deadline)
for future research use.

## Reproduction

```
# On the droplet (needs OANDA credentials); reuses performance_scorer.py and src/data/oanda.py unmodified
python3 alpha_phase0a/wp3_disputed_signal2.py
```