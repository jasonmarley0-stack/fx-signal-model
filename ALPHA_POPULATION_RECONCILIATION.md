# Project Alpha — Phase 3, WP15: Population Reconciliation

## #1 — Control B's "523 resolved" was wrong; true population is 521

`ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS.csv`'s own category field (computed exclusively via
`economic_outcome.classify_economic_outcome()`, never re-derived ad hoc) confirms: **521 trades, 262
target, 259 stop.** Phase 2's report filtered on `first_barrier in (stop, target)`, which incorrectly
included 2 `indeterminate_earlier_evidence_gap` rows that do have a `first_barrier` value but are
explicitly **not** determined outcomes (an unseen earlier barrier touch cannot be ruled out). Fixed by
centralizing eligibility in one function — see `alpha_phase0a/economic_outcome.py` — so this specific
class of mistake (checking a proxy field instead of the authoritative classification) cannot recur.

## #2 — 3,792 vs. 1,897 reconciled

`ALPHA_CANONICAL_REPRODUCTION_REPORT.md`'s original 3,792 figure included every `no_trade` direction
transition as a "fired" signal. `performance_scorer.py`'s own docstring is explicit that only "fired
(non-no_trade)" signals are ever scored. Fixed in `canonical_reproduction.py` (excluding `no_trade` from
the fired-signal definition); **1,897 is the correct count**, confirmed by rerunning the full pipeline —
parity against the 14 known real signals stayed 14/14 exact, confirming no_trade's prior inclusion never
affected signal *generation*, only downstream bookkeeping. The original 3,792-count evidence
(`git log` history on `research/alpha-phase0a`) is preserved, not deleted; this document is the
authoritative erratum pointing to it.

## #3 — The 38 "missing" signals, resolved

All 38 have fully matured (30h-elapsed) deadlines — confirmed directly, none is "not yet matured."
They were silently skipped because their entire post-entry query window returned zero H1 bars (every one
fires right at a Friday-close/session-boundary instant, and the full 30h+ horizon falls inside the
weekend). Root cause: `measurement.classify_window()` always called a completely empty window
`incomplete_evidence`, even when the whole span is affirmatively explained by the known weekly closure.
Fixed: an empty window is now checked against `is_within_known_weekly_closure()` before falling back to
`incomplete_evidence` — explained empty windows become `neither_barrier_observed_with_closure` (and, with
economic time-exit scoring applied, `unresolved_closure` wherever no exit price is available, as is the
case for all 38, since the market was never open in that window to provide one). **All 38 are now
present and correctly classified** (`ALPHA_CORRECTED_ECONOMIC_CONTROL_RESULTS.csv`'s `category` field:
`unresolved_closure`, count = 38, exactly matching).

## #4 — Control C pips, corrected

`economic_outcome.to_pips()` applies the pair-specific pip size (`0.01` for USDJPY, `0.0001` for all
other majors in scope) to the signed price difference, replacing the raw, unconverted price delta used
in Phase 2's `ALPHA_CONTROL_C_RESULTS.csv`.

## #5/#6/#7 — Mutually exclusive economic categories, including real time-exit returns

| Category | Count (all 1,897, before period filtering) |
|---|---|
| `target` | 262 |
| `stop` | 258 |
| `time_exit` | 1,145 |
| `unresolved_closure` | 38 |
| `indeterminate_evidence_gap` | 18 |
| `purged_boundary_straddle` | 1 |
| `excluded_beyond_validation` | 175 |

**1,145 matches management's own cited figure exactly.** Every signal maps to exactly one category —
`economic_outcome.py`'s own test suite (13 tests) asserts this is enforced by construction, including
the specific case that caused #1 (an earlier-gap row with a real barrier value must never land in a
determined category).

## #8 — Development/validation separated, with boundary purging

`alpha_phase0a/periods.py` classifies every signal into exactly one of `development` (2021-12-05 →
2024-12-04), `validation` (2024-12-05 → 2026-06-04), `purged_boundary_straddle` (any trade whose 30h
window crosses either internal boundary — 1 found), or `excluded_beyond_validation` (175 — the embargo
and known-contaminated window, consistent with Phase 1/2's own scope). See
`ALPHA_CORRECTED_CANONICAL_BASELINE_REPORT.md` for the separated performance figures.

## #11 — Control A vs. B reconciled on the identical 300-signal sample

Matched 300/300. Of the 81 signals Control A resolved (41 target, 40 stop), Control B's corrected
pipeline **agrees on 80 of 81** — the sole disagreement (USDCHF, 2022-05-04T17:00:00Z) is Control A
calling it a clean "stop" while Control B's gap-aware chronological check finds an earlier unexplained
H1 evidence gap before that same observed stop touch, correctly downgrading it to
`indeterminate_evidence_gap` rather than a determined outcome. **Separately, Control B determines an
economic outcome (via time-exit) for 290 of the same 300 signals** — 209 more than Control A's 81,
because Control A's legacy scorer never attempts a time-exit calculation at all, only ever reporting
"unresolved" for anything that doesn't touch a barrier. Per the instruction, full-population legacy
reproduction (beyond this 300-signal sample) remains a secondary, explicitly out-of-scope limitation in
this phase — resource cost (one live, uncached M30 request per signal) was the reason in Phase 2 and
remains so here.