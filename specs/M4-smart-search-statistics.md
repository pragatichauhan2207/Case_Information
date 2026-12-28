# M4: Smart search and statistics

**Lead:** Premshankar
**Depends on:** M2, and M3 reviewed

## Objective
Ask in normal words and see trends.

## Why
Users do not always think in filters.

## Input and output
**Input:** A sentence, or court and year for statistics.

**Output:** Filters with results; counts by year and result.

## Tasks and subtasks
### 1. LLM provider
- [ ] All of Pragati, Rani and Premshankar choose, checking cost and data terms

### 2. Sentence to filters
- [ ] Define a validated filter schema
- [ ] Call the LLM; never generate SQL
- [ ] Fall back to normal search on failure

### 3. Statistics
- [ ] `/stats` by year and result
- [ ] Cache results

### 4. Sentence tests
- [ ] Collect many kinds of sentences with expected filters

## How
- Reuse the M2 search
- Optional saving: simple rules for court and year before calling the LLM

## Responsibility
Premshankar does all tasks in this milestone, with their tests and doc updates.

## Testing
- Filter parsing with a mocked LLM
- Invalid LLM output
- Statistics match database counts

## Deliverables
- `/search/natural`, `/stats`, sentence test set

## Definition of Done and acceptance criteria
- Filters come back with results so a wrong reading can be corrected
- Tests pass and the work is merged
