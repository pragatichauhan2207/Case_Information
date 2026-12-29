"""Fetch the full details of one case from the source, the first time they are needed."""

from datetime import datetime, timezone

import duckdb
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session, sessionmaker

from app.db.models import Case, CaseDetail, CaseJudge, Court, Judge
from app.loader.clean import clean_row, clean_text
from app.loader.source import S3_ROOT, read_case_rows


def judge_names(value: str | None) -> list[str]:
    """Split the source's comma-separated judge list, without repeats."""
    names = (clean_text(part) for part in (value or "").split(","))
    return list(dict.fromkeys(name for name in names if name))
