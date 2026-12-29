import pytest

from app.search.detect import Query, detect


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("SKHC010000012023", Query("cnr", "SKHC010000012023")),
        (" skhc01-000001-2023 ", Query("cnr", "SKHC010000012023")),
        ("WP(C)/60/2023", Query("case_number", "WP(C)/60/2023")),
        ("wp(c) 60/2023", Query("case_number", "WP(C)/60/2023")),
        ("WP(C) / 60 / 2023", Query("case_number", "WP(C)/60/2023")),
        ("60/2023", Query("case_number", "60/2023")),
        ("Ramesh  Sharma", Query("name", "ramesh sharma")),
        ("State of Kerala", Query("name", "state of kerala")),
    ],
)
def test_detect(raw, expected):
    assert detect(raw) == expected
