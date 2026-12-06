# R02 Data Licence Assessment and Reserved-Data Quarantine

Date: 2026-12-06. Companion to `ALPHA_R02_DATA_ACQUISITION_MANIFEST.csv`. Nothing has been acquired. No licence is accepted on a blanket basis; every source is assessed separately for five uses, and commercial redistribution, the fifth, is recorded apart from internal research. Evidence tags: [S] stated on a page I read; [B] my belief; [A] assumption; [unverified] not checked.

## 1. Source-by-source status
| Source | Internal research | Attribution | Retention | Derived data | Commercial redistribution | Status |
|---|---|---|---|---|---|---|
| M01 French Data Library | Probably acceptable (academic resource), but no licence text was found [S] | Cite Fama and French and the library | Keep raw file, hash, date | Unclear; underlying CRSP and ICE/Ibbotson data may carry separate terms [B] | Unknown: treat as not permitted | CLARIFICATION REQUIRED before acquisition |
| M02/M03 Fed H.15 (Board) | Expected acceptable: Board website content is generally public domain, citation requested [S] | Cite the Board and retrieval date | Keep raw file, hash, date | Expected acceptable | Not restricted for the Board source [S]; confirm the series notice | Expected CLEAR; confirm before acquisition |
| FRED copy of DGS10 / DGS1MO | Series tagged "Public Domain: Citation Requested" [S]; the FRED site also carries a generic copyright and terms notice [S], so the two must be reconciled | Cite FRED, series id and the Board | As above | As above | Check FRED terms and series notes | Prefer the Board's download; FRED optional |
| M04 Damodaran | No licence statement retrieved | Cite the author | Keep raw file | Validation statistics only | Unknown | Optional, low priority |
| M05 Shiller | Not assessed (site unreachable) | n/a | n/a | n/a | n/a | EXCLUDED |

FRED series classification (D3): DGS10 and DGS1MO republish Board of Governors H.15 data. FRED records the classification per series; for these the tag is public domain with citation requested, while the site-wide copyright notice still applies to FRED's own presentation. Action: at acquisition time, record the exact series-page wording and the site's terms text, with retrieval date, in the licence ledger. Using the Board's own H.15 file avoids the ambiguity.

## 2. Clarification requests for management to send (drafts; not sent by Project Alpha)
**To the French Data Library maintainers.** "We intend to use the monthly Mkt-RF and RF series from F-F_Research_Data_Factors for internal, non-public research on trend-following overlays, with citation. Please confirm (1) internal research use, (2) whether derived monthly return series computed from the file may be kept in internal systems, (3) whether results and summary statistics may appear in commercial research products, (4) any restrictions inherited from CRSP or ICE/Ibbotson, and (5) the preferred citation."

**To the Board (only if the website terms leave doubt).** "Please confirm that H.15 constant-maturity yields may be downloaded, stored and used in derived return series and published research with citation to the Board."

Alternatives if clarification is negative or absent: use only public-domain Board series for cash and bond. For equity no free public-domain total-return substitute has been identified, so R02 would pause rather than substitute a price-return series (the lab rejects price-return substitution by design).

## 3. Acquisition rules (when and if approved)
No credentials created or used. No paid acquisition. Only files named in the manifest; one retrieval each into a quarantine directory; record URL, timestamp, size, SHA-256, licence ledger entry and the exact terms text; never overwrite a raw file; unpack nothing outside the quarantine.

## 4. Reserved-data quarantine protocol for Z
1. The acquisition runner is separate from lab code, computes no statistic and prints no value.
2. After retrieval it splits the raw files into read-only E/P analysis inputs and a sealed Z file whose hash is recorded in the ledger.
3. The Z file lives outside the analysed paths with filesystem permissions removing read access for analysis processes; the lab refuses to import any file lacking a ledger release record.
4. Release requires a written management decision naming the specification hash and purpose; the access ledger (item E2 of the Codex assignment) records it, consumption is fail-closed, and a repeat is permitted only as recorded deterministic reproduction.
5. Until the runner and ledger exist and pass independent verification, no real data are acquired at all, so Z cannot be exposed accidentally.
6. Limit: the most recent months of these monthly series are visible in public sources. Quarantine controls access within the programme, not the researcher's general market knowledge, which the exposure declaration states.

## 5. Open items
Management to authorise the clarification requests; confirm whether acquisition of the Board files may proceed without further clarification; decide whether M04 is worth any effort. Until then R02 stays stopped before data acquisition.
