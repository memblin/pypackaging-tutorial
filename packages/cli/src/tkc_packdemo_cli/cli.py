"""Command-line entry point for ``packdemo``."""

import argparse
from collections.abc import Callable, Sequence

from tkc_packdemo_cli import __version__
from tkc_packdemo_core.core import parse_duration
from tkc_packdemo_core.formatters import load_formatters

_print: Callable[..., None]
try:  # optional: installed via the `color` extra
    from rich import print as _rich_print  # type: ignore[import-not-found, unused-ignore]

    _print = _rich_print
except ImportError:
    _print = print


def main(argv: Sequence[str] | None = None) -> int:
    formatters = load_formatters()
    parser = argparse.ArgumentParser(prog="packdemo")
    parser.add_argument("duration", help="e.g. 1h30m")
    parser.add_argument(
        "--format", choices=list(formatters), default="plain", help="output format"
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    args = parser.parse_args(argv)
    try:
        seconds = parse_duration(args.duration)
    except ValueError as exc:
        parser.error(str(exc))
    _print(formatters[args.format](args.duration, seconds))
    return 0
