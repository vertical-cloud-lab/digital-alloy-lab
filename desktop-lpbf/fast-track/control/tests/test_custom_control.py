"""custom-control (issue 550): the README's generated tables match their data, and the card-unit check catches the
units bug that the mm/s rule passes."""
import importlib.util
import pathlib
import subprocess
import sys

from ftctl.config import Config

CONTROL = pathlib.Path(__file__).resolve().parents[1]
CC = CONTROL / "custom-control"


def _check(script: str, cwd: pathlib.Path):
    return subprocess.run([sys.executable, str(CC / script), "--check"], cwd=cwd, capture_output=True, text=True)


def test_additions_table_is_current():
    r = _check("rank.py", CC)
    assert r.returncode == 0, r.stdout + r.stderr


def test_program_limits_table_is_current():
    r = _check("program_limits.py", CONTROL)
    assert r.returncode == 0, r.stdout + r.stderr


def test_card_unit_check_catches_a_units_bug():
    spec = importlib.util.spec_from_file_location("program_limits", CC / "program_limits.py")
    pl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pl)
    if not pl.PROGRAMS:
        return                                  # no committed programs on this checkout
    d = pl.units_bug_demo(Config())
    assert d["mm_s_check_errors"] == 0          # the mm/s rule passes the bug
    assert d["card_check_clean"] == []          # no bug: the card-unit check passes
    assert d["card_check_with_bug"]             # the bug: the card-unit check refuses it
