"""Compare what was loaded with the source, and list what is missing."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Court, FetchStatus


def court_report(session: Session, court_code: str, source_years: list[int]) -> dict:
    """Summarise one court from its fetch_status rows.

    source_years are the years the source has files for.
    """
    statuses = session.scalars(
        select(FetchStatus)
        .join(Court, Court.id == FetchStatus.court_id)
        .where(Court.code == court_code)
        .order_by(FetchStatus.year)
    ).all()
    ready = [status for status in statuses if status.status == "ready"]
    tried = {status.year for status in statuses}
    return {
        "years_ready": len(ready),
        "source_count": sum(status.source_count for status in ready),
        "loaded_count": sum(status.loaded_count for status in ready),
        "not_ready": {s.year: s.status for s in statuses if s.status != "ready"},
        "missing_years": sorted(set(source_years) - tried),
    }


def format_report(court_code: str, name: str, report: dict) -> str:
    """Write the report of one court as readable text."""
    difference = report["source_count"] - report["loaded_count"]
    lines = [
        f"{court_code} {name}",
        f"  years ready: {report['years_ready']}",
        f"  source rows: {report['source_count']}, loaded: {report['loaded_count']},"
        f" difference: {difference}",
    ]
    if report["not_ready"]:
        lines.append(f"  not ready: {report['not_ready']}")
    if report["missing_years"]:
        years = ", ".join(map(str, report["missing_years"]))
        lines.append(f"  not loaded: {years}")
    return "\n".join(lines)
