# Case Information: full app plan

Dec 22, 2026 · Pragati Chauhan

## What the app does

Anyone can search High Court cases and read them in one place. The plan starts with Sikkim (about 2,500 cases) and adds other courts later.

- **Search:** type plain words, such as "land cases from 2023".
- **Charts:** see case counts by year, judge and outcome.
- **Read a case:** open its details and text.
- **Ask (later):** get a summary or answer with its source shown.

## How it works

Amazon is used only when your database lacks something.

```mermaid
flowchart TD
    U[User on the website<br/>Searches or opens a case] --> B[FastAPI backend<br/>Handles each request]
    B --> D[(Your PostgreSQL database<br/>All case details, saved text)]
    D --> R[Show the answer<br/>Text saved: shown directly]
    R -->|only if text is missing| S[(Amazon S3)]
    S -->|Read the PDF, save its text, then show it| R
```

Before all this: case details are loaded from Dattam Labs Parquet files into your database.

Search and charts use only your database. A PDF is fetched once, the first time anyone opens that case. If no PDF is found, show the case details and say so.

## Tech and data

| Part | Choice |
| --- | --- |
| Website | React, TypeScript, Vite, Tailwind |
| Backend | FastAPI (Python) |
| Database | PostgreSQL, with pgvector for Q&A |
| Data loading | DuckDB in Colab |
| Scanned PDFs | OCR |
| Smart search and answers | An LLM |
| Source | [Dattam Labs High Court dataset](https://github.com/vanga/indian-high-court-judgments), CC-BY-4.0 |

The database keeps details for every loaded case. It keeps text only for opened cases. Credit Dattam Labs on the website.

## Build steps

Steps 1-4 make the college demo.

1. Load Sikkim case details from Parquet, clean them and remove duplicates.
2. Set up PostgreSQL and the FastAPI search and chart endpoints.
3. Build the React pages: search, case page, charts.
4. Add PDF fetch on first open, and save the text.
5. Add plain-language search with the LLM.
6. Add summaries and Q&A with sources.
7. Add more courts, one small court at a time, and schedule data updates.

## Risks and open checks

- [ ] Confirm that court code `11_24` is Sikkim.
- [ ] Test how `pdf_link` maps to the PDF file on Amazon S3.
- [ ] Time one real PDF fetch, including a scanned one.
- [ ] Check the database size before adding large courts.

Search inside judgments covers only opened cases, unless all PDFs are processed in advance.
