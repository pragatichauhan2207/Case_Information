"""Load the slim index into the cases table, one court and year at a time."""

import re
from datetime import datetime, timezone

import duckdb
from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session, sessionmaker

from app.db.models import Case, Court, FetchStatus
from app.loader.clean import clean_row, remove_duplicates
from app.loader.courts import s3_code
from app.loader.source import S3_ROOT, read_cases

BATCH_SIZE = 2000


def available_years(
    connection: duckdb.DuckDBPyConnection, court_code: str, root: str = S3_ROOT
) -> list[int]:
    """List the years for which the source has files for this court."""
    pattern = f"{root}/year=*/court={s3_code(court_code)}/bench=*/*.parquet"
    files = connection.execute("SELECT file FROM glob(?)", [pattern]).fetchall()
    return sorted({int(re.search(r"year=(\d+)", path).group(1)) for (path,) in files})


def upsert_cases(session: Session, rows: list[dict]) -> None:
    """Insert rows. A row with the same unique key is updated instead."""
    for start in range(0, len(rows), BATCH_SIZE):
        statement = insert(Case).values(rows[start : start + BATCH_SIZE])
        statement = statement.on_conflict_do_update(
            constraint="uq_cases_court_cnr_decision_date_case_number",
            set_={
                name: statement.excluded[name]
                for name in ("year", "bench", "title", "disposal_nature")
            },
        )
        session.execute(statement)


def save_status(session: Session, court_id: int, year: int, **values) -> None:
    """Create or update the fetch_status row of one court and year."""
    statement = insert(FetchStatus).values(court_id=court_id, year=year, **values)
    statement = statement.on_conflict_do_update(
        index_elements=[FetchStatus.court_id, FetchStatus.year],
        set_=values,
    )
    session.execute(statement)
