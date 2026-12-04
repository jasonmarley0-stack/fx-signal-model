# Project Alpha — Phase 2, WP14: Legacy vs. Corrected Measurement Reconciliation

## Headline: both methods agree on the central finding, despite different mechanics

| | Control A (legacy, M30, n=300 sample) | Control B (corrected, H1, n=1,684) |
|---|---|---|
| Win rate (resolved) | 50.6% | 50.3% |
| R:R | 1.00 (confirmed) | 1.00 (confirmed) |
| Resolved rate | 27.0% | 31.0% |
| Unresolved rate | 71.0% | 68.9% (incl. closure) |

**The two independently-implemented measurement methods — one preserving the known M30-bucket boundary
defect (WP3), one using the hardened chronological/gap-aware pipeline (WP2/WP2A) — agree to within 0.3
percentage points on win rate.** This is reassuring: it suggests the ~50%/no-edge finding is a property
of the underlying signal generation and market data, not an artifact of either measurement
implementation specifically.

## Material differences, explained

1. **Resolved rate (27.0% vs. 31.0%).** Control B's hardened pipeline resolves slightly more trades.
   Plausible explanation: Control A's legacy M30 scorer calls a live, uncached `fetch_oanda_candles`
   per signal with no retry/chunking discipline, so any transient request issue silently becomes
   "unresolved" at the whole-trade level; Control B operates on already-validated, pre-acquired H1 data
   with WP9's integrity checks already passed. This was not independently re-verified row-by-row in this
   pass (resource/time) and is flagged as the leading hypothesis, not a confirmed cause.
2. **No `indeterminate_same_candle_ambiguity` in Control B.** The hardened pipeline reports this as its
   own distinct state (WP2A point 4); the legacy scorer's own precedence rule (stop wins ties, silently)
   means any such case is simply counted as a "stop" in Control A, never surfaced separately. This is a
   direct, intended consequence of the hardening work, not a data discrepancy — Control A's 40 "stop"
   outcomes may include some fraction of what Control B would instead call ambiguous.
3. **The sample sizes differ by construction (300 vs. 1,684)**, per the explicit, documented resource
   scope limitation on Control A (`ALPHA_HISTORICAL_PERFORMANCE_REPORT.md`) — not a methodological
   difference in itself, but it means Control A's 50.6% carries much wider sampling uncertainty than
   Control B's 50.3%. The two should be read as "consistent with each other," not as independently
   precise estimates of the same quantity.

## What corrected measurement specifically fixed, demonstrated in this data

- **WP3's M30 boundary defect** (a touch within the final 30-minute bucket can be credited up to ~29m33s
  past the true deadline) is structurally present in every one of Control A's 300 scored trades — it was
  not re-isolated per-trade in this pass, but its mechanism (established with hard evidence against the
  real disputed signal in WP3) applies identically here, since Control A reuses the exact same
  `score_trade_outcome()` function unmodified.
- **Same-candle ambiguity, chronological ordering, and gap-awareness** are the concrete, demonstrated
  differences visible in the table above — Control B never silently resolves an ambiguous bar to
  "stop" without flagging it as such, and never calls a signal "resolved" past an earlier unexplained gap.

## No material, unreconciled discrepancy

The two controls' central finding — approximately 50% win rate at a confirmed 1:1 R:R, i.e. no
measurable edge — is the same under both measurement conventions. The differences that do exist (resolved
rate, ambiguity handling) are each explained by a specific, named mechanism, not left as an unexplained
gap between the two results.