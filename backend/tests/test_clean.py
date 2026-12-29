from datetime import date, datetime

import pytest

from app.loader.clean import (
    clean_text,
)


def test_clean_text():
    assert clean_text("  A \n  B\x00 ") == "A B"
    assert clean_text("   ") is None
    assert clean_text(None) is None
