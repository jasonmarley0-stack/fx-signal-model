# Project Alpha — Phase 0B, WP4: Barrier Distance Provenance

## The observation, confirmed exactly

Every one of the 14 signals' stop and target distance from entry is **identical within its pair, to
five decimal places**, and (per `combine_signal()`'s rr=1.5, medium-confidence construction) stop and
target distance are equal to each other too:

| Pair | Observed stop/target distance | ATR range across the 14 signals |
|---|---|---|
| USDJPY | 0.57000 (57 pips) | 0.1805 – 0.3314 (nearly 2x range) |
| EURUSD | 0.00370 (37 pips) | 0.002238 – 0.002343 |
| USDCHF | 0.00920 (92 pips) | 0.002283 – 0.002335 |
| NZDUSD | 0.01590 (159 pips) | 0.001451 – 0.001580 |

The distance is constant **despite ATR varying meaningfully between signals** — ruling out "the distance
just happens to track a stable ATR" as an explanation.

## Root cause: the spread floor is binding on every single one of these 14 signals, not cached ATR

`src/spreads.py`'s `SPREADS` dict (a static snapshot from 2026-09-11, by its own docstring) gives:

```
USDJPY: 0.057000   EURUSD: 0.000370   USDCHF: 0.000920   NZDUSD: 0.001590
```

`combiner.py`'s `MIN_RISK_SPREAD_MULTIPLE = 10`. `10 × get_spread(pair)` reproduces every observed
distance **exactly**: `10×0.057=0.570`, `10×0.00037=0.0037`, `10×0.00092=0.0092`, `10×0.00159=0.0159`.

**Mechanism, traced through `combine_signal()` (`src/combiner.py:93-99`):** the nominal, ATR-based stop
distance is `sl_near = 1.5 × atr_value`. The floor logic computes `min_sl_near = 10 × spread` and, if
`min_sl_near > sl_near`, rescales `sl_near` (and `sl_far`, `tp_near`, `tp_far` by the same factor) up to
`min_sl_near`. Algebraically, when the floor binds, the final `sl_near` becomes exactly
`(1.5×atr) × (10×spread)/(1.5×atr) = 10×spread` — **the ATR term cancels out of the result entirely.**
It still determines *whether* the floor binds, but once it does, it has zero further influence on the
actual distance used. For all 14 signals in this sample, `1.5 × atr_value` is smaller than
`10 × get_spread(pair)` for every single one — confirmed directly from the ATR figures above (the largest,
USDJPY's 0.3314, gives `1.5×0.3314=0.497`, still below `10×0.057=0.570`).

**This is not cached ATR, not a fixed input, and not a different timeframe** — ATR is being computed
fresh and correctly each time (confirmed by the real variation in the table above); it is simply
overridden by design, every time, because current H4-scale ATR on these pairs is smaller than the static
spread-derived floor. The "±" symmetry (stop distance == target distance) is a separate, structural
consequence of the same scaling: pre-floor, `sl_near` and `tp_far` are both `1.5×atr` at this rr tier
(see `ALPHA_RECENT_TRADE_FORENSICS.csv`'s earlier note on this), so scaling both by the identical factor
preserves their equality.

## Consequence for interpreting "relative barrier distance in ATR units"

Phase 0A's WP3 forensics computed `relative_stop_distance_atr = |entry-stop| / pre_entry_atr` and found
it varied enormously by pair (≈1.6–3.0 for USDJPY/EURUSD vs. ≈9.7–10.8 for NZDUSD), proposing this as a
structural explanation for NZDUSD's unresolved rate. **That figure is still arithmetically correct, but
its interpretation changes given this finding**: because the numerator (`|entry-stop|`) is actually the
*spread floor*, not an ATR-derived quantity, a high ATR-relative-distance for a pair doesn't mean "this
pair's R:R construction is unusually wide relative to its own volatility" — it means "this pair's current
ATR is unusually small relative to its own September-dated static spread snapshot." The practical effect
on resolution rate is the same either way (a wider absolute barrier is harder to reach in a fixed
horizon), but the *mechanism* is spread-floor dominance, not an ATR-scaling design choice, and the fix
implied is different: refreshing the static spread snapshot or revisiting the floor multiple, not
rescaling stops by volatility (which is already attempted, and simply overridden).

## Scope check across the four configurations (WP4's canonical register)

The spread floor is implemented inside `combine_signal()` itself, so it applies identically regardless of
caller. The determining variable is only whether `1.5×atr_value < 10×get_spread(pair)` for whatever ATR
that specific call computed. Both currently-observable configurations (V1/V2 research observers, H4 ATR;
`live_scanner.py`, also H4 ATR) show the floor binding in 14/14 real signals checked. The pre-2026-09-23
`streaming_scanner.py` configuration used M30 bars — M30 ATR is typically smaller than H4 ATR for the same
instrument, which would make the floor *at least as likely*, plausibly more likely, to bind under that
configuration too, though this could not be directly verified against live signals from that period in
this phase (no surviving `streaming_scanner.py` signal instances with recorded ATR were available to
check against). This is flagged as a reasoned inference, not a verified fact, in
`ALPHA_CANONICAL_STRATEGY_REGISTER.md`.