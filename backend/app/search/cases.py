"""One case with its details."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Case, CaseDetail, CaseJudge, Court, Judge


def case_view(session: Session, case_id: int) -> dict | None:
    """The saved case and its details, or None if there is no such case."""
    found = session.execute(
        select(Case, Court.name)
        .join(Court, Court.id == Case.court_id)
        .where(Case.id == case_id)
    ).one_or_none()
    if found is None:
        return None
    case, court = found

    detail = session.get(CaseDetail, case_id)
    judges = session.scalars(
        select(Judge.name)
        .join(CaseJudge, CaseJudge.judge_id == Judge.id)
        .where(CaseJudge.case_id == case_id)
        .order_by(Judge.name)
    ).all()
    return {
        "id": case.id,
        "title": case.title,
        "case_number": case.case_number,
        "cnr": case.cnr,
        "court": court,
        "year": case.year,
        "bench": case.bench,
        "decision_date": case.decision_date,
        "disposal_nature": case.disposal_nature,
        "description": detail.description if detail else None,
        "pdf_link": detail.pdf_link if detail else None,
        "judges": list(judges),
    }
