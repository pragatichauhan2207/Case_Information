# Case Information

A backend service to search, open and understand judgments of all 25 Indian High Courts.

> **Status:** in development, starting with setup (M0). The features below describe what is being built.

## Why

People usually remember a party name, not the court or year of a case. Case Information is designed to search all 25 High Courts from a name, case number or CNR.

## Planned features

- **Search** by party name, case number or CNR, with optional court and year
- **Spelling tolerance** for party names
- **Suggestions** while typing
- **Plain-language search**, where a sentence is turned into filters
- **Case pages** with details, the judgment PDF and its text
- **Statistics** by year and result
- **Summaries** of long judgments
- **Question answering** based on the judgment itself, with page numbers

## Scope

The current work is backend only. The website comes later.

## How it works

```mermaid
flowchart LR
    U[User] <--> A[FastAPI backend]
    A <--> R[(Redis)]
    A <--> DB[(PostgreSQL)]
    A -->|if missing| S[(AWS S3)]
```

1. The user enters a name, case number or CNR.
2. The backend searches the project database and returns results.
3. When a case is opened, missing details and the PDF come from S3.
4. The PDF text is extracted once and saved.

## Where data lives

| Store | Holds |
| --- | --- |
| PostgreSQL | Courts, slim index, case details, judges, text, chunks, embeddings, summaries, fetch status |
| Redis | Results of repeated searches, for a short time |
| AWS S3 (public, read only) | Source PDFs and metadata |

PDF files are not stored by this project. The **slim index** holds the name, case number, court and year of every case, so that the first search is fast.

## Tech stack

| Part | Choice |
| --- | --- |
| API | Python, FastAPI |
| Database | PostgreSQL with `pg_trgm` and `pgvector` |
| Tables and migrations | SQLAlchemy, Alembic |
| Cache | Redis |
| Data loading | DuckDB |
| PDF text | PyMuPDF (licence to be checked), Tesseract OCR for scans |
| AI features | An LLM with retrieval (provider not chosen yet) |

## Search and AI design

- Case numbers and CNRs use exact match.
- Names use word search. Trigram search is used only for spelling mistakes.
- Results come 20 per page, and repeated searches are cached.
- Suggestions start at 3 letters and come from a table of unique party names.
- Short judgments are sent to the LLM in full. Long ones are split into chunks, and only the matching chunks are sent.
- Each summary is created once and saved.
- If an answer is not in the judgment, the service should say so.

### Speed targets and estimates

These have not been measured yet.

| Action | Time |
| --- | --- |
| Search | under 0.3 s (target) |
| Opening a new case | 5 to 15 s |
| Scanned PDF | 30 s to a few minutes |
| AI answer | 5 to 20 s |

## Data source

[Indian High Court Judgments](https://github.com/vanga/indian-high-court-judgments), a public dataset from Dattam Labs, licensed under CC-BY-4.0.

Bucket: `s3://indian-high-court-judgments`
