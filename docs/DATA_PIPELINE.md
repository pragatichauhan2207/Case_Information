# Data pipeline

Source: `s3://indian-high-court-judgments`, Dattam Labs, CC-BY-4.0, region ap-south-1, public read.

| What | Path | When |
| --- | --- | --- |
| Metadata | `metadata/parquet/year=Y/court=C/bench=B/` | M1 load, and details on demand |
| PDF | `data/pdf/year=Y/court=C/bench=B/` | when a case is opened |

## Slim index load (M1)
1. List the 25 court codes; change `~` to `_` for S3 paths.
2. Read Parquet with DuckDB, only the needed columns, never `raw_html`.
3. Clean dates, names and case numbers; remove duplicates.
4. Upsert in batches, one court and year at a time, recording status in `fetch_status`.
5. Order: Sikkim as first test, then small courts, then all 25.
6. Compare counts with the source; list anything missing.

Loading twice must create no duplicates. A failed court and year can be rerun alone.
The full load runs on a cloud server; laptops hold a sample.

## Updates (M6)
Load new judgments with the same upsert. Schedule: not decided.

## Verify early
- Columns and partitions are the same across courts.
- Where case number comes from, and whether names are in `title`.
- How `pdf_link` maps to the PDF key.
- Size of the slim index (estimate 10 GB or more, not measured).
