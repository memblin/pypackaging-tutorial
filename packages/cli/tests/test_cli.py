import importlib.metadata

import pytest

from tkc_packdemo_cli.cli import main


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    expected = f"packdemo {importlib.metadata.version('tkc-packdemo-cli')}\n"
    assert capsys.readouterr().out == expected


def test_plain(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["1h30m"]) == 0
    assert capsys.readouterr().out == "1h30m = 5400s\n"


def test_json(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--format", "json", "1h30m"]) == 0
    assert capsys.readouterr().out == '{"input": "1h30m", "seconds": 5400}\n'


def test_bad_duration(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["nope"])
    assert exc.value.code == 2
    assert "packdemo: error: invalid duration: 'nope'" in capsys.readouterr().err
