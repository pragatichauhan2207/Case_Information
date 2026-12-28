# Architecture

```mermaid
flowchart LR
    U[User] <--> A[FastAPI backend]
    A <--> R[(Redis)]
    A <--> DB[(PostgreSQL)]
    A -->|if missing| S[(AWS S3, public)]
    A --> L[LLM provider]
```

| Store | Holds | Note |
| --- | --- | --- |
| PostgreSQL | Courts, slim index, details, judges, text, chunks, embeddings, summaries, fetch status | main database |
| Redis | Repeated search results, short time | safe to lose |
| AWS S3 | Source metadata and PDFs | read only; PDFs are not stored by us |

## Flows
**Search:** Redis, then PostgreSQL. Search never waits for S3, because the slim index is already loaded.

**Open a case:** return saved details and text. If missing, fetch from S3, save, return. Text is extracted once.

## Code layout (proposed)
```
backend/app/
  main.py
  config.py        # settings and court codes
  db/              # models, session
  routes/          # HTTP endpoints only
  services/        # search, fetch, pdf, stats, llm
  loader/          # slim index loading scripts
backend/alembic/
backend/tests/
```
No court gets its own code path. Sikkim is only the first load test.
