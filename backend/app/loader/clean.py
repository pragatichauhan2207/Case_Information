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
