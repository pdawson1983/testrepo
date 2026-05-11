"""Tests for count_by_5s.py — invokes the script as a subprocess."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "count_by_5s.py"
EXPECTED_NUMBERS = list(range(5, 101, 5))
EXPECTED_STDOUT = "".join(f"{n}\n" for n in EXPECTED_NUMBERS)


def run_script() -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT)],
        capture_output=True,
        text=True,
        timeout=10,
    )


@pytest.fixture(scope="module")
def result() -> subprocess.CompletedProcess[str]:
    return run_script()


def test_script_exists() -> None:
    assert SCRIPT.is_file(), f"expected script at {SCRIPT}"


def test_exit_code_is_zero(result: subprocess.CompletedProcess[str]) -> None:
    assert result.returncode == 0, (
        f"expected exit code 0, got {result.returncode}; stderr={result.stderr!r}"
    )


def test_stderr_is_empty(result: subprocess.CompletedProcess[str]) -> None:
    assert result.stderr == "", f"expected empty stderr, got {result.stderr!r}"


def test_stdout_matches_expected(result: subprocess.CompletedProcess[str]) -> None:
    assert result.stdout == EXPECTED_STDOUT


def test_stdout_has_twenty_lines(result: subprocess.CompletedProcess[str]) -> None:
    lines = result.stdout.splitlines()
    assert len(lines) == 20, f"expected 20 lines, got {len(lines)}"


def test_first_line_is_five(result: subprocess.CompletedProcess[str]) -> None:
    assert result.stdout.splitlines()[0] == "5"


def test_last_line_is_one_hundred(result: subprocess.CompletedProcess[str]) -> None:
    assert result.stdout.splitlines()[-1] == "100"


def test_every_line_is_a_multiple_of_five(
    result: subprocess.CompletedProcess[str],
) -> None:
    for line in result.stdout.splitlines():
        n = int(line)
        assert n % 5 == 0, f"line {line!r} is not a multiple of 5"
        assert 5 <= n <= 100, f"line {line!r} is outside the 5..100 range"


def test_lines_are_in_ascending_order(
    result: subprocess.CompletedProcess[str],
) -> None:
    numbers = [int(line) for line in result.stdout.splitlines()]
    assert numbers == sorted(numbers)
    assert numbers == EXPECTED_NUMBERS


def test_no_trailing_blank_line(result: subprocess.CompletedProcess[str]) -> None:
    # print() adds exactly one newline; the script must not emit an extra blank line.
    assert result.stdout.endswith("100\n")
    assert not result.stdout.endswith("\n\n")


def test_no_cli_args_required() -> None:
    # Re-run with no args explicitly to confirm the script needs none.
    proc = subprocess.run(
        [sys.executable, str(SCRIPT)],
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert proc.returncode == 0
    assert proc.stdout == EXPECTED_STDOUT
