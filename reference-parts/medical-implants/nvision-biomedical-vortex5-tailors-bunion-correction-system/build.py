"""Nvision Biomedical Vortex5 Tailor's Bunion Correction System plate (additively manufactured titanium alloy, FDA 510(k) K260291).
Reconstruction for issue 579 (grade D): S1 gives no dimensions but says they are similar to the predicate Javelin plates, which are
30 and 40 mm long in GUDID (S2); the 30 mm length is drawn as a flat plate with a tapered end and two locking-screw holes.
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
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "510(k) summary: AM titanium alloy plate, tapered end, screw-receiving holes, locking screws",
                                                "S2": "predicate Javelin plate lengths (30, 40 mm) and screw diameters"})
d = {
    "L": Dim(30.0, "est.: the predicate Javelin plate TB-30-4 is 30 mm long (S2, stated there); S1 says the dimensions are similar", "+-10"),
    "W_head": Dim(7.0, "est.: head width around the screw holes", "+-2"),
    "W_stem": Dim(5.0, "est.: width of the tapered stem", "+-1.5"),
    "W_tip": Dim(2.0, "est.: width at the tapered end", "+-1"),
    "L_head": Dim(11.0, "est.: head length", "+-3"),
    "L_taper": Dim(9.0, "est.: length of the tapered end", "+-3"),
    "t": Dim(2.5, "est.: plate thickness", "+-0.7"),
    "screw": Dim(2.4, "est.: the predicate's 2.4 mm locking screws (S2)", "+-0.6"),
    "hole_clear": Dim(0.4, "est.: hole over the screw diameter", "+-0.3"),
}
D = {k: float(v.value) for k, v in d.items()}
t, L, Lh = D["t"], D["L"], D["L_head"]
x_h = L - Lh  # start of the head
stem = (cq.Workplane("XY")
        .polyline([(0, -D["W_tip"] / 2), (D["L_taper"], -D["W_stem"] / 2), (x_h - 2.0, -D["W_stem"] / 2), (x_h + 0.5, -D["W_head"] / 2),
                   (x_h + 0.5, D["W_head"] / 2), (x_h - 2.0, D["W_stem"] / 2), (D["L_taper"], D["W_stem"] / 2), (0, D["W_tip"] / 2)])
        .close().extrude(t))
head = cq.Workplane("XY").box(Lh, D["W_head"], t).edges("|Z and >X").fillet(D["W_head"] * 0.45).translate((x_h + Lh / 2, 0, t / 2))
plate = stem.union(head)
hd = D["screw"] + D["hole_clear"]
for x in (x_h + 3.0, L - 3.5):
    plate = plate.cut(cq.Workplane("XY").circle(hd / 2).extrude(t + 4, both=True).translate((x, 0, 0)))
shape = plate

part = Part(
    slug=SLUG, name="Nvision Vortex5 Tailor's Bunion plate (30 mm, tapered end, two locking holes, AM titanium alloy)",
    catalog_id=SLUG, material="titanium alloy (grade not stated)", process="additive manufacturing (process not named)", grade="D",
    grade_reason="the sources give no dimensions for this plate; the length is the predicate's, and the shape a plausible one from the features the summary lists",
    sources=S, dims=d,
    plausible=["tapered end and screw-receiving holes, as S1 lists", "30 mm length, like the predicate's shorter plate"],
    pins_down=["additively manufactured titanium alloy plate with machined locking screws, for 5th metatarsal osteotomies (S1)",
               "dimensions similar to the predicate Javelin plates, 30 and 40 mm long (S1, S2)"],
    still_guessed=["width, thickness and the outline", "number and position of the holes", "any bend or offset between stem and head (drawn flat)"],
    min_wall=1.5, min_hole=1.0, section_axis="y",
    method="Tapered stem outline united with a rounded head, cut with two holes sized for 2.4 mm locking screws.",
    print_note="{fit} Print it flat on T3; it is small, so several fit on one plate.",
    section_suggestion="The whole plate, flat.",
    role="A small plate for the outer (5th) metatarsal: after the bone is cut to straighten a tailor's bunion, the tapered end goes into the bone and locking screws hold the shifted head.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
