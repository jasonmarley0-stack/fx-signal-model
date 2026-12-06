# Project Alpha — R02 Data-Readiness Report

2026-12-06. Companion to `ALPHA_R02_PREREGISTERED_SPECIFICATION.md`. **No data has been downloaded, opened or analysed.** This report records what the free sources are, what their own pages say about use, what the study needs, and what must be approved before acquisition. Management authorised acquisition of suitable free data only *after access boundaries and licence controls are established*; they are not yet established (they need management's approval of the boundaries below), so I have acquired nothing.

## 1. What the study needs (from the specification)
Monthly **total-return** series for US equity, US 10-year government bonds and a risk-free cash rate (primary tier), ideally also developed ex-US equity, real estate and commodities (secondary tier) and GBP UCITS ETFs (tertiary). Each needs: stable identifier, licence-ledger entry, raw-file SHA-256, retrieval date, total-return label, currency, and a point-in-time availability statement. Minimum history for the primary tier: inception to the latest complete month, so that segments E (to 2006-12), P (2007-01 to 2022-12) and Z (2023-01 onward) all exist.

## 2. Source checks (official pages read 2026-12-06; quotes are brief)
| Source | What the page offers | What the page says about terms | Assessment |
|---|---|---|---|
| Kenneth French Data Library (Dartmouth) | US research returns (factors with market and risk-free rate), industry portfolios, international/developed-market factors; international data come from MSCI (1975–2006) and Bloomberg (2007 onward) | Only "Copyright Eugene F. Fama and Kenneth R. French"; no terms of use, licence or citation instruction on the page; start dates not stated on the page | US market and risk-free monthly returns are the natural primary source (start date [B] about 1926, not verified here). **No licence is stated**; underlying vendor rights for the international data are unknown. Treat as personal-research use pending specialist review; do not redistribute |
| Robert Shiller data (shillerdata.com) | Monthly US stock prices, dividends, earnings since 1871, interest rates, CPI, CAPE, a total-return CAPE series | "No licence or formal terms of use"; disclaimer of accuracy, not investment advice; credits S&P, Cowles, BLS and others | Candidate for long-history US equity and a yield series from which a bond total return could be **constructed**. No licence stated. Interest-rate series are probably monthly averages, not month-end [B]: using averages would blur timing, so a month-end yield source is preferred |
| FRED (St. Louis Fed) API terms | Time series including Treasury bill and bond yields | Terms do not address redistribution or caching; series marked "Copyright" may be owned by third parties and need the owner's permission for non-personal use; attribution notice required when the API is used; copies must be destroyed on termination | Usable for personal research of public-domain series; cannot be redistributed as a derived dataset without checking each series' owner. API key would be needed (a credential: I would not create one without approval) |
| AQR datasets page | Monthly and daily factor datasets (value/momentum everywhere, quality, betting against beta) | Page contains no permitted-use statement; links to a general Terms of Use not read | Not needed for R02's primary tier; time-series-momentum factor data not listed on the page fetched |
| Bank of England research datasets | A millennium of macroeconomic data and others | Licence not stated on the page; contact given | Not needed for the primary tier; possible long-history UK series later |
| Damodaran historical returns (NYU Stern) | Annual (not monthly) returns on US stocks, bonds, bills and real estate from 1928 | Terms not on the page; link to usage rules not read | **Validation only** (annual cross-check of a constructed bond return); cannot drive a monthly study |
| UCITS ETF price histories | Exchanges, fund sites, vendors | Not reviewed | Terms vary; scraping prohibited by many sites; likely needs a paid source for clean total-return series. Tertiary tier only |
| Commodity and real-estate total-return indices | Not found among free official sources | n/a | **Not verified**; a free licensed long-history monthly source is not established, so S_GLOBAL may not be fully buildable for free |

**Reading of the evidence.** Several of the best free sources state **no licence at all**. That is not permission and not prohibition: it means a specialist should confirm whether personal-research use, derived statistics, and any later commercial use (pathway B) are acceptable before the data is relied on. The licence ledger (`portfolio_lab/series.py`) requires an entry for every series and will not validate a series without one; for these sources the ledger entry would honestly say "no terms stated; retrieved for personal research; redistribution not permitted by default".

## 3. Readiness verdict by tier
| Tier | Sources identified | Licence status | Point-in-time and quality issues | Ready? |
|---|---|---|---|---|
| P_US (US equity, 10-year Treasury, cash) | French or Shiller equity; a month-end Treasury yield or return; French/FRED risk-free | Not stated (French, Shiller); FRED per-series | Bond total return must be constructed or sourced; revisions to CRSP-based files; monthly-average versus month-end yields | **Sources identified; acquisition awaits management approval of boundaries and the licence reading above** |
| S_GLOBAL | Developed ex-US equity from French (short, from MSCI-based data); real estate and commodities: no free licensed source verified | Not stated or unknown | Currency of foreign equity; index splicing; real-estate and commodity definitions | **Not ready** |
| T_UCITS | Paid or exchange-licensed | Unknown | Launch dates 2008–2012 [B]; GBP-hedged versus unhedged | **Not ready** |

## 4. Controls ready before acquisition (all implemented and tested on synthetic data)
* Licence ledger that rejects any series without an entry; price-return series blocked from total-return use; monthly-index, sorting, duplicate, gap, NaN and ≤ −100% checks; currency conversion with identical-index enforcement.
* Segment guard: approved specification hash required; unapproved months blocked; reserved segment readable once.
* Acquisition protocol (proposed, no action taken): download into an empty quarantine directory; record URL, retrieval time, file size and SHA-256 in the ledger; keep the raw file immutable; derive series in a separate step; never load files from the lab code paths; record every splice.

## 5. Power given the available history (scenario values; table in `ALPHA_R02_POWER_TABLE.csv`)
Primary segment P is about 16 years. At tracking error 4.5% the standard error of annualised excess is about 1.1% (1.4% with a design effect of 1.5). Probability that the 90% lower bound on excess exceeds −1pp: **at true zero excess about 35% (16 years); at true +1pp about 69%; at +2pp about 92%** (computed for 16 years; 29% at zero excess with a design effect of 1.5). In a synthetic world where the rule is designed to work, the probability of passing every criterion over 20 years is about 32%. The study should therefore be expected to return **INCONCLUSIVE** unless the effect is large; the specification says what that outcome means.

## 6. Decisions requested before acquisition
1. Approve the primary universe tier (P_US) and accept that S_GLOBAL and T_UCITS are not ready.
2. Accept, or direct specialist review of, the reading that "no stated licence" sources may be used for personal research only, with no redistribution, and that any pathway-B use needs separate clearance.
3. Approve named files and sources for download (I will state filename, source and size when asking, as the download rule requires), and whether a FRED API key may be created, or whether the US risk-free series should come from the French file.
4. Approve the segment boundaries and thresholds listed in the specification §10.
5. Confirm the cost scenario values or supply fund and platform schedules.

## 7. Limits
Source pages were read through a summarising fetch; terms linked from those pages (FRED website terms, AQR and Damodaran usage rules) were not read. Start dates marked [B] are from memory. No file was opened. Nothing here is legal advice.
