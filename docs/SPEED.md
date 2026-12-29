# Search speed (M2)

Measured with `python scripts/search_speed.py --explain` on a laptop, PostgreSQL 16 in Docker, **without Redis** (every search reaches the database). Median and worst of 20 runs, after one warm-up run.

Data: 3,891,986 cases from 3 courts (Allahabad 3.44 M, Delhi 0.40 M, Madras 0.05 M, partly loaded). This is a part of the full dataset, not all of it.

| Search | Median | Worst |
| --- | --- | --- |
| CNR | 0.001 s | 0.002 s |
| Case number | 0.001 s | 0.001 s |
| Name, one rare word | 0.016 s | 0.022 s |
| Name, common word ("state", in 3 M titles) | 0.002 s | 0.004 s |
| Name, two words ("state bank") | 0.134 s | 0.142 s |
| Name with court and year | 0.002 s | 0.002 s |
| Misspelt name, common ("sharmaa") | 0.001 s | 0.002 s |
| Misspelt name, rare ("bhattacharjeee") | 0.041 s | 0.044 s |
| No match at all | 0.003 s | 0.007 s |
| Suggestions, 3 letters | 0.058 s | 0.064 s |

All are under the 0.3 s target. Cached searches skip the database.

## What the query plans showed
- **Statistics matter.** Right after the load, "state" took 5.7 s: PostgreSQL had no statistics and sorted 3 M matches. After `ANALYZE cases` it takes 0.5 ms. The loader now runs `ANALYZE` after each load, and `names` runs it for `party_names`.
- **`ix_cases_recent`** (year, decision date, id, newest first) lets PostgreSQL read results in order and stop after one page. Without it, a word in most titles needs a sort of every match.
- CNR and case number use `ix_cases_cnr` and `ix_cases_case_number`. Names use the full-text index; the trigram index serves misspellings and suggestions.

## Risks
- "state bank" is the slowest case. PostgreSQL assumes the two words are independent, so it walks the recency index and throws away about 25,000 rows before it finds 21 matches. The cost grows with the data and with how rare the word pair is; a cold cache will also be slower. **Re-run the script on the full dataset.** If a case goes above 0.3 s, a stored `tsvector` column or a better ordering key is the next step (D11 says a separate search engine only if this is not enough).
- Building `party_names` for 3.9 M cases took about 2 minutes (1.47 M names). Indexes on a loaded table take longer than on an empty one, so run migrations before loading.
