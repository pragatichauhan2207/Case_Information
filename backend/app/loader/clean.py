"""Turn raw source rows into rows for the slim index."""

import re
from datetime import date, datetime

# "WP(C)/60/2023 of A Vs B": type, number, year. The type is sometimes missing.
CASE_NUMBER = re.compile(r"^(.{0,40}?)/(\d+)/(\d{4})(?=\s+of\b|$)", re.IGNORECASE)

OLDEST_YEAR = 1860  # the oldest High Courts date from the 1860s


def clean_text(value: str | None) -> str | None:
    """Remove extra spaces and line breaks. Empty text becomes None."""
    if value is None:
        return None
    text = " ".join(value.replace("\x00", "").split())
    return text or None


def normalise_case_number(value: str | None) -> str | None:
    """Write a case number in one form: upper case, no spaces around "/"."""
    text = clean_text(value)
    if text is None:
        return None
    return re.sub(r"\s*/\s*", "/", text).upper().lstrip("/") or None


def case_number_from_title(title: str | None) -> str | None:
    """Take the case number from the start of a title, if it has one."""
    match = CASE_NUMBER.match(clean_text(title) or "")
    if match is None:
        return None
    return normalise_case_number("/".join(match.groups()))


def clean_date(value: date | datetime | None) -> date | None:
    """Keep only the date. Dates that cannot be right become None."""
    if value is None:
        return None
    day = value.date() if isinstance(value, datetime) else value
    if day.year < OLDEST_YEAR or day > date.today():
        return None
    return day


def clean_row(raw: dict) -> dict:
    """Clean one row from the reader. Withheld rows are kept as the source has them."""
    title = clean_text(raw["title"])
    disposal = clean_text(raw["disposal_nature"])
    cnr = clean_text(raw["cnr"])
    return {
        "bench": clean_text(raw["bench"]),
        "cnr": cnr.upper() if cnr else None,
        "case_number": case_number_from_title(title),
        "title": title,
        "decision_date": clean_date(raw["decision_date"]),
        "disposal_nature": disposal.capitalize() if disposal else None,
    }
