# M5: Summary and question answering

**Lead:** Pragati
**Depends on:** M3, M4

## Objective
Make long judgments easy to understand.

## Why
Judgments are long and hard to read.

## Input and output
**Input:** Judgment text and a question.

**Output:** A saved summary, or an answer with page numbers.

## Tasks and subtasks
### 1. Prepare text
- [ ] Short judgment: send full text
- [ ] Long judgment: split into chunks and save embeddings

### 2. Summary
- [ ] Create once, save with model name

### 3. Question answering
- [ ] Use full text or matching chunks of this case only
- [ ] Return page numbers
- [ ] Say when the answer is not there

### 4. Accuracy check
- [ ] Compare answers with judgments on a test set

## How
- Choose the embedding model, then add the `chunks` migration
- Decide the short/long limit by testing

## Responsibility
Pragati does all tasks in this milestone, with their tests and doc updates.

## Testing
- Summary created only once
- Question with no answer in the text
- LLM failure
- Page numbers are correct

## Deliverables
- Two endpoints, migrations, accuracy report

## Definition of Done and acceptance criteria
- If the answer is not in the judgment, the service says so
- Tests pass and the work is merged
