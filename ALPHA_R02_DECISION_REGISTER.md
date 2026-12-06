# R02 Decision Register

Date: 2026-12-06. Records management decisions (directive "R02 pre-execution review") and what remains open. Status values: APPROVED (management), PROPOSED (Project Alpha, needs approval), OPEN.

| ID | Decision | Status | Effect in V2 specification |
|---|---|---|---|
| R02-D01 | Option A: retain existing criteria and acknowledge statistical limitations | APPROVED | Criteria C1–C6 unchanged; limitation stated in section 2 |
| R02-D02 | INCONCLUSIVE does not justify threshold change or repetition of the same historical experiment | APPROVED | classification.after_INCONCLUSIVE |
| R02-D03 | P_US is the primary universe; no extrapolation to global futures or other portfolio strategies | APPROVED | universe.P_US.not_extrapolable_to |
| R02-D04 | Two registered variants only (MA10, SIGN12) | APPROVED | trial_declaration |
| R02-D05 | Segment boundaries E to 2006-12, P 2007-01 to 2022-12, Z 2023-01 to 2026-11 | APPROVED as proposed (Z end depends on data coverage) | segments |
| R02-D06 | Z separately controlled; explicit management release | APPROVED | Z release control |
| R02-D07 | Document researcher and literature exposure; P not pristine | APPROVED | section 3 declaration |
| R02-D08 | Twelve source-review findings resolved in a versioned specification before freeze | APPROVED; specification amended, engineering pending | A1–A12 |
| R02-D09 | Cost scenario values (5bp spread, 10bp TER) | OPEN [A] | needs verified fund and platform schedules |
| R02-D10 | Episode boundary dates | OPEN [B] | verify against NBER dates before freeze |
| R02-D11 | Return-enhancement standard RE1–RE6 and separate Holm families | PROPOSED | needs approval |
| R02-D12 | Exposure-dominance flag at 50% | PROPOSED [A] | reporting flag only |
| R02-D13 | Executable next-session timing test on daily data | OPEN | separate approval; daily data not in manifest |
| R02-D14 | Bond total-return construction (par-bond from CMT yields) | PROPOSED | acceptable for drawdown screen only |
| R02-D15 | Data sources and licences | OPEN | `ALPHA_R02_DATA_ACQUISITION_MANIFEST.csv`, `ALPHA_R02_LICENCE_ASSESSMENT.md` |
| R02-D16 | Corrective engineering acceptance | OPEN | `ALPHA_CODEX_ASSIGNMENT_R02_PORTFOLIO_LAB.md`; independent verification required |
| R02-D17 | Execution on real data | NOT AUTHORISED | stopped at this gate |
