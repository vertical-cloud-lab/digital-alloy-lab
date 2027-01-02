"""Adler Ortho Pantheon Proximal Femur Reconstruction (PFR) System: the proximal body, additively manufactured from
Ti6Al4V (FDA 510(k) K241059, 2025-01-13; the bridging collars are printed too).
Reconstruction for issue 579 (grade C). The modeled body is Pantheon Proximal Body - Smooth - L50mm (Medium) (GUDID,
S2): its 50 mm length is stated, and S1 gives the 12/14 head taper, a female conical taper for the shaft or salvage
stem and a through-hole for the locking screw. The body section, neck angle and length (the Medium offset), the
taper and bore sizes are estimated. Shape: a body that widens from a round distal end to an oval shoulder, a neck at
135 degrees to the shaft axis ending in the 12/14 trunnion, a distal female taper and an axial locking-screw hole
from the shoulder into it.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "AM Ti6Al4V proximal body; 12/14 head taper, female conical taper for the shaft or stem, locking-screw through-hole; L50 and L70, Medium and Long",
    "S2": "the modeled body: Smooth, L50mm, Medium, length 50 mm",
})
d = {
    "L": Dim(50.0, "S2 (stated): GUDID length of the Smooth L50mm (Medium) body; also S1", "exact"),
    "d_distal": Dim(26.0, "est.: round distal end, matching a 26-30 mm shaft", "+-4"),
    "w_top": Dim(34.0, "est.: mediolateral width of the shoulder", "+-5"),
    "t_top": Dim(26.0, "est.: anteroposterior depth of the shoulder", "+-4"),
    "neck_angle": Dim(135.0, "est.: neck-shaft angle, usual for proximal femoral replacements", "+-5"),
    "neck_d": Dim(13.0, "est.: neck diameter below the trunnion", "+-2"),
    "neck_len": Dim(22.0, "est.: neck length from the body to the taper base (Medium offset)", "+-6"),
    "taper_d_base": Dim(14.0, "S1 (stated as 12/14): nominal large diameter of the head taper", "+-0.5"),
    "taper_d_tip": Dim(12.0, "S1 (stated as 12/14): nominal small diameter of the head taper", "+-0.5"),
    "taper_len": Dim(15.0, "est.: trunnion length", "+-3"),
    "bore_d": Dim(16.0, "est.: female conical taper for the Pantheon shaft or salvage stem (drawn straight)", "+-3"),
    "bore_depth": Dim(28.0, "est.", "+-6"),
    "screw_d": Dim(6.5, "est.: axial through-hole for the locking screw", "+-1.5"),
}
D = {k: float(v.value) for k, v in d.items()}
L = D["L"]
# body: shaft axis z, distal end at z = 0, medial is -x
body = (cq.Workplane("XY").circle(D["d_distal"] / 2).workplane(offset=L)
        .center(-3.0, 0).ellipse(D["w_top"] / 2, D["t_top"] / 2).loft())
# neck and 12/14 trunnion, pointing medially and up at the neck-shaft angle
ang = math.radians(180.0 - D["neck_angle"])     # angle from the shaft axis toward medial
u = (-math.sin(ang), 0.0, math.cos(ang))
p0 = (-6.0, 0.0, L - 10.0)                        # neck root inside the shoulder
p1 = tuple(p0[i] + u[i] * D["neck_len"] for i in range(3))
neck = medlib.wp(medlib.cyl_between(p0, p1, D["neck_d"] / 2))
body = body.union(neck)
tl = D["taper_len"]
trunnion = (cq.Workplane("XY").circle(D["taper_d_base"] / 2).workplane(offset=tl).circle(D["taper_d_tip"] / 2).loft()
            .rotate((0, 0, 0), (0, 1, 0), -math.degrees(ang)).translate(p1))
body = body.union(trunnion)
# distal female taper for the shaft or stem, and the axial locking-screw hole from the shoulder into it
body = body.cut(cq.Workplane("XY").circle(D["bore_d"] / 2).extrude(D["bore_depth"]))
body = body.cut(cq.Workplane("XY").circle(D["screw_d"] / 2).extrude(L + 2.0))

part = Part(
    slug=SLUG,
    name="Adler Pantheon PFR proximal body, Smooth L50 Medium (AM Ti6Al4V, K241059)",
    catalog_id=SLUG, material="Ti6Al4V", process="additive manufacturing (S1; laser or electron beam not named)",
    grade="C",
    grade_reason="the 50 mm body length (S2, S1) and the 12/14 head taper (S1) are stated; the body section, neck angle and length, and the bores are estimated",
    sources=S, dims=d,
    plausible=["round 26 mm distal end widening to a 34 x 26 mm shoulder", "135 degree neck with a 12/14 trunnion",
               "distal bore and axial locking-screw hole", "surface texture or porous zones not drawn"],
    pins_down=["AM Ti6Al4V proximal body, 50 mm long, Smooth, Medium (S1, S2)", "12/14 head taper, female taper and locking-screw hole (S1)"],
    still_guessed=["body section and shape", "neck angle, length and offset", "bore and taper sizes",
                   "any porous or textured zones on the printed body"],
    min_wall=3.0, min_hole=6.0, section_axis="y",
    method="Circle-to-ellipse loft for the body, a cylinder neck at 135 degrees and a 14-to-12 mm loft for the trunnion; distal bore and axial screw hole cut (plain CadQuery).",
    print_note="{fit} Print the full-size lower-slab-11mm piece in `print/` on T3: the distal 10.9 mm of the body, cut flat, a ring around the female taper for the shaft or stem.",
    section_suggestion="the distal 10.9 mm of the body (ring around the shaft taper), cut flat, fits T3 at full size",
    role="The top of a modular proximal femoral replacement: after the upper femur is lost to revision or a tumor, it carries the femoral head on its 12/14 trunnion and sits on a Pantheon shaft or salvage stem fixed in the remaining femur.",
    view=(1, 1.3, 0.5),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
