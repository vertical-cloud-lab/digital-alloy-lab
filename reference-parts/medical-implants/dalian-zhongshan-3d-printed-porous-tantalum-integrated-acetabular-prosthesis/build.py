"""Affiliated Zhongshan Hospital of Dalian University 3D-printed porous tantalum integrated acetabular prosthesis (IAP):
a one-piece cup with a built-in superolateral augment for hip dysplasia (laser powder bed fusion of tantalum; custom
device under hospital ethics approval).
Reconstruction for issue 579 (grade D). The biomechanics paper (S1) states the 50 mm cup of its FE model and the 6.0 x
35 mm screws through the augment; the augment's size and shape, the wall and the hole positions are not published
(they are designed per Crowe type or per patient, S2), so they are estimates. Drawn: a 50 mm hemispherical cup fused
to a rounded block on its superolateral side, with two screw holes through the block into the ilium. The porous
tantalum is drawn solid: no lattice numbers are published.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "LPBF tantalum, porous structure applied in Magics; FE model with a 50 mm cup, 6.0 x 35 mm screws through the augment, a polyethylene liner and a 32 mm head",
    "S2": "a series of IAPs designed for each Crowe type; 85 patients (no dimensions)",
})
d = {
    "cup_od": Dim(50.0, "S1 (stated: the 50 mm cup of the FE model)", "+-0.5"),
    "wall": Dim(4.5, "est.: cup wall", "+-1"),
    "aug_w": Dim(34.0, "est.: augment width along the rim", "+-8"),
    "aug_reach": Dim(15.0, "est.: how far the augment stands out from the cup's outer surface, superolaterally", "+-8"),
    "aug_h": Dim(25.0, "est.: augment height from the rim plane toward the dome", "+-10"),
    "aug_r": Dim(5.0, "est.: rounding of the augment's vertical edges", "+-2"),
    "screw_d": Dim(6.0, "S1 (stated: 6.0 mm screws in the FE model)", "+-0.2"),
    "hole_d": Dim(6.5, "est.: clearance for the 6.0 mm screws", "+-0.3"),
    "screw_len": Dim(35.0, "S1 (stated: 35 mm screws in the FE model; recorded only)", "+-2"),
    "n_holes": Dim(2, "est.: two screws through the augment", "+-1", unit="count"),
    "hole_x": Dim(8.0, "est.: holes 8 mm either side of the augment's middle", "+-3"),
    "hole_tilt": Dim(15.0, "est.: screws tilted 15 deg from the rim plane toward the dome side, into the ilium", "+-10", unit="deg"),
}
D = {k: float(v.value) for k, v in d.items()}
R, Ri = D["cup_od"] / 2.0, D["cup_od"] / 2.0 - D["wall"]
# cup opening up at z = 0, dome down; superolateral (toward the ilium) is +y
cup = medlib.acetabular_shell(D["cup_od"], D["wall"], n_holes=0, apex_hole_d=0.0, rim_band=0.0)
y0 = 8.0
aug = (cq.Workplane("XY").box(D["aug_w"], R + D["aug_reach"] - y0, D["aug_h"], centered=(True, False, False))
       .edges("|Z").fillet(D["aug_r"]).translate((0, y0, -D["aug_h"])))
body = cup.union(aug).cut(cq.Workplane("XY").sphere(Ri))
t = math.radians(D["hole_tilt"])
u = np.array([0.0, math.cos(t), -math.sin(t)])
for sx in (-1, 1):
    p0 = np.array([sx * D["hole_x"], 0.0, -9.0])
    body = body.cut(medlib.wp(medlib.cyl_between(p0, p0 + u * (R + D["aug_reach"] + 10), D["hole_d"] / 2)))
assert 2 * D["hole_x"] - D["hole_d"] >= 1.5

part = Part(
    slug=SLUG,
    name="Dalian Zhongshan porous tantalum integrated acetabular prosthesis: 50 mm cup with a superolateral augment (LPBF Ta; estimated augment)",
    catalog_id=SLUG, material="Ta", process="LPBF (laser powder bed fusion of tantalum)", grade="D",
    grade_reason="only the FE model's 50 mm cup and 6.0 x 35 mm screws are stated (S1); the augment, the wall and the hole positions are designed per Crowe type or patient and are estimates",
    sources=S, dims=d,
    plausible=["4.5 mm cup wall", "a rounded augment block 34 mm wide standing 15 mm out from the cup and 25 mm tall", "two screw holes through it, tilted into the ilium",
               "plain cup interior (the liner's fixation is not described)", "the porous tantalum drawn solid"],
    pins_down=["50 mm cup (S1, FE model)", "6.0 x 35 mm screws through the augment (S1)", "one-piece cup and augment in printed tantalum (S1, S2)"],
    still_guessed=["the augment's size and shape (per Crowe type or patient)", "the wall", "hole positions and angles", "the lattice"],
    min_wall=3.0, min_hole=None, section_axis="x",
    method="medlib.acetabular_shell (50 mm, 4.5 mm wall, plain rim) united with a box on its superolateral side whose vertical edges are rounded; the cup cavity is cut again through the union, and two 6.5 mm holes run from the cavity through the augment, tilted 15 deg toward the dome side.",
    print_note="{fit} Worth printing at full size: an 11 mm slice of the augment across its screw holes, with the strip of cup wall it joins, laid flat.",
    section_suggestion="an 11 mm slice of the augment across its screw holes (about 34 x 32 x 11 mm) fits T3 at full size",
    role="The acetabular component of a total hip for a dysplastic hip: the cup sits at the true hip center while its built-in augment covers the deficient superolateral rim and is screwed to the ilium; it carries the polyethylene liner, and bone grows into its porous tantalum.",
    view=(1, -1.1, 0.9),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
