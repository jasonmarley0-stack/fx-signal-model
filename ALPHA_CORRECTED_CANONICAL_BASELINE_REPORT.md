# Project Alpha — Phase 3 (Gate D): Corrected Canonical Economic Baseline — final

Supersedes the WP15 checkpoint version (preserved unmodified as
`ALPHA_CORRECTED_CANONICAL_BASELINE_REPORT_WP15_CHECKPOINT.md`; commit `ee456c7`). The canonical A3 strategy is a
**research control**, not a candidate that must be made profitable. Final population file:
`ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS_V3.csv` (1,897 rows). The checkpoint file
`ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS.csv` is retained unmodified so management's independent recalculation of it
remains reproducible; every difference between the two is itemised below. Producer: `alpha_phase0a/run_controls_v3.py`;
statistics: `alpha_phase0a/wp15_gate_d_baseline.py` → `alpha_phase0a/output_gate_d/baseline.json`.

## Verdict

Under every treatment tested, canonical A3 shows **no demonstrated economic edge**. Development expectancy is +0.0195 R
per trade (95% CI −0.033 to +0.070, profit factor 1.08); validation expectancy is −0.0239 R (95% CI −0.093 to +0.044,
profit factor 0.90). Neither interval excludes zero, both profit factors are far below the 1.30 qualification threshold, and
once the observed spread distribution is charged the development expectancy is −0.0002 R and the validation expectancy
−0.0435 R. This confirms and slightly tightens the Gate C conclusion; it does not change it.

## Corrections to the WP15 checkpoint (management points and self-found defects)

| # | Statement in the checkpoint | Correction |
|---|---|---|
| 1 | "Control B resolved population is 521 (262 target / 259 stop)" while the CSV held 520 | Two different populations were conflated. Bridge in the next section: 523 → 521 → **520**. The CSV figure (262/258) is the final barrier-determined population. |
| 2 | "development effective sample ≈ 498 / validation 244" | Those were **counts of non-empty trading-day clusters**, not effective sample sizes. Estimated effective sample sizes are now computed as a variance ratio (see `ALPHA_STATISTICAL_UNCERTAINTY_REPORT.md`): development ≈ 582, validation ≈ 305 at the primary 5-day block length. |
| 3 | Bootstrap "resamples whole day-clusters" | That treated non-empty days as independent. It cannot see serial dependence between adjacent days or the overlap of 30-hour trade windows. Replaced by a moving-block bootstrap over calendar days with block-length sensitivity (1–20 days). |
| 4 | Entry-sensitivity "median 0.00048 price units" pooled across JPY and non-JPY pairs | Meaningless pooled unit. Replaced by per-pair pips, ATR-normalised units and R, with the effect on economic outcomes (below). |
| 5 | "benchmark entry_time = bar_close + 4h" | Wording error. `bar_close_utc` already **is** the close (open + 4h); benchmark E adds 4 h to a bar's *open* stamp to reach it. No measurement path adds a second 4 h. Demonstrated below. |
| 6 | Time exits used the last available close even when it was up to ~48 h old | The frozen 120-second freshness tolerance was not enforced. 379 closure-affected exits were therefore priced at a stale pre-weekend close with no gap risk. Now exited at the first real open after the deadline (closure-delayed). |
| 7 | 38 signals labelled `unresolved_closure` | Under the frozen entry-eligibility rule (a real open within 60 s of the decision instant) they could never have been entered. They are `missed_entry` (with 3 more; 41 in total). |
| 8 | "Benchmark review found no bugs" (point 10) | **Withdrawn.** Phase 2's benchmark D used `index <= entry_time` on bar *start* stamps, so its moving averages and reference price included the H1 bar opening at the decision instant (a one-hour look-ahead of the reference price). Benchmarks are recomputed in WP16 with bar-END ≤ decision-instant logic; the Phase 2 benchmark table is superseded. |
| 9 | (new) | `data_platform.query_range` skipped the next month's partition when a query started late in a day and ended early on the 1st of the next month. It affected only the two signals below (Phase-2/checkpoint windows ended only 2 h past the deadline); V3's wider windows are unaffected (verified: V3 output is byte-identical with and without the fix). Fixed; regression test added. |

## Population reconciliation (point 1)

| Step | Barrier-determined trades | Target | Stop |
|---|---|---|---|
| Phase 2 filter: `first_barrier ∈ {stop, target}` ("523") | 523 | 263 | 260 |
| − 2 rows whose `window_state` is `indeterminate_earlier_evidence_gap` (EURUSD 2022-05-11 17:00 target; USDCHF 2022-05-04 17:00 stop) — an unseen earlier barrier touch cannot be excluded | **521** | 262 | 259 |
| − 1 row purged at the development/validation boundary (EURUSD 2024-12-04 10:00 stop; its 30 h window straddles 2024-12-05) | **520** | 262 | 258 |
| V3 (frozen entry/freshness rules applied) | **520** (unchanged) | 262 | 258 |

The 521 figure in the checkpoint narrative was the pre-purge population; the CSV (and V3) is post-purge. The additional
downgrade is the boundary-straddle purge required by the frozen protocol. Development holds 369 barrier-determined trades and
validation 151 (369 + 151 = 520).

All 1,897 signals map to exactly one V3 category:

| Category | Count | Development | Validation |
|---|---|---|---|
| target | 262 | 189 | 73 |
| stop | 258 | 180 | 78 |
| time_exit (30 h deadline, fresh price) | 768 | 503 | 265 |
| time_exit (closure-delayed exit) | 379 | 250 | 129 |
| missed_entry (no real open within 60 s — market closed) | 41 | 28 | 13 |
| indeterminate_evidence_gap | 13 | 4 | 9 |
| purged_boundary_straddle | 1 | — | — |
| excluded_beyond_validation | 175 | — | — |
| **Total** | **1,897** | 1,154 | 567 |

Barrier-only totals per period: 369 (189 + 180) and 151 (73 + 78).
Change from the checkpoint CSV: 38 `unresolved_closure` → `missed_entry`; 3 `indeterminate_evidence_gap` → `missed_entry`;
2 `indeterminate_evidence_gap` → `time_exit` (the two `query_range` month-boundary rows: EURUSD 2025-07-30 21:00, USDCHF 2022-08-30 21:00).
Entry-eligibility miss rate: 2.4% (development), 2.3% (validation); misses are reported as a rate, never as wins or losses.

## Final economic performance (points 5, 6, 7, 8 of WP15)

All values are R (initial-risk units). "Realised" = every determined trade (barrier exits and time exits); "barrier-only" =
target/stop trades only. Gross = no transaction cost.

| | Development | Validation |
|---|---|---|
| Signals in period | 1,154 | 567 |
| Determined (has an R) | 1,122 (97.2%) | 545 (96.1%) |
| **Realised gross R** | **+21.84** | **−13.00** |
| Expectancy (R/trade) | +0.0195 | −0.0239 |
| Median R | +0.006 | −0.025 |
| Win rate (R > 0) | 50.4% | 46.6% |
| Profit factor (gross) | 1.080 | 0.904 |
| Barrier-only: n / expectancy / PF | 369 / +0.0244 / 1.05 | 151 / −0.0331 / 0.94 |
| Time-exit-only: n / expectancy / PF | 753 / +0.0170 / 1.14 | 394 / −0.0203 / 0.86 |
| Checkpoint (stale-close exits) expectancy / PF | +0.0250 / 1.104 | −0.0255 / 0.897 |
| Holding time, latest-exit basis (h): p5 / p25 / p50 / p75 / p95 | 6 / 23 / 30 / 30 / 72 | 6 / 27 / 30 / 30 / 68 |

Realised returns include a real exit return for every time-exited trade; barrier-only figures cover just the 520
trades that touched a barrier and are shown to prevent the barrier subset being read as the strategy's performance.

**Cost-adjusted** (round-trip spread per trade expressed in each trade's own R; observed bands are the WP5A 5-day sample,
a stated limitation, not a 5-year spread measurement):

| Cost basis | Dev expectancy / PF | Val expectancy / PF |
|---|---|---|
| Gross | +0.0195 / 1.080 | −0.0239 / 0.904 |
| Observed p50 spread (primary) | −0.0002 / 0.999 | −0.0435 / 0.832 |
| Observed p90 spread | −0.0018 / 0.993 | −0.0451 / 0.827 |
| Observed p95 spread | −0.0025 / 0.990 | −0.0460 / 0.824 |
| Static Sept-2026 snapshot (= 0.1 R by construction of the stop floor) | −0.0750 / 0.745 | −0.1186 / 0.611 |
| Flat 0.02 R | −0.0005 / 0.998 | −0.0439 / 0.831 |

The cost-adjusted profit factor never exceeds 1.0 in either period; the 1.30 threshold is not approached.

## Uncertainty (points 2 and 3 — full method in `ALPHA_STATISTICAL_UNCERTAINTY_REPORT.md`)

| | Development | Validation |
|---|---|---|
| Mean R, primary block 5 days | +0.0195 [−0.0330, +0.0704], p = 0.47 | −0.0239 [−0.0927, +0.0442], p = 0.48 |
| Non-empty trading-day clusters (a count, **not** an effective sample size) | 499 | 244 |
| Estimated effective sample size (variance ratio), 5-day blocks | 582 (range 582–774 across block lengths) | 305 (range 300–379) |
| Design effect (trades ÷ ESS) | 1.93 | 1.79 |

Relation to the 500-effective-trade criterion: the criterion is for **out-of-sample** trades. Development is in-sample for
hypothesis formation (its ESS of ≈582 does not count), and the only out-of-sample historical window, validation, reaches
only ≈305 — **criterion not met**; at the observed trade rate (≈30 determined trades/month) and design effect, 500 effective
trades would need ≈895 trades ≈ 29 further months. With ESS = 305 the minimum detectable true expectancy (80% power, α = 0.05) is
≈ 0.098 R/trade; at ESS = 500 it would be ≈ 0.077 R/trade.

## Drawdown — three distinct definitions (point 5)

| R, peak-to-trough | Development | Validation |
|---|---|---|
| Signal-ordered cumulative R (sorted by entry; includes P&L not yet realised) | 16.22 | 37.89 |
| **Exit-ordered realised cumulative R** (sorted by latest possible exit instant) | 15.23 | 37.89 |
| **Concurrent mark-to-market portfolio** (hourly; realised + open P&L of every open trade) | 16.10 | 38.71 |
| Checkpoint signal-ordered figure (stale-close exits) | 16.73 | 38.66 |
| Max concurrent open trades (mean when ≥1 open / p95) | 12 (2.2 / 5) | 10 (2.3 / 5) |
| Concurrent-drawdown peak → trough | 2024-01-17 15:00 → 2024-05-10 13:00 | 2025-01-10 17:00 → 2025-11-19 04:00 |

Exit timestamps exist for every determined trade: barrier trades carry the touch bar's start (earliest) and end (latest)
instants; time exits carry the deadline or the closure-delayed reopening bar. Earliest- and latest-exit orderings give the
same drawdown. Drawdowns assume 1 R risk per trade with no netting across pairs and no position-size scaling; peak concurrency of
10–12 simultaneous 1 R positions across seven USD-linked pairs means the concurrent book carries materially more correlated
exposure than a one-trade-at-a-time reading of the signal-ordered figure suggests.

## Entry convention — is `bar_close_utc` really a close? (point 6)

Yes. Evidence (`alpha_phase0a/wp15_entry_convention_check.py` → `output_gate_d/entry_convention.json`):
* **14 known real signals** (14/14 direction and score parity): each was logged 27.5 s to 20.8 min (median 3.2 min) **after** the matching
  `bar_close_utc`, inside the scanner's 30-minute polling interval. Had `bar_close_utc` been an open time requiring a +4 h adjustment, the lag would have been
  14,428–15,645 s (≈4 h), which no real signal shows.
* All 1,897 reproduced signals have `bar_close_utc − bar_open_utc = 4:00:00` exactly.
* For all 1,680 entry-eligible development/validation signals the first H1 bar opens **exactly** at `bar_close_utc`
  (0 s delay), and the H4 close used as the entry price equals the close of the last H1 bar before it (max difference 0.0 R).
* The measurement entry instant everywhere is `bar_close_utc` itself (`run_controls_v3.py`, `signal_returns.py`); no path adds a further 4 h.

## Closure-delayed exit policy (point 7)

No document in this repository is titled "closure-delayed exit policy"; the closest frozen elements are the 120-second
freshness tolerance (`measurement.FRESHNESS_TOLERANCE_SECONDS`) and the entry rule (`MAX_ENTRY_DELAY_SECONDS = 60`). The checkpoint violated
the first; Gate D applies both and records the resulting policy explicitly (also in `ALPHA_PHASE3_FROZEN_COMPARISONS.md`):
1. **Entry in a closure** → `missed_entry` (41 signals). Not an unresolved outcome; excluded and counted.
2. **Deadline in a closure** (379 trades: 250 development, 129 validation) → the position cannot be closed at the deadline; the exit is the first real traded
   open after it (median delay 30 h, p95 46 h), carrying the genuine reopening gap. Compared with the stale-close treatment on the same 379 trades:
   mean R −0.0094 vs +0.0058 (mean difference −0.0152 R, sd 0.18 R, range −1.34 to +0.93 R; 11 trades differ by more than 0.5 R).
3. **No observation after the deadline** → the outcome stays unresolved; no price is manufactured (none occurred in this dataset).

## Entry-price substitution sensitivity (point 4)

Per pair, adverse fill = (new entry − H4-close entry) signed against the trade, expressed in pips, ATR (deciding bar's ATR14) and R
(`alpha_phase0a/wp15_entry_sensitivity_v2.py`; stop/target are re-anchored at the same distances and the full frozen simulation is re-run).

**S0 — first real H1 open at the decision instant instead of the H4 close** (n = 1,680; absolute differences):

| Pair | n | pips med / p90 / p95 / max | ATR med / p95 / max | R med / p95 / max |
|---|---|---|---|---|
| AUDUSD | 235 | 0.1 / 0.5 / 0.8 / 4.8 | 0.005 / 0.028 / 0.20 | 0.0009 / 0.007 / 0.042 |
| EURUSD | 243 | 0.1 / 0.8 / 1.8 / 6.4 | 0.004 / 0.067 / 0.19 | 0.0027 / 0.045 / 0.125 |
| GBPUSD | 246 | 0.1 / 0.6 / 3.0 / 7.6 | 0.004 / 0.078 / 0.24 | 0.0013 / 0.040 / 0.101 |
| NZDUSD | 251 | 0.1 / 0.4 / 2.3 / 13.8 | 0.005 / 0.074 / 0.34 | 0.0006 / 0.014 / 0.087 |
| USDCAD | 224 | 0.1 / 1.4 / 3.1 / 19.7 | 0.004 / 0.108 / 0.48 | 0.0010 / 0.031 / 0.199 |
| USDCHF | 248 | 0.1 / 0.7 / 3.2 / 17.2 | 0.005 / 0.119 / 0.57 | 0.0011 / 0.035 / 0.187 |
| USDJPY | 233 | 0.1 / 1.1 / 3.5 / 11.9 | 0.002 / 0.081 / 0.24 | 0.0016 / 0.054 / 0.135 |

Economic effect: mean ΔR per trade +0.0020 (dev; 95% CI +0.0008 to +0.0036) and +0.0017 (val; +0.0006 to +0.0030) — a mechanical
consequence of the real open being on average 0.002 R better than the prior bar's close; 2 of 1,122 (dev) and 1 of 545 (val)
trades change category. Expectancy moves from +0.0195 to +0.0214 R (dev) and −0.0239 to −0.0221 R (val). **Immaterial.**

**S60 — a deliberate one-hour entry delay stress** (≈3× the longest observed real polling lag; n = 1,678): R median 0.055 / p90 0.232 / p95 0.313 / max 1.375;
ATR median 0.177 / p95 0.713; pips median 5.2 / p90 17.8 / p95 26.0 (JPY p95 38 pips, other pairs 18–29). Paired ΔR +0.0039 (dev; CI −0.0128 to +0.0206) and
+0.0015 (val; CI −0.0225 to +0.0244): no significant effect on expectancy, although 5.8% / 5.0% of trades change category and individual trades move by up to 2 R.

**Realistic polling delays** (30-day pilot window, M5 data, 30 signals; non-performance, excluded period): uniform 0–30 min — pips median 1.9 / p95 6.9 / max 13.9,
R median 0.025 / p95 0.097; empirical real lags (the 14 real signals' own lags) — pips median 0.1 / p95 3.0, R median 0.002 / p95 0.043.
**Real logged entries vs the H4-close substitute** (the 14 real signals): pips median 0.3 / p90 3.1 / max 9.7; R median 0.003 / p95 0.119 / max 0.170.
Conclusion: the substitution moves individual trades by a few hundredths of an R at the 95th percentile and the aggregate expectancy by ≈ 0.002 R, two orders of
magnitude below the ±0.05 R uncertainty of the expectancy itself.

## Control A vs Control B on the same 300 signals (point 11)

Unchanged from the checkpoint (`ALPHA_POPULATION_RECONCILIATION.md`): 300/300 matched; Control B agrees with Control A on 80 of 81 Control-A-determined outcomes;
the single disagreement (USDCHF 2022-05-04 17:00) is an earlier unexplained H1 gap that Control A cannot see. Full-population legacy (Control A) reproduction
remains secondary and un-run (one live M30 request per signal).

## Threshold status (retained thresholds, never optimisation targets)

| Criterion | Requirement | Development | Validation | Met? |
|---|---|---|---|---|
| Effective out-of-sample trades | ≥ 500 | n/a (in-sample) | ≈ 305 | **No** |
| Cost-adjusted profit factor | ≥ 1.30 | 0.999 | 0.832 | **No** |
| Positive robust expectancy | > 0, stable | −0.0002 R net; CI spans 0 | −0.0435 R net; CI spans 0 | **No** |

## Limitations

Entry price is a flagged H4-close substitution (sensitivity above); data are mid prices (spread charged separately from a 5-day observed sample);
the weekly-closure test is a Friday 21:00 – Sunday 21:00 UTC heuristic, not a holiday calendar; the 30-hour horizon is one fixed trade-management
rule, not an optimum; results are for the canonical A3 reproduced on historical data and do not say A3 was running then.
