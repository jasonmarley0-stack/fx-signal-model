"""WP35: writes the R02 named data acquisition manifest. Nothing is downloaded; every row is PROPOSED - NOT ACQUIRED."""
import csv, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
COLS = ["manifest_id","role","source","file_or_series_id","access_method","estimated_size","coverage","frequency","currency","return_type","construction",
        "licence_status","attribution","retention","internal_research_use","derived_data","commercial_redistribution","clarification_needed","alternative","segment_use","status"]
rows = [
 ["M01","US equity total return and cash proxy (E)","Kenneth R. French Data Library (Dartmouth)","F-F_Research_Data_Factors_CSV.zip (columns Mkt-RF, RF)","single HTTPS file download from the library page; no account, no API",
  "13,078 bytes (HEAD request, 2026-12)","1926-07 to 2026-09 as listed [S]","monthly","USD","TOTAL_RETURN (market = Mkt-RF + RF)","Market return = Mkt-RF + RF; CRSP value-weighted all US firms; RF from the one-month Treasury bill series",
  "NO EXPLICIT LICENCE STATED on the page [S]; academic research resource; terms unclear","Cite Fama and French; cite the library","keep raw file, hash and retrieval date","expected acceptable but not confirmed in writing","derived monthly series: unclear; keep internal until clarified","UNKNOWN; treat as not permitted until clarified",
  "Written query to the library maintainers on permitted internal and commercial use; underlying CRSP and ICE/Ibbotson data may carry separate restrictions","Alternative: public-domain Federal Reserve series for cash; no free public-domain equity total-return alternative identified","E (warm-up and cash), P, Z","PROPOSED - NOT ACQUIRED"],
 ["M02","US 10-year Treasury yield (all segments)","Federal Reserve Board, H.15 Selected Interest Rates (Treasury constant maturities)","H.15 data download, series 10-year CMT (FRED mirror id DGS10 for convenience)","H.15 Data Download Program file for 10-year CMT, or FRED CSV link for DGS10; no API key",
  "about 250-300 KB for daily history [A]; month-end subset a few KB","1962-01 onwards [S]","daily (month-end value used)","USD (percent per annum)","YIELD ONLY (not a return)","Month-end par yield; constructed total return built under R02-D14 (CONSTRUCTED_TOTAL_RETURN); not a bond index",
  "Federal Reserve Board website content is generally public domain; cite the Board [S]; FRED labels DGS10 'Public Domain: Citation Requested' but its site carries a generic copyright notice","Cite 'Board of Governors of the Federal Reserve System, H.15' and retrieval date; if FRED used, cite FRED and series id","keep raw file, hash and retrieval date","expected acceptable; confirm series-level notice","expected acceptable with citation","No restriction expected for the Board source; confirm for the FRED copy","Read the series-specific FRED notes and the official Board terms and record in the licence assessment; prefer the Board's own download","Damodaran annual returns for validation only (M04)","E (warm-up), P, Z","PROPOSED - NOT ACQUIRED"],
 ["M03","Cash for P and Z (preferred)","Federal Reserve Board, H.15 (1-month Treasury constant maturity)","H.15 1-month CMT (FRED mirror id DGS1MO)","as M02","about 100-150 KB for daily history [A]","2001-07 onwards [B]","daily (month-end value used)","USD","YIELD ONLY","Monthly cash return approximated as month-end 1-month yield divided by 12; stated approximation; M01 RF used for cross-check",
  "as M02","as M02","as M02","as M02","as M02","as M02","as M02","M01 RF as the alternative if clarification of M01 is positive","P, Z; E uses M01 RF","PROPOSED - NOT ACQUIRED"],
 ["M04","Bond validation only","Aswath Damodaran, NYU Stern, historical returns on stocks, T-bonds and T-bills","histretSP.xls (annual)","single file download from the author's page","less than 1 MB [A]","1928 onwards [S]","annual","USD","TOTAL_RETURN (annual) for validation only","Used only to sanity-check the constructed bond series on annual totals; never a decision input",
  "No licence statement retrieved; terms not verified","Cite Damodaran","keep raw file, hash and date","unclear","validation statistics only; do not republish file","UNKNOWN","Confirm with the author if the file would be redistributed; internal validation only","Skip validation and use ex-post plausibility checks","validation only; no segment decision use","PROPOSED - NOT ACQUIRED - OPTIONAL"],
 ["M05","Excluded source","Robert Shiller online data (Yale)","ie_data.xls","not attempted: yale.edu connection refused during the check (2026-12)","not applicable","1871 onwards","monthly","USD","price index plus dividends (total-return needs construction)","not used",
  "unclear; no licence statement retrieved","not applicable","not applicable","not applicable","not applicable","not applicable","Source unreachable; needs terms before use","M01 and M02 already cover the question","not used","EXCLUDED"],
]
with open(os.path.join(ROOT, "ALPHA_R02_DATA_ACQUISITION_MANIFEST.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(COLS)
    for r in rows:
        assert len(r) == len(COLS), (r[0], len(r))
        w.writerow(r)
print(len(rows), "rows")
