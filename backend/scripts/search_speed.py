"""Time common searches on the loaded data. Run from backend/.

python scripts/search_speed.py [--explain]

Uses the development database, without Redis, so every search reaches PostgreSQL.
"""

import argparse
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import func, select, text  # noqa: E402

from app.db.models import Case  # noqa: E402
from app.db.session import SessionLocal  # noqa: E402
from app.search.detect import detect  # noqa: E402
from app.search.names import suggest  # noqa: E402
from app.search.query import search  # noqa: E402

RUNS = 20
TARGET = 0.3  # seconds


def sample_searches(session) -> list[tuple[str, str, dict]]:
    """(label, text, filters) for searches that find something in the loaded data."""
    case = session.execute(
        select(Case.cnr, Case.case_number).where(
            Case.cnr.is_not(None), Case.case_number.is_not(None)
        ).limit(1)
    ).one()
    return [
        ("CNR", case.cnr, {}),
        ("case number", case.case_number, {}),
        ("name, one rare word", "kumari", {}),
        ("name, common word", "state", {}),
        ("name, two words", "state bank", {}),
        ("name with court and year", "state", {"court": "7~26", "year": 2023}),
        ("misspelt name, common", "sharmaa", {}),
        ("misspelt name, rare", "bhattacharjeee", {}),
        ("no match at all", "qqqqqqqq", {}),
    ]


def timed(call) -> float:
    call()  # warm up
    times = []
    for _ in range(RUNS):
        started = time.perf_counter()
        call()
        times.append(time.perf_counter() - started)
    return statistics.median(times), max(times)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--explain", action="store_true", help="also print query plans")
    args = parser.parse_args()

    with SessionLocal() as session:
        total = session.scalar(select(func.count()).select_from(Case))
        print(f"{total} cases loaded. Median and worst of {RUNS} runs, target {TARGET} s.\n")
        print(f"{'search':32} {'median':>8} {'worst':>8}")

        for label, typed, filters in sample_searches(session):
            query = detect(typed)
            call = lambda: search(  # noqa: E731
                session, query, filters.get("court"), filters.get("year"), 1
            )
            median, worst = timed(call)
            flag = "" if worst < TARGET else "  <-- slow"
            print(f"{label:32} {median:8.3f} {worst:8.3f}{flag}")

        median, worst = timed(lambda: suggest(session, "sha"))
        print(f"{'suggest (3 letters)':32} {median:8.3f} {worst:8.3f}")

        if args.explain:
            for sql in (
                "SELECT id FROM cases WHERE to_tsvector('simple', coalesce(title, '')) "
                "@@ plainto_tsquery('simple', 'state') ORDER BY year DESC, "
                "decision_date DESC NULLS LAST, id LIMIT 21",
                "SELECT id FROM cases WHERE title %> 'sharmaa' LIMIT 21",
                "SELECT id FROM cases WHERE cnr = 'X'",
            ):
                print("\n" + sql)
                for row in session.execute(text("EXPLAIN (ANALYZE, COSTS OFF) " + sql)):
                    print("  " + row[0])


if __name__ == "__main__":
    main()
