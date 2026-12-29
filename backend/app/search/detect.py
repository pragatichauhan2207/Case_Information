"""Decide whether a search text is a CNR, a case number or a name."""

import re
from dataclasses import dataclass

from app.loader.clean import clean_text, normalise_case_number

# A CNR is a 4-letter court prefix and 12 digits: SKHC010000012023.
CNR = re.compile(r"^[A-Z]{4}\d{12}$")
# "WP(C)/60/2023", "WP(C) 60/2023" or "60/2023": optional type, number, year.
CASE_NUMBER = re.compile(r"^(.*?)[\s/]*(\d+)\s*/\s*(\d{4})$")


@dataclass(frozen=True)
class Query:
    kind: str  # "cnr", "case_number" or "name"
    text: str  # the normalised text: what is searched and what the cache key uses


def detect(raw: str) -> Query:
    text = clean_text(raw) or ""

    compact = re.sub(r"[\s-]", "", text).upper()
    if CNR.match(compact):
        return Query("cnr", compact)

    match = CASE_NUMBER.match(text)
    if match is not None:
        number = normalise_case_number("/".join(part for part in match.groups() if part))
        return Query("case_number", number)

    return Query("name", text.casefold())
