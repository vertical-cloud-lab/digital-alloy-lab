"""PR 682's scan programs on the joined control program, from purge to vent (Sterling's Dec 31 request on PR 683,
part 3), a few layers of each in the suite: tests/program_runs.py runs every layer (out/program-runs.json).

What each list the controller ran is checked against (tests/drawn.py): every line of the layer present, in order,
through the same points; its power and speed; the laser gate on and off within 10 um of each run's ends at 98% of
the mark speed or more, by PR 682's galvo model; no power the layer doesn't ask for; and nothing lit above 50 W inside
the keep-out. The files with lines above 300 W must be refused before anything purges, heats or arms.
"""
from __future__ import annotations

import pathlib
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import program_runs  # noqa: E402

RUN = [c for c, v in program_runs.CASES.items() if v[3] == "run"]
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


# T3's contours are cut into six runs whose seams move along the contour each layer. Until Dec 31 a seam could land
# within 0.7 mm of a corner (21 of the 366 layers); those runs started or ended with the mirrors still turning, up to
# 90 um short at two thirds of the mark speed. process/scan_rules.split_loop now keeps every seam CORNER_CLEAR_MM from
# every corner. These are layers whose seams used to fall on a corner (0, 137, 233, 281: the 0.05 mm overlap just past
# it, the worst case) or within 0.2 mm of one (48, 89, 144).
T3_SEAM_LAYERS = {"t3-30": [0, 48, 137, 233], "t3-15": [89, 144, 281]}


@pytest.mark.parametrize("case", ["t3-30", "t3-15"])
def test_t3_every_run_ends_melted_where_a_seam_used_to_fall_on_a_corner(case):
    out = program_runs.run_case(case, layers=T3_SEAM_LAYERS[case])
    assert out["passed"], out["first_problems"] or out["message"]
    assert out["lists_checked"] == len(T3_SEAM_LAYERS[case]) and SKY in out["timing"][0]
    assert out["worst_start_um"] <= 10 and out["worst_end_um"] <= 10
    assert out["min_v_on"] >= 0.98 and out["min_v_off"] >= 0.98
    assert out["r_min_lit_mm"] >= out["keepout_mm"]


def _contour_runs(prog, k):
    """Layer k's contour polylines (kind 1), each as its chained segments."""
    import numpy as np
    a, b = int(prog.layer_ptr[k]), int(prog.layer_ptr[k + 1])
    segs, kinds = prog.segs[a:b], prog.kind[a:b]
    runs, cur = [], []
    for s_, kd in zip(segs, kinds):
        if kd != 1:
            continue
        if cur and not np.allclose(cur[-1][2:], s_[:2], atol=1e-9):
            runs.append(np.array(cur))
            cur = []
        cur.append(s_)
    if cur:
        runs.append(np.array(cur))
    return runs


@pytest.mark.parametrize("case", ["t3-30", "t3-15"])
def test_no_stored_t3_contour_run_starts_or_ends_within_1_mm_of_a_corner(case):
    """Every layer of the stored files, on the geometry alone: a contour run that turns a corner has at least
    CORNER_CLEAR_MM of straight line before its first corner and after its last one (1 um for the file's grid), no
    run holds the gate past the bed's limit, and each run ends on the seam overlap past the next one's start."""
    import numpy as np
    import scan_rules as SR
    from ftctl.scanprog import load_npz
    prog = load_npz(program_runs.PROCESS / program_runs.CASES[case][0])
    n_runs = 0
    shortest = float("inf")
    for k in range(prog.n_layers):
        runs = _contour_runs(prog, k)
        assert len(runs) % 6 == 0 and runs, (k, len(runs))               # six runs a bar
        for i, r in enumerate(runs):
            L = np.hypot(r[:, 2] - r[:, 0], r[:, 3] - r[:, 1])
            if len(r) > 1:
                shortest = min(shortest, float(L[0]), float(L[-1]))
            assert SR.gate_on_s(r, 800.0, SR.POLY_DELAY_MAX_S, SR.OFF_MINUS_ON_MAX_S) <= SR.RUN_MAX_FRAC * SR.GATE_ON_MAX_S
            nxt = runs[i + 1 if (i + 1) % 6 else i - 5]                  # the next run round the same bar
            assert abs(np.hypot(*(r[-1, 2:] - nxt[0, :2])) - SR.SEAM_OVERLAP_MM) < 2e-3, (k, i)
        n_runs += len(runs)
    assert shortest >= SR.CORNER_CLEAR_MM - 1e-3, shortest
    assert n_runs == prog.n_layers * 6 * (2 if case == "t3-30" else 3)


def test_split_loop_keeps_seams_clear_of_corners_and_covers_the_loop():
    import numpy as np
    import scan_rules as SR
    x0, x1, y0, y1 = -51.92, 51.92, 2.08, 14.92                         # a T3 bar's contour
    c = np.array([(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)], float)
    P = 2 * (x1 - x0) + 2 * (y1 - y0)
    verts = [0.0, x1 - x0, x1 - x0 + y1 - y0, 2 * (x1 - x0) + y1 - y0]
    for phase in np.r_[np.linspace(0.0, P / 6, 400), [v + d for v in verts for d in (-0.99, -0.5, -0.05, 0.0, 0.05, 0.5, 0.99)]]:
        runs = SR.split_loop(c, 6, phase=float(phase))
        total = 0.0
        for i, r in enumerate(runs):
            L = np.hypot(r[:, 2] - r[:, 0], r[:, 3] - r[:, 1])
            total += L.sum()
            assert np.allclose(r[1:, :2], r[:-1, 2:])                    # chained
            if len(r) > 1:
                assert L[0] >= SR.CORNER_CLEAR_MM - 1e-9 and L[-1] >= SR.CORNER_CLEAR_MM - 1e-9, (phase, i, L)
            assert abs(np.hypot(*(r[-1, 2:] - runs[(i + 1) % 6][0, :2])) - SR.SEAM_OVERLAP_MM) < 1e-9
            assert abs(L.sum() - SR.SEAM_OVERLAP_MM - P / 6) <= 2 * SR.CORNER_CLEAR_MM + 1e-9
        assert abs(total - (P + 6 * SR.SEAM_OVERLAP_MM)) < 1e-9          # the whole loop once, plus the overlaps
    # a seam is moved by the least that clears the corner, to the side it was on
    for s, want in ((0.0, 1.0), (0.3, 1.0), (P - 0.3, P - 1.0), (verts[1] - 0.2, verts[1] - 1.0), (50.0, 50.0)):
        assert abs(SR.clear_of_corners(s, verts, P) - want) < 1e-9, (s, want)
    # a side too short for a seam sends it to the nearest side that has room; no room anywhere is an error
    sq = np.array([(0, 0, 10, 0), (10, 0, 10, 1.5), (10, 1.5, 0, 1.5), (0, 1.5, 0, 0)], float)
    assert abs(SR.clear_of_corners(10.7, [0, 10, 11.5, 21.5], 23.0) - 9.0) < 1e-9
    with pytest.raises(ValueError):
        SR.clear_of_corners(0.5, [0, 1.5, 3.0, 4.5], 6.0)
    assert len(SR.split_loop(sq, 2, phase=10.7)) == 2
    # and the count of runs allows for the longer run a moved seam can make
    for layer in range(400):
        for r in SR.contour_runs(c, 800.0, SR.POLY_DELAY_MAX_S, SR.OFF_MINUS_ON_MAX_S, layer):
            assert SR.gate_on_s(r, 800.0, SR.POLY_DELAY_MAX_S, SR.OFF_MINUS_ON_MAX_S) <= SR.RUN_MAX_FRAC * SR.GATE_ON_MAX_S
