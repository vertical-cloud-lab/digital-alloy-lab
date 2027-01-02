"""Met One Technologies Wrist Fracture System distal radius plate (offered additively manufactured in Ti-6Al-4V ELI to ASTM F3001
or grade 1 CP Ti, FDA 510(k) K251732).
Reconstruction for issue 579 (grade D): S1 states only the screw (2.4 and 3.0 mm) and K-wire (1.1 mm) diameters and no GUDID records
were found, so the plate is a typical volar distal radius T-plate (57 mm long, 24 mm head), drawn flat.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "510(k) summary: plates offered additively manufactured in Ti-6Al-4V ELI (F3001) and CP Ti; screw and K-wire diameters"})
d = {
    "L": Dim(57.0, "est.: overall length of a typical volar distal radius plate (S1 gives various lengths, no values)", "+-15"),
    "W_head": Dim(24.0, "est.: distal head width (S1 gives various widths, no values)", "+-4"),
    "L_head": Dim(17.0, "est.: head length along the plate", "+-4"),
    "W_shaft": Dim(11.0, "est.: shaft width", "+-2"),
    "t": Dim(2.2, "est.: plate thickness", "+-0.5"),
    "screw_va": Dim(2.4, "S1 (stated): 2.4 mm screws, 30 degree variable-angle locking", "0"),
    "screw_fixed": Dim(3.0, "S1 (stated): 3.0 mm screws, fixed-angle locking", "0"),
    "kwire": Dim(1.1, "S1 (stated): 1.1 mm K-wires", "0"),
    "hole_clear": Dim(0.4, "est.: hole over the screw or K-wire diameter", "+-0.3"),
}
D = {k: float(v.value) for k, v in d.items()}
t, Ws, Wh, Lh = D["t"], D["W_shaft"], D["W_head"], D["L_head"]
Ls = D["L"] - Lh + 2.0  # shaft overlaps the head by 2 mm

shaft = cq.Workplane("XY").box(Ls, Ws, t).edges("|Z").fillet(Ws * 0.45).translate((Ls / 2, 0, 0))
head = cq.Workplane("XY").box(Lh, Wh, t).edges("|Z").fillet(3.0).translate((Ls - 2.0 + Lh / 2, 0, 0))
flare = (cq.Workplane("XY").polyline([(Ls - 12, -Ws / 2), (Ls - 1, -Wh / 2 + 1.5), (Ls - 1, Wh / 2 - 1.5), (Ls - 12, Ws / 2)])
         .close().extrude(t).translate((0, 0, -t / 2)))
plate = shaft.union(flare).union(head)


def hole(x, y, dia):
    return cq.Workplane("XY").circle(dia / 2).extrude(t + 4, both=True).translate((x, y, 0))


x0 = Ls - 2.0  # proximal edge of the head
h_va = D["screw_va"] + D["hole_clear"]
h_fx = D["screw_fixed"] + D["hole_clear"]
h_kw = D["kwire"] + D["hole_clear"]
for y in (-8.4, -2.8, 2.8, 8.4):  # distal row of variable-angle locking holes
    plate = plate.cut(hole(x0 + Lh - 4.5, y, h_va))
for y in (-5.6, 0.0, 5.6):  # second row
    plate = plate.cut(hole(x0 + Lh - 10.0, y, h_va))
for y in (-10.0, 10.0):  # K-wire holes at the distal corners
    plate = plate.cut(hole(x0 + Lh - 1.6, y, h_kw))
for x in (6.0, 22.0, 30.0):  # shaft locking holes for the 3.0 mm screws
    plate = plate.cut(hole(x, 0, h_fx))
slot = cq.Workplane("XY").slot2D(7.5, h_fx).extrude(t + 4, both=True).translate((14.0, 0, 0))
plate = plate.cut(slot).cut(hole(2.6, 0, h_kw))
shape = plate.translate((0, 0, t / 2))

part = Part(
    slug=SLUG, name="Met One Wrist Fracture System distal radius plate (typical 57 mm volar T-plate, flat, AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="additive manufacturing (ASTM F3001; process not named)",
    grade="D",
    grade_reason="the sources give no plate dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one",
    sources=S, dims=d,
    plausible=["T-shaped plate with a wider distal head", "two rows of variable-angle holes in the head, locking holes and a slot in the shaft",
               "hole sizes from the stated screw and K-wire diameters"],
    pins_down=["plates offered additively manufactured in Ti-6Al-4V ELI to ASTM F3001 and in grade 1 CP Ti (S1)",
               "2.4 mm variable-angle and 3.0 mm fixed-angle locking screws, 1.1 mm K-wires (S1)"],
    still_guessed=["length, widths and thickness", "hole count and layout", "the volar bend and bone-side contour (drawn flat)",
                   "which sizes are sold printed"],
    min_wall=1.5, min_hole=1.0, section_axis="y",
    method="Rounded shaft, flare and head boxes united into a T-plate, then cut with screw holes sized from the stated screw diameters, "
           "a slot and K-wire holes.",
    print_note="{fit} Print it flat on T3, bone side down; the 1.5 mm K-wire holes are near the smallest hole FT-1 resolves, so check them.",
    section_suggestion="The whole plate, flat.",
    role="A plate on the front of the wrist end of the radius, holding a broken or cut distal radius in place with locking screws while it heals.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
