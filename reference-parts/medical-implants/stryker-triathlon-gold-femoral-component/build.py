"""Stryker (Howmedica Osteonics) Triathlon Gold Femoral Component: the cruciate-retaining femoral component of the
Triathlon Total Knee System, additively manufactured from Ti-6Al-4V powder by electron beam melting (EBM), fully
coated with titanium nitride (TiN) by PVD, with the Tritanium porous structure on its bone-cut-facing surfaces
(FDA 510(k) K252044, 2025-10-24).
Reconstruction for issue 579 (grade D). S1 gives eight proportional sizes (1-8, left and right) and GUDID (S2) lists
each catalog number with its size and side only, so no millimeter dimension is published. This is size 4: its width
is estimated from the same-size Triathlon all-poly tibia (70 mm M/L, S3; Triathlon femurs and tibiae are size
matched) and the rest from typical CR femoral components. Shape: a J-shaped sagittal profile over five bone cuts,
two condyles split by an intercondylar notch (cruciate retaining), a trochlear groove on the anterior flange and two
fixation pegs. Left and right are not distinguished, the TiN coat is not drawn and the porous bone-facing layer is
drawn solid (no pore size or thickness published), so no lattice is solved.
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
    "S1": "EBM Ti-6Al-4V, fully TiN coated, porous bone-facing surfaces, CR design, eight proportional sizes (no millimeters)",
    "S2": "the modeled record: 5518-F-401, size 4, left",
    "S3": "same-size tibia M/L (size 4: 70 mm) and size matching between Triathlon femurs and tibiae, used for the width estimate",
})
d = {
    "size": Dim(4.0, "S2 (stated): GUDID 5518-F-401 is size 4 of the eight sizes in S1", "exact"),
    "ML": Dim(68.0, "est.: about the 70 mm M/L of the size 4 Triathlon tibia (S3), which it is size matched to, less 2 mm", "+-4"),
    "AP": Dim(61.0, "est.: anteroposterior size from the posterior condyles to the anterior flange (about 0.9 of ML)", "+-4"),
    "t_distal": Dim(9.0, "est.: distal condyle thickness, the usual 9 mm distal resection", "+-1"),
    "t_post": Dim(8.5, "est.: posterior condyle thickness", "+-1"),
    "t_ant": Dim(5.5, "est.: anterior flange thickness", "+-1"),
    "flange_h": Dim(44.0, "est.: height of the anterior flange above the distal cut", "+-5"),
    "post_h": Dim(35.0, "est.: height of the posterior condyles above the distal cut", "+-4"),
    "chamfer": Dim(9.5, "est.: size of the 45 deg anterior and posterior chamfer cuts", "+-2"),
    "notch_w": Dim(18.0, "est.: intercondylar notch width (cruciate-retaining shape)", "+-3"),
    "notch_front": Dim(6.0, "est.: the notch runs forward to about the front of the distal cut (center of its rounded end)", "+-4"),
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
    name="Stryker Triathlon Gold CR femoral component, size 4 (about 68 x 61 mm, est.; EBM Ti-6Al-4V, TiN coated)",
    catalog_id=SLUG, material="Ti-6Al-4V (fully TiN coated)", process="electron beam melting (EBM), then PVD titanium nitride coating (S1)",
    grade="D",
    grade_reason="S1 and GUDID (S2) give the size number and side but no millimeters; the width is estimated from the same-size Triathlon tibia (S3) and the rest from typical CR femoral components",
    sources=S, dims=d,
    plausible=["68 x 61 mm envelope for size 4", "J-shaped sagittal profile over five bone cuts", "cruciate-retaining intercondylar notch",
               "trochlear groove", "two fixation pegs", "porous bone-facing layer drawn solid", "left and right not distinguished"],
    pins_down=["CR femoral component, EBM Ti-6Al-4V, fully TiN coated, porous bone-facing surfaces, eight proportional sizes (S1)",
               "size 4 left is catalog number 5518-F-401 (S2)"],
    still_guessed=["every millimeter dimension and the Triathlon articular curvature", "peg layout",
                   "Tritanium porous layer (thickness, pore size, porosity)"],
    min_wall=3.5, min_hole=None, section_axis="x", section_at=20.0,
    method="Sagittal J profile (outer spline, inner five-cut polyline) extruded across the width; intersected with a coronal outline (flange narrowing to its top, rounded outer distal edges) and a plan outline with rounded corners; intercondylar notch, trochlear groove and two pegs cut or added in plain CadQuery (the same method as the Naton femoral build).",
    print_note="{fit} Print the full-size lower-slab-11mm piece in `print/` on T3: the lowest 10.9 mm of the femoral component as modeled, cut flat and trimmed to the T3 plate, showing both distal condyles' outer surface and the bone face behind them.",
    section_suggestion="the lowest 10.9 mm (both distal condyles), cut flat, fits T3 at full size",
    role="The femoral component of a total knee: it caps the resected distal femur, its TiN-coated condyles roll and slide on the polyethylene insert on the tibial tray, its anterior flange carries the patella in the trochlear groove, and its porous bone-facing side lets bone grow in when it is used without cement.",
    view=(1, 1.3, -0.45),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
