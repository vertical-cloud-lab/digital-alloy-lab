"""Saipem's WAAM tee branch with an integrated substrate: a branch printed by Vallourec onto a seamless base pipe, with a square
base so the interface can be inspected, qualified to the contractor's requirements under DNV-ST-B203. Grade D: no dimension or
image is published in the abstract; drawn as a typical subsea pipeline tee. Issue 574.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Wire Arc Additive Manufacturing (WAAM) Component with Integrated Substrate for Subsea Tee Branch Application "
           "(Caron et al., Saipem and Vallourec, OTC-35610-MS)", "Offshore Technology Conference", "2025-04-28",
           "https://doi.org/10.4043/35610-MS", "abstract read through OpenAlex (W4409856024); paper not read",
           "text: WAAM branch on a seamless base pipe used as the substrate, a novel square base design, machining for LPI and UT, "
           "destructive tests (chemistry, tensile, hardness, Charpy, macro and micro, porosity, bend), qualified to the "
           "contractor's requirements under DNV-ST-B203"),
    Source("S2", "Wire Arc Additive Manufacturing for Subsea Components - The First of a Kind 3D Printed Subsea Flange (OTC-32364-MS)",
           "Offshore Technology Conference", "2023-04-24", "https://doi.org/10.4043/32364-MS",
           "abstract read through OpenAlex (W4366777536)", "the same program's first part, in an ASTM A694 F65-equivalent grade"),
]
d = {
    "run_od": Dim(323.9, "est.: 12 in run pipe (no size published, S1)", "+-40 %"),
    "run_wt": Dim(25.0, "est.: run pipe wall", "+-40 %"),
    "run_l": Dim(700.0, "est.: run length", "+-40 %"),
    "base_w": Dim(300.0, "est.: side of the square WAAM base on the pipe (S1 names a square base design; size not published)", "+-40 %"),
    "base_h": Dim(60.0, "est.: height of the square base above the pipe crown", "+-40 %"),
    "br_od": Dim(219.1, "est.: 8 in branch outlet", "+-40 %"),
    "br_wt": Dim(25.0, "est.: branch wall", "+-40 %"),
    "br_h": Dim(220.0, "est.: branch height above the pipe crown", "+-40 %"),
}
v = lambda k: float(d[k].value)
R, L = v("run_od") / 2, v("run_l")
run = cq.Workplane("YZ").circle(R).extrude(L / 2, both=True)
# square base: a block on the crown, trimmed to the pipe's outside below and the branch above
base = cq.Workplane("XY").workplane(offset=R * 0.55).rect(v("base_w"), v("base_w")).extrude(R * 0.45 + v("base_h"))
branch = cq.Workplane("XY").workplane(offset=R * 0.55).circle(v("br_od") / 2).extrude(R * 0.45 + v("br_h"))
s = run.union(base).union(branch)
# bores: the run bore and the branch bore down into it
s = s.cut(cq.Workplane("YZ").circle(R - v("run_wt")).extrude(L / 2 + 1, both=True))
s = s.cut(cq.Workplane("XY").circle(v("br_od") / 2 - v("br_wt")).extrude(R + v("br_h") + 1))
SHAPE = s

part = Part(
    slug="saipem-vallourec-waam-subsea-tee-branch-integrated-substrate", sources=S, dims=d,
    name="WAAM tee branch with integrated substrate for a subsea pipeline (Saipem, printed by Vallourec)",
    catalog_id="saipem-vallourec-waam-subsea-tee-branch-integrated-substrate",
    material="HSLA steel",
    process="WAAM (wire arc DED) onto a seamless base pipe, then machined",
    grade="D",
    grade_reason="the abstract (S1) describes the component in words only: no size, alloy or image is published there, so a "
                 "typical subsea tee is drawn, with the square WAAM base it names.",
    plausible=["a 12 in run pipe with an 8 in branch", "the square base's size and height", "pipeline steel as the alloy (S2's grade)"],
    pins_down=["a WAAM branch deposited on a seamless base pipe that serves as the substrate, with a square base so the interface "
               "between the pipe and the deposit can be inspected (S1)", "machined for LPI and UT, which found no defect, then "
               "destructively tested in the WAAM region and across the interface; it globally met the contractor's specification and "
               "was qualified to it under DNV-ST-B203 (S1)"],
    still_guessed=["every dimension", "the alloy", "the branch's shape above the base"],
    min_wall=25.0, min_hole=None,
    section_axis="x", section_at=0.0, view=(1.0, -1.0, 0.8),
    role="Branch connection in a subsea pipeline: the tee joins a branch line to the run pipe (S1).",
    method="A 12 in run pipe with a square block on its crown and an 8 in branch rising from it, bored through to the run. The "
           "square base stands for S1's 'novel square base design'; every size is an estimate.",
    section_suggestion="far larger than FT-1; an 11 mm slab across the square base and branch wall at full size would show the "
                       "deposit-to-pipe interface the qualification inspected",
    print_note="Not a candidate for FT-1 at full size; its value is the qualification route: a WAAM deposit on a wrought substrate "
               "qualified under DNV-ST-B203, with the interface inspected and tested.",
    notes="Second part of Saipem's WAAM program after the 11 in API 6A flange (cataloged separately).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.2, angtol=0.2)
