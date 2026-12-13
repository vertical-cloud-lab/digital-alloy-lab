"""F135 turbine exhaust case (TEC) trailing edge box, additively manufactured in place of hydroformed sheet (Pratt &
Whitney, work begun 2018). Reconstruction for issue 430: grade D, an envelope with plausible topology (a hollow
wedge-section box that forms the aft end of a TEC strut). Every number is a Dim with its source.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Pratt plans 3-D printed parts for F-35 engine", "Breaking Defense", "2024-07",
           "https://web.archive.org/web/20251004155819/https://breakingdefense.com/2024/07/pratt-plans-3-d-printed-parts-for-f-35-engine/", "copyrighted, cited only",
           "Pratt began work in 2018 to additively manufacture the turbine exhaust case trailing edge box, which "
           "directs exhaust gases; it departs from hydroforming (high-pressure fluid shaping metal plates)"),
]
EST = "est.: plausible, no published value"
d = {
    "span": Dim(230.0, "est.: TEC flow-path annulus height of a 40,000 lbf-class engine (outer about 1.0 m, hub about "
                "0.55 m in diameter)", "+-30 %"),
    "chord": Dim(110.0, EST + "; aft part of a TEC strut fairing", "+-40 %"),
    "w_fwd": Dim(36.0, EST + "; box width where it joins the strut", "+-40 %"),
    "w_te": Dim(3.0, EST + "; trailing-edge thickness", "+-1.5"),
    "wall": Dim(1.0, "est.: hydroformed sheet gauge (about 0.040 in) that the printed box replaces", "+-0.4"),
    "rib_t": Dim(1.2, EST + "; internal stiffening ribs", "+-0.5"),
    "flange_t": Dim(2.0, EST + "; inner and outer attachment flanges", "+-1"),
    "flange_w": Dim(14.0, EST, "+-50 %"),
}
v = lambda k: float(d[k].value)

sp, c, wf, wte, t = v("span"), v("chord"), v("w_fwd"), v("w_te"), v("wall")
# section in XY (x along the flow, y across), z radial; a wedge with a slightly convex profile
prof = [(0, -wf / 2), (c * 0.45, -wf * 0.38), (c, -wte / 2), (c, wte / 2), (c * 0.45, wf * 0.38), (0, wf / 2)]
outer = cq.Workplane("XY").polyline(prof).close().extrude(sp)
inner_prof = [(-1, -wf / 2 + t), (c * 0.45, -wf * 0.38 + t), (c - 12, -wte / 2 - 0.0 + 0.6),
              (c - 12, wte / 2 - 0.6), (c * 0.45, wf * 0.38 - t), (-1, wf / 2 - t)]
inner = cq.Workplane("XY").polyline(inner_prof).close().extrude(sp - 2 * t).translate((0, 0, t))
box = outer.cut(inner)  # open at the forward end (it fits over the strut), closed at the inner and outer ends
# internal ribs: two chordwise ribs at 1/3 and 2/3 span; every bay stays open at the forward end
ribs = []  # ribs are cut from the OUTER section so they overlap the walls and fuse with the box
for zf in (1 / 3, 2 / 3):
    ribs.append(cq.Workplane("XY").polyline(prof).close().extrude(v("rib_t")).translate((0, 0, sp * zf)))
# (no radial rib: with one, the aft bays would be sealed voids holding powder)
for r in ribs:
    box = box.union(r)
# attachment flanges at the inner and outer ends (lap joints to the hub and the outer case)
fw, ft = v("flange_w"), v("flange_t")
for z0 in (-ft + 0.5, sp - 0.5):  # flanges overlap the end caps by 0.5 mm so they fuse
    fl = cq.Workplane("XY").rect(fw * 2.2, wf + 2 * fw * 0.6).extrude(ft).translate((fw * 0.4, 0, z0))
    fl = fl.cut(cq.Workplane("XY").pushPoints([(fw * 0.4 - fw * 0.75, s * (wf / 2 + fw * 0.3)) for s in (-1, 1)] +
                                                [(fw * 0.4 + fw * 0.75, s * (wf / 2 + fw * 0.3)) for s in (-1, 1)])
                .circle(2.6).extrude(ft + 2).translate((0, 0, z0 - 1)))
    box = box.union(fl)

part = Part(
    slug="f135-tec-trailing-edge-box",
    name="F135 turbine exhaust case trailing edge box (Pratt & Whitney, AM in place of hydroforming)",
    catalog_id="f135-tec-trailing-edge-box",
    material="IN625",
    process="metal AM (process not named; LPBF assumed)",
    grade="D",
    grade_reason="the only public facts are the part's name, its job (directing exhaust gases), that it replaces a "
                 "hydroformed sheet part and that work began in 2018 (S1); the hollow wedge-section box, its size, "
                 "walls, ribs and flanges are estimates.",
    sources=S,
    dims=d,
    plausible=["the whole geometry: a hollow wedge box forming the aft end of one TEC strut fairing, 230 mm span, "
               "110 mm chord, 1.0 mm walls, two chordwise ribs, end flanges",
               "IN625: TEC sheet-metal parts are commonly nickel alloys; the alloy is not published"],
    pins_down=["the part's role in the turbine exhaust case (it directs exhaust gases) and that the printed part "
               "replaces hydroformed sheet (S1)"],
    still_guessed=["everything dimensional", "how many boxes per engine (one per TEC strut is assumed)",
                   "process and alloy"],
    min_wall=v("wall"), min_hole=5.2,
    section_axis="z", section_at=v("span") * 0.5, view=(1.0, -1.0, 0.6),
    role="Part of the F135's turbine exhaust case, the frame behind the low-pressure turbine whose struts carry the "
         "rear bearing and turn and direct the exhaust flow toward the augmentor and nozzle. The trailing edge box is "
         "taken here to be the hollow aft section of a TEC strut fairing. Pratt & Whitney began work in 2018 to print "
         "it instead of hydroforming it from sheet (S1); in-service status is not published.",
    method="""
1. S1 gives only the name, the job (directs exhaust gases) and the change from hydroforming to AM.
2. The model is one plausible trailing-edge box: a hollow wedge-section fairing 230 mm in span (an estimate of the
   TEC annulus height), 110 mm chord, 36 mm wide at the strut joint tapering to a 3 mm trailing edge, 1.0 mm walls
   (the hydroformed sheet gauge it replaces), two chordwise ribs and bolted end flanges; every bay is open at the
   forward end, where the box fits over the strut, so no powder is trapped.
3. Every number is an estimate; treat the model as the right kind of part, not this part.
""",
    section_suggestion="a 11 mm-tall chordwise slice of the box (110 x 36 mm wedge with 1.0 mm walls) on the T3 plate "
                       "tests thin-wall wedge printing at full size",
    print_note="""
The box (about 140 x 53 x 234 mm with flanges) is far larger than FT-1's beds. Print a full-size 11 mm chordwise
slice on the T3 plate (the wedge section fits 108 x 47 mm), which tests 1.0 mm walls closing to a 3 mm trailing edge.
""",
)

if __name__ == "__main__":
    print("solids in body:", len(box.solids().vals()))
    finish(part, cq.Workplane("XY").add(box.val()), HERE, tol=0.03, angtol=0.2)
