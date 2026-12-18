"""RedPoint Medical Better Bunion System, patient-specific titanium bone resection guide for a first-metatarsal
(hallux valgus) correction (Ti-6Al-4V ELI per ASTM F3001, powder bed fusion; FDA 510(k) K220717).
Reconstruction for issue 579 (grade D): the 510(k) summary (S1) describes single-use, patient-specific titanium guides
designed from the patient's CT and the surgeon's prescription that guide bone cuts in foot and ankle osteotomies, and
gives no dimensions. One representative guide is drawn at typical sizes (est.): a block that sits on the dorsomedial
first tarsometatarsal region with a concave, bone-matched underside (a cylinder stands in for the patient's bone), two
1.0 mm saw slots, one square to the bone and one tilted so the two cuts take out the planned correction wedge, and two
pin holes on each side. It is an instrument, not an implant, kept in scope as a patient-specific metal cutting guide.
Solid: no lattice.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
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
    "S1": "510(k) summary: single-use patient-specific Ti-6Al-4V ELI (ASTM F3001) guides from CT and the surgeon's "
          "prescription, guiding bone cuts such as first-metatarsal hallux valgus correction; no dimensions"})
d = {
    "L": Dim(35.0, "est.: length along the first ray, spanning the joint (research hints)", "+-10"),
    "W": Dim(15.0, "est.: width across the bone (research hints)", "+-5"),
    "H": Dim(10.0, "est.: height, enough to steer the blade (research hints)", "+-4"),
    "slot_w": Dim(1.0, "est.: slot for a small sagittal saw blade (research hints)", "+-0.3"),
    "slot_len": Dim(11.0, "est.: slot length across the bone, leaving 2 mm side rails", "+-3"),
    "slot_gap": Dim(5.0, "est.: spacing of the two slots at the top face", "+-2"),
    "tilt": Dim(10.0, "est.: tilt of the second slot, which sets the correction wedge", "+-6", unit="deg"),
    "pin_d": Dim(1.7, "est.: holes for 1.6 mm pins", "+-0.3"),
    "bone_R": Dim(9.0, "est.: radius of the cylinder standing in for the bone's dorsomedial surface", "+-3"),
    "bone_depth": Dim(3.0, "est.: depth of the concave underside at its center", "+-1.5"),
}
D = {k: float(v.value) for k, v in d.items()}
L, W, H, sw = D["L"], D["W"], D["H"], D["slot_w"]
# x along the first ray, y across it, z up from the bone; the underside is z = 0
block = cq.Workplane("XY").box(L, W, H, centered=(True, True, False)).edges("|Z").fillet(3.0)
bone = cq.Workplane("YZ").circle(D["bone_R"]).extrude(L + 4, both=True).translate((0, 0, D["bone_depth"] - D["bone_R"]))
block = block.cut(bone)
x_a, x_b = -D["slot_gap"] / 2, D["slot_gap"] / 2
for x, tilt in ((x_a, 0.0), (x_b, D["tilt"])):  # the tilted cut converges on the first toward the bone
    cut = (cq.Workplane("XY").box(sw, D["slot_len"], 3 * H).edges("|Z").fillet(sw / 2 - 0.01)
           .rotate((0, 0, 0), (0, 1, 0), tilt).translate((x, 0, H)))
    block = block.cut(cut)
for x in (-L / 2 + 5.0, L / 2 - 5.0):
    for y in (-3.5, 3.5):
        block = block.cut(cq.Workplane("XY").circle(D["pin_d"] / 2).extrude(3 * H, both=True).translate((x, y, 0)))
part = Part(
    slug=SLUG, name="RedPoint Better Bunion patient-specific titanium resection guide (typical shape; AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (ASTM F3001)", grade="D",
    grade_reason="each guide is patient specific and S1 gives no dimensions; the envelope is a typical first-ray "
                 "cutting guide and the shape a plausible one",
    sources=S, dims=d,
    plausible=["block size", "two slots, one tilted to take out a wedge", "four pin holes",
               "a cylinder in place of the patient's bone surface"],
    pins_down=["single-use patient-specific Ti-6Al-4V ELI guides (ASTM F3001) for foot and ankle osteotomy cuts such "
               "as hallux valgus correction (S1)"],
    still_guessed=["every dimension", "the cuts each guide carries and their angles", "the bone-matched surface"],
    min_wall=1.5, min_hole=1.0, section_axis="y", section_at=0.0,
    method="Rounded block with a concave underside cut by a cylinder (the bone stand-in); two 1.0 mm through slots, "
           "the second tilted 10 deg, and four 1.7 mm pin holes.",
    print_note="{fit} Print it standing on its flat top face, so both slots build vertically and stay open.",
    section_suggestion="The whole guide, top face down.",
    role="Pinned onto the first metatarsal and medial cuneiform during a bunion correction, it guides the saw so the "
         "two cuts take out the wedge planned from the patient's CT, then is removed.",
    view=(1, -1.3, 1.0),
)
medlib.finish_implant(part, block, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
