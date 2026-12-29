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
