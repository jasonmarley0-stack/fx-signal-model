# Data Licensing Assessment, Version 2: public terms, alternatives and recommended acquisition route

Date: 2026-12-06. Supersedes `ALPHA_R02_LICENCE_ASSESSMENT.md` (preserved). Responds to management's amendment: **no provider is contacted**; public licence terms were read; where terms stay ambiguous the limitation is recorded and an alternative with clearer rights is preferred. Machine-readable detail: `ALPHA_R02_DATA_ACQUISITION_MANIFEST_V2.csv`. Nothing has been acquired, purchased or downloaded; no account or credential exists.

## 1. Verified usage terms (public pages read this session)
| Source | What the public terms say | Residual limitation | Verdict |
|---|---|---|---|
| Federal Reserve Board website (H.15) | "Generally public domain … may be copied and distributed without permission"; cite the Board; silent on commercial use; logos and insignia excluded | No series-level notice on the H.15 release page; commercial use not addressed | **Clear enough for internal and derived-research use**; record series pages at acquisition |
| FRED copies | Terms prohibit scraping or mining, storing or caching content, and AI/ML development; commercial use of FRED services needs written consent; API key registration required | Series tagged "Public Domain: Citation requested" may be used with citation, but the site terms still govern the copy | **Not used**; the Board's own files avoid both the key and the storage prohibition |
| French Data Library | "Copyright Eugene F. Fama and Kenneth R. French"; no licence, terms or citation statement; no contact details in the retrieved page | Permission cannot be established from public terms; management will not seek clarification | **Not relied on** |
| Damodaran | Usage rules: acknowledgement welcomed; no restrictions; he cautions that the data suit current corporate finance and that he may change methods | Does not describe the T-bond construction | **Usable for supplementary checks only** |
| Welch–Goyal page | No licence or citation statement | Ambiguous | Not relied on |
| GSW yield-curve file (Board) | No terms on the dataset page; Board general statement applies [I]; "not an official statistical release" | Revisions and unclear update status | Optional cross-check only |
| FirstRate Data | Licence agreement: import into databases and internal models allowed; research, charts and models built from the data may be distributed; no resale or redistribution of raw data; attribution to FirstRate for published work; multi-user licence for one institution; FAQ: commercial use and derivative works including backtests permitted, perpetual licence; no refunds | The agreement also says the data is "for the private use of the Subscriber only". The "internal models" clause and the FAQ indicate internal commercial research is covered; redistributing raw bars inside any Signal IQ product would not be | **Terms verified; adequate for internal research and derived results**; do not ship raw data |
| Tick Data | Terms page not retrieved; personal versus commercial unstated | Price not published | Candidate only |
| Databento | Standard plan USD 199 a month with 1 year of L1 history; unlimited USD 4,500 a month; tiers named personal and commercial | History too short | Rejected on coverage |

Commercial redistribution rights are recorded separately in the manifest. None of the recommended sources grants redistribution of raw data; none is needed for internal research. If a Signal IQ research product later embeds raw bars or yields, that is a separate licensing question for the specific source (the Board's public-domain statement is the strongest).

## 2. Equity total-return alternatives, with their terms
There is no free source with a clearly stated licence for US equity **total** returns over 2007–2026. The options are:
1. **French library (free):** copyright notice, no licence. Not relied on.
2. **FirstRate SPY (split+dividend adjusted daily):** terms verified above; GBP 199.95 displayed (storefront localised; USD price not seen); covers 2000-01-03 to 2026-12-04; one purchase also supplies the R20 Stage 1 intraday data. SPY tracks the S&P 500 (large caps), not the CRSP all-cap market, and its returns are net of the fund's expense ratio.
3. **Tick Data / Databento:** covered in section 1; not suitable or not priced.
Recommendation: route 2, accepting the large-cap and ETF-return definition as the P_US equity series (stated limitation).

## 3. Treasury sources
Yields from the Board's H.15 (clear). Total returns are constructed (`ALPHA_R02_CASH_AND_TREASURY_RETURN_CONSTRUCTION.md`). The only clearly licensed way to validate against actual bond-fund returns found is the IEF dataset from the same vendor (GBP 199.95 displayed; from 2002-07-30). Damodaran's annual file and the Board's GSW fit are supplementary and cannot validate the construction independently.

## 4. Recommended acquisition route and cost
| Step | Item | Cost | Status |
|---|---|---|---|
| 1 | M02, M03: Board H.15 ten-year and one-month yields (one DDP query, or the XML zip) | free | conditionally approved by management; requires engineering acceptance first |
| 2 | M06: FirstRate SPY dataset (R02 equity daily series and R20 Stage 1 intraday bars) | GBP 199.95 displayed | needs purchase approval; optional USD 99.95 a year of updates not needed |
| 3 | M07: FirstRate IEF dataset (bond validation) | GBP 199.95 displayed | needs purchase approval; without it no validated bond series exists |
| 4 | M04: Damodaran file (supplementary) | free | optional |
Total one-off for steps 2–3: about GBP 400 (two items at the displayed price; the prices are rendered by the storefront and the USD equivalent and any basket-level tax were not visible [S]). The vendor offers no discounts or custom subsets. Because of the dependence on the vendor's storefront, the price should be re-read at the purchase gate.
**Dependencies on management:** none for the licence questions. The decisions that remain are purchase approvals (steps 2–3), which the directive reserves to the purchase gate, and one optional approval: downloading the free sample files linked from the vendor pages (`frd_sample_etf_SPY.zip`, `frd_sample_etf_IEF.zip`, size not shown) to confirm closing-print semantics and adjustment columns before paying; I have not downloaded them.

## 5. Quarantine and controls (unchanged in substance)
The acquisition runner is separate from lab code, retrieves only the named items, records URL, timestamp, size, SHA-256, order reference and the exact terms text, never overwrites raw files, and seals the reserved months (2023-01 onward for R02; 2023 onward for R20) into a read-only file outside analysed paths. For vendor datasets that contain every period in one file, the split happens at ingestion before any statistic is computed. No acquisition occurs before engineering acceptance.
