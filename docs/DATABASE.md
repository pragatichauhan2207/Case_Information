# Database

PostgreSQL with `pg_trgm` and `pgvector`. SQLAlchemy models, Alembic migrations.

| Table | Columns | Added in |
| --- | --- | --- |
| courts | id, code (unique), name | M0 |
| cases (slim index) | id, court_id, year, bench, cnr, case_number, title, decision_date, disposal_nature | M0 |
| case_details | case_id (PK), description, pdf_link, pdf_key, fetched_at | M0 |
| judges | id, name (unique) | M0 |
| case_judges | case_id, judge_id | M0 |
| fetch_status | court_id, year (unique together), status (loading, ready, failed), source_count, loaded_count, loaded_at, error | M0 |
| party_names | id, name (unique), case_count; built from titles by `python -m app.loader names` | M2 |
| documents | case_id (PK), status (processing, ready, failed), error, processed_at | M3 |
| case_pages | case_id, page_no, text | M3 |
| summaries | case_id (PK), summary, model, created_at | M5 |
| chunks | id, case_id, page_no, position, content, embedding | M5 |

## Indexes
- Unique: (court_id, cnr, decision_date, case_number), `NULLS NOT DISTINCT` (PostgreSQL 15+). Check against real data.
- Exact: cnr; case_number (stored normalised: upper case, no spaces around "/").
- Word search: GIN full-text on title, `simple` configuration.
- Spelling: GIN trigram on title and party_names.name.
- Filters: (court_id, year).

`bench`, `decision_date` and `disposal_nature` are additions to the draft's slim index: they locate the source row and support statistics by result. See OPEN_QUESTIONS.md.

The embedding column size depends on the model, so `chunks` waits for M5.
