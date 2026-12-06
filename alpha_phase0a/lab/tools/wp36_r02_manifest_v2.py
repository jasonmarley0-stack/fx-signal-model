"""WP36: R02 data acquisition manifest V2 (public licence terms read 2026-12-06; no provider contacted; nothing acquired)."""
import csv
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
COLS = ["manifest_id","role","source","file_or_series_id","access_method","estimated_size","coverage","frequency","currency","return_type","construction",
        "licence_status_verified_from_public_terms","attribution","retention","internal_research_use","derived_data_and_results","commercial_redistribution_of_raw_data",
        "price_one_off","price_recurring","clarification_policy","segment_use","status"]
NC = "No provider is contacted; ambiguity is recorded and an alternative preferred"
BOARD_TERMS = ("Board website information is 'generally public domain ... may be copied and distributed without permission'; 'Please cite to the Board as the source' "
               "(Board disclaimer page read 2026-12-06); silent on commercial use; the H.15 release page carries no separate copyright statement; series-level notice to be recorded at acquisition")
FRD_TERMS = ("FirstRate licence agreement read: data may be imported into databases and used in internal models; research, charts and models built from it may be distributed provided raw data are not; "
             "no resale or redistribution to third parties; multi-user licence allows sharing inside one institution; attribution to FirstRate Data required for published work; FAQ says commercial use and "
             "derivative works including backtests are permitted and the licence is perpetual. Residual ambiguity: the agreement text also says the data is 'for the private use of the Subscriber only'; "
             "the FAQ and the 'internal models' clause indicate internal commercial research is covered. Limitation recorded; no clarification requested")
def row(**k):
    r = {c: "" for c in COLS}
    r.update(k)
    bad = set(k) - set(COLS)
    assert not bad, bad
    return r
R = [
 row(manifest_id="M01", role="US equity (route A, not relied on)", source="Kenneth R. French Data Library", file_or_series_id="F-F_Research_Data_Factors_CSV.zip (Mkt-RF, RF)",
     access_method="single HTTPS download, no account", estimated_size="13,078 bytes (HEAD, 2026-12)", coverage="1926-07 to 2026-09 [S]", frequency="monthly", currency="USD",
     return_type="TOTAL_RETURN (Mkt-RF + RF)", construction="CRSP value-weighted all US firms plus bill return",
     licence_status_verified_from_public_terms="Page carries 'Copyright Eugene F. Fama and Kenneth R. French'; no licence, terms of use or citation statement found",
     attribution="cite Fama and French (customary)", retention="not stated", internal_research_use="unclear", derived_data_and_results="unclear", commercial_redistribution_of_raw_data="not stated: treat as not permitted",
     price_one_off="free", price_recurring="none", clarification_policy=NC+"; NOT RELIED ON", segment_use="none", status="NOT PURSUED - AMBIGUOUS LICENCE"),
 row(manifest_id="M02", role="US 10-year Treasury yield (all segments)", source="Board of Governors of the Federal Reserve System, H.15 Data Download Program",
     file_or_series_id="H15 ten-year Treasury constant maturity, daily; DDP series RIFLGFCY10_N.B [B, confirm at acquisition]; alternative file FRB_h15_xml.zip",
     access_method="DDP CSV download link (no API, no key) or the XML zip", estimated_size="a few hundred KB [A]", coverage="1962 onward [S]", frequency="daily; month-end observation used", currency="USD, percent per annum",
     return_type="YIELD ONLY", construction="constructed total return per ALPHA_R02_CASH_AND_TREASURY_RETURN_CONSTRUCTION.md",
     licence_status_verified_from_public_terms=BOARD_TERMS, attribution="cite the Board and the retrieval date", retention="no limit stated; keep raw file, hash and date",
     internal_research_use="permitted by the stated terms", derived_data_and_results="permitted by the stated terms", commercial_redistribution_of_raw_data="not restricted by the stated terms",
     price_one_off="free", price_recurring="none", clarification_policy=NC, segment_use="E warm-up, P, Z (Z sealed)",
     status="CONDITIONALLY APPROVED (management) - NOT ACQUIRED; note the DDP package feature retires 2027-03-31 and the DDP page 2027-07-01"),
 row(manifest_id="M03", role="Cash (all segments)", source="Board of Governors of the Federal Reserve System, H.15 Data Download Program",
     file_or_series_id="H15 one-month Treasury constant maturity, daily; DDP series RIFLGFCM01_N.B [B, confirm at acquisition]", access_method="as M02 (same query)", estimated_size="about 100-200 KB [A]",
     coverage="from mid-2001 [B]; the H.15 page does not state the start date", frequency="daily; month-end observation used", currency="USD, percent per annum", return_type="YIELD ONLY",
     construction="cash return = previous observation yield x days / 365", licence_status_verified_from_public_terms=BOARD_TERMS, attribution="as M02", retention="as M02",
     internal_research_use="as M02", derived_data_and_results="as M02", commercial_redistribution_of_raw_data="as M02", price_one_off="free", price_recurring="none", clarification_policy=NC,
     segment_use="E (from 2001-08), P, Z (Z sealed)", status="CONDITIONALLY APPROVED (management) - NOT ACQUIRED"),
 row(manifest_id="M04", role="Supplementary annual checks", source="Aswath Damodaran, NYU Stern", file_or_series_id="histretSP.xls (historical annual returns on stocks, T-bonds, T-bills)",
     access_method="single file from the author's site", estimated_size="under 1 MB [A]", coverage="1928 onward", frequency="annual", currency="USD",
     return_type="TOTAL_RETURN (annual); T-bond construction not described on the pages read", construction="validation only",
     licence_status_verified_from_public_terms="Usage rules page read: acknowledgement welcomed, no restriction stated; the author says the data suit real-time corporate finance better than historical research and he may change methods in later years",
     attribution="acknowledge the source (requested)", retention="not stated", internal_research_use="not restricted by the stated rules", derived_data_and_results="not restricted by the stated rules",
     commercial_redistribution_of_raw_data="not addressed: do not redistribute the file", price_one_off="free", price_recurring="none", clarification_policy=NC,
     segment_use="supplementary only; no pass/fail role", status="OPTIONAL - NOT ACQUIRED"),
 row(manifest_id="M05", role="Excluded", source="Robert Shiller online data (Yale)", file_or_series_id="ie_data.xls", access_method="not attempted (host refused connection during checks)",
     licence_status_verified_from_public_terms="not retrieved", clarification_policy=NC, segment_use="not used", status="EXCLUDED"),
 row(manifest_id="M06", role="US equity (route B, recommended) and R20 Stage 1 intraday data", source="FirstRate Data LLC, SPY ETF intraday dataset",
     file_or_series_id="'SPDR S&P 500 (SPY) Datasets: Intraday Bars' (storefront item x-spy-etf-ds-2921): 1-minute, 5-minute, 30-minute, 1-hour and 1-day OHLCV; unadjusted, split-adjusted and split+dividend adjusted; file names recorded at delivery",
     access_method="one-off purchase on the vendor storefront with immediate zipped CSV download; needs a customer record but no API credentials; requires management approval at the purchase gate",
     estimated_size="about 100-200 MB uncompressed across timeframes, 30-60 MB zipped [A]", coverage="2000-01-03 to 2026-12-04 (vendor page)", frequency="1m, 5m, 30m, 1h, 1d", currency="USD",
     return_type="TOTAL_RETURN via split+dividend adjusted series; unadjusted kept for dividend derivation",
     construction="vendor ETF page: pre-ex-date prices multiplied by (1 - dividend / prior close); bars stamped at bar start, US Eastern time (vendor FAQ)",
     licence_status_verified_from_public_terms=FRD_TERMS, attribution="credit 'FirstRate Data' as the source of raw data in published work", retention="perpetual per the vendor summary; downloaded data may be stored and used indefinitely",
     internal_research_use="permitted (internal models)", derived_data_and_results="permitted (research, charts, models, backtests; AI training per FAQ) provided raw data are not redistributed",
     commercial_redistribution_of_raw_data="not permitted", price_one_off="GBP 199.95 displayed on the vendor page 2026-12-06 (storefront localised; USD equivalent not shown)",
     price_recurring="optional daily updates USD 99.95 a year after one free month (not needed for a fixed-period study); no refunds", clarification_policy=NC,
     segment_use="R02 equity (daily) and R20 Stage 1; reserved months sealed", status="PROPOSED - PURCHASE REQUIRES APPROVAL - NOT ACQUIRED"),
 row(manifest_id="M07", role="R02 independent bond validation", source="FirstRate Data LLC, IEF (iShares 7-10 Year Treasury Bond ETF) intraday dataset",
     file_or_series_id="'Intraday Bars' for IEF; the daily split+dividend adjusted series is used", access_method="as M06", estimated_size="about 30-60 MB zipped [A]",
     coverage="2002-07-30 to 2026-12-04", frequency="1d used (other timeframes included)", currency="USD", return_type="TOTAL_RETURN (fund)", construction="validation V-3",
     licence_status_verified_from_public_terms=FRD_TERMS, attribution="as M06", retention="as M06", internal_research_use="as M06", derived_data_and_results="as M06", commercial_redistribution_of_raw_data="not permitted",
     price_one_off="GBP 199.95 displayed on the vendor page 2026-12-06", price_recurring="as M06", clarification_policy=NC, segment_use="validation, months 2002-08 to 2022-12 only; reserved months sealed",
     status="PROPOSED - PURCHASE REQUIRES APPROVAL - NOT ACQUIRED"),
 row(manifest_id="M08", role="Not used", source="FRED (Federal Reserve Bank of St. Louis) copies of DGS10 and DGS1MO", file_or_series_id="DGS10, DGS1MO", access_method="API key or site download",
     coverage="as H.15", frequency="daily", currency="USD", return_type="YIELD ONLY",
     licence_status_verified_from_public_terms="FRED terms read: prohibit scraping or mining, storing or caching content, and use to develop AI/ML systems; commercial use of FRED services needs prior written consent; an API key needs registration; series labelled 'Public Domain: Citation requested' may be used with citation",
     attribution="cite FRED and the Board", retention="storing and caching prohibited by the site terms", derived_data_and_results="n/a", commercial_redistribution_of_raw_data="not permitted",
     price_one_off="free", clarification_policy="no API key authorised; the Board's own H.15 files are used instead", segment_use="not used", status="NOT USED"),
 row(manifest_id="M09", role="Optional yield cross-check", source="Board, Gurkaynak-Sack-Wright nominal yield curve dataset", file_or_series_id="feds200628.csv", access_method="single CSV download",
     estimated_size="tens of MB [A]", coverage="1961 onward", frequency="daily", currency="USD", return_type="YIELD ONLY (fitted)", construction="optional second yield-based cross-check",
     licence_status_verified_from_public_terms="Page states no terms of use or copyright; it is on the Board website (general public-domain statement); the model is 'not an official statistical release'; the page's 'Last Update' date (November 2019) is out of date",
     attribution="cite Gurkaynak, Sack and Wright (2006) and the Board", retention="not stated", internal_research_use="not stated", derived_data_and_results="not stated", commercial_redistribution_of_raw_data="not stated",
     price_one_off="free", clarification_policy=NC, segment_use="optional; no decision role", status="OPTIONAL - NOT ACQUIRED"),
 row(manifest_id="M10", role="Candidate, full-period intraday (R20)", source="Tick Data, US equities", file_or_series_id="trades and Level I quotes from 1993-01-01; NBBO quotes and 1-minute quote bars from 2004-01-01",
     access_method="order by year, market or custom symbol list; TickWrite for adjustment", coverage="1993 onward", frequency="tick, 1-minute", currency="USD", return_type="price (adjustable for dividends and splits)",
     construction="candidate to close the 1993-1999 gap", licence_status_verified_from_public_terms="terms page not retrieved; product page does not state personal versus commercial use",
     price_one_off="not published (request form)", clarification_policy=NC, segment_use="R20 optional extension", status="CANDIDATE - NOT PURSUED - PRICE NOT PUBLISHED"),
 row(manifest_id="M11", role="Candidate, not suitable", source="Databento (US equities)", file_or_series_id="historical US equities", access_method="pay-as-you-go or subscription",
     coverage="order-level history from 2018 [S]; Standard plan lists 1 year of L1 history", frequency="tick, bars", currency="USD", return_type="price",
     licence_status_verified_from_public_terms="Pricing page: Standard USD 199 a month (1 year of L1 history); Unlimited USD 4,500 a month; personal and commercial licence tiers exist but the text does not state which covers internal research",
     price_one_off="USD 199 a month (Standard)", clarification_policy=NC, segment_use="not suitable: history too short for 2000-2022", status="REJECTED - COVERAGE"),
 row(manifest_id="M12", role="Candidate, no licence stated", source="Welch-Goyal equity premium dataset (Amit Goyal's page)", file_or_series_id="monthly predictor data to 2025 (ltr/corpr from Bloomberg indices from 2022)",
     access_method="download from the author's page", coverage="1871 to 2025", frequency="monthly", currency="USD", return_type="price/total return (variables not itemised on the page)", construction="possible validation of equity and long bond",
     licence_status_verified_from_public_terms="Page states no licence or citation request", attribution="cite the source papers", price_one_off="free", clarification_policy=NC, segment_use="not relied on", status="NOT PURSUED - NO LICENCE STATED"),
]
with open(ROOT / "ALPHA_R02_DATA_ACQUISITION_MANIFEST_V2.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    w.writerows(R)
print(len(R), "rows")
