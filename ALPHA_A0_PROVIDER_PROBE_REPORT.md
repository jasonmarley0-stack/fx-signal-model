# Project Alpha — A0 Provider Probe Report (Gate F)

**Outcome: BLOCKED. No request was made to any provider.** The probe was prepared, tested against mocked responses and executed in its blocked state; it has not obtained any provider evidence.

## What was authorised (Gate E decision D2)
A0 only: 14 historical H1 bid/ask availability requests through the existing free OANDA **practice** API mechanism. No production credentials, no production droplet access, no paid data. Recording of the actual provider responses, coverage, request counts and limitations. A1–A4 require separate Gate G authorisation. If approved credentials are unavailable, report the blocker rather than copying credentials or accessing production.

## Blocker
`OANDA_API_KEY` is not present in this environment's process environment (checked with `env`; only the variable's presence was tested, never its value). The repository's existing mechanism (`src/data/oanda.py`) reads the key only from that variable; on the production droplet it is supplied by a systemd `EnvironmentFile`, which this work does not touch. I did **not** search the file system for credential files, did not read `setup/*.env` or any shell profile, did not copy a key, and did not contact the droplet. Running the probe in this state returns `BLOCKED_NO_CREDENTIALS` with `requests_made = 0`; the record is `alpha_phase0a/output_stage0/a0_probe_result.json`.

| Item | Value |
|---|---|
| Requests planned / made / permitted | 14 / **0** / 14 |
| Endpoint | OANDA **practice** (`OANDA_ENVIRONMENT=live` is refused by the code) |
| Provider responses recorded | none |
| Bid/ask history available for 2021-12-05 onward | **UNKNOWN** — not tested |
| Larger chunk sizes accepted | UNKNOWN — not tested |
| Request latency / rate-limit behaviour | UNKNOWN — not measured |
| Mid versus stored-mid comparison | NOT PERFORMED |

## Probe design (ready to run once a practice token is supplied)
7 pairs (EURUSD, GBPUSD, USDJPY, USDCHF, AUDUSD, USDCAD, NZDUSD) × 2 windows, `granularity=H1`, `price=BAM` (bid, ask, mid):
window 1 `2021-12-06T00:00Z → 2021-12-08T00:00Z` (oldest sample-window start, includes the first full Monday–Tuesday), window 2 `2024-06-05T00:00Z → 2024-06-07T00:00Z` (mid-window). Both lie inside the Stage 1–3 sample window; nothing touches R0 or the excluded period.
Per response the probe records: HTTP outcome and any provider error text (token redacted), number of candles and completes, bid/ask/mid presence counts, first/last bar time, median open spread, maximum |mid − (bid+ask)/2| and crossed-quote count, and a classification (`BID_ASK_AVAILABLE`, `BID_ASK_PARTIAL`, `NO_BID_ASK`, `NO_DATA`, `REQUEST_FAILED`). A hard counter makes a 15th request impossible. `--dry-run` lists the 14 requests without contacting anyone.

```bash
.venv/bin/python alpha_phase0a/a0_probe.py --dry-run
OANDA_API_KEY=<approved practice token> .venv/bin/python alpha_phase0a/a0_probe.py
```

Tests (`alpha_phase0a/tests/test_a0_probe.py`, 7, all provider traffic mocked): exactly 14 planned requests inside the sample window; zero requests without a key; live environment refused; dry run makes none; full run never exceeds 14 and never leaks the token; provider errors and partial data recorded verbatim; crossed-quote and mid-inconsistency detection.

## Limitations
- The probe checks availability and consistency at two 2-day windows per pair. It cannot show that bid/ask exists for every hour from 2021-12-05, that it is complete around rollover, or that earlier-year spreads are representative; A1–A2 would be needed for that.
- The returned mid is compared with the bid/ask midpoint, and (when a local store is supplied) with the stored mid; the stored-mid comparison is wired as an injectable hook but not exercised against real data.
- The existing 5-day S5 spread sample (2026-11-29 → 12-04, one calm week) remains the only observed spread evidence. The cost model therefore stays `MODELLED` until A1–A2 run.

## What management needs to provide
An approved OANDA **practice** API token supplied to the process environment of the machine that runs the probe (or written confirmation of another approved route). No other action unblocks A0.
