"""LimaCorporate (Enovis) ProMade custom acetabular and pelvic implant (EBM Ti-6Al-4V with Trabecular Titanium;
custom-made device, used in the US on a compassionate-use basis per S1).
Reconstruction for issue 579 (grade D): the implant is planned from each patient's CT and no dimensions are
published, so this models a generic flanged ("triflange-like") cup: a 56 mm hemispherical cup with iliac, ischial and
pubic flanges that carry screw holes, every size an estimate. The Trabecular Titanium regions are represented by a
hexagonal unit cell solved to the Trabecular Titanium family values (about 65 % porosity and 640 um mean pore size)
from a systematic review of Lima's TT cups (S3, added here from the Delta Revision TT catalog row). They are family
values from a review paper, not ProMade measurements.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import refpart  # noqa: E402
import medlib  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(
    SLUG,
    used_for={
        "S1": "ProMade point-of-care workflow, EBM Ti-6Al-4V with Trabecular Titanium regions, custom-made and "
              "compassionate-use routes; patient-specific acetabular and pelvic implants (no dimensions)",
        "S2": "clinical series of the off-the-shelf Delta TT cup (context only; no dimensions used)",
    },
    extra=(refpart.Source("S3", "Trabecular titanium cups in hip revision surgery: a systematic review",
                          "Annals of Joint", "2023-10", "https://doi.org/10.21037/aoj-23-28",
                          "copyrighted, cited only",
                          "Trabecular Titanium family porosity about 65 % and mean pore size about 640 um (the "
                          "lattice); a review paper, values not specific to ProMade"),),
)
d = {
    "od": Dim(56.0, "est.: typical cup size for a custom pelvic reconstruction (patient specific; no sizes in S1)",
              "+-8"),
    "wall": Dim(4.0, "est.: overall cup wall (dense plus Trabecular Titanium)", "+-1"),
    "n_holes": Dim(3, "est.: dome screw holes", "+-2", unit="count"),
    "hole_d": Dim(6.9, "est.: clearance for 6.5 mm cancellous screws", "+-0.5"),
    "hole_polar": Dim(30.0, "est.: dome holes about 30 deg from the pole", "+-10", unit="deg"),
    "apex_hole_d": Dim(6.0, "est.: apical hole", "+-1.5"),
    "rim_band": Dim(4.5, "est.: seat for the liner (S1: polyethylene liner machined from bar stock)", "+-2"),
    "rim_taper": Dim(9.0, "est.: liner taper half-angle", "+-3", unit="deg"),
    "flange_t": Dim(3.5, "est.: flange thickness", "+-1"),
    "iliac_len": Dim(40.0, "est.: iliac flange length from the rim (patient specific)", "+-15"),
    "iliac_span": Dim(70.0, "est.: angular width of the iliac flange at the rim (about 38 mm)", "+-20", unit="deg"),
    "iliac_flare": Dim(50.0, "est.: iliac flange turned out so it lies about 40 deg below the face plane, on the "
                             "outer table of the ilium", "+-15", unit="deg"),
    "ischial_len": Dim(28.0, "est.: ischial flange length", "+-10"),
    "ischial_span": Dim(40.0, "est.", "+-15", unit="deg"),
    "ischial_flare": Dim(35.0, "est.", "+-15", unit="deg"),
    "pubic_len": Dim(22.0, "est.: pubic flange length", "+-8"),
    "pubic_span": Dim(30.0, "est.", "+-10", unit="deg"),
    "pubic_flare": Dim(55.0, "est.", "+-15", unit="deg"),
    "flange_hole_d": Dim(6.9, "est.: flange screw holes for 6.5 mm screws", "+-1.5"),
}
D = {k: float(v.value) for k, v in d.items()}
R = D["od"] / 2.0
t = D["flange_t"]
shell = medlib.acetabular_shell(D["od"], D["wall"], n_holes=int(D["n_holes"]), hole_d=D["hole_d"],
                                hole_polar_deg=D["hole_polar"], hole_az0_deg=200.0, hole_spread_deg=50.0,
                                apex_hole_d=D["apex_hole_d"], rim_band=D["rim_band"], rim_taper_deg=D["rim_taper"])
above = cq.Workplane("XY").box(6 * R, 6 * R, 3 * R, centered=(True, True, False))  # z >= 0, the cup's face side


def sleeve_flange(az, span, length, flare, holes, hole_d):
    """A sector of a sleeve hanging from the rim (r from R - 1.5 to R + t, z from -length to +2) with radial holes at
    (z, d_azimuth), turned outward by `flare` about the rim tangent and trimmed to z <= 0."""
    ring = cq.Workplane("XY").circle(R + t).circle(R - 1.5).extrude(length + 2.0).translate((0, 0, -length))
    a0, a1, ac = (math.radians(x) for x in (az - span / 2, az + span / 2, az))
    big = 3 * (R + t)
    pts = [(0, 0), (big * math.cos(a0), big * math.sin(a0)), (big * math.cos(ac), big * math.sin(ac)),
           (big * math.cos(a1), big * math.sin(a1))]
    sector = cq.Workplane("XY").polyline(pts).close().extrude(length + 6).translate((0, 0, -length - 2))
    f = ring.intersect(sector)
    for (zh, daz) in holes:
        a = math.radians(az + daz)
        u = np.array([math.cos(a), math.sin(a), 0.0])
        f = f.cut(medlib.wp(medlib.cyl_between(u * (R - 6) + np.array([0, 0, zh]),
                                               u * (R + t + 6) + np.array([0, 0, zh]), hole_d / 2)))
    p = (R * math.cos(ac), R * math.sin(ac), 0.0)
    tang = (-math.sin(ac), math.cos(ac), 0.0)
    f = f.rotate(p, (p[0] + tang[0], p[1] + tang[1], 0.0), -flare)
    return f.cut(above)


hd = D["flange_hole_d"]
L1, L2, L3 = D["iliac_len"], D["ischial_len"], D["pubic_len"]
FLANGES = [  # (azimuth: +y cranial, +x anterior; span; length; flare; holes (z, d_azimuth))
    (90.0, D["iliac_span"], L1, D["iliac_flare"], [(-0.35 * L1, -17.0), (-0.35 * L1, 17.0), (-0.75 * L1, 0.0)]),
    (235.0, D["ischial_span"], L2, D["ischial_flare"], [(-0.4 * L2, 0.0), (-0.8 * L2, 0.0)]),
    (325.0, D["pubic_span"], L3, D["pubic_flare"], [(-0.6 * L3, 0.0)]),
]
body = shell
for (az, span, length, flare, holes) in FLANGES:
    body = body.union(sleeve_flange(az, span, length, flare, holes, hd))
lat = medlib.Lattice(
    "hexagonal",
    {"pore_um": (640, "S3 review: mean pore size of the Trabecular Titanium family (about 640 um); not ProMade data"),
     "porosity_pct": (65, "S3 review: Trabecular Titanium family porosity (about 65 %); not ProMade data")},
    "Lima's Trabecular Titanium is a regular cell structure built from hexagonal cells; a hexagonal cell stands in "
    "for it, as for the Delta TT cup in this field",
)
part = Part(
    slug=SLUG,
    name="LimaCorporate ProMade custom acetabular and pelvic implant, generic 56 mm flanged cup (EBM Ti-6Al-4V, "
         "Trabecular Titanium)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="EBM (S1; Trabecular Titanium regions)",
    grade="D",
    grade_reason="the implant is patient specific and no dimensions are published (S1); the flanged cup is a "
                 "generic case of its class",
    sources=S, dims=d,
    plausible=["56 mm cup and 4 mm wall", "iliac, ischial and pubic flanges, their sizes, angles and screw holes",
               "three dome holes and an apical hole",
               "the Trabecular Titanium regions are drawn solid in the envelope; see the lattice section"],
    pins_down=["patient-specific EBM Ti-6Al-4V acetabular/pelvic implant with Trabecular Titanium regions (S1)"],
    still_guessed=["every dimension (each implant is planned from the patient's CT)", "flange layout and screws",
                   "which surfaces are Trabecular Titanium",
                   "the lattice uses Trabecular Titanium family values from a review paper (S3), not ProMade data"],
    min_wall=0.38, min_hole=0.64, section_axis="x",
    method="Hemispherical cup (medlib.acetabular_shell) with iliac, ischial and pubic flanges made as sectors of a "
           "sleeve hanging from the rim, turned outward about the rim tangent onto the bone and trimmed at the face "
           "plane, with radial screw holes. All sizes are estimates for a generic case.",
    print_note="The implant does not fit FT-1 at full size. Print the cup's polar cap as a full-size section (the "
               "dome inside a 35.7 mm circle and 14.9 mm tall, D40), the iliac flange's screw-hole region as an 11 mm "
               "piece on T3, and the lattice coupon (`print/lattice-coupon.stl`).",
    section_suggestion="the cup's polar cap inside a 35.7 mm circle, 14.9 mm tall, fits D40 at full size",
    role="A patient-matched cup with flanges that bridges a large acetabular or pelvic defect (revision or tumor "
         "surgery): the cup replaces the acetabulum, the flanges are screwed to the remaining ilium, ischium and "
         "pubis, and it carries the polyethylene liner for the femoral head.",
    view=(1, -1.1, 0.9),
)
medlib.finish_implant(part, body, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
