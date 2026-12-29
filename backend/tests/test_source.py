"""The reader is tested on small local Parquet files, so no internet is needed."""

import duckdb
import pytest

from app.loader.source import COLUMNS, read_cases


@pytest.fixture
def connection():
    with duckdb.connect() as connection:
        yield connection


def write_parquet(connection, root, bench, select):
    folder = root / "year=2024" / "court=11_24" / f"bench={bench}"
    folder.mkdir(parents=True)
    path = (folder / "data.parquet").as_posix()
    connection.execute(f"COPY ({select}) TO '{path}' (FORMAT parquet)")


def read_all(connection, root, **options):
    batches = read_cases(connection, "11~24", 2024, root=root.as_posix(), **options)
    return [row for batch in batches for row in batch]


def test_reads_only_needed_columns(connection, tmp_path):
    write_parquet(
        connection, tmp_path, "a",
        "SELECT 'T1' AS title, 'C1' AS cnr, '<p>' AS raw_html",
    )

    rows = read_all(connection, tmp_path)

    assert list(rows[0]) == list(COLUMNS)
    assert rows[0]["title"] == "T1"
    assert rows[0]["bench"] == "a"


def test_missing_column_becomes_none(connection, tmp_path):
    write_parquet(connection, tmp_path, "a", "SELECT 'T1' AS title")
    write_parquet(connection, tmp_path, "b", "SELECT 'T2' AS title, true AS withheld")

    rows = read_all(connection, tmp_path)

    withheld = {row["title"]: row["withheld"] for row in rows}
    assert withheld == {"T1": None, "T2": True}
    assert rows[0]["decision_date"] is None


def test_rows_come_in_batches(connection, tmp_path):
    write_parquet(connection, tmp_path, "a", "SELECT range::VARCHAR AS title FROM range(5)")

    batches = read_cases(connection, "11~24", 2024, root=tmp_path.as_posix(), batch_size=2)

    assert [len(batch) for batch in batches] == [2, 2, 1]


def test_no_files_gives_no_rows(connection, tmp_path):
    assert read_all(connection, tmp_path) == []
