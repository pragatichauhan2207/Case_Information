from datetime import date, datetime

import pytest

from app.loader.clean import (
    case_number_from_title,
    clean_date,
    clean_text,
)


def test_clean_text():
    assert clean_text("  A \n  B\x00 ") == "A B"
    assert clean_text("   ") is None
    assert clean_text(None) is None


@pytest.mark.parametrize(
    "title, expected",
    [
        ("WP(C)/60/2023 of A Vs B", "WP(C)/60/2023"),
        ("MAC App./7/2023 of A Vs B", "MAC APP./7/2023"),
        ("/93/2023 of A Vs B", "93/2023"),
        ("A482/14349/2024", "A482/14349/2024"),
        ("WA/1/2022 of STATE\nDEPT Vs B", "WA/1/2022"),
        ("A Vs B", None),
        (None, None),
    ],
)
def test_case_number_from_title(title, expected):
    assert case_number_from_title(title) == expected


def test_clean_date():
    assert clean_date(datetime(2024, 9, 20, 0, 0)) == date(2024, 9, 20)
    assert clean_date(date(1700, 1, 1)) is None
    assert clean_date(date(2999, 1, 1)) is None
