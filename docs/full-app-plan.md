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
