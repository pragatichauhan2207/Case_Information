# Product requirements

## Goal
Find a High Court judgment from a party name, case number or CNR, open it and understand it.

## Scope now
Backend API only, for all 25 High Courts.

## Functional requirements
| ID | Requirement | Milestone |
| --- | --- | --- |
| FR1 | Load a slim index of every case before launch | M1 |
| FR2 | Fetch full details from S3 when needed, then save them | M1, M2 |
| FR3 | Search by name, case number or CNR; court and year optional | M2 |
| FR4 | Spelling tolerance, name suggestions, 20 results per page | M2 |
| FR5 | Case details | M2 |
| FR6 | PDF and extracted text, processed once | M3 |
| FR7 | Plain-language search that returns the filters used | M4 |
| FR8 | Statistics by year and result | M4 |
| FR9 | Summaries created once; answers with page numbers | M5 |
| FR10 | All courts tested, new judgments added, deployed with disclaimer and credit | M6 |

## Targets (not measured)
| Action | Time |
| --- | --- |
| Search | under 0.3 s |
| Opening a new case | 5 to 15 s |
| Scanned PDF | 30 s to a few minutes |
| AI answer | 5 to 20 s |

## Later (do not build now)
Website, accounts, mobile app, saved cases, search history, alerts, Hindi and regional languages, downloads, feedback, payments, usage limits, admin panel, Supreme Court and district courts.

## Before public launch
Security and rate limiting, backups, monitoring, privacy policy, terms and disclaimer (check the DPDP law).
