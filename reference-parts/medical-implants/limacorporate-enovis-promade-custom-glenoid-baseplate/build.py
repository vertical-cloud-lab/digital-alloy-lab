"""LimaCorporate (Enovis) ProMade custom glenoid baseplate for reverse shoulder arthroplasty (EBM Ti-6Al-4V with
Trabecular Titanium; custom-made device).
Reconstruction for issue 579 (grade D): the baseplate is patient specific and S1 gives no dimensions. This models a
typical case: a 28 mm disc with a central peg, four screw holes and a boss for the glenosphere, plus a
patient-specific augment block on the bone side that fills a posterior glenoid defect (a wedge from 10 mm deep at
the rim to nothing at the center line). Every size is an estimate. The outcomes study in the catalog row is known
only from a literature-search summary and needs verifying before it is cited; nothing here depends on it. No lattice
is solved: no pore size or porosity is published for this product (Trabecular Titanium family values exist for the
Delta cups but are not product data).
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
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
    "S1": "ProMade custom implants by LimaCorporate: patient-specific glenoid baseplate, EBM Ti-6Al-4V with "
          "Trabecular Titanium, custom-made route; no dimensions",
})
d = {
    "plate_d": Dim(28.0, "est.: typical reverse-shoulder baseplate diameter (patient specific; no sizes in S1)", "+-4"),
    "plate_t": Dim(4.0, "est.: baseplate thickness", "+-1"),
    "boss_d": Dim(11.0, "est.: boss that takes the glenosphere's taper", "+-2"),
    "boss_h": Dim(3.0, "est.", "+-1"),
    "peg_d": Dim(7.0, "est.: central peg", "+-1.5"),
    "peg_len": Dim(15.0, "est.: peg length below the plate", "+-5"),
    "hole_d": Dim(4.6, "est.: clearance for 4.5 mm class screws", "+-0.6"),
    "hole_r": Dim(9.5, "est.: radius of the four-hole circle", "+-1.5"),
    "aug_depth": Dim(10.0, "est.: greatest depth of the augment at the posterior rim (patient specific)", "+-5"),
    "aug_reach": Dim(1.5, "est.: the augment wedge ends 1.5 mm past the center line", "+-3"),
}
D = {k: float(v.value) for k, v in d.items()}
r = D["plate_d"] / 2.0
# z = 0 is the bone-facing (medial) face of the plate, +z lateral (toward the glenosphere); -y is posterior
plate = cq.Workplane("XY").circle(r).extrude(D["plate_t"])
boss = cq.Workplane("XY").circle(D["boss_d"] / 2).extrude(D["boss_h"]).translate((0, 0, D["plate_t"]))
peg = medlib.wp(cq.Solid.makeCone(D["peg_d"] / 2, D["peg_d"] / 2 - 0.8, D["peg_len"], cq.Vector(0, 0, 0.01),
                                  cq.Vector(0, 0, -1)))
# augment: the plate's disc below z = 0, cut by a plane from depth aug_depth at y = -r to 0 at y = +aug_reach
y0, y1 = -r - 1.0, D["aug_reach"]
slope = D["aug_depth"] / (y1 + r)
wedge_pts = [(y1, 0.01), (y0, 0.01), (y0, -slope * (y1 - y0))]
aug = (cq.Workplane("YZ").polyline(wedge_pts).close().extrude(r + 2, both=True)
       .intersect(cq.Workplane("XY").circle(r).extrude(D["aug_depth"] + 2).translate((0, 0, -D["aug_depth"] - 1.99))))
body = plate.union(boss).union(aug).union(peg)
for k in range(4):
    a = math.radians(45.0 + 90.0 * k)
    hole = (cq.Workplane("XY").circle(D["hole_d"] / 2).extrude(D["plate_t"] + D["aug_depth"] + 6)
            .translate((D["hole_r"] * math.cos(a), D["hole_r"] * math.sin(a), -D["aug_depth"] - 3)))
    body = body.cut(hole)
part = Part(
    slug=SLUG, name="LimaCorporate (Enovis) ProMade custom glenoid baseplate, typical 28 mm with a posterior augment "
                    "(EBM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="EBM (S1; Trabecular Titanium)",
    grade="D",
    grade_reason="the baseplate is patient specific and no dimensions are published (S1); this is a typical part "
                 "of its class",
    sources=S, dims=d,
    plausible=["28 mm disc, 4 mm thick, with a glenosphere boss", "central peg", "four axial screw holes",
               "a posterior wedge augment, 10 mm deep at the rim", "the Trabecular Titanium bone face is drawn solid"],
    pins_down=["patient-specific EBM Ti-6Al-4V glenoid baseplate with Trabecular Titanium (S1)"],
    still_guessed=["every dimension and the augment's shape (patient specific)", "screw count, size and angles",
                   "the glenosphere interface", "the Trabecular Titanium layer (no product values)",
                   "the 23-shoulder outcomes study in the catalog row is known only from a literature-search summary "
                   "and is unverified"],
    min_wall=1.5, min_hole=4.6, section_axis="x",
    method="Disc with a lateral boss, a tapered central peg and a wedge augment (the disc's outline below the plate "
           "cut by an inclined plane), with four axial screw holes through plate and augment (plain CadQuery).",
    print_note="The baseplate does not fit FT-1 at full size (the peg and boss make it 22 mm tall). Print the plate "
               "and augment with the peg and boss cut off, 14 mm tall and 28 mm across, at full size on D40.",
    section_suggestion="the plate and augment with the peg and boss cut off, 14 mm tall, fit D40 at full size",
    role="The scapular half of a reverse shoulder: screwed into the glenoid, with its augment filling the patient's "
         "bone loss, it carries the glenosphere that the humeral cup articulates on.",
    view=(1, -1.2, 0.6),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
