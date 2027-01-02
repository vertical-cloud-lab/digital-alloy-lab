"""Overture Orthopaedics OvertureTi Knee Resurfacing System (FDA 510(k) K242746, 2024-10-07) and its predicate, the
Uni Knee Resurfacing System (K221292, 2023-03-10): the femoral implant, additively manufactured from Ti-6Al-4V ELI per
ASTM F3001, with a spherical polished articulating surface coated with titanium nitride (TiN), a porous titanium
bone-contacting side and cemented pegs.
Reconstruction for issue 579 (grade B). The modeled implant is the oblong femoral implant of GUDID record
PKG-90-OVR-101730 (S3): 30 mm long and 17.5 mm wide, inside the ranges of S1 and S2 (25-40 mm long, 17.5-27.5 mm
diameter). Its outline is a stadium (two semicircles of the stated width joined by straight sides). The sphere radius
of the articulating surface, the thickness and the two pegs are estimated. The porous back is drawn solid (no pore
size or thickness published), so no lattice is solved, and the TiN coat is not drawn.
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
    "S1": "AM Ti-6Al-4V ELI per ASTM F3001, spherical polished TiN-coated articulating surface, porous back, cemented pegs, oblong and round size ranges",
    "S2": "the predicate with the same material, process and size ranges",
    "S3": "the modeled implant: oblong, length 30 mm, width 17.5 mm",
})
d = {
    "L": Dim(30.0, "S3 (stated): GUDID PKG-90-OVR-101730 length", "exact"),
    "W": Dim(17.5, "S3 (stated): GUDID PKG-90-OVR-101730 width (the implant diameter in S1)", "exact"),
    "R_sphere": Dim(35.0, "est.: radius of the spherical articulating surface, about that of a femoral condyle in the sagittal plane", "+-10"),
    "t_center": Dim(5.5, "est.: thickness at the center, the porous back included", "+-1.5"),
    "peg_d": Dim(4.0, "est.: cemented peg diameter", "+-1"),
    "peg_len": Dim(5.0, "est.: peg length below the bone side", "+-2"),
    "peg_dx": Dim(7.5, "est.: pegs on the long axis, half-way to each end", "+-2"),
}
D = {k: float(v.value) for k, v in d.items()}
L, W, R, tc = D["L"], D["W"], D["R_sphere"], D["t_center"]
# stadium outline (long axis x), flat bone side at z = 0, convex spherical top whose apex is tc above it
outline = cq.Workplane("XY").slot2D(L, W, 0).extrude(tc + 1.0)
sphere = cq.Workplane("XY").sphere(R).translate((0, 0, tc - R))
body = outline.intersect(sphere)
# two cemented pegs on the bone side
for sx in (-1, 1):
    peg = (cq.Workplane("XY").circle(D["peg_d"] / 2).extrude(D["peg_len"] + 0.3).translate((sx * D["peg_dx"], 0, -D["peg_len"]))
           .faces("<Z").chamfer(0.6))
    body = body.union(peg)

edge_t = tc - (R - (R ** 2 - (L / 2) ** 2) ** 0.5)
part = Part(
    slug=SLUG,
    name="OvertureTi knee resurfacing femoral implant, oblong 30 x 17.5 mm (AM Ti-6Al-4V ELI, TiN coated)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI (TiN-coated articulating surface)",
    process="additive manufacturing per ASTM F3001 (powder bed fusion; laser or electron beam not named)",
    grade="B",
    grade_reason="the implant's length and width are stated in its GUDID record (S3) and fall in the stated ranges of S1 and S2; the sphere radius, thickness and pegs are estimated",
    sources=S, dims=d,
    plausible=[f"stadium outline, convex spherical top of radius 35 mm, {edge_t:.1f} mm thick at the ends of the long axis",
               "flat porous bone side drawn solid", "two cemented pegs"],
    pins_down=["oblong femoral implant 30 x 17.5 mm (S3)", "AM Ti-6Al-4V ELI per ASTM F3001 with a TiN-coated spherical surface, cemented pegs and porous back (S1, S2)"],
    still_guessed=["sphere radius and thickness", "peg number, size and layout", "porous layer (thickness, pore size, porosity)",
                   "whether the bone side is flat or curved"],
    min_wall=2.0, min_hole=None, section_axis="y",
    method="Stadium outline (slot2D, 30 x 17.5 mm) extruded and intersected with a 35 mm sphere for the articulating surface; two chamfered pegs added on the flat bone side.",
    print_note="{fit} Print it whole at full size on T3 or D40, pegs down, with supports under the flat bone side.",
    section_suggestion="the whole implant fits D40 at full size",
    role="A partial (unicompartmental) knee resurfacing implant: cemented into a shallow seat on one femoral condyle, its polished TiN-coated spherical surface rolls and slides on the polyethylene of a small tibial implant, replacing only the worn part of the joint.",
    view=(1, 1.3, 0.8),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
