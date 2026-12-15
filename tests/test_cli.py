"""Smoke tests: prove the package installs and the CLI starts."""

import pytest

from footballbot import __version__
from footballbot.cli import main


def test_version_is_defined():
    assert __version__ == "0.1.0"


def test_cli_runs_without_arguments():
    assert main([]) == 0


def test_cli_version_flag(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    assert __version__ in capsys.readouterr().out
