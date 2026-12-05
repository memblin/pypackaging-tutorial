"""Output formatters, discovered through the ``tkc_packdemo.formatters`` group."""

import json as _json
from collections.abc import Callable
from importlib.metadata import entry_points

Formatter = Callable[[str, int], str]


def plain(text: str, seconds: int) -> str:
    return f"{text} = {seconds}s"


def json(text: str, seconds: int) -> str:
    return _json.dumps({"input": text, "seconds": seconds})


def load_formatters() -> dict[str, Formatter]:
    """Load every registered formatter, sorted by entry-point name."""
    found = entry_points(group="tkc_packdemo.formatters")
    return {ep.name: ep.load() for ep in sorted(found, key=lambda ep: ep.name)}
