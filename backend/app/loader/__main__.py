"""Command line for the loader. Run from backend/.

python -m app.loader courts
python -m app.loader load --court 11~24 [--year 2024]
python -m app.loader report [--court 11~24]
"""

import argparse
import sys
import time

from sqlalchemy import select

from app.db.models import Court, FetchStatus
from app.db.session import SessionLocal
from app.loader.courts import COURTS, load_courts
from app.loader.load import available_years, load_court_year
from app.loader.report import court_report, format_report
from app.loader.source import connect


def load(court_code: str, year: int | None) -> int:
    """Load one court, all years or one year. Returns the number of failures."""
    connection = connect()
    years = [year] if year else available_years(connection, court_code)
    if not years:
        print(f"The source has no files for court {court_code}.")
        return 1

    failures = 0
    for current in years:
        started = time.perf_counter()
        ok = load_court_year(SessionLocal, connection, court_code, current)
        failures += not ok
        with SessionLocal() as session:
            status = session.scalars(
                select(FetchStatus)
                .join(Court, Court.id == FetchStatus.court_id)
                .where(Court.code == court_code, FetchStatus.year == current)
            ).one()
        result = (
            f"source={status.source_count} loaded={status.loaded_count}"
            if ok
            else f"error={status.error}"
        )
        seconds = time.perf_counter() - started
        print(f"{court_code} {current}: {status.status} {result} ({seconds:.1f} s)")
    return failures


def report(court_code: str | None) -> None:
    """Print loaded counts and missing years, for one court or all."""
    connection = connect()
    for code in [court_code] if court_code else COURTS:
        years = available_years(connection, code)
        with SessionLocal() as session:
            summary = court_report(session, code, years)
        print(format_report(code, COURTS[code], summary), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m app.loader")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("courts", help="save the 25 courts")
    load_parser = commands.add_parser("load", help="load the cases of one court")
    load_parser.add_argument("--court", required=True, choices=list(COURTS))
    load_parser.add_argument("--year", type=int, help="default: all years")
    report_parser = commands.add_parser("report", help="counts and missing data")
    report_parser.add_argument("--court", choices=list(COURTS), help="default: all")
    args = parser.parse_args()

    with SessionLocal.begin() as session:
        load_courts(session)

    if args.command == "courts":
        print(f"Saved {len(COURTS)} courts.")
    elif args.command == "report":
        report(args.court)
    elif load(args.court, args.year):
        sys.exit(1)


if __name__ == "__main__":
    main()
