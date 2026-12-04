# Project Alpha — Phase 0B, WP5A: Static vs. Observed Spread Analysis

**Descriptive research only. No change to `src/spreads.py`, `combiner.py`'s `MIN_RISK_SPREAD_MULTIPLE`,
or any production barrier is made or recommended here.**

## Method

A bounded, recent 5-calendar-day S5 bid/ask sample was pulled for all 7 majors (62,662–77,826 matched
bid/ask observations per pair, zero request errors — see `ALPHA_HISTORICAL_SPREAD_DISTRIBUTIONS.csv` for
full figures). Spread is computed **only from the same S5 bucket's bid and ask close**, at the identical
timestamp — never by subtracting independently-occurring bid/ask extrema from different instants, per
the explicit instruction. A bid/ask pair where ask < bid (an inverted/bad tick) is dropped, never
fabricated or corrected.

## Distribution summary

| Pair | Median | Mean | p75 | p90 | p95 | p99 | Max | Static configured | Static/median ratio | Static vs. p99 |
|---|---|---|---|---|---|---|---|---|---|---|
| EURUSD | 0.00016 | 0.000162 | 0.00016 | 0.00017 | 0.00017 | 0.00034 | 0.00092 | 0.00037 | **2.31x** | above |
| GBPUSD | 0.00019 | 0.000198 | 0.00020 | 0.00020 | 0.00021 | 0.00067 | 0.00188 | 0.00075 | **3.95x** | above |
| USDJPY | 0.01500 | 0.015927 | 0.01600 | 0.01700 | 0.01800 | 0.04800 | 0.10000 | 0.05700 | **3.80x** | above |
| USDCHF | 0.00015 | 0.000177 | 0.00016 | 0.00017 | 0.00018 | 0.00135 | 0.00150 | 0.00092 | **6.13x** | below (p99 is wider) |
| AUDUSD | 0.00013 | 0.000137 | 0.00014 | 0.00014 | 0.00015 | 0.00036 | 0.00120 | 0.00113 | **8.69x** | above |
| USDCAD | 0.00018 | 0.000190 | 0.00019 | 0.00019 | 0.00020 | 0.00067 | 0.00150 | 0.00099 | **5.50x** | above |
| NZDUSD | 0.00015 | 0.000153 | 0.00015 | 0.00016 | 0.00016 | 0.00045 | 0.00199 | 0.00159 | **10.60x** | above |

**The static configured spread exceeds the observed 99th percentile for 6 of 7 pairs**, and is 2.3x to
10.6x the real observed median. USDCHF is the sole exception where the real distribution has a heavier
tail (p99=0.00135) than the static value (0.00092) — but even there the static value is still 6.1x the
median.

## Spread at the 14 recent signal timestamps, where evidence permits

Matched within 60 seconds of the signal's own timestamp, from the same 5-day sample: 10 of the 14 fall
inside the sampled window (the other 4 — the earliest two USDJPY signals and one NZDUSD signal — predate
it). Full detail in the script's stderr output, archived in the evidence manifest; representative
examples: USDJPY 2026-11-30 spread ≈0.012 (vs. static 0.057 — the static value is **4.75x** the actual
spread at that exact signal's moment); NZDUSD 2026-11-30 spread ≈0.00015 (vs. static 0.00159 — static is
**10.6x** actual).

## Floor-binding frequency using the real observed distribution instead of the static snapshot

Using each pair's representative pre-entry ATR (the mean of this phase's own 14-signal sample, from
`ALPHA_CORRECTED_MARKET_REGIMES.csv`) against the **full observed spread distribution** rather than the
single static value:

| Pair | Representative ATR | Floor binds (10×observed spread > 1.5×ATR) |
|---|---|---|
| EURUSD | 0.002291 | 675 / 72,800 (**0.9%**) |
| USDJPY | 0.262122 | 963 / 77,826 (**1.2%**) |
| USDCHF | 0.002309 | 1,518 / 68,815 (**2.2%**) |
| NZDUSD | 0.001535 | 1,501 / 62,662 (**2.4%**) |

**This is the central finding of this analysis.** Using the *static* spread snapshot, the floor bound on
100% of the 14 real signals checked in WP4 (`ALPHA_BARRIER_PROVENANCE_REPORT.md`). Using the *real,
time-matched observed* spread distribution instead, the floor would bind in roughly **1–2.5% of cases** —
nearly the opposite conclusion. The practical consequence of WP4's finding (barrier distance is currently
determined by the spread floor, not ATR, for every one of the 14 signals) is unchanged as a description
of what actually happened — but it is a direct consequence of the static configuration being
unrepresentatively wide, not of ATR being structurally too small to matter. With a representative
current spread instead of the September snapshot, ATR would be the governing input the large majority of
the time.

## Explicit scope limits

- 5-day sample, not multi-year — descriptive, not a claim about long-run spread stability.
- GBPUSD/AUDUSD/USDCAD/NZDUSD were not independently cross-checked against the 14-signal ATR sample the
  way EURUSD/USDJPY/USDCHF were (those three pairs appear in the 14-signal sample; the others only in the
  spread-only portion of this analysis).
- No optimisation, re-tuning, or production change is proposed or implemented from this finding — purely
  descriptive, per the explicit instruction.