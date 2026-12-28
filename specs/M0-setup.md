# M0: Setup

**Lead:** both
**Depends on:** nothing

## Objective and why
A shared base that runs on both laptops.

## Status on GitHub `main` (checked 28 December 2026)
| Task | Owner | Status |
| --- | --- | --- |
| Structure and branches | Pragati | Done |
| FastAPI with /health | Pragati | Done |
| PostgreSQL with pg_trgm and pgvector | Rani | Not found in the repository |
| Tables with SQLAlchemy and Alembic | Rani | Not found in the repository |

Check for unpushed local work before adding anything.

## Input and output
**Input:** existing `backend/`. **Output:** API plus a database with empty tables.

## Remaining tasks
### 3. Database
- [ ] `docker-compose.yml` with PostgreSQL 15+ including pgvector
- [ ] Enable `pg_trgm` and `vector` in a migration
- [ ] `.env.example` with `DATABASE_URL`

### 4. Tables
- [ ] Add SQLAlchemy, Alembic and a driver to requirements
- [ ] Models and first migration for the tables marked M0 in `docs/DATABASE.md`

## How
Keep the existing app and `/health`. Add files; do not rebuild the project.

## Responsibilities
Pragati: tasks 1 and 2. Rani: tasks 3 and 4.

## Testing
- `/health` returns ok
- Migration runs on an empty database, and downgrade then upgrade works

## Deliverables
Compose file, `.env.example`, models, migration, `/health` test.

## Definition of Done
- The backend runs on both laptops and migrations create the tables
- Setup steps in the root README work
