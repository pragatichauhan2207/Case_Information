# Case Information: Indian High Court Judgment Portal

Search, explore and understand judgments from India's 25 High Courts in one place.

> **Project status:** this README describes the integrated app being built. The existing code is a Flask portal for the Sikkim High Court. Features and setup steps below are the target design and will work once built.

## Contents

- [Features](#features)
- [Architecture](#architecture)
- [How a request works](#how-a-request-works)
- [Tech stack](#tech-stack)
- [Data source](#data-source)
- [Database design](#database-design)
- [API](#api)
- [Project structure](#project-structure)
- [Setup](#setup)
- [Loading and updating data](#loading-and-updating-data)
- [Roadmap](#roadmap)
- [Limitations](#limitations)
- [Attribution and disclaimer](#attribution-and-disclaimer)

## Features

- **Multi-court search:** filter by High Court, bench, judge, year and outcome.
- **Plain-language search:** an LLM turns a question such as "land cases in Sikkim from 2023" into search filters.
- **Case pages:** case details, plus the judgment PDF and its text.
- **Dashboards:** case counts by court, year, judge and disposal outcome.
- **Summaries and Q&A:** answers built from the judgment text, with sources shown.

## Architecture

```mermaid
flowchart TD
    U[User] --> W[React website]
    W --> A[FastAPI backend]
    A --> DB[(PostgreSQL + pgvector)]
    A --> L[LLM]
    A -->|only if text is not saved| S[(Amazon S3: judgment PDFs)]
    D[Dattam Labs Parquet metadata] --> I[DuckDB import and cleaning]
    I --> DB
```

## How a request works

**Search and dashboards** use only the project database.

**Opening a case:**

1. The backend checks whether the judgment text is already saved.
2. If it is, the text is returned from the database.
3. If not, the backend fetches that one PDF from Amazon S3.
4. It extracts the text, using OCR for scanned pages.
5. It saves the text, so later users get it from the database.
6. If no PDF is found, the case details are shown with "PDF not available".

**Asking a question:** the backend picks the relevant parts of the judgment and asks the LLM to answer from them, showing the sources.

## Tech stack

| Part | Choice |
| --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Backend | Python, FastAPI |
| Database | PostgreSQL with pgvector |
| Data import | DuckDB |
| PDF text | PDF text extraction, OCR for scans |
| AI features | An LLM with retrieval (RAG), LangGraph |

## Data source

The [Indian High Court Judgments](https://github.com/vanga/indian-high-court-judgments) open dataset from Dattam Labs.

- Covers 25 High Courts, about 17.8 million judgments
- Public bucket: `s3://indian-high-court-judgments` (region `ap-south-1`)
- No AWS account or API key needed
- Updated daily
- Licence: CC-BY-4.0

| Path | Contents |
| --- | --- |
| `metadata/parquet/` | Case details, used for import |
| `data/pdf/` | Single judgment PDFs, used on demand |
| `data/tar/` | PDF archives, for bulk processing |

The dataset is large (about 1.25 TiB of archives), so the app does **not** download all PDFs.

## Database design

| Table | Holds |
| --- | --- |
| `courts` | High Courts and their dataset codes |
| `judges` | Judge names |
| `case_types` | Case type values |
| `judgments` | CNR, title, dates, outcome, PDF pointer, saved text |
| `judgment_judges` | Which judges sat on which judgment |
| `chunks` | Text pieces and embeddings for Q&A |

Duplicates are removed using `cnr`, `decision_date` and `order_number`. Older rows without an order number use `cnr` and `decision_date`.

## API

Planned endpoints:

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/courts` | List courts |
| GET | `/api/judgments` | Search with filters and pagination |
| POST | `/api/search` | Plain-language search |
| GET | `/api/judgments/{id}` | Case details |
| GET | `/api/judgments/{id}/text` | Judgment text, fetched on first open |
| POST | `/api/judgments/{id}/ask` | Question and answer with sources |
| GET | `/api/stats` | Dashboard numbers |

## Project structure

```
Case_Information/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI entry point
│   │   ├── routes/          # API endpoints
│   │   ├── services/        # search, PDF fetch, LLM
│   │   └── db/              # models and migrations
│   └── requirements.txt
├── frontend/                # React app
├── pipeline/                # dataset import and cleaning
└── README.md
```

## Setup

**You need:** Python 3.11+, Node.js 20+, PostgreSQL with pgvector, and Tesseract for OCR.

```bash
git clone https://github.com/pragatichauhan2207/Case_Information.git
cd Case_Information
```

Create `backend/.env` and never commit it:

```
DATABASE_URL=postgresql://user:password@localhost:5432/caseinfo
LLM_API_KEY=your-key
```

Backend:

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Loading and updating data

Load one court and year at a time. Court codes are listed in the dataset's `high_courts.csv`; replace `~` with `_` in S3 paths.

```bash
aws s3 sync s3://indian-high-court-judgments/metadata/parquet/ ./data/parquet \
  --exclude "*" --include "year=2024/court=XX_Y/*" --no-sign-request
```

Run the same command on a schedule to fetch only new or changed files, then import them.

## Roadmap

- [ ] Import and clean one small court
- [ ] FastAPI search and dashboard endpoints
- [ ] React search, case and dashboard pages
- [ ] PDF fetch and text saving on first open
- [ ] Plain-language search
- [ ] Summaries and Q&A with sources
- [ ] Add the remaining High Courts in stages
- [ ] Scheduled data updates

## Limitations

- Covers High Courts only, not the Supreme Court, district courts or Acts.
- Search inside judgment text covers only saved text.
- The first opening of a case is slower, especially for scanned PDFs.
- Completeness depends on the source dataset.
- The full dataset needs paid database hosting.

## Attribution and disclaimer

Judgment data comes from the Indian High Court Judgments dataset by [Dattam Labs](https://dattam.in), licensed under CC-BY-4.0.

This is an educational project, not legal advice. AI summaries can be wrong. Always check the official court record.
