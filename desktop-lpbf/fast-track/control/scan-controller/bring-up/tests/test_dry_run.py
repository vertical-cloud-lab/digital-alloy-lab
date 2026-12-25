"""A dry run of every step of bringup.py, with no board: the Pico program runs on fake pins (bringup.py --dry-run),
and a script types the person's answers. Checks that every step of CHECKLIST.md section C is walked through, that
nothing is marked passed without an answer, and what lands in the per-board file.

    python -m pytest -q tests/test_dry_run.py        # from bring-up/
"""
from __future__ import annotations

import csv
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parents[1]

ALL_PASS = [
    "yes",                       # no laser
    "p", "85", "",               # step 1: pass, 24 V current, note
    "",                          # 24 V off, USB in, 24 V on
    "p", "",                     # 2
    "", "p", "",                 # 3
    "", "p", "",                 # 4
    "", "p", "",                 # 5
    "", "", "p", "120", "",      # 6a (with the optional time)
    "", "", "p", "", "",         # 6b
    "", "", "p", "", "",         # 6c
    "", "", "p", "250", "",      # 7a
    "", "", "p", "", "",         # 7b
    "", "", "p", "101", "",      # 8: the T_max time
    "", "p", "",                 # 8b: still off without RESET
    "", "", "p", "", "",         # 9a
    "", "", "p", "", "",         # 9b
    "", "", "p", "",             # 10
    "", "", "p", "",             # 11
]


def run(answers, tmp_path, board="T1"):
    p = subprocess.run([sys.executable, str(HERE / "bringup.py"), "--dry-run", "--fast", "--board", board,
                        "--operator", "ZZ", "--results", str(tmp_path)],
                       input="\n".join(answers) + "\n", capture_output=True, text=True, timeout=120)
    rows = list(csv.DictReader((tmp_path / ("DRY-RUN-board-%s.csv" % board)).open()))
    return p, rows


def checklist_steps():
    text = (HERE / "CHECKLIST.md").read_text()
    c = text[text.index("**C."):text.index("**D.")]
    return [int(m) for m in re.findall(r"^\s*(\d+)\. ", c, flags=re.M)]


def test_every_step_walked_and_recorded(tmp_path):
    p, rows = run(ALL_PASS, tmp_path)
    assert p.returncode == 0, p.stdout[-2000:] + p.stderr[-2000:]
    steps = [r["step"] for r in rows]
    assert steps == ["setup", "1", "2", "3", "4", "5", "6a", "6b", "6c", "7a", "7b", "8", "8b", "9a", "9b", "10", "11"]
    assert all(r["result"] == "pass" for r in rows[1:])
    by = {r["step"]: r for r in rows}
    assert (by["1"]["value"], by["1"]["unit"]) == ("85", "mA")
    assert (by["8"]["value"], by["8"]["unit"]) == ("101", "ms")
    assert by["6a"]["value"] == "120" and by["6b"]["value"] == ""
    assert "ALL STEPS PASSED (as judged by you)" in p.stdout
    # the Pico program was asked for every signal the steps need
    for s in ("frames on (SYNC 100 kHz)", "GATE_REQ pulses at 1 kHz", "GATE_REQ held high for 500 ms",
              "the frames stop 20 ms in", "the heartbeat stops 20 ms in", "frames stopped, heartbeat on"):
        assert s in p.stdout


def test_program_covers_the_checklist(tmp_path):
    """Section C's numbered steps and the program's steps agree (6, 7, 8 and 9 have sub-steps in the program)."""
    assert checklist_steps() == list(range(1, 12))
    p, rows = run(ALL_PASS, tmp_path)
    nums = sorted({int(re.match(r"\d+", r["step"]).group()) for r in rows[1:]})
    assert nums == list(range(1, 12))


def test_fail_is_recorded_and_flagged(tmp_path):
    answers = list(ALL_PASS)
    assert answers[5:7] == ["p", ""]
    answers[5:7] = ["f", "D62 lit at power-up"]                # step 2 fails
    p, rows = run(answers, tmp_path)
    by = {r["step"]: r for r in rows}
    assert by["2"]["result"] == "fail" and by["2"]["note"] == "D62 lit at power-up"
    assert "must not drive a laser" in p.stdout


def test_quit_stops_and_records(tmp_path):
    answers = ALL_PASS[:8] + ["q"]           # quit at step 3's question
    p, rows = run(answers, tmp_path, board="T2")
    assert p.returncode == 1
    assert rows[-1]["step"] == "quit" and "3" not in [r["step"] for r in rows]


def test_no_answer_no_pass(tmp_path):
    """End of input in the middle (the person walks away): nothing after it is marked."""
    p, rows = run(ALL_PASS[:12], tmp_path, board="T3")
    assert p.returncode == 1
    assert [r["step"] for r in rows] == ["setup", "1", "2", "3", "quit"]
