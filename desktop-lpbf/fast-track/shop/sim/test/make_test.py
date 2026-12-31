"""Build gsim.py's self-test jobs, run them, and check the results.

    xvfb-run -a /tmp/venv/bin/python shop/sim/test/make_test.py [--video] [--no-run]

Two jobs, written into test/vise/ and test/rotary/ (inputs) with results in test/vise/out/ and test/rotary/out/:

vise: a 60 x 60 x 25 block (part frame: x, y -30..30, z -24..1; the finished top is z 0) in a vise, two jaw STLs.
    Setup A (A.nc) faces the top 1 mm with a 2 in. face mill, pockets a 30 mm square 5 deep (corner radius 6.35)
    with a 1/2 in. flat end mill (helix entries, two levels), spot drills with a 90 deg spot drill and drills a
    5 mm hole 15 deep (full diameter) with G83 at X-22 Y0. The target is the same block, pocket and hole (with the
    spot's 0.5 mm chamfer and the drill's 118 deg point), so gouges and material left should be at the voxel scale.
    Setup B (B.nc) deliberately rapids the 1/2 in. end mill down beside the fixed jaw: its holder lands in the jaw.
rotary: a 40 x 40 square bar along the A axis (x -45..30) in a chuck (a rotary fixture). A 5 mm hole goes into
    the top at A0 (part +Z face, X10) and another at A90 (it enters the part's +Y face, X-10): the target has both,
    so this checks the A sign convention. Then the program indexes A90 -> A135 -> A90 with the drill 2 mm above
    the bar: the bar's corners sweep into the drill, which the A-move check must catch (both indexes).
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
SIM = HERE.parent / "gsim.py"

MACHINE = {"name": "Haas VF-4", "travel": {"X": [-1270, 0], "Y": [-508, 0], "Z": [-635, 0]},
           "table": {"size": [1321, 457], "top_z_machine": -760.0, "center_xy_machine": [-635, -254]},
           "spindle_nose": [[0, 60, 70], [60, 400, 110]], "rapid_mm_min": 25400}

TOOLS = {
    "1": {"name": "2 in. face mill", "type": "face", "d": 50.8, "flute_len": 6.0, "shank_d": 45.0,
          "gauge_len": 90.0, "holder": [[40, 60, 22.0], [60, 90, 31.75]]},
    "2": {"name": "1/2 in. flat end mill", "type": "flat", "d": 12.7, "flute_len": 25.4, "shank_d": 12.7,
          "gauge_len": 100.0, "holder": [[40, 85, 16.0], [85, 100, 31.75]]},
    "3": {"name": "10 mm 90 deg spot drill", "type": "spot", "d": 10.0, "point_angle": 90, "flute_len": 12.0,
          "shank_d": 10.0, "gauge_len": 85.0, "holder": [[35, 70, 12.0], [70, 85, 31.75]]},
    "4": {"name": "5 mm jobber drill", "type": "drill", "d": 5.0, "point_angle": 118, "flute_len": 36.0,
          "shank_d": 5.0, "gauge_len": 95.0, "holder": [[50, 80, 10.0], [80, 95, 31.75]]},
}
DRILL_TIP = 2.5 / math.tan(math.radians(59.0))     # 118 deg point length of a 5 mm drill


def export(shape, path):
    import cadquery as cq
    cq.exporters.export(shape, str(path), tolerance=0.02, angularTolerance=0.1)


def hole(cq, at, direction, depth_full, chamfer=0.0):
    """a 5 mm drilled hole (118 deg point) going in from point `at` along `direction`, full diameter for
    depth_full; optional 45 deg chamfer at the mouth"""
    d = cq.Vector(*direction)
    solid = cq.Solid.makeCylinder(2.5, depth_full + 1.0, cq.Vector(*at) - d * 1.0, d)
    tip = cq.Solid.makeCone(2.5, 0.0, DRILL_TIP, cq.Vector(*at) + d * depth_full, d)
    s = solid.fuse(tip)
    if chamfer:
        s = s.fuse(cq.Solid.makeCone(2.5 + chamfer + 1.0, 2.5, chamfer + 1.0, cq.Vector(*at) - d * 1.0, d))
    return s


def build_vise():
    import cadquery as cq
    d = HERE / "vise"
    d.mkdir(exist_ok=True)
    blank = cq.Workplane().box(60, 60, 25, centered=(True, True, False)).translate((0, 0, -24))
    target = cq.Workplane().box(60, 60, 24, centered=(True, True, False)).translate((0, 0, -24))
    pocket = (cq.Workplane().rect(30, 30).extrude(6).edges("|Z").fillet(6.35).translate((0, 0, -5)))
    target = target.cut(pocket)
    target = target.cut(cq.Workplane().add(hole(cq, (-22, 0, 0), (0, 0, -1), 15.0, chamfer=0.5)))
    export(blank, d / "blank.stl")
    export(target, d / "target.stl")
    # vise jaws: fixed jaw behind the part (+Y), movable jaw in front; tops 8 mm below the finished top
    export(cq.Workplane().box(152, 15, 32, centered=(True, False, False)).translate((0, 30, -40)), d / "jaw_fixed.stl")
    export(cq.Workplane().box(152, 15, 32, centered=(True, False, False)).translate((0, -45, -40)), d / "jaw_moving.stl")
    (d / "A.nc").write_text(PROG_A)
    (d / "B.nc").write_text(PROG_B)
    ident = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    fx = [{"name": "vise fixed jaw", "stl": "jaw_fixed.stl", "frame": "wcs", "color": "#5a6b7a"},
          {"name": "vise moving jaw", "stl": "jaw_moving.stl", "frame": "wcs", "color": "#6d7f8f"}]
    job = {"piece": "gsim self-test (vise)", "out": "out", "units": "mm", "blank_stl": "blank.stl",
           "target_stl": "target.stl", "voxel_mm": 0.4, "machine": MACHINE,
           "setups": [
               {"name": "A", "title": "Setup A: face, pocket, spot and drill (block in the vise)", "gcode": "A.nc",
                "part_to_wcs": ident, "wcs_in_machine": [-635, -254, -600], "rotary": None, "fixtures": fx,
                "tools": TOOLS},
               {"name": "B", "title": "Setup B: deliberate crash, the holder rapids into the fixed jaw",
                "gcode": "B.nc", "part_to_wcs": ident, "wcs_in_machine": [-635, -254, -600], "rotary": None,
                "fixtures": fx, "tools": TOOLS}]}
    (d / "job.json").write_text(json.dumps(job, indent=1))
    return d / "job.json"


def build_rotary():
    import cadquery as cq
    d = HERE / "rotary"
    d.mkdir(exist_ok=True)
    bar = cq.Workplane("YZ").rect(40, 40).extrude(75).translate((-45, 0, 0))
    export(bar, d / "blank.stl")
    tgt = bar.cut(cq.Workplane().add(hole(cq, (10, 0, 20), (0, 0, -1), 10.0)))
    tgt = tgt.cut(cq.Workplane().add(hole(cq, (-10, 20, 0), (0, -1, 0), 10.0)))
    export(tgt, d / "target.stl")
    chuck = cq.Workplane("YZ").circle(60).extrude(30).translate((-75, 0, 0))
    jaws = cq.Workplane("YZ").rect(80, 12).extrude(10).translate((-45, 0, 26))
    export(chuck.union(jaws).union(jaws.rotate((0, 0, 0), (1, 0, 0), 180)), d / "chuck.stl")
    (d / "R.nc").write_text(PROG_R)
    job = {"piece": "gsim self-test (rotary)", "out": "out", "units": "mm", "blank_stl": "blank.stl",
           "target_stl": "target.stl", "voxel_mm": 0.4, "machine": dict(MACHINE, rapid_a_deg_s=90.0),
           "setups": [{"name": "R", "title": "Setup R: holes at A0 and A90, then an A index with the drill too low",
                       "gcode": "R.nc", "part_to_wcs": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
                       "wcs_in_machine": [-635, -254, -607.6], "rotary": {"axis": "X"},
                       "fixtures": [{"name": "chuck", "stl": "chuck.stl", "frame": "rotary", "color": "#4f5d6b"}],
                       "tools": {"4": TOOLS["4"]}}]}
    (d / "job.json").write_text(json.dumps(job, indent=1))
    return d / "job.json"


PROG_A = """%
O01001 (GSIM SELF-TEST SETUP A)
(OP: FACE TOP 1 MM)
T1 M06
G00 G90 G17 G21 G54 X-65. Y-15. S3000 M03
G43 H01 Z25. M08
Z5.
G01 Z0. F800.
X65.
G00 Y15.
G01 X-65.
G00 Z25.
(OP: POCKET 30 SQ 5 DEEP)
T2 M06
G00 G90 G54 X2. Y0. S8000 M03
G43 H02 Z25. M08
Z2.
G01 Z0.5 F300.
G03 X2. Y0. I-2. J0. Z-0.5
G03 X2. Y0. I-2. J0. Z-1.5
G03 X2. Y0. I-2. J0. Z-2.5
G03 X2. Y0. I-2. J0.
G01 X8.65 Y0. F600.
Y8.65
X-8.65
Y-8.65
X8.65
Y0.
X2.
G03 X2. Y0. I-2. J0. Z-3.5 F300.
G03 X2. Y0. I-2. J0. Z-4.5
G03 X2. Y0. I-2. J0. Z-5.
G03 X2. Y0. I-2. J0.
G01 X8.65 Y0. F600.
Y8.65
X-8.65
Y-8.65
X8.65
Y0.
G00 Z25.
(OP: SPOT DRILL 6 MM CHAMFER)
T3 M06
G00 G90 G54 X-22. Y0. S2000 M03
G43 H03 Z25. M08
G98 G81 X-22. Y0. Z-3. R2. F150.
G80
G00 Z25.
(OP: DRILL 5 MM 15 DEEP G83)
T4 M06
G00 G90 G54 X-22. Y0. S2500 M03
G43 H04 Z25. M08
G98 G83 X-22. Y0. Z-{ZA} R2. Q3. F200.
G80
G00 Z25. M09
M05
G91 G28 Z0.
G90
M30
%
""".replace("{ZA}", "%.3f" % (15.0 + DRILL_TIP))

PROG_B = """%
O01002 (GSIM SELF-TEST SETUP B: DELIBERATE CRASH)
(OP: RAPID THE HOLDER INTO THE FIXED JAW)
T2 M06
G00 G90 G54 X0. Y52. S8000 M03
G43 H02 Z25.
G00 Z-60.
G00 Z25.
M05
G91 G28 Z0.
M30
%
"""

PROG_R = """%
O02001 (GSIM SELF-TEST ROTARY)
(OP: DRILL THE TOP AT A0)
T4 M06
G00 G90 G54 X10. Y0. A0. S2500 M03
G43 H04 Z50. M08
M10
G98 G83 X10. Y0. Z{ZR} R22. Q4. F200.
G80
G00 Z50.
M11
G00 A90.
M10
(OP: DRILL THE +Y FACE AT A90)
G98 G83 X-10. Y0. Z{ZR} R22. Q4. F200.
G80
(OP: DELIBERATE: INDEX WITH THE DRILL 2 MM ABOVE THE BAR)
G00 Z22.
M11
G00 A135.
G00 A90.
M10
G00 Z50.
M05
G91 G28 Z0.
M30
%
""".replace("{ZR}", "%.3f" % (10.0 - DRILL_TIP))


def run(job, extra):
    cmd = ["nice", sys.executable, str(SIM), str(job)] + extra
    print(" ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)
    return json.loads((job.parent / "out" / "sim.json").read_text())


def check(cond, msg, fails):
    print(("ok    " if cond else "FAIL  ") + msg, flush=True)
    if not cond:
        fails.append(msg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", action="store_true")
    ap.add_argument("--no-run", action="store_true")
    a = ap.parse_args()
    vise, rot = build_vise(), build_rotary()
    if a.no_run:
        return
    fails = []
    r = run(vise, ["--video", "--max-seconds", "28"] if a.video else [])
    A, B = r["setups"]
    f = r["final"]
    h = r["voxel_mm"]
    check(not A["collisions"], "setup A: no collisions (%d)" % len(A["collisions"]), fails)
    check(not A["rapids_into_stock"], "setup A: no rapids into stock (%d)" % len(A["rapids_into_stock"]), fails)
    hits = [c for c in B["collisions"] if c["body"] == "holder" and c["hit"] == "vise fixed jaw"]
    check(bool(hits), "setup B: the holder hits the fixed jaw (%s)" % (
        ", ".join("line %d %.2f mm" % (c["line"], c["depth_mm"]) for c in hits) or "not found"), fails)
    check(not [c for c in B["collisions"] if c["body"] == "cutter"], "setup B: the cutter itself clears the jaw",
          fails)
    check(f["gouge"]["max_depth_mm"] <= 1.01 * h, "final: deepest gouge %.3f mm <= one voxel (%.2f)" % (
        f["gouge"]["max_depth_mm"], h), fails)
    check(f["left"]["max_thickness_mm"] <= 1.01 * h, "final: thickest material left %.3f mm <= one voxel" %
          f["left"]["max_thickness_mm"], fails)
    check(abs(f["removed_pct_of_expected"] - 100) < 3, "final: removed %.1f%% of the expected volume" %
          f["removed_pct_of_expected"], fails)
    t = A["time_s"]["total"]
    check(60 < t < 400, "setup A run time %.0f s is plausible" % t, fails)
    rr = run(rot, [])
    R = rr["setups"][0]
    fr = rr["final"]
    bad = [m for m in R["a_moves"] if not m["ok"]]
    check(len(R["a_moves"]) == 3 and [m["to_deg"] for m in bad] == [135, 90],
          "rotary: the A90 -> A135 -> A90 indexes with the drill low are caught (%s)" % [m["collisions"] for m in bad],
          fails)
    check(fr["gouge"]["max_depth_mm"] <= 1.01 * h and fr["left"]["max_thickness_mm"] <= 1.01 * h,
          "rotary: holes at A0 and A90 match the target (gouge %.3f, left %.3f mm)" % (
              fr["gouge"]["max_depth_mm"], fr["left"]["max_thickness_mm"]), fails)
    check(not R["collisions"], "rotary: no collisions on the moves themselves (%d)" % len(R["collisions"]), fails)
    print("\n%d checks failed" % len(fails) if fails else "\nall checks passed")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
