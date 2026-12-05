# Project Alpha Phase 4 (WP23): Execution and Cost Evidence Plan

**Status: plan for Gate E approval. No acquisition has been started and none will be without management authorisation (decision D2).** Everything numeric below is market-descriptive arithmetic (no signal or return of any hypothesis was computed): `alpha_phase0a/phase4_market_descriptive.py` writes `alpha_phase0a/output_phase4/cost_to_risk_arithmetic.csv`.

## 1. What exists and why it is not enough

| Evidence | Content | Limit |
|---|---|---|
| Stored H1/H4 candles | OANDA practice **mid** prices, 7 pairs, 2021-12-05 to 2026-12-03 | No bid or ask; executable entry, stop-trigger side and spread are unobserved |
| 5-day S5 bid/ask sample | 62,662-77,826 matched bid/ask observations per pair, 2026-11-29 to 2026-12-04; per-pair p50 spreads of 0.00013-0.00019 (non-JPY) and 0.015 (USDJPY) | One calm week. Cannot represent rollover, scheduled-event, high-volatility or earlier-year conditions |
| Static snapshot (`src/spreads.py`) | One-day live snapshot, 2026-09-11 | 2.3x-10.6x the observed median; above the observed p99 for 6 of 7 pairs; conservative but not a distribution |
| Observer logs | Existing research observers store per-pair quote history (see `BOUNDED_RESEARCH_REPAIR.md`) | Production-owned; read-only; coverage and fields to be confirmed in Stage 0 |

The 5-day sample is therefore a **scenario input**, never evidence of historical execution cost. Until better evidence is approved and acquired, Stage 2 results use the static snapshot as the primary cost and are labelled PROVISIONAL.

## 2. Cost-to-risk arithmetic (market-descriptive)

R = 2.0 x median ATR14 of NY-day bars (CSC risk unit). One full modelled spread per round trip, in R:

| Pair | Median ATR14 (price) | R (price) | Observed p50 | Observed p95 | Static snapshot |
|---|---|---|---|---|---|
| EURUSD | 0.00743 | 0.01487 | 0.0108 R | 0.0114 R | 0.0249 R |
| GBPUSD | 0.00896 | 0.01792 | 0.0106 R | 0.0117 R | 0.0419 R |
| USDJPY | 1.268 | 2.536 | 0.0059 R | 0.0071 R | 0.0225 R |
| USDCHF | 0.00616 | 0.01233 | 0.0122 R | 0.0146 R | 0.0746 R |
| AUDUSD | 0.00616 | 0.01231 | 0.0106 R | 0.0122 R | 0.0918 R |
| USDCAD | 0.00720 | 0.01440 | 0.0125 R | 0.0139 R | 0.0688 R |
| NZDUSD | 0.00567 | 0.01135 | 0.0132 R | 0.0141 R | 0.1401 R |

Implications. (i) For daily-horizon rules the observed-spread cost is about 0.006-0.013 R, small beside an expected edge that must reach ~0.13 x mean|R| for PF 1.30; the static snapshot is 2-10x larger and is the real cost uncertainty. (ii) Financing is not small: for a 1-4 percent annual rate differential the arithmetic cost is about 0.0015-0.008 R per calendar day, so a 10-trading-day (14-calendar-day) hold against the carry can cost 0.02-0.11 R, more than the spread. (iii) For intraday rules (SS-1, SS-2) the expected gross effect is a small fraction of R, so spread at the specific opening hours decides the outcome.

## 3. Cost model (CSC `costs`, frozen with the specifications)

| Layer | Primary treatment | Stress or scenario |
|---|---|---|
| Executable prices | Long at ask = mid + s/2, short at bid = mid - s/2; stops trigger on the executable side | If bid/ask history is acquired, use the observed bid and ask open of the entry/exit bar directly instead of mid +/- s/2 |
| Spread by pair, session, state | s from the per-pair, per-session-bucket median of observed bar-open spreads; session buckets defined in section 3's note (Asia, London, overlap, New York afternoon, rollover) | p95 of the same bucket; static snapshot; 1.5 x primary; rollover and high-volatility windows from section 5 |
| Slippage | Fraction phi of the spread, adverse, at market entry, market exit and stop fills | phi in {0, 0.5, 1.0}; stop gap fills at the next executable open (no better-than-stop fills) |
| Entry timing and latency | Entry at the H1 open 60 minutes after the decision instant; covers the observed scanner delays (27.5 s to 20.8 min, median 3.2 min, 14 real signals) | +30 and +120 minute entry sensitivity; empirical delay draws from observer logs mapped to the next H1 open |
| Financing | Daily at each 17:00 New York roll, Wednesday = 3 days; proxy rate = policy-rate differential (FRED short-rate series, `carry_system/fred_rates.py`) plus provider markup 0, 1, 2 percent per annum | Direction-dependent; reported separately from spread; prospective evidence from daily snapshots of provider financing rates |
| Weekend closures and delayed exits | Frozen closure-delayed exit; daily horizons are multiples of 5 trading days so exits on Monday-Thursday are never planned into the weekend | Weekend gap distribution in R; share of closure-delayed exits per hypothesis; stop-gap excess reported |
| Concurrent and correlated exposure | Equal 1R risk per trade; net R per currency and effective independent positions reported (protocol section 8) | Management-set caps simulated as scenarios: maximum positions per currency and in total |

Session buckets (London local time, consistent with the CSC placebo windows): Asia = 23:00-08:00; London = 08:00-13:00; London-New York overlap = 13:00-16:00; New York afternoon = 16:00-21:00; rollover = 21:00-23:00 (16:00-18:00 New York). They are conventions for pooling spread observations, not trading windows.

## 4. Evidence grades (carried in every stage report)

| Grade | Basis | Use |
|---|---|---|
| G0 | Static snapshot only | Stage 2 PROVISIONAL |
| G1 | 5-day observed sample added as a scenario | Scenario only |
| G2 | Bid/ask H1 candles 2021-12-05 to 2026-12-03 (acquisition A1) | Stage 2 primary, no longer provisional |
| G3 | G2 plus stress windows (acquisitions A2, A3) | Stage 2 stress and Stage 3 |
| G4 | Prospective observed quotes and financing snapshots at decision, entry and exit | Stage 4 qualification |

## 5. Proposed bounded additional data acquisition (NOT STARTED, needs D2)

All sources are the free OANDA practice API already used in earlier phases (no paid data), through the existing hardened platform (atomic writes, partition verification, manifest hashes, fixed-size chunking, error logging).

| ID | Content | Requests | Storage | Purpose |
|---|---|---|---|---|
| A0 | Probe: H1 bid/ask for 7 pairs at two dates (the oldest window start and a mid-window date), 14 requests | 14 | negligible | Confirm that bid/ask history exists for 2021-12-05 onward and compare its mid with the stored mid |
| A1 | H1 bid/ask candles (`price=BA`), 7 pairs, 2021-12-05 to 2026-12-03, in the platform's existing 15-day H1 chunks | about 860 (about 123 chunks x 7 pairs, the same chunking as Phase 2's H1 pull); about 60 if the A0 probe shows larger chunks are accepted | about 40 MB (stored H1 mid is about 20 MB) | G2: bar-open spread by pair and hour of week; real bid/ask highs and lows for stop triggers; entry-bar spreads |
| A2 | M1 bid/ask, rollover windows 16:30-18:30 New York on 40 days stratified across years and the US/UK daylight-saving regimes, 7 pairs | 280 | under 20 MB | Rollover spread and widening profile |
| A3 | M1 bid/ask, +/-2 hours around 60 scheduled-event days (first-Friday US employment releases and central-bank decision days from public schedules only; any day whose date needs a paid calendar is dropped), 7 pairs; plus 175 pair-days around the largest realised-range hours (the 5 largest daily-range days per pair-year, chosen from H1 mid ranges, a market statistic) | 420 + 175 = 595 | under 60 MB | High-volatility and event spread/slippage stress |
| A4 | FRED short-rate series for the 8 currencies (free) | 8 | negligible | Financing proxy |
| A5 | Daily read-only snapshot of provider financing and spread fields per instrument (prospective) | 1 per day | negligible | Prospective financing evidence; no orders are placed |
| Total A0-A4 | | about 1,760 requests (about 960 with larger H1 chunks) | about 120 MB | |

Rate limits and runtime follow the Phase 2 experience (1,282 chunks acquired without error); acquisition is a few hours of unattended local runtime, to be measured in the A0 probe. The droplet and production services are not used. The acquisition reuses `data_platform.acquire_range`; it would need a price-component option (bid/ask) and bid/ask partition schema, a Stage 0 platform extension rather than a redesign. Measurement and production code are untouched.

**Authorisation is requested separately (D2) and nothing here starts without it.** If D2 is declined, Stage 2 proceeds at grade G0/G1 and every Stage 2 result is PROVISIONAL; no candidate may be nominated for Stage 4 on provisional cost evidence alone.

## 6. Prospective execution evidence (Stage 4)

The frozen candidate pipeline, run as a recorder (no orders), must log for every signal: decision instant, entry-bar instant, quoted bid and ask at those instants and at exit and during the stop-monitoring interval, the spread, the financing rate snapshot, and the measured latency from bar close to log. These observed quantities replace the modelled costs for qualification; the modelled costs are retained as stress scenarios.

## 7. What this plan does not do

It does not choose a cost level to favour any hypothesis, estimate any hypothesis' edge, place orders, buy data, or touch production. It does not assert that practice-account quotes equal live retail execution; that residual risk is stated and must be addressed in the Stage 4 freeze package if the qualification claim is intended to apply to a live account.
