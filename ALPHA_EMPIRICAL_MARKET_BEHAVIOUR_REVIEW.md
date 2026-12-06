# Project Alpha — Empirical Market-Behaviour Review (WP26)

Purpose: identify published, peer-reviewed evidence on repeatable FX behaviour at M15–H4 horizons, what it implies for a retail-cost, USD-pair, H1/H4 research programme, and how far each finding can be relied on. This is a desk review; no market data were examined and nothing here is an approved strategy rule.

## 1. Verification status (read first)
Searches were run on 2026-12-06 against bibliographic records (EconPapers/IDEAS, SNB, Bank of Canada, NBER, journal pages). **I could read the full text of only one source**: the Krohn–Mueller–Whelan Bank of Canada working paper (2021), extracted from its PDF text layer (the table rows were read from garbled text and should be checked against the published paper). Every other source is verified at the level stated in the last column: bibliographic record plus abstract or search-snippet summary. Magnitudes are quoted only where I actually read them. I found no peer-reviewed support for session-open breakouts and say so rather than citing practitioner material. Nothing is assumed to remain profitable.

## 2. Findings that matter for this programme

### 2.1 USD returns around the three major fixes — the one directly applicable, recent, literature-supported intraday finding
Krohn, Mueller & Whelan, "Foreign Exchange Fixings and Returns around the Clock", *Journal of Finance* 79(1), 541–578 (2024); working paper: Bank of Canada SWP 2021-48.
* **Claim.** The US dollar appreciates against all nine currencies studied (AUD, CAD, EUR, GBP, JPY, NZD, NOK, SEK, CHF) ahead of the Tokyo (9:55 JST), ECB-Frankfurt (2:15 pm CET) and London (4:00 pm) fixes and reverses afterwards; a V-shaped foreign-currency / W-shaped dollar pattern. Window t-statistics 4.5–11.7 over 1999–2019 (Refinitiv Tick History; robustness on forwards, CME futures, Refinitiv Matching trades and ICE DX).
* **Size.** "Roughly 2.5 basis points" per day before the fixes and the same afterwards; annualised, the authors report averages of about 6.5% either side of the Tokyo fix and about 5.0% for the ECB and London fixes in 1999–2014 (cumulative window returns in their Table I vary from about 4% to 9%).
* **Persistence — weakening.** In the 2014–2019 subsample the dollar-portfolio window returns were smaller: pre-Tokyo −1.59%, post-Tokyo +2.08%, pre-ECB −3.14%, ECB-to-London −1.52%, post-London +2.16% a year (t = −2.64, 2.25, −2.28, −1.02, 1.62), i.e. roughly 0.6–1.2 bp per day per window. The authors describe the Tokyo reversal as "notably smaller" in 2014–2019.
* **Costs.** Using the full quoted bid–ask spreads in their data the strategy's returns "turn negative", with negative Sharpe ratios; halving the spread gives positive returns (e.g. 2.65%, 0.51%, 2.73% a year for EUR, GBP, JPY) and Sharpe ratios of 0.12–1.03 across windows. The authors note that indicative spreads overstate what large professional traders pay. They also describe the trading as up to four position changes a day.
* **Mechanism.** Dealer inventory risk when intermediating unconditional dollar demand at the fixes.
* **Applicability to this programme.** Directly relevant (USD pairs, windows of several hours, testable on H1). Limits: 1–2.5 bp per window against round-trip retail spreads of ~1 pip (≈ 0.9 bp on EURUSD) means very little survives, and net-of-cost evidence in the later subsample is negative for EUR and GBP at the 50% spread level. Changes to fix methodology and regulatory scrutiny around 2013–2015 are plausible reasons for decay (my background knowledge, not verified here); I have not verified post-2019 persistence.
* **Related.** Evans, "Forex trading and the WMR Fix", *J. Banking & Finance* 87, 233–247 (2018): abstract reports "extraordinary volatility and negative serial correlation" around the fix over about ten years and 21 currencies (abstract level).

### 2.2 Local-trading-hours effect (already screened here as SS-1)
Breedon & Ranaldo, "Intraday patterns in FX returns and order flow", *J. Money, Credit and Banking* 45(5), 953–965 (2013); Ranaldo, "Segmentation and time-of-day patterns in foreign exchange markets", *J. Banking & Finance* 33(12), 2199–2206 (2009). Currencies tend to depreciate during their own local trading hours (domestic agents are net buyers of foreign currency). Abstract-level only; the SNB working-paper abstract describes a "simple, profitable trading strategy" for EUR/USD without addressing costs. **Stage 1's SS-1 tested a version of this on 2021–2026 H1 data: gross mean +0.002R, paired Δ +0.001R, CI −0.009…+0.010, against an assumed cost of about 0.010R.** It is not re-proposed.

### 2.3 Intraday momentum (first to last period)
Elaut, Frömmel & Lampaert, *J. Financial Markets* 37, 35–51 (2018): positive relation between first-half-hour and last-half-hour returns in the **RUB/USD** market on MICEX with explicit trading hours, 2005–2014, attributed to liquidity providers' aversion to overnight positions. Not a 24-hour G10 market; not applicable by construction. SS-2 (a G10 analogue) was not established.

### 2.4 Intraday technical trading rules
Neely & Weller, *J. International Money and Finance* 22(2), 223–237 (2003): out-of-sample intraday rules chosen by genetic programming and linear forecasting show **no evidence of excess returns once realistic transaction costs and trading hours are included**. Hsu, Taylor & Wang, "Technical trading: Is it still beating the foreign exchange market?", *J. International Economics* 102, 188–208 (2016): 45 years of daily data, 30 currencies, empirical bid–ask costs; a third-party summary reports effectiveness declining over time (I did not read the paper's own conclusion). Olson, *J. Banking & Finance* 28(1), 85–105 (2004): moving-average rule profits fell from about 3% a year to about zero by the 1990s (abstract seen via a third-party mirror, unverified against the publisher). Park & Irwin, *J. Economic Surveys* 21(4), 786–826 (2007): of 95 modern studies 56 positive, 20 negative, 19 mixed, with positive findings undermined by data snooping, ex-post rule selection and poor cost/risk estimation. **Taken together: a low prior for any new generic H1/H4 trend or reversal rule.**

### 2.5 Stop-loss and take-profit clustering at round numbers
Osler, *J. Finance* 58(5), 1791–1819 (2003): using data on individual currency stop-loss and take-profit orders, take-profit orders cluster at round numbers and stop-losses just beyond them, which the paper uses to explain why trends reverse at support/resistance and accelerate after crossing (snippet level; the sample years and effect size were not verified by me, and the order data are not available to us). Testable only with sub-hourly prices, which are not stored for the sample window.

### 2.6 Scheduled macroeconomic announcements
Andersen, Bollerslev, Diebold & Vega, *American Economic Review* 93(1), 38–62 (2003): announcement surprises (actual minus expected) shift the conditional mean of USD exchange rates; bad news moves prices more than good news; adjustment is in real time. Relevant but **blocked** here: it needs point-in-time consensus forecasts and releases (not held, not authorised to acquire) and one-minute data; spreads and slippage at release times are not available.

### 2.7 Month-end equity-hedging flows
Melvin & Prins, *J. Financial Markets* 22, 50–72 (2015): the London 4 pm fix identifies when hedging trades cluster, and their direction is inferred from past equity returns (the working-paper version links month-long equity appreciation to currency depreciation before the month-end fix). Mechanism-level only; about twelve events a year makes prospective qualification impossible (see the matrix).

### 2.8 Cross-sectional currency momentum
Menkhoff, Sarno, Schmeling & Schrimpf, *J. Financial Economics* 106(3), 660–684 (2012): up to about 10% a year between past winners and losers, "partially explained by transaction costs", with limits to arbitrage. Monthly horizon and a broad cross-section; not intraday; the weekly analogue (RS-1) was not established here.

### 2.9 Cross-currency lead–lag
Basnarkov, Stojkoski, Utkovski & Kocarev, *Physica A* (2020): one-minute returns; lagged correlations among currency pairs mostly insignificant; significant lags mainly involve stock-index "rates" (snippet level). Consistent with no exploitable lead–lag at H1 or retail latency. Cross rates are deterministic functions of the USD legs.

### 2.10 Intraday seasonality and volatility
Ito & Hashimoto, *J. Japanese and International Economies* 20(4), 637–664 (2006): U-shaped intraday activity and return volatility for Tokyo and London participants (EBS data on USD/JPY and EUR/USD), with volatility positively related to activity and negatively to the bid–ask spread. This is about **volatility and liquidity, not direction**: it is useful for scheduling and cost modelling, not as a signal. Glattfelder, Dupuis & Olsen, *Quantitative Finance* 11(4), 599–614 (some indexes date it 2010): twelve empirical scaling laws in high-frequency FX data, descriptive statistics of price moves, no tradable-return claim read by me.

### 2.11 Market structure
BIS Triennial Survey 2022: the US dollar is on one side of about 90% of FX trades; electronic brokers account for only about 7% of global turnover. Supports focusing on USD pairs for liquidity but also confirms every USD pair shares one dominant factor.

## 3. Not found
* Peer-reviewed evidence for session-open range breakouts (Asian range, London or New York open) or for generic "volatility expansion then continuation": only practitioner material, which I did not use.
* Any retail-cost-net profitable intraday FX rule with documented persistence after 2019.
* Order-flow data of the type used in Breedon–Ranaldo, Osler and Evans are not available to this programme.

## 4. Summary table

| Source | Behaviour | Horizon | Net of retail cost? | Persistence | Verification |
|---|---|---|---|---|---|
| Krohn et al. (JF 2024) | USD pre-fix up / post-fix down | multi-hour | Negative at full spreads; positive only at ~50% spreads | Weakened in 2014–19; later unverified | Full text of 2021 WP (table text layer) |
| Breedon–Ranaldo (2013), Ranaldo (2009) | Domestic currency weakens in own hours | hourly | Not addressed in abstracts | Stated as persistent over years (abstract) | Abstract |
| Elaut et al. (2018) | First→last-period momentum | 30 min | n/a | RUB only | Abstract |
| Neely–Weller (2003) | Intraday technical rules | intraday | No excess returns | — | Abstract |
| Hsu–Taylor–Wang (2016), Olson (2004), Park–Irwin (2007) | Technical rules | daily | Declining / data-snooping | Declined | Partial abstract / third-party |
| Osler (2003) | Round-number order clustering | minutes–hours | Not assessed | Dated | Snippet |
| Andersen et al. (2003) | Announcement surprises | minutes | Not assessed | — | Abstract |
| Melvin–Prins (2015) | Month-end hedging flows | hours | Not assessed | — | Abstract |
| Menkhoff et al. (2012) | Currency momentum | monthly | Partly cost-explained | — | Abstract |
| Basnarkov et al. (2020) | Cross-pair lead–lag | 1 minute | n/a | mostly insignificant | Snippet |
