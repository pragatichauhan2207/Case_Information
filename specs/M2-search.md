# M2: Search

**Lead:** Rani
**Depends on:** M1

## Objective
Find a case fast by name, case number or CNR.

## Why
It is the main feature.

## Input and output
**Input:** Query, optional court and year, page.

**Output:** 20 results, suggestions and case details.

## Tasks and subtasks
### 1. Search API
- [ ] Detect CNR, case number or name
- [ ] Optional court and year filters

### 2. Matching and ranking
- [ ] Exact match for CNR and case number
- [ ] Word search for names
- [ ] Trigram only when the others find nothing
- [ ] 20 per page with `has_more`

### 3. Cache
- [ ] Redis keyed by normalised query, filters and page
- [ ] Short expiry; search works if Redis is down

### 4. Suggestions
- [ ] Build `party_names` from titles
- [ ] `/suggest` from 3 letters, top 5 to 8

### 5. Case details API
- [ ] Return saved details, else fetch with the M1 function

### 6. Speed
- [ ] Time common searches on full data
- [ ] Check query plans and indexes

## How
- Follow `docs/API_DOCUMENTATION.md` and `docs/DATABASE.md`
- The 0.2 s typing pause belongs to the later frontend

## Responsibility
Rani does all tasks in this milestone, with their tests and doc updates.

## Testing
- Exact, word and misspelled searches
- Filters and paging
- Redis stopped
- Second case open does not call S3

## Deliverables
- `/search`, `/suggest`, `/cases/{id}`
- Speed report

## Definition of Done and acceptance criteria
- Common searches take under 0.3 s (target)
- Court and year are optional
- Tests pass and the work is merged
