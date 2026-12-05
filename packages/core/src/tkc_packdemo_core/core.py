"""Parse compact duration strings such as ``1h30m`` into seconds."""

import functools
import json
import re
from importlib import resources


@functools.cache
def load_units() -> dict[str, int]:
    """Return unit suffix -> seconds, read from the packaged ``units.json``."""
    data = resources.files("tkc_packdemo_core").joinpath("data/units.json")
    units: dict[str, int] = json.loads(data.read_text(encoding="utf-8"))
    return units


@functools.cache
def _pattern() -> re.Pattern[str]:
    # Accepted unit order = key order of data/units.json (largest first).
    # One optional <digits><unit> pair per unit, in the file's (descending) order,
    # so each unit appears at most once and out-of-order input fails to match.
    pairs = "".join(f"(?:([0-9]+){re.escape(unit)})?" for unit in load_units())
    return re.compile(pairs)


def parse_duration(text: str) -> int:
    """Convert ``text`` (e.g. ``"1d2h3m4s"``) to whole seconds.

    Raises ``ValueError`` naming the input if it is not a valid duration.
    """
    match = _pattern().fullmatch(text)
    if not text or match is None:
        raise ValueError(f"invalid duration: {text!r}")
    return sum(
        int(count) * seconds
        for count, seconds in zip(match.groups(), load_units().values(), strict=True)
        if count is not None
    )
