# Project Alpha — Multi-Asset Empirical Review (WP29)

Desk research and arithmetic only, 2026-12-06. No data were downloaded, no provider API or credential was used, no strategy was backtested. Numbers per asset class are in `ALPHA_MULTI_ASSET_FEASIBILITY_MATRIX.csv`; the arithmetic is reproducible with `alpha_phase0a/lab/tools/wp29_arithmetic.py` and `wp29_matrix.py`.

## 1. How to read the evidence tags
* **[V]** checked this session against a bibliographic record, abstract, regulator page or vendor page.
* **[S]** search-snippet or secondary-summary level only; treat as a lead, not a fact.
* **[B]** my background knowledge, **not** verified this session.
* **[A]** assumption or estimate, always given as a range.

Most papers were verified at abstract level; I did not read their bodies. Prices, spreads and fees change and some sources conflicted; they are indicative and must be re-checked before any decision rests on them. I did not verify which UK retail instruments a particular broker offers today.

## 2. What cuts across every asset class
1. **Published return premia exist, and they weaken after publication.** McLean & Pontiff (*J. Finance* 2016) study 97 return predictors and find that investors learn from publication and returns fall, without disappearing entirely [V]. Chordia, Subrahmanyam & Tong (*J. Accounting & Economics* 2014) find anomaly returns roughly halved after decimalisation, linked to arbitrage activity; a later study (Auer & Rottmann 2019) finds the US evidence not fully robust [V].
2. **Statistical hurdles for new claims are high.** Harvey, Liu & Zhu (*Review of Financial Studies* 2016): after allowing for the hundreds of factors tried, a new factor needs t > 3.0 [V].
3. **Costs decide what survives.** Lesmond, Schill & Zhou (*J. Financial Economics* 2004): relative-strength strategies trade disproportionately in high-cost securities, creating "an illusion of trading profit opportunities" [V abstract excerpt]. Novy-Marx & Velikov (*RFS* 2016): most anomalies with under 50% monthly turnover keep significant net spreads when designed to limit costs; few higher-turnover ones do [V].
4. **Institutional or fund evidence is not retail evidence.** Bhardwaj, Gorton & Rouwenhorst (*RFS* 2014): over 1994–2012 CTA excess returns net of fees were insignificantly different from zero while gross excess returns were 6.1% [V]. The effect that exists on paper was largely absorbed by fees and costs in the funds that tried to capture it.
5. **Recent trend-following performance has been weak.** One secondary summary of AQR (2019) reports an SG Trend Index Sharpe ratio of 0.05 in 2010–2018 against 0.28 since 2000, attributed to smaller price moves, and Babbedge & Kerson (2019) report a Barclay CTA Index Sharpe of about 0.1 (± 0.3) since March 2009 [S].
6. **Selection bias in our own work.** Backtest overfitting is a documented risk; Bailey & López de Prado (*JPM* 2014) propose a deflated Sharpe ratio and Bailey et al. (*Notices AMS* 2014) a minimum backtest length that rises with the number of trials [V]. Any new programme must count its trials.

## 3. Asset classes

### 3.1 Equity indices
* **Evidence.** Time-series momentum is significant in every one of 58 liquid futures including equity indices, and a diversified time-series-momentum portfolio earns substantial abnormal returns with little exposure to standard factors, doing best in extreme markets (Moskowitz, Ooi & Pedersen, *JFE* 2012) [V]. Value and momentum premia appear across eight markets and asset classes with a strong common factor (Asness, Moskowitz & Pedersen, *J. Finance* 2013) [V]. A 10-month moving-average timing rule on US equities since 1900 is reported to give equity-like returns with bond-like volatility and drawdown (Faber 2007), with a caveat that the window may have been optimised on the US sample [S].
* **Rationale.** Under-reaction followed by delayed over-reaction (MOP abstract) and, for futures, speculators earning from hedgers [V].
* **Costs and retail instruments.** UCITS index ETFs (US-listed ETFs are generally unavailable to UK retail investors without a PRIIPs KID) [V]; index CFDs or spread bets with spreads from about 1 point on one IG page and overnight funding of benchmark rate plus an admin fee (IG's UK worked example uses 3.4%) [S]; micro index futures at about USD 2.25 all-in for a standard E-mini contract and about USD 0.35 exchange fee for a micro [S].
* **Frequency and dependence.** A monthly rule on six major indices gives 72 decisions a year, but at assumed pairwise correlations of 0.6–0.8 only about 1.2–1.5 independent bets.
* **Assessment.** A building block, not a standalone programme.

### 3.2 Energy commodities
* **Evidence.** A collateralised commodity-futures index returned about 5% a year over T-bills in 1959–2004, comparable to US equities, negatively correlated with stocks and bonds and positively with inflation (Gorton & Rouwenhorst, *FAJ* 2006) [V]. Thirteen of 56 momentum strategies were profitable, contrarian strategies were not, and returns were related to backwardation or contango (Miffre & Rallis, *JBF* 2007) [V]. Carry predicts returns in commodities (Koijen, Moskowitz, Pedersen & Vrugt, *JFE* 2018) [V].
* **Rationale.** Compensation for providing price insurance to producers; term-structure and hedging pressure [V abstract].
* **Costs.** CFDs on futures show spreads of roughly 2.8–3 'points' for Brent and natural gas on one IG UK page, labels unclear [S]; futures carry roll and term-structure costs that CFDs embed; commodity ETCs carry roll drag inside the product.
* **Assessment.** A diversifier within a multi-asset trend or carry portfolio; weak standalone retail case.

### 3.3 Precious metals
* **Evidence.** Erb & Harvey (*FAJ* 2013): gold is an unreliable inflation hedge over practical horizons and a weak currency hedge; its real price mean-reverts [V]. Metals sit inside the commodity trend evidence above.
* **Assessment.** An allocation question (is gold in the portfolio and at what weight), not a signal-research programme. Two highly correlated markets give about 1.1–1.25 independent bets.

### 3.4 Agricultural commodities
* **Evidence.** Only the general commodity papers above; I reviewed no agriculture-specific primary source.
* **Retail access.** Limited CFD coverage, likely wide spreads (not verified) [A]; futures need a futures broker.
* **Assessment.** Low priority.

### 3.5 Government bonds and interest-rate instruments
* **Evidence.** Time-series momentum in developed government-bond futures (MOP 2012) [V]; carry predicts returns in global bonds and US Treasuries (Koijen et al. 2018) [V]; Faber's rule applied to 10-year Treasuries since 1973 [S].
* **Instruments.** Gilts held directly [B]; UCITS bond ETFs (one Vanguard hedged global aggregate fund quotes an ongoing charge of 0.08%) [S]; bond CFDs, where the FCA set 30:1 against ESMA's 5:1 for certain government-bond CFDs [V]; bond futures.
* **Assessment.** Useful in the passive benchmark and in a multi-asset portfolio; standalone signal research not recommended.

### 3.6 Liquid individual equities
* **Evidence.** Cross-sectional anomalies exist but decay after publication and were roughly halved after decimalisation (McLean–Pontiff; Chordia et al.) [V]; high-turnover anomalies mostly fail after costs (Novy-Marx–Velikov) and momentum profits may be an illusion once costs are counted (Lesmond et al.) [V].
* **Retail.** Directly held shares in tax wrappers [B], share CFDs (short selling and leverage, lower leverage caps) [V partially], UCITS factor ETFs. Survivorship-free equity histories are paid [B]; UK stamp duty on purchases [B].
* **Assessment.** Weakest net-of-cost evidence for an active retail programme; factor ETFs are the only low-friction form.

### 3.7 Foreign exchange (comparison control)
* **Evidence.** Our eight hypotheses were not established (Stage 1). The fix-time pattern is a liquidity premium earned by dealers; the client-market trader's cost-adjusted returns are significantly negative (Krohn, Mueller & Whelan 2024, published manuscript) [V]. Daily technical rules show "substantial predictability and excess profitability" in the abstract of Hsu, Taylor & Wang (2016), with variation across periods and currencies and no cost statement in the abstract [V]. Intraday rules show no excess return after realistic costs (Neely & Weller 2003) [V].
* **Dependence.** Seven USD pairs give roughly 1.35–2.5 independent bets under the assumed correlations.
* **Assessment.** Closed for new strategy discovery; retained as the comparison control and the reusable infrastructure.

## 4. Institutional performance is not achievable retail CFD performance
| Dimension | Institutional futures strategy in the papers | UK retail CFD participant |
|---|---|---|
| Execution cost | Futures commissions of a few dollars per contract, negotiated, near-mid fills in size | Quoted spread on every round trip; wider around releases and rollover (not measured by us) |
| Financing | Margin earns interest; no overnight funding on futures | CFD held overnight pays benchmark plus an admin fee (IG UK example 3.4%) on notional [S] |
| Leverage | Chosen by the manager | Capped by volatility tier (30:1 to 2:1), 50% margin close-out, negative-balance protection (FCA PS19/18) [V] |
| Instruments | Direct futures, swaps, cash securities | CFDs, spread bets, UCITS ETFs/ETCs, directly held securities; US-listed ETFs generally unavailable [V] |
| Client outcomes | n/a | FCA reports about 80% (82% in one sample) of retail CFD accounts lose money [V] |
| Shorting | Natural | Possible through CFDs at a financing cost; not via UCITS ETFs |
| Data | Institutional vendors | Free sources carry personal-use restrictions [S]; paid futures histories are the research requirement |
| Capacity and fees | Fund fees absorb much of gross return (Bhardwaj et al.) | No fund fee but full spread and financing |

A strategy that works in a published futures backtest must be re-costed for the actual retail instrument (ETF long/flat, micro futures, or CFD) before any claim of value.

## 5. Data availability, quality and cost
| Source | What it gives | Licence / cost evidence |
|---|---|---|
| AQR monthly time-series-momentum factors | Published factor returns (original paper's data from January 1985 to December 2009; updated monthly file) | Free dataset page [V]; terms to be read |
| Norgate Data | About 100 futures markets from 11 exchanges, history from about 1980, unadjusted and back-adjusted continuous contracts | Subscription only; price evidence conflicts (USD 270 per 12 months in one listing, USD 30 per month in another) [S] |
| Databento (CME and others) | Historical futures data, OHLCV schemas | From USD 0.50/GB on the vendor page, about USD 2/GB in a third-party article; cost can be checked before querying; historical-licence terms not found [S] |
| Yahoo Finance, Stooq (free) | Daily price histories | Third-party sources describe personal-use restrictions; commercial terms not retrieved [S] |
| UCITS ETF histories | Roughly 15–20 years for the major funds | Free via vendors under personal-use terms [A] |

For any portfolio-level work the long histories (decades) matter far more than frequency; multi-decade index and futures series are the main data requirement.

## 6. What this review cannot conclude
* It does not establish that any strategy would be profitable for a UK retail participant after all costs, tax and behaviour.
* It does not verify current broker spreads, funding or product availability, or tax treatment (not advice).
* It does not read paper bodies beyond the Krohn–Mueller–Whelan manuscript.
* Whether Signal IQ is managing its own capital or supplying signals to others changes the regulatory position materially; I have not assumed either.
