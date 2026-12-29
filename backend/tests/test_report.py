from sqlalchemy import select

from app.db.models import Court
from app.loader.load import save_status
from app.loader.report import court_report, format_report
from test_load import sessions  # noqa: F401  (shared fixture)


def test_report_lists_counts_and_gaps(sessions):  # noqa: F811
    with sessions.begin() as session:
        court_id = session.scalars(select(Court.id).where(Court.code == "11~24")).one()
        save_status(
            session, court_id, 2022, status="ready", source_count=10, loaded_count=9
        )
        save_status(session, court_id, 2023, status="failed")

    with sessions() as session:
        report = court_report(session, "11~24", [2022, 2023, 2024])

    assert report == {
        "years_ready": 1,
        "source_count": 10,
        "loaded_count": 9,
        "not_ready": {2023: "failed"},
        "missing_years": [2024],
    }
    text = format_report("11~24", "Sikkim", report)
    assert "difference: 1" in text
    assert "not loaded: 2024" in text
