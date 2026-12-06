# R20 Stage 1 Procurement Business Case: smallest suitable SPY dataset (PURCHASE-READY, STOPPED AT THE PURCHASE GATE)

Date: 2026-12-06. Nothing has been purchased or downloaded; no account or credential exists. Prices were read from public vendor pages on 2026-12-06 and must be re-read at purchase. Companion: `ALPHA_R20_STAGE0_PROTOCOL.md`, `ALPHA_R02_DATA_ACQUISITION_MANIFEST_V2.csv` (M06), `ALPHA_R02_LICENCE_ASSESSMENT_V2.md`.

## 1. Request
Approve purchase of **one** dataset: FirstRate Data LLC, "SPDR S&P 500 (SPY) Datasets: Intraday Bars", at **GBP 199.95** (one-off, as displayed). It serves R20 Stage 1 and the R02 equity series.

## 2. Vendor and product particulars
| Item | Finding | Source |
|---|---|---|
| Vendor / product | FirstRate Data LLC; SPY "Intraday Bars" (storefront item x-spy-etf-ds-2921) | product page |
| Named files | Zipped CSV for 1-minute, 5-minute, 30-minute, 1-hour and 1-day open/high/low/close/volume; unadjusted, split-adjusted and split+dividend adjusted variants (FAQ: unadjusted intraday only for 1-minute and 1-day on the stock page). Exact file names are shown only at delivery; they are recorded in the ledger and verified against section 7 | vendor FAQ and pages |
| Coverage | 2000-01-03 to 2026-12-04 | product page |
| Frequencies | 1m, 5m, 30m, 1h, 1d | product page |
| File sizes | Not published. Estimate for SPY: about 2.6 million regular-session 1-minute rows, roughly 100–200 MB uncompressed in total and 30–60 MB zipped [A] | estimate |
| Bar semantics | Bars stamped at their start time, US Eastern time (EST/EDT); a minute with no trade has no bar; gaps unfilled | FAQ |
| Source of prints | "Collected and aggregated from 25 exchanges (including dark pools)"; FAQ lists the Consolidated Tape System and Consolidated Quote System among sources; not stated whether the closing auction print is in the 15:30–16:00 bar | product page, FAQ |
| Official-close semantics | **Not stated** for stocks and ETFs (the FAQ states official settlement only for futures); daily volume can include after-the-fact trades | FAQ |
| Extended hours | Not confirmed on the pages | FAQ |
| Adjustment methodology | Splits: earlier prices multiplied by the split ratio. Dividends: pre-ex-date prices multiplied by (1 − dividend / prior close). Corporate-action data cover splits and dividends only | ETF dataset page, FAQ |
| Licence | Internal models and databases permitted; research, charts and models built from the data may be distributed; no raw-data resale or redistribution; attribution to FirstRate for published work; perpetual; multi-user only within one institution; commercial use and derivative works (including backtests, AI training) permitted per the FAQ. Residual ambiguity: the agreement also says "for the private use of the Subscriber only". Recorded as a limitation; not clarified with the vendor | licence page, FAQ |
| Retention and derived data | Perpetual storage; derived results may be published with attribution; raw data not redistributable | licence page |
| One-off price | GBP 199.95 displayed (storefront localised; USD price not seen) | product page rendered in the browser pane |
| Recurring | Daily updates USD 99.95 a year after one free month; not needed for a fixed-period study | product page |
| Refunds, discounts | No refunds; no discounts, coupons or custom subsets (so this is the smallest purchasable unit) | licence page, FAQ |

## 3. Alternatives compared
| Option | Coverage | Price (public) | Terms | Verdict |
|---|---|---|---|---|
| **FirstRate SPY** | 2000-01-03 to date; all timeframes | GBP 199.95 one-off | verified (above) | **Recommended** |
| Tick Data US equities | trades and Level I quotes from 1993-01-01; NBBO quotes and 1-minute quote bars from 2004-01-01; dividend-adjustable | not published (request form) | terms page not retrieved | Only candidate covering 1993–1999 and quotes; price unknown; not pursued unless the 1993–1999 gap is judged necessary |
| Databento | order-level history from 2018 [S] | Standard USD 199 a month with 1 year of L1 history; Unlimited USD 4,500 a month | personal/commercial tiers; internal-research coverage not stated | Rejected: cannot cover 2000–2017 |
| AlgoSeek | minute bars from 2020 [S] | not retrieved | n/a | Rejected: coverage |
| Kibot | 1-minute data for over 10 years [S, forum] | a few hundred dollars [S, forum, unverified] | not retrieved | Not pursued: unverified terms and coverage |
| WRDS TAQ (academic) | 1993 onward | institutional subscription | academic terms | Not available without an institution; not pursued |
| Dukascopy CFD ticks | about 2011 onward | free | terms unverified; a different instrument (CFD, vendor-derived) | Not a SPY replication; possible later Stage 3 sidecar |
No alternative covers 1993–1999 at a published price. By management's guidance, an explicitly partial replication (S1, 2000–2013, about two-thirds of the original days) is scientifically sufficient to test whether the effect reproduces; the missing 1993–1999 years are not needed to answer the persistence question.

## 4. 1-minute versus 30-minute data
The vendor sells all timeframes in one purchase at one price, so the marginal cost of the 1-minute bars is zero and the choice is only about use. Primary analysis needs only the 30-minute grid. The 1-minute bars add real value in four places: (1) resolving bar labelling and closing-print semantics (does the 15:59 bar's close equal the 30-minute 15:30 bar's close; is there a 16:00 bar); (2) validating DST and time-zone stamping from the first-bar time each day; (3) the original's first-half-hour realised volatility, built from one-minute returns, for the volatility-conditioned results; (4) robustness to the definition of "price at 10:00" (09:59 versus 10:00 prints). Recommendation: buy the single dataset; use 30-minute bars for the registered primary analysis and 1-minute bars only for the checks above.

## 5. Why this is the smallest suitable purchase
It is the smallest unit the vendor sells for SPY; it covers S1–S4; it matches the original instrument; it carries verified licence terms for internal research and derived results; and at one price it also supplies the R02 equity return series. A cheaper subset does not exist; a more expensive full-period purchase (Tick Data) adds only 1993–1999, which the protocol declares literature-only.

## 6. Costs
One-off GBP 199.95 for SPY. The R02 bond-validation dataset (IEF, GBP 199.95) is a separate R02 item, not part of this request. Update subscription not requested. No other spend.

## 7. Delivery acceptance tests (before any analysis)
(a) File names, row counts, date ranges, SHA-256 recorded; (b) dates 2000-01-03 to 2026-12-04; (c) no bars outside the exchange calendar; (d) timeframe consistency: aggregated 1-minute equals the 30-minute and daily files to within vendor rounding; (e) closing-print and bar-label checks from the protocol (section 4); (f) dividend-adjustment recomputation within 1e-6 of vendor adjusted closes; (g) ex-dividend dates compared with SPY's quarterly pattern; (h) reserved months (2023-01-03 onward) split into a sealed file before any statistic is computed. Failure of (c)–(f) is a stop condition; no refund is available, so the sample check below is advised.

## 8. Risks
No refunds; bar semantics undocumented; licence wording ambiguity about "private use"; the vendor's price display is localised and may differ at checkout; 1993–1999 unavailable; the instrument is SPY, not the retail CFD. Mitigation: free sample inspection first, recorded licence text, price re-read at purchase.

## 9. Decisions requested at the purchase gate
1. Approve the Stage 0 protocol. 2. Approve purchase of the SPY dataset at about GBP 199.95 (re-read at purchase). 3. Optionally approve downloading the vendor's free SPY sample file first (`frd_sample_etf_SPY.zip`; size not shown) to resolve closing-print semantics before paying. This stop is the only gate; nothing is bought or downloaded until you decide.
