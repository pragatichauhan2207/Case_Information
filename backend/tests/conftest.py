"""Point the tests at a separate `<name>_test` database, never the development one."""

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

load_dotenv()

_dev_url = os.environ.get("DATABASE_URL", "")
if _dev_url:
    _test_url = make_url(_dev_url)
    _test_url = _test_url.set(database=f"{_test_url.database}_test")

    _admin = create_engine(
        _test_url.set(database="postgres"), isolation_level="AUTOCOMMIT"
    )
    with _admin.connect() as conn:
        exists = conn.execute(
            text("SELECT 1 FROM pg_database WHERE datname = :name"),
            {"name": _test_url.database},
        ).scalar()
        if not exists:
            conn.execute(text(f'CREATE DATABASE "{_test_url.database}"'))
    _admin.dispose()

    os.environ["DATABASE_URL"] = _test_url.render_as_string(hide_password=False)
