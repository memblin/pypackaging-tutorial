import re

import pytest

from tkc_packdemo_core.core import load_units, parse_duration


@pytest.mark.parametrize(
    ("text", "seconds"),
    [("1h30m", 5400), ("45s", 45), ("2d", 172800), ("1d2h3m4s", 93784)],
)
def test_parse_duration_valid(text: str, seconds: int) -> None:
    assert parse_duration(text) == seconds


@pytest.mark.parametrize(
    "text", ["", "90", "1x", "1h1h", "h", "-1h", " 1h", "1H", "30m1h"]
)
def test_parse_duration_rejects_malformed(text: str) -> None:
    with pytest.raises(ValueError, match=re.escape(repr(text))):
        parse_duration(text)


def test_load_units() -> None:
    assert load_units()["h"] == 3600
