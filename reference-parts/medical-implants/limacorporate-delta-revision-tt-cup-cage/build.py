"""LimaCorporate (Enovis) Delta Revision TT acetabular cup-cage (EBM titanium alloy with Trabecular Titanium; CE
marked in Europe, no US 510(k) found).
Reconstruction for issue 579 (grade D): the reviews (S1, S3) describe a porous hemispherical shell with a caudal hook
and three cranial wings that are screwed to the ilium, but give no dimensions. This models a typical 54 mm shell with
three wings (one screw hole each) flared down onto the bone and a caudal hook; every size is an estimate. The
Trabecular Titanium layer is represented by a hexagonal unit cell solved to the family values in S1 (about 65 %
porosity and 640 um mean pore size). Those are Trabecular Titanium family values from a review paper, not measurements
of this product. The alloy is reported as Ti-6Al-4V or commercially pure titanium depending on the source (confirm in
the IFU); Ti-6Al-4V is assumed. Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "review: Delta Revision TT has a caudal hook and three cranial wings; Trabecular Titanium family porosity "
          "about 65 % and mean pore size about 640 um",
    "S2": "review: EBM Trabecular Titanium architecture of the Delta cups",
    "S3": "clinical series: Delta Revision TT used for Paprosky II-III defects (design described in words)",
})
d = {
    "od": Dim(54.0, "est.: typical revision cup size; no size table in S1-S3", "+-6"),
    "wall": Dim(4.0, "est.: overall wall (dense plus Trabecular Titanium)", "+-1"),
    "n_holes": Dim(3, "est.: dome screw holes", "+-2", unit="count"),
    "hole_d": Dim(6.9, "est.: clearance for 6.5 mm cancellous screws", "+-0.5"),
    "hole_polar": Dim(30.0, "est.: dome holes about 30 deg from the pole", "+-10", unit="deg"),
    "apex_hole_d": Dim(6.0, "est.: apical hole for the impactor", "+-1.5"),
    "rim_band": Dim(4.5, "est.: liner seat at the rim", "+-2"),
    "rim_taper": Dim(9.0, "est.: liner taper half-angle", "+-3", unit="deg"),
    "flange_t": Dim(3.0, "est.: wing and hook thickness", "+-1"),
    "wing_len": Dim(18.0, "est.: wing length from the rim", "+-6"),
    "wing_span": Dim(22.0, "est.: angular width of each wing at the rim (about 10 mm)", "+-6", unit="deg"),
    "wing_pitch": Dim(34.0, "est.: azimuth step between the three cranial wings (S1: three wings)", "+-8", unit="deg"),
    "wing_flare": Dim(55.0, "est.: wings turned out from the cup axis so they lie about 35 deg below the face plane, "
                            "on the ilium", "+-15", unit="deg"),
    "wing_hole_d": Dim(6.9, "est.: one screw hole per wing", "+-0.5"),
    "hook_len": Dim(16.0, "est.: caudal hook length below the rim (S1: caudal hook)", "+-5"),
    "hook_span": Dim(20.0, "est.: angular width of the hook", "+-6", unit="deg"),
    "hook_flare": Dim(10.0, "est.: slight outward turn of the hook", "+-10", unit="deg"),
}
D = {k: float(v.value) for k, v in d.items()}
R = D["od"] / 2.0
t = D["flange_t"]
shell = medlib.acetabular_shell(D["od"], D["wall"], n_holes=int(D["n_holes"]), hole_d=D["hole_d"],
                                hole_polar_deg=D["hole_polar"], hole_az0_deg=90.0, hole_spread_deg=60.0,
                                apex_hole_d=D["apex_hole_d"], rim_band=D["rim_band"], rim_taper_deg=D["rim_taper"])
above = cq.Workplane("XY").box(6 * R, 6 * R, 3 * R, centered=(True, True, False))  # z >= 0, the cup's face side


def sleeve_flange(az, span, length, flare, holes, hole_d, lip=0.0):
    """A sector of a sleeve hanging from the rim (r from R - 1.5 to R + t, z from -length to +2), with radial holes
    at (z, d_azimuth), turned outward by `flare` about the rim tangent and trimmed to z <= 0. `lip` adds an inward
    tooth at the tip (the hook)."""
    ring = cq.Workplane("XY").circle(R + t).circle(R - 1.5).extrude(length + 2.0).translate((0, 0, -length))
    a0, a1, ac = (math.radians(x) for x in (az - span / 2, az + span / 2, az))
    big = 3 * (R + t)
    pts = [(0, 0), (big * math.cos(a0), big * math.sin(a0)), (big * math.cos(ac), big * math.sin(ac)),
           (big * math.cos(a1), big * math.sin(a1))]
    sector = cq.Workplane("XY").polyline(pts).close().extrude(length + 6).translate((0, 0, -length - 2))
    f = ring.intersect(sector)
    if lip:
        tooth = (cq.Workplane("XY").circle(R + t).circle(R - lip).extrude(2.5).translate((0, 0, -length))
                 .intersect(sector))
        f = f.union(tooth)
    for (zh, daz) in holes:
        a = math.radians(az + daz)
        u = np.array([math.cos(a), math.sin(a), 0.0])
        f = f.cut(medlib.wp(medlib.cyl_between(u * (R - 6) + np.array([0, 0, zh]),
                                               u * (R + t + 6) + np.array([0, 0, zh]), hole_d / 2)))
    p = (R * math.cos(ac), R * math.sin(ac), 0.0)
    tang = (-math.sin(ac), math.cos(ac), 0.0)
    f = f.rotate(p, (p[0] + tang[0], p[1] + tang[1], 0.0), -flare)
    return f.cut(above)


body = shell
for k in (-1, 0, 1):  # three cranial wings around +y
    body = body.union(sleeve_flange(90.0 + k * D["wing_pitch"], D["wing_span"], D["wing_len"], D["wing_flare"],
                                    [(-D["wing_len"] * 0.6, 0.0)], D["wing_hole_d"]))
body = body.union(sleeve_flange(270.0, D["hook_span"], D["hook_len"], D["hook_flare"], [], 0.0, lip=2.0))
lat = medlib.Lattice(
    "hexagonal",
    {"pore_um": (640, "S1 review: mean pore size of the Trabecular Titanium family (about 640 um); not measured on "
                      "this product"),
     "porosity_pct": (65, "S1 review: Trabecular Titanium family porosity (about 65 %); not measured on this product")},
    "Lima's Trabecular Titanium is a regular cell structure built from hexagonal cells; a hexagonal cell stands in "
    "for it, as for the Delta TT cup in this field",
)
part = Part(
    slug=SLUG,
    name="LimaCorporate Delta Revision TT cup-cage, typical 54 mm with three cranial wings and a caudal hook (EBM, "
         "Trabecular Titanium)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="EBM (S1, S2)",
    grade="D",
    grade_reason="the reviews describe the layout (shell, caudal hook, three cranial wings) but give no dimensions; "
                 "the 54 mm cup and all flange sizes are a typical part of the class",
    sources=S, dims=d,
    plausible=["54 mm shell and 4 mm wall", "three wings, 18 mm long, each with one screw hole, flared onto the "
               "ilium", "a 16 mm caudal hook with an inward lip", "three dome holes and an apical hole",
               "the Trabecular Titanium layer is drawn solid in the envelope; see the lattice section"],
    pins_down=["hemispherical porous shell with a caudal hook and three cranial wings (S1, S3)",
               "EBM Trabecular Titanium (S1, S2)"],
    still_guessed=["all dimensions and the size range", "wing and hook shape and angles", "hole layout",
                   "alloy (Ti-6Al-4V or CP titanium are both reported; confirm in the IFU)",
                   "the lattice uses Trabecular Titanium family values from a review paper (S1), not product data"],
    min_wall=0.38, min_hole=0.64, section_axis="x",
    method="Hemispherical shell (medlib.acetabular_shell), with the wings and hook made as sectors of a sleeve "
           "hanging from the rim, turned outward about the rim tangent and trimmed at the face plane; holes are "
           "radial cylinders. All sizes are estimates.",
    print_note="The cup-cage does not fit FT-1 at full size. Print the polar cap as a full-size section (the dome "
               "inside a 35.7 mm circle and 14.9 mm tall, D40), one wing with its screw hole and the adjoining rim "
               "as an 11 mm piece on T3, and the lattice coupon (`print/lattice-coupon.stl`).",
    section_suggestion="the polar cap inside a 35.7 mm circle, 14.9 mm tall, fits D40 at full size",
    role="A revision acetabular component for severe bone loss (Paprosky IIIA/IIIB): the porous cup is pressed into "
         "the remaining acetabulum, its hook catches the ischium below and its three wings are screwed to the ilium "
         "above, and it carries a polyethylene or dual-mobility liner.",
    view=(1, -1.1, 0.9),
)
medlib.finish_implant(part, body, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
