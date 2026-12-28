# M3: PDF to text

**Lead:** Premshankar
**Depends on:** M2

## Objective
Get the text of a judgment once and save it.

## Why
Summaries and answers need the text.

## Input and output
**Input:** A case ID.

**Output:** Saved page text and a status; the PDF on request.

## Tasks and subtasks
### 1. PDF mapping
- [ ] Test how `pdf_link` maps to the S3 key, on several courts

### 2. Extraction
- [ ] Check the PyMuPDF licence
- [ ] Extract text page by page

### 3. OCR
- [ ] Detect pages with no text
- [ ] Run Tesseract on them

### 4. Status
- [ ] Save `processing`, `ready`, `failed`
- [ ] Claim atomically so two requests do not both process
- [ ] Reset stuck jobs

### 5. API
- [ ] `/cases/{id}/text` and `/cases/{id}/pdf` (streamed, not stored)

## How
- Run extraction in the background and return 202 meanwhile
- Keep page numbers for M5

## Responsibility
Premshankar does all tasks in this milestone, with their tests and doc updates.

## Testing
- Text PDF, scanned PDF, missing PDF
- Two requests at once
- Retry after failure

## Deliverables
- Extraction service, two endpoints, migration

## Definition of Done and acceptance criteria
- One case is never processed twice once it succeeds
- Failures can be retried
- Tests pass and the work is merged
