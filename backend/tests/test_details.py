import duckdb
import pytest
from sqlalchemy import func, select, text

from app.db.models import Case, CaseDetail, CaseJudge, Judge
from app.loader import details, load
from test_load import sessions  # noqa: F401  (shared fixture)


@pytest.fixture
def case(sessions, tmp_path):  # noqa: F811
    """One loaded Sikkim case, with its source file."""
    folder = tmp_path / "year=2024" / "court=11_24" / "bench=a"
    folder.mkdir(parents=True)
    path = (folder / "data.parquet").as_posix()
    with sessions.begin() as session:
        session.execute(text("TRUNCATE judges CASCADE"))
    with duckdb.connect() as connection:
        connection.execute(f"""
            COPY (
                SELECT 'WP/1/2024 of A Vs B' AS title, 'C1' AS cnr,
                       DATE '2024-01-05' AS decision_date,
                       'Order text' AS description,
                       'JUSTICE X, JUSTICE Y' AS judge,
                       'court/a.pdf' AS pdf_link
            ) TO '{path}' (FORMAT parquet)
        """)
        root = tmp_path.as_posix()
        assert load.load_court_year(sessions, connection, "11~24", 2024, root=root)
        with sessions() as session:
            case_id = session.scalars(select(Case.id)).one()
        yield connection, case_id, root


def test_judge_names():
    assert details.judge_names("A , B,A,") == ["A", "B"]
    assert details.judge_names(None) == []


def test_details_and_judges_are_saved(sessions, case):  # noqa: F811
    connection, case_id, root = case

    assert details.ensure_case_details(sessions, connection, case_id, root=root)

    with sessions() as session:
        saved = session.get(CaseDetail, case_id)
        assert (saved.description, saved.pdf_link) == ("Order text", "court/a.pdf")
        assert saved.fetched_at is not None
        names = session.scalars(
            select(Judge.name).join(CaseJudge).order_by(Judge.name)
        ).all()
        assert names == ["JUSTICE X", "JUSTICE Y"]


def test_saved_details_are_not_fetched_again(sessions, case, monkeypatch):  # noqa: F811
    connection, case_id, root = case
    assert details.ensure_case_details(sessions, connection, case_id, root=root)

    def fail(*args, **kwargs):
        raise AssertionError("the source was read again")

    monkeypatch.setattr(details, "read_case_rows", fail)

    assert details.ensure_case_details(sessions, connection, case_id, root=root)
    with sessions() as session:
        assert session.scalar(select(func.count()).select_from(CaseDetail)) == 1


def test_unknown_case(sessions, case):  # noqa: F811
    connection, case_id, root = case
    assert not details.ensure_case_details(sessions, connection, case_id + 1, root=root)
