from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text

from app.config import DATABASE_URL

BACKEND_DIR = Path(__file__).resolve().parent.parent
M0_TABLES = {
    "courts",
    "cases",
    "case_details",
    "judges",
    "case_judges",
    "fetch_status",
}


@pytest.fixture
def engine():
    if not DATABASE_URL:
        pytest.skip("DATABASE_URL is not set")
    engine = create_engine(DATABASE_URL)
    yield engine
    engine.dispose()


@pytest.fixture
def alembic_config():
    return Config(str(BACKEND_DIR / "alembic.ini"))


def test_upgrade_creates_tables_and_extensions(engine, alembic_config):
    command.downgrade(alembic_config, "base")
    command.upgrade(alembic_config, "head")

    assert M0_TABLES <= set(inspect(engine).get_table_names())
    with engine.connect() as conn:
        extensions = {
            row[0] for row in conn.execute(text("SELECT extname FROM pg_extension"))
        }
    assert {"pg_trgm", "vector"} <= extensions


def test_downgrade_then_upgrade(engine, alembic_config):
    command.upgrade(alembic_config, "head")
    command.downgrade(alembic_config, "base")

    assert not M0_TABLES & set(inspect(engine).get_table_names())

    command.upgrade(alembic_config, "head")
    assert M0_TABLES <= set(inspect(engine).get_table_names())
