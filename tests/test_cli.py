"""Tests for the CLI error/exit handling."""

import sys

import pytest
import typer
from typer.testing import CliRunner

from text_humanizer.cli import app, main

runner = CliRunner()


def test_missing_file_exits_without_unexpected_error():
    """File-not-found should exit 1 once, without a generic error line."""
    result = runner.invoke(app, ["/definitely/not/a/file.txt"])
    assert result.exit_code == 1
    assert "not found" in result.stdout
    assert "Unexpected error" not in result.stdout


def test_empty_stdin_exits_cleanly():
    """Empty stdin should report the intended message and not double-print."""
    result = runner.invoke(app, [], input="")
    assert result.exit_code == 1
    assert "No input provided" in result.stdout
    assert "Unexpected error" not in result.stdout


def test_no_arguments_tty_usage_exits_zero(monkeypatch):
    """Usage help path must keep its exit code 0 instead of becoming 1."""
    class TTYStdin:
        def isatty(self):
            return True

    monkeypatch.setattr(sys, "stdin", TTYStdin())

    with pytest.raises(typer.Exit) as exc_info:
        main(file_path=None, verbose=False)

    assert exc_info.value.exit_code == 0
