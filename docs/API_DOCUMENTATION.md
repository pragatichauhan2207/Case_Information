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

## Status codes
- 202 `{"status":"processing"}`: text is being prepared; retry.
- 404: unknown case, or PDF not in the source.
- 422: invalid input.
- 503: S3 or LLM unavailable.
