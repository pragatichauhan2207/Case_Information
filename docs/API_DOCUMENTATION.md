# API (proposed contract)

| Method | Path | Purpose | Milestone |
| --- | --- | --- | --- |
| GET | /health | returns `{"status":"ok"}` (exists) | M0 |
| GET | /courts | the 25 courts | M1 |
| GET | /search | `q`, optional `court`, `year`, `page` | M2 |
| GET | /suggest | `q` (3+ letters), up to 8 names | M2 |
| GET | /cases/{id} | details, fetched on first open | M2 |
| GET | /cases/{id}/text | pages of text | M3 |
| GET | /cases/{id}/pdf | streams the PDF from S3 | M3 |
| POST | /search/natural | `{"query":"..."}` returns filters and results | M4 |
| GET | /stats | by year and result; optional `court`, `year` | M4 |
| POST | /cases/{id}/summary | saved summary, created once | M5 |
| POST | /cases/{id}/ask | `{"question":"..."}` returns answer, pages, `found` | M5 |

## Search response
```json
{"items":[{"id":1,"title":"...","case_number":"...","cnr":"...","court":"...","year":2024}],
 "page":1,"page_size":20,"has_more":false}
```
`has_more` is used instead of a total, because counting millions of rows is slow.

## Search (M2)
`q` is detected as a CNR (`SKHC010000012023`, dashes and spaces ignored), a case number (`WP(C)/60/2023`, `WP(C) 60/2023` or `60/2023`) or a name. CNRs and case numbers match exactly. A name must contain all typed words; only if no title has them, a spelling-tolerant (trigram) search runs. `court` is a court code such as `7~26`; `year` is the filing year. Results are newest first, 20 per page. Repeated searches are cached in Redis for 5 minutes; if Redis is down, search still works.

## Suggestions
`GET /suggest?q=sha` returns up to 8 party names (a JSON list of strings) that contain the text, those starting with it first. `q` needs 3 or more characters, else 422. The names come from `python -m app.loader names`, which is safe to run again after loading more data.

## Case details
`GET /cases/{id}` returns the case, its `court`, `bench`, `decision_date`, `disposal_nature`, `judges`, `description` and `pdf_link`. On first open the details are read from S3 and saved; later opens read only the database. 404 for an unknown id, 503 if the source cannot be read.

## Status codes
- 202 `{"status":"processing"}`: text is being prepared; retry.
- 404: unknown case, or PDF not in the source.
- 422: invalid input.
- 503: S3 or LLM unavailable.
