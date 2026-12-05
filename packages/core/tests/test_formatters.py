from tkc_packdemo_core import formatters


def test_plain() -> None:
    assert formatters.plain("1h30m", 5400) == "1h30m = 5400s"


def test_json() -> None:
    assert formatters.json("1h30m", 5400) == '{"input": "1h30m", "seconds": 5400}'


def test_load_formatters_discovers_entry_points() -> None:
    loaded = formatters.load_formatters()
    assert {"plain", "json"} <= set(loaded)
    assert loaded["plain"] is formatters.plain
