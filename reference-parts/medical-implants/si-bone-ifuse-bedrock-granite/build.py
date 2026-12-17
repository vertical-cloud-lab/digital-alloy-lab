"""SI-BONE iFuse Bedrock Granite sacral-alar-iliac implant (porous fusion sleeve on a solid post, Ti-6Al-4V ELI, FDA 510(k) K222774).
Reconstruction for issue 579 (grade D): a 9.5 mm diameter, 40 mm threaded sleeve (S2 GUDID: 9.5 mm, 40-120 mm) over a solid
post that ends in an open (tulip) head for a 5.5 mm rod (S1). Thread form, head size and post diameter are plausible.
No pore size is published, so no lattice section. Ring teeth stand in for the helical thread.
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
    "S1": "porous fusion sleeve with threaded length attached to a solid post; 5.5 or 6.0 mm rods; Ti-6Al-4V ELI",
    "S2": "GUDID: 9.5 mm diameter, 40-120 mm lengths, closed-head and open-head versions",
})
d = {
    "major_d": Dim(9.5, "S2 GUDID (stated)", "exact"),
    "thread_len": Dim(40.0, "S2 GUDID (stated length 40-120 mm; whether it is the threaded length or overall is not stated, est.)", "+-5"),
    "thread_depth": Dim(1.0, "est.", "+-0.4"),
    "pitch": Dim(3.0, "est.", "+-1"),
    "tip_len": Dim(5.0, "est.", "+-2"),
    "post_d": Dim(6.0, "est.: solid post above the sleeve", "+-1"),
    "neck_len": Dim(6.0, "est.: post between sleeve and head", "+-2"),
    "head_d": Dim(11.5, "est.: tulip head diameter", "+-1.5"),
    "head_h": Dim(11.0, "est.", "+-2"),
    "rod_d": Dim(5.5, "S1 (stated rod size 5.5 or 6.0 mm)", "exact"),
    "cannula_d": Dim(2.0, "est.: guidewire channel through the sleeve", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}
R = D["major_d"] / 2
r = R - D["thread_depth"]
L = D["thread_len"]
tip, p = D["tip_len"], D["pitch"]
pts = [(0, 0), (r * 0.5, 0), (r, tip)]
z = tip
while z + p < L - 1.0:
    pts += [(r, z + 0.2 * p), (R, z + 0.35 * p), (R, z + 0.65 * p), (r, z + 0.8 * p)]
    z += p
pts += [(r, z + 0.2 * p), (R, z + 0.35 * p), (R, L), (0, L)]
sleeve = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
neck = cq.Workplane("XY").circle(D["post_d"] / 2).extrude(D["neck_len"] + 1).translate((0, 0, L - 1))
z0 = L + D["neck_len"]
head = (cq.Workplane("XY").circle(D["head_d"] / 2).extrude(D["head_h"]).faces(">Z").edges().chamfer(0.6)
        .translate((0, 0, z0)))
slot_h = 8.0
slot = (cq.Workplane("XY").box(D["rod_d"] + 0.2, D["head_d"] + 2, slot_h)
        .translate((0, 0, z0 + D["head_h"] - 6.0 + slot_h / 2)))
body = sleeve.union(neck).union(head).cut(slot)
body = body.cut(cq.Workplane("XY").circle(D["cannula_d"] / 2).extrude(L - 2).translate((0, 0, -1)))
part = Part(
    slug=SLUG, name="SI-BONE iFuse Bedrock Granite SAI implant, 9.5 x 40 mm sleeve, open head (Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (porous sleeve; whole-implant process not stated, S1)", grade="D",
    grade_reason="only the 9.5 mm diameter, 40-120 mm length range and rod size are stated (S1, S2); the rest is plausible",
    sources=S, dims=d,
    plausible=["ring teeth in place of the thread", "tulip head and rod slot sized for a 5.5 mm rod", "post and neck diameters",
               "the sleeve is drawn solid in the envelope; the real one is porous"],
    pins_down=["9.5 mm diameter, 40-120 mm lengths (S2)", "5.5 or 6.0 mm rods (S1)"],
    still_guessed=["thread form", "head and post sizes", "pore structure", "whether only the sleeve is printed (S1 does not say)"],
    min_wall=1.0, min_hole=2.0, section_axis="x",
    method="A sawtooth profile revolved about the axis gives the threaded sleeve; a post, a cylindrical head and a rod slot are added; a thin cannula runs through the sleeve.",
    print_note="About 57 mm overall: too long for FT-1 whole. Print a 30 mm section of sleeve with the head, lying down.",
    section_suggestion="Sleeve cut at 20 mm from the head plus the head: about 9.5 x 37 mm, which fits FT-1 lying on a T3 plate.",
    role="Placed from the sacrum through the SI joint into the ilium (sacral-alar-iliac trajectory), it anchors a spinal fusion rod construct to the pelvis and fuses the SI joint through its porous sleeve.",
    view=(1, -1.3, 0.6),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
