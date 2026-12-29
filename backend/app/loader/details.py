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


def ensure_case_details(
    sessions: sessionmaker,
    connection: duckdb.DuckDBPyConnection,
    case_id: int,
    root: str = S3_ROOT,
) -> bool:
    """Make sure the details of a case are saved.

    Returns False if the case does not exist or the source no longer has it.
    The source is read only if the details are not saved yet.
    """
    with sessions() as session:
        if session.get(CaseDetail, case_id) is not None:
            return True
        found = session.execute(
            select(Case, Court.code)
            .join(Court, Court.id == Case.court_id)
            .where(Case.id == case_id)
        ).one_or_none()
    if found is None:
        return False
    case, court_code = found

    raw = _source_row(connection, case, court_code, root)
    if raw is None:
        return False

    with sessions.begin() as session:
        session.execute(
            insert(CaseDetail)
            .values(
                case_id=case_id,
                description=clean_text(raw["description"]),
                pdf_link=clean_text(raw["pdf_link"]),
                fetched_at=datetime.now(timezone.utc),
            )
            .on_conflict_do_nothing()
        )
        _save_judges(session, case_id, judge_names(raw["judge"]))
    return True


def _source_row(connection, case: Case, court_code: str, root: str) -> dict | None:
    """Find the source row that the slim index row came from."""
    wanted = (case.cnr, case.decision_date, case.case_number)
    matches = []
    for raw in read_case_rows(connection, court_code, case.year, case.cnr, root=root):
        row = clean_row(raw)
        if (row["cnr"], row["decision_date"], row["case_number"]) == wanted:
            matches.append(raw)
    # Among repeated rows, take the one with the longest description.
    return max(matches, key=lambda raw: len(raw["description"] or ""), default=None)


def _save_judges(session: Session, case_id: int, names: list[str]) -> None:
    """Save new judge names and link all of them to the case."""
    if not names:
        return
    session.execute(
        insert(Judge).values([{"name": name} for name in names]).on_conflict_do_nothing()
    )
    ids = session.scalars(select(Judge.id).where(Judge.name.in_(names))).all()
    session.execute(
        insert(CaseJudge)
        .values([{"case_id": case_id, "judge_id": judge_id} for judge_id in ids])
        .on_conflict_do_nothing()
    )
