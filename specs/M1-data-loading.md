# M1: Data loading

**Lead:** Pragati
**Depends on:** M0
**Before starting:** choose a cloud server for the full load.

## Objective
Load a slim index of all 25 High Courts.

## Why
Search needs data from every court.

## Input and output
**Input:** Parquet metadata on S3.

**Output:** Rows in `cases` and a status per court and year.

## Tasks and subtasks
### 1. Court codes
- [ ] List 25 codes and names
- [ ] Convert `~` to `_` for S3 paths

### 2. Read metadata
- [ ] DuckDB, needed columns only, no `raw_html`
- [ ] Check columns for several courts

### 3. Clean
- [ ] Dates, names, case numbers
- [ ] Remove duplicates

### 4. Load slim index
- [ ] Upsert in batches with `fetch_status`
- [ ] Sikkim first, then small courts, then all 25
- [ ] Measure size and time

### 5. Full details on demand
- [ ] Function that fetches one case's details and saves them

### 6. Repeat safety
- [ ] Load twice; counts unchanged
- [ ] Rerun a failed court and year

## How
- Follow `docs/DATA_PIPELINE.md`
- Command-line loader in `app/loader/`
- Full load on a cloud server; a sample on laptops

## Responsibility
Pragati does all tasks in this milestone, with their tests and doc updates.

## Testing
- Cleaning unit tests
- Load twice without duplicates
- Failed load is marked `failed` and can be rerun

## Deliverables
- Loader, `/courts`, detail fetch function
- Count report with missing data

## Definition of Done and acceptance criteria
- All 25 courts loaded
- Counts match the source and anything missing is listed
- Tests pass and the work is merged
