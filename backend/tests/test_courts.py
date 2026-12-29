from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from app.config import DATABASE_URL
from app.db.models import Court
from app.loader.courts import COURTS, load_courts, s3_code

BACKEND_DIR = Path(__file__).resolve().parent.parent


@pytest.fixture
def session():
    if not DATABASE_URL:
        pytest.skip("DATABASE_URL is not set")
    command.upgrade(Config(str(BACKEND_DIR / "alembic.ini")), "head")
    engine = create_engine(DATABASE_URL)
    with Session(engine) as session:
        yield session
        session.rollback()
    engine.dispose()


def test_there_are_25_courts():
    assert len(COURTS) == 25
    assert len(set(COURTS.values())) == 25


def test_s3_code():
    assert s3_code("11~24") == "11_24"


def test_loading_twice_creates_no_duplicates(session):
    load_courts(session)
    load_courts(session)

    count = session.scalar(select(func.count()).select_from(Court))
    assert count == 25
