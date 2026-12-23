"""Medacta MSS Monobloc stem, short 3D Metal version, size S12 (Ti6Al4V powder, additive manufacturing; FDA 510(k)
K250644, 2026-02-03).
Reconstruction for issue 579, grade C: no stem dimension is published. The 12 mm diaphyseal diameter is read from the
size label S12 and the matching GUDID record "Short Monobloc Stem Broach – Ø12" (S2). The length, the taper, the
metaphyseal flare, the integral metaphysis (two diameters exist, S1) and the inclination are estimates for a short
reverse humeral stem; suture holes and any porous structure are not drawn.
Run with the CadQuery env: python ../_lib/runbuild.py <slug>
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "short stem also made from Ti6Al4V powder by additive manufacturing; 11 sizes; small and large metaphysis diameters",
    "S2": "size S12 of the 3D Metal short stem and the matching Ø12 short-stem broach",
})
d = {
    "dia": Dim(12.0, "S2 (stated for the matching broach 04.01.10.0975: Short Monobloc Stem Broach – Ø12; read as the S12 stem's diaphyseal diameter)", "+-1"),
    "tip_d": Dim(9.0, "est.: distal taper of a press-fit short stem", "+-2"),
    "dia_len": Dim(50.0, "est.: diaphyseal part from the tip to the start of the metaphyseal flare", "+-12"),
    "flare_len": Dim(30.0, "est.: metaphyseal flare, running from the diaphysis up into the metaphysis", "+-8"),
    "flare_d": Dim(33.0, "est.: diameter the flare reaches inside the metaphysis (its exposed part ends where it meets the metaphysis)", "+-5"),
    "face_z": Dim(80.0, "est.: height of the metaphysis face center above the tip, along the stem axis (short stem)", "+-15"),
    "face_x": Dim(4.0, "est.: medial offset of the face center from the stem axis", "+-4"),
    "met_d": Dim(36.0, "est.: outer diameter of the integral metaphysis (S1 lists small and large; the small one assumed)", "+-4"),
    "met_h": Dim(14.0, "est.: metaphysis height along its axis", "+-4"),
    "recess_d": Dim(30.0, "est.: liner recess in the metaphysis (S1: the liners couple with the metaphysis)", "+-4"),
    "recess_depth": Dim(7.0, "est.", "+-3"),
    "incl": Dim(145.0, "est.: neck-shaft inclination; not stated (S1 says it matches the predicates)", "+-10", unit="deg"),
}
D = {k: float(v.value) for k, v in d.items()}
V = cq.Vector
tilt = math.radians(180.0 - D["incl"])  # angle of the face normal from the proximal stem axis (145 deg -> 35 deg)
n = V(math.sin(tilt), 0, math.cos(tilt))  # face normal, tilted medially (+X) from the stem axis (+Z)
c = V(D["face_x"], 0, D["face_z"])  # face center
rt = D["tip_d"] / 2
body = cq.Workplane("XY").add(cq.Solid.makeSphere(rt, V(0, 0, rt), angleDegrees1=-90, angleDegrees2=90))
body = body.union(medlib.wp(cq.Solid.makeCone(rt, D["dia"] / 2, D["dia_len"] - rt, V(0, 0, rt), V(0, 0, 1))))
body = body.union(medlib.wp(cq.Solid.makeCone(D["dia"] / 2, D["flare_d"] / 2, D["flare_len"], V(0, 0, D["dia_len"]), V(0, 0, 1))))
body = body.union(medlib.wp(cq.Solid.makeCylinder(D["met_d"] / 2, D["met_h"], c - n * D["met_h"], n)))
body = body.cut(medlib.wp(cq.Solid.makeCylinder(200, 200, c, n)))  # nothing above the face plane
body = body.cut(medlib.wp(cq.Solid.makeCylinder(D["recess_d"] / 2, D["recess_depth"] + 0.01, c - n * D["recess_depth"], n)))
wall = (D["met_d"] - D["recess_d"]) / 2
assert wall >= 2.0, wall
# lay it down for printing and viewing: stem axis along X, the medial-lateral plane horizontal (XY), AP along Z
body = body.rotate((0, 0, 0), (1, 0, 0), -90).rotate((0, 0, 0), (0, 0, 1), -90)

part = Part(
    slug=SLUG,
    name="Medacta MSS short monobloc stem, 3D Metal, size S12 (AM Ti6Al4V, K250644)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (DMLS, per the shared Mpact 3D Metal process K202568)", grade="C",
    grade_reason="no stem dimension is published; the 12 mm diaphyseal diameter comes from the matching Ø12 broach record (S2), and the length, metaphysis and inclination are estimates",
    sources=S, dims=d,
    plausible=["a short press-fit stem tapering from 12 to 9 mm", "a metaphyseal flare that runs up into the metaphysis", f"an integral 36 mm metaphysis with a 30 mm liner recess ({wall:.0f} mm wall)",
               "145 deg inclination", "no suture holes or porous structure drawn"],
    pins_down=["size S12 of the 3D Metal short stem, 11 sizes S6-S16 (S1, S2)", "Ø12 matching broach (S2)", "additive Ti6Al4V (S1)"],
    still_guessed=["stem length and taper", "metaphysis diameter, height and liner recess", "inclination and offset", "suture holes, fins and any porous region"],
    min_wall=1.0, min_hole=1.0, section_axis="z",
    method="A rounded tip and a frustum from 9 to 12 mm (the Ø12 broach of size S12, S2) over 50 mm, a conical flare over 30 mm that runs up into an integral 36 mm metaphysis cylinder whose face is tilted 35 deg from the stem axis (145 deg inclination, est.), cut flat at the face and recessed 7 mm for the liner; laid with the stem along X.",
    print_note="{fit} Print the full-size mid-plane slab in `print/` on T3: a 10.8 mm slice through the stem's axis that shows its whole length, taper and flare and the metaphysis with its liner recess.",
    section_suggestion="a 10.8 mm mid-plane slab through the stem axis fits T3 at full size",
    role="The humeral component of a reverse (or anatomic) shoulder: the short stem is pressed into the humeral canal for bone fixation, and its integral metaphysis carries the polyethylene liner that articulates on the glenosphere.",
    view=(0.4, -1, 0.9),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
