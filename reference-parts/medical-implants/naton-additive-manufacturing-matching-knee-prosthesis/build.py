"""Naton Biotechnology (Beijing) Additive Manufacturing Matching Knee Prosthesis: the patient-matched femoral condylar
component, laser additive manufactured from CoCrMo powder (NMPA Class III registration, 2023).
Reconstruction for issue 579 (grade D). The NMPA notice (S1) says the femoral and tibial metal components are printed
from CoCrMo to fit each osteotomy plane and cemented, and gives no dimensions. The femoral component is modeled as a
typical mid-size cemented cruciate-retaining shape: a J-shaped sagittal profile over five bone cuts (anterior,
anterior chamfer, distal, posterior chamfer, posterior), two condyles split by an intercondylar notch, a trochlear
groove on the anterior flange and two fixation pegs. The tibial tray of the same system is not modeled.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "printed CoCrMo femoral condylar and tibial tray components, patient-matched to the osteotomy planes, cemented, bionic joint surface (no dimensions)",
})
d = {
    "ML": Dim(65.0, "est.: mediolateral width of a mid-size femoral component (adult sizes run about 55-78 mm); patient-matched, no sizes published", "+-6"),
    "AP": Dim(60.5, "est.: anteroposterior size from the posterior condyles to the anterior flange (about 0.93 of ML)", "+-6"),
    "t_distal": Dim(9.0, "est.: distal condyle thickness (typical 8-10 mm)", "+-1"),
    "t_post": Dim(8.0, "est.: posterior condyle thickness", "+-1"),
    "t_ant": Dim(5.5, "est.: anterior flange thickness", "+-1"),
    "flange_h": Dim(44.0, "est.: height of the anterior flange above the distal cut", "+-5"),
    "post_h": Dim(34.0, "est.: height of the posterior condyles above the distal cut", "+-4"),
    "chamfer": Dim(9.5, "est.: size of the 45 deg anterior and posterior chamfer cuts", "+-2"),
    "notch_w": Dim(18.0, "est.: intercondylar notch width (cruciate-retaining shape)", "+-3"),
    "notch_front": Dim(6.0, "est.: notch runs forward to about the front of the distal cut (center of its rounded end)", "+-4"),
    "groove_depth": Dim(2.0, "est.: trochlear groove depth on the anterior flange", "+-1"),
    "groove_r": Dim(14.0, "est.: trochlear groove radius", "+-4"),
    "edge_r": Dim(8.0, "est.: coronal rounding of the outer condyle edges", "+-3"),
    "peg_d": Dim(6.0, "est.: fixation peg diameter", "+-1"),
    "peg_len": Dim(10.0, "est.: fixation peg length above the distal cut", "+-3"),
    "peg_x": Dim(20.0, "est.: pegs centered on each condyle", "+-3"),
}
D = {k: float(v.value) for k, v in d.items()}
ML, td, tp, ta = D["ML"], D["t_distal"], D["t_post"], D["t_ant"]
y_post_out = -30.0
y_post_in = y_post_out + tp            # posterior cut
y_ant_in = y_post_out + D["AP"] - ta   # anterior cut at the bottom of the flange
c = D["chamfer"]
# sagittal profile (y anterior, z proximal; the distal cut is z = 0): outer J curve as a spline, bone cuts as lines
outer = [(y_ant_in + ta + 0.5, D["flange_h"]), (y_ant_in + ta + 0.2, 30.0), (y_ant_in + ta, 20.0), (y_ant_in + ta, 10.0),
         (y_ant_in + 0.5, 1.0), (18.0, -6.0), (8.0, -td), (-3.0, -td - 0.2), (-13.0, -td + 1.5), (-21.0, -3.0),
         (-27.0, 4.0), (y_post_out, 13.0), (y_post_out, 22.0), (y_post_out + 1.5, 30.0), (y_post_out + 4.0, D["post_h"])]
inner = [(y_post_in, D["post_h"]), (y_post_in, c), (y_post_in + c, 0.0), (y_ant_in - c, 0.0), (y_ant_in, c),
         (y_ant_in + 1.5, D["flange_h"])]
wp = cq.Workplane("YZ").moveTo(*outer[0]).spline(outer[1:], includeCurrent=True)
for p in inner:
    wp = wp.lineTo(*p)
body = wp.close().extrude(ML / 2, both=True)
# coronal shape: full width over the condyles, the anterior flange narrowing toward its top, outer distal edges rounded
coronal = (cq.Workplane("XZ").polyline([(-ML / 2, -td - 1), (ML / 2, -td - 1), (ML / 2, 20.0), (ML / 2 - 8.5, D["flange_h"] + 2),
                                        (-ML / 2 + 8.5, D["flange_h"] + 2), (-ML / 2, 20.0)]).close().extrude(60, both=True))
body = body.intersect(coronal)
rounding = (cq.Workplane("XY").box(ML, 140, 80, centered=(True, True, False)).translate((0, 0, -td - 0.25))
            .edges("|Y and <Z").fillet(D["edge_r"]))
body = body.intersect(rounding)
plan = cq.Workplane("XY").box(ML, D["AP"] + 0.6, 120).translate((0, y_post_out + (D["AP"] + 0.6) / 2 - 0.3, 20)).edges("|Z").fillet(9.0)
body = body.intersect(plan)
# intercondylar notch: open to the back and bottom, rounded at its front end
nw = D["notch_w"]
notch = cq.Workplane("XY").box(nw, 60, 120).translate((0, D["notch_front"] - 30, 20))
notch = notch.union(cq.Workplane("XY").circle(nw / 2).extrude(120).translate((0, D["notch_front"], -40)))
body = body.cut(notch)
# trochlear groove along the anterior flange
gr, gd = D["groove_r"], D["groove_depth"]
groove = medlib.cyl_between((0, y_ant_in + ta + gr - gd, -10.0), (0, y_ant_in + ta + 0.5 + gr - gd + 0.2, D["flange_h"] + 10), gr)
body = body.cut(medlib.wp(groove))
# two fixation pegs on the distal cut, into the femur
for sx in (-1, 1):
    peg = (cq.Workplane("XY").circle(D["peg_d"] / 2).extrude(D["peg_len"] + 0.3).translate((sx * D["peg_x"], -2.0, -0.3))
           .faces(">Z").chamfer(1.0))
    body = body.union(peg)

part = Part(
    slug=SLUG,
    name="Naton AM matching knee: printed CoCrMo femoral component, mid size (about 65 x 60 mm; estimated, patient-matched)",
    catalog_id=SLUG, material="CoCrMo", process="laser powder bed fusion (laser additive manufacturing of CoCrMo powder)", grade="D",
    grade_reason="the NMPA notice (S1) gives the components, alloy and process but no dimensions, and every part is patient-matched; the envelope is a typical mid-size femoral component",
    sources=S, dims=d,
    plausible=["65 x 60 mm envelope", "J-shaped sagittal profile over five bone cuts", "cruciate-retaining intercondylar notch",
               "trochlear groove", "two fixation pegs", "smooth cemented inner surfaces (no cement pockets drawn)"],
    pins_down=["printed CoCrMo femoral component, cemented, patient-matched to the osteotomy planes (S1)"],
    still_guessed=["every dimension and the articular curvature (the bionic surface of S1 is not published)", "CR versus PS shape",
                   "peg layout", "the printed tibial tray (not modeled)"],
    min_wall=3.5, min_hole=None, section_axis="x", section_at=20.0,
    method="Sagittal J profile (outer spline, inner five-cut polyline) extruded across the width; intersected with a coronal outline (flange narrowing to its top, rounded outer distal edges) and a plan outline with rounded corners; intercondylar notch, trochlear groove and two pegs cut or added in plain CadQuery.",
    print_note="{fit} Worth printing at full size: one condyle's distal slab (the distal cut with its peg and the outer condyle surface below it), laid on the flat cut face.",
    section_suggestion="one distal condyle slab about 24 mm wide, cut 1 mm above the distal cut with its peg root, fits D40 at full size",
    role="The femoral component of a cemented total knee: it caps the resected distal femur, its condyles roll and slide on the polyethylene insert on the tibial tray, and its anterior flange carries the patella in the trochlear groove.",
    view=(1, 1.3, -0.45),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
