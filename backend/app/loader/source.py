"""Read the case list of one court and year from the dataset's Parquet files."""

from collections.abc import Iterator

import duckdb

from app.loader.courts import s3_code

S3_ROOT = "s3://indian-high-court-judgments/metadata/parquet"

# Only what the slim index needs. raw_html is never read.
COLUMNS = ("title", "cnr", "decision_date", "disposal_nature", "bench", "withheld")

# Read for one case only, when its details are asked for.
DETAIL_COLUMNS = COLUMNS + ("description", "judge", "pdf_link")


def connect() -> duckdb.DuckDBPyConnection:
    """Open a DuckDB connection that can read the public S3 bucket."""
    connection = duckdb.connect()
    connection.execute("INSTALL httpfs; LOAD httpfs; SET s3_region='ap-south-1';")
    return connection


def read_cases(
    connection: duckdb.DuckDBPyConnection,
    court_code: str,
    year: int,
    root: str = S3_ROOT,
    batch_size: int = 5000,
) -> Iterator[list[dict]]:
    """Yield the rows of one court and year in batches.

    A column that a court does not have is returned as None.
    Nothing is yielded if the source has no files for that court and year.
    """
    query = _select(connection, court_code, year, root, COLUMNS)
    if query is None:
        return
    sql, pattern = query

    result = connection.execute(sql, [pattern])
    while rows := result.fetchmany(batch_size):
        yield [dict(zip(COLUMNS, row)) for row in rows]


def read_case_rows(
    connection: duckdb.DuckDBPyConnection,
    court_code: str,
    year: int,
    cnr: str,
    root: str = S3_ROOT,
) -> list[dict]:
    """Return the source rows of one CNR, with the detail columns."""
    query = _select(connection, court_code, year, root, DETAIL_COLUMNS)
    if query is None:
        return []
    sql, pattern = query
    result = connection.execute(
        f"SELECT * FROM ({sql}) WHERE upper(trim(cnr)) = ?", [pattern, cnr]
    )
    return [dict(zip(DETAIL_COLUMNS, row)) for row in result.fetchall()]


def _select(connection, court_code, year, root, columns) -> tuple[str, str] | None:
    """Build the query for one court and year, or None if there are no files.

    A column that this court does not have is selected as NULL.
    """
    pattern = f"{root}/year={year}/court={s3_code(court_code)}/bench=*/*.parquet"
    if not connection.execute("SELECT file FROM glob(?) LIMIT 1", [pattern]).fetchall():
        return None

    source = "read_parquet(?, union_by_name=true, hive_partitioning=true)"
    described = connection.execute(f"DESCRIBE SELECT * FROM {source}", [pattern])
    available = {row[0] for row in described.fetchall()}
    selected = ", ".join(
        name if name in available else f"NULL AS {name}" for name in columns
    )
    return f"SELECT {selected} FROM {source}", pattern
