"""PR 682's scan programs on the joined control program, from purge to vent (Sterling's Dec 31 request on PR 683,
part 3), a few layers of each in the suite: tests/program_runs.py runs every layer (out/program-runs.json).

What each list the controller ran is checked against (tests/drawn.py): every line of the layer present, in order,
through the same points; its power and speed; the laser gate on and off within 10 um of each run's ends at 98% of
the mark speed or more, by PR 682's galvo model; no power the layer doesn't ask for; and nothing lit above 50 W inside
the keep-out. The files with lines above 300 W must be refused before anything purges, heats or arms.
"""
from __future__ import annotations

import pathlib
import re
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import program_runs  # noqa: E402

RUN = [c for c, v in program_runs.CASES.items() if v[3] == "run" and not c.startswith("t3")]
REFUSE = [c for c, v in program_runs.CASES.items() if v[3] == "refuse"]
SKY = "run-in 1597.5 us, run-out 497.5 us, timelag 500 us"


@pytest.mark.parametrize("case", RUN)
def test_the_program_runs_from_purge_to_vent_as_the_file_asks(case):
    out = program_runs.run_case(case, n_layers=2)
    assert out["passed"], out["first_problems"] or out["message"]
    assert out["lists_checked"] == out["layers"] and out["lines_checked"] > 0
    assert out["timing"] and SKY in out["timing"][0]
    assert out["worst_start_um"] <= 10 and out["worst_end_um"] <= 10
    assert out["min_v_on"] >= 0.98 and out["min_v_off"] >= 0.98
    assert out["r_min_lit_mm"] >= out["keepout_mm"]


@pytest.mark.parametrize("case", REFUSE)
def test_the_lines_above_300_W_are_refused_before_anything_purges_or_arms(case):
    out = program_runs.run_case(case)
    assert out["passed"], out
    assert out["fault"] == "FIELD_LIMIT" and "POWER" in out["message"]
    assert "purged, heated and marked nothing" in out["message"]
    assert out["lists_run"] == 0 and not out["armed"] and not out["purged"]


T3_STUB = re.compile(r"run \d+: the gate turns off \+\d+\.\d um from its end at \d+\.\d% of the mark speed")


@pytest.mark.parametrize("case", ["t3-30", "t3-15"])
def test_t3_runs_from_purge_to_vent_and_only_its_seam_stubs_end_short(case):
    """T3 runs end to end on the control program, and everything is drawn as asked, except where PR 682's
    split_loop puts a contour's 0.05 mm seam overlap just past a 90 degree corner: the run ends on that stub, the
    mirrors are still turning, and the gate goes off about 90 um short of the end at two thirds of the mark speed.
    That is in the scan files (process/scan_rules.py), not in the control program; when the seams are moved, the
    strict xfail below fails, and this one should be tightened to out['passed']."""
    out = program_runs.run_case(case, n_layers=1)
    assert out["result"] == "complete" and out["purged"] and out["vented"], out["message"]
    assert out["lists_checked"] == 1 and out["timing"] and SKY in out["timing"][0]
    assert out["worst_start_um"] <= 10 and out["min_v_on"] >= 0.98
    assert out["r_min_lit_mm"] >= out["keepout_mm"]
    for p in out["first_problems"]:
        assert T3_STUB.search(p), p


@pytest.mark.xfail(strict=True, reason="PR 682's T3 contours end on a 0.05 mm seam stub past a corner (see above)")
def test_t3_every_run_ends_melted():
    out = program_runs.run_case("t3-30", n_layers=1)
    assert out["passed"], out["first_problems"]
