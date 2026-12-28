# M6: Final checks and deploy

**Lead:** Rani
**Depends on:** M1 to M5

## Objective
Make it work for real users.

## Why
Features must work for all courts on a live server.

## Input and output
**Input:** Finished features.

**Output:** A live API.

## Tasks and subtasks
### 1. All courts
- [ ] Search and open cases from each of the 25 courts
- [ ] List gaps

### 2. New judgments
- [ ] Load updates without duplicates

### 3. Deploy
- [ ] Server and database in Mumbai
- [ ] Secrets, migrations, data

### 4. Full testing
- [ ] Regression, speed, failure cases

### 5. Legal text
- [ ] Disclaimer and Dattam Labs credit
- [ ] Case-removal contact

## How
- Follow `docs/CLOUD.md`
- Do the launch items in `docs/SECURITY.md` before opening to the public

## Responsibility
Rani does all tasks in this milestone, with their tests and doc updates.

## Testing
- Full test suite
- Update run twice
- Live smoke test

## Deliverables
- Live API, court report, deployment notes

## Definition of Done and acceptance criteria
- The live API works for all courts
- Tests pass and the work is merged
