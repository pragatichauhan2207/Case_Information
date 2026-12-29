"""Command line for the loader. Run from backend/: python -m app.loader courts"""

import argparse

from app.db.session import SessionLocal
from app.loader.courts import COURTS, load_courts


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m app.loader")
    parser.add_argument("command", choices=["courts"], help="what to load")
    parser.parse_args()

    with SessionLocal.begin() as session:
        load_courts(session)
    print(f"Saved {len(COURTS)} courts.")


if __name__ == "__main__":
    main()
