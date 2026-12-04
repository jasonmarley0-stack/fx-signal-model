# Project Alpha — Phase 0B, WP5A: Spread Provenance Investigation

## How the static snapshot was generated

`src/spreads.py` was added in commit `c2b7f767890e2505400a55177a7693898ae33ec3` (2026-09-13), the same
commit that introduced the spread floor into `combine_signal()`. Its own docstring states the values are
"a live snapshot from the OANDA practice account (2026-09-11)," and the commit message says the module
contains a "real spread snapshot per pair, fetched live via PricingInfo." **No generation script survives
in the repository** — `git log --follow` on `src/spreads.py` shows exactly one commit (its introduction);
the fetch was a one-off manual call, not an automated or scheduled job.

## Whether the values are instantaneous, average, maximum, or conservative

OANDA's `PricingInfo` endpoint returns a single current bid/ask quote at call time — by the nature of the
API used (per the commit message), these values are most likely **instantaneous single quotes**, not an
average or maximum over any window. This is an inference from the documented method, not something that
can be directly re-verified (the original call itself is not reproducible to the exact instant it ran).

## Pip/price-unit conversion

Checked directly: `USDJPY: 0.057000` = 5.7 pips (JPY pip = 0.01) and `EURUSD: 0.000370` = 3.7 pips
(non-JPY pip = 0.0001) — both plausible, correctly-scaled retail spread magnitudes in the instrument's own
price units, consistent with `combine_signal()`'s use of them directly against entry/stop/target levels
(no unit mismatch found).

## Whether the snapshot was collected during normal, rollover, or abnormal conditions

**Not directly determinable** — the commit records only the date (2026-09-11), not a time of day, and no
log of the original `PricingInfo` call survives. However, the comparison in
`ALPHA_STATIC_VS_OBSERVED_SPREAD_ANALYSIS.md` below provides strong circumstantial evidence: the static
value sits **above the 99th percentile** of a real 5-day observed distribution for 6 of 7 pairs. A single
instantaneous quote landing above the 99th percentile of typical conditions is far more consistent with
having been captured during an elevated-spread moment (thin liquidity, rollover, or a news event) than
during normal trading — though this cannot be confirmed as fact without the original call's timestamp.

## Whether the original values can be independently reproduced

**Not exactly** (the original was a single instant, now three months in the past, inherently
unrepeatable) — but a live `PricingInfo` call was made during this investigation as a sanity check of
the mechanism itself, confirming the endpoint and account still function as described. The historical
comparison below is the practical substitute for "reproduction": it checks whether the *configured*
assumption is representative of typical real conditions, which is the question that actually matters for
the strategy's cost model.

## Summary

The static spread snapshot is real, correctly unit-converted, and was collected via the documented
mechanism — but it was never automated, has no surviving generation script, and (per the distribution
analysis below) is not representative of typical observed spread for 6 of the 7 pairs it is used for.
This is reported descriptively; see `ALPHA_STATIC_VS_OBSERVED_SPREAD_ANALYSIS.md` for the quantitative
comparison and explicit scope limits.