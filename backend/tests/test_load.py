from pathlib import Path

import duckdb
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, func, select, text
from sqlalchemy.orm import sessionmaker

from app.config import DATABASE_URL
from app.db.models import Case, FetchStatus
from app.loader import load
from app.loader.courts import load_courts

BACKEND_DIR = Path(__file__).resolve().parent.parent


@pytest.fixture
def sessions():
    if not DATABASE_URL:
        pytest.skip("DATABASE_URL is not set")
    command.upgrade(Config(str(BACKEND_DIR / "alembic.ini")), "head")
    engine = create_engine(DATABASE_URL)
    assert engine.url.database.endswith("_test"), "never empty the real database"
    factory = sessionmaker(bind=engine)

    def empty():
        with factory.begin() as session:
            session.execute(text("TRUNCATE cases, fetch_status CASCADE"))

    empty()
    with factory.begin() as session:
        load_courts(session)
    yield factory
    empty()
    engine.dispose()


@pytest.fixture
def source(tmp_path):
    """Three source rows for Sikkim 2024, two of them the same."""
    folder = tmp_path / "year=2024" / "court=11_24" / "bench=a"
    folder.mkdir(parents=True)
    path = (folder / "data.parquet").as_posix()
    with duckdb.connect() as connection:
        connection.execute(f"""
            COPY (
                SELECT * FROM (VALUES
                    ('WP/1/2024 of A Vs B', 'C1', DATE '2024-01-05'),
                    ('WP/1/2024 of A VS B', 'C1', DATE '2024-01-05'),
                    (NULL, 'C2', NULL)
                ) AS t(title, cnr, decision_date)
            ) TO '{path}' (FORMAT parquet)
        """)
        yield connection, tmp_path.as_posix()


def run(sessions, source):
    connection, root = source
    return load.load_court_year(sessions, connection, "11~24", 2024, root=root)


def saved(sessions):
    with sessions() as session:
        count = session.scalar(select(func.count()).select_from(Case))
        status = session.scalars(select(FetchStatus)).one()
    return count, status


def test_available_years(source):
    connection, root = source
    assert load.available_years(connection, "11~24", root=root) == [2024]


def test_load_twice_creates_no_duplicates(sessions, source):
    assert run(sessions, source)
    assert run(sessions, source)

    count, status = saved(sessions)
    assert count == 2
    assert (status.status, status.source_count, status.loaded_count) == ("ready", 3, 2)


def test_failed_load_is_marked_and_can_be_rerun(sessions, source, monkeypatch):
    def broken(*args, **kwargs):
        raise OSError("network lost")

    with monkeypatch.context() as patch:
        patch.setattr(load, "read_cases", broken)
        assert not run(sessions, source)

    count, status = saved(sessions)
    assert (count, status.status, status.error) == (0, "failed", "network lost")

    assert run(sessions, source)
    count, status = saved(sessions)
    assert (count, status.status, status.error) == (2, "ready", None)
