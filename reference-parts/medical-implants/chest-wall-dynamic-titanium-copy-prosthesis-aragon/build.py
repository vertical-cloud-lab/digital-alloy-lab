"""Dynamic 3D-printed titanium copy prosthesis for chest wall reconstruction (Aragon; EBM, custom-made device in Spain).
Reconstruction for issue 579 (grade C): the final implant is stated as 147.36 x 180.14 x 128.30 mm (S1), replacing ribs 4-6 and a hemisternum.
The sternal plate and three curved rib arms are drawn and scaled to that envelope; plate and rod thicknesses are est., and the
spring-like chondrosternal articulations are simplified to ball joints.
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
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "case report: envelope 147.36 x 180.14 x 128.30 mm, ribs 4-6 and hemisternum, EBM", "S2": "multicenter series: Ti-6Al-4V ELI"})
d = {
    "X": Dim(147.36, "S1 (stated): final implant, first axis (taken as the lateral reach)", "exact"),
    "Y": Dim(180.14, "S1 (stated): second axis (taken as the cranio-caudal height)", "exact"),
    "Z": Dim(128.30, "S1 (stated): third axis (taken as the depth the ribs wrap back)", "exact"),
    "plate_w": Dim(32.0, "est.: hemisternal plate width", "+-8"),
    "plate_t": Dim(3.0, "est.: plate thickness", "+-1"),
    "rod_d": Dim(7.0, "est.: rib rod diameter", "+-2"),
    "n_ribs": Dim(3, "S1 (stated): ribs 4-6", "exact", unit="count"),
}
D = {k: float(v.value) for k, v in d.items()}


def rod_path(pts, r):
    """Rod of radius r along a polyline of 3D points: cylinders joined by spheres, fused."""
    parts = [medlib.cyl_between(p, q, r) for p, q in zip(pts[:-1], pts[1:])]
    parts += [cq.Solid.makeSphere(r, cq.Vector(*p)) for p in pts]
    return parts


def rib(y0, side, reach, depth, drop, n=14, x0=0.0):
    """Rib centerline: leaves the plate edge at (side*x0, y0, 0), runs outward to `reach`, curves back (z) by `depth`,
    sloping down by `drop` along y."""
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((side * (x0 + reach * math.sin(t * math.pi / 2 * 0.95)), y0 - drop * t, -depth * t ** 2.2))
    return pts

plate = cq.Workplane("XY").box(D["plate_w"], 150.0, D["plate_t"], centered=(False, True, True)).edges("|Z").fillet(8.0)
for k in range(5):
    plate = plate.cut(cq.Workplane("XY").slot2D(18, 6, 90).extrude(D["plate_t"] + 2).translate((D["plate_w"] / 2, -56 + k * 28, -D["plate_t"] / 2 - 1)))
parts = [plate.val()]
for y0 in (-55, 0, 55):
    pts = rib(y0, 1, D["X"] - D["plate_w"] - 8, D["Z"], 30, x0=D["plate_w"])
    parts += rod_path(pts, D["rod_d"] / 2)
    parts.append(cq.Solid.makeSphere(D["rod_d"] * 0.75, cq.Vector(D["plate_w"], y0, 0)))
body = parts[0].fuse(*parts[1:]).clean()
bb = body.BoundingBox()
body = body.transformGeometry(cq.Matrix([[D["X"] / bb.xlen, 0, 0, 0], [0, D["Y"] / bb.ylen, 0, 0], [0, 0, D["Z"] / bb.zlen, 0]]))
shape = cq.Workplane("XY").add(body)
part = Part(
    slug=SLUG, name="Aragon dynamic titanium chest-wall copy prosthesis (sternal hemiplate and three rib arms, 147 x 180 x 128 mm)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="EBM (electron beam melting)", grade="D",
    grade_reason="the overall envelope is stated (S1: 147.36 x 180.14 x 128.30 mm) but the shape was read from the case description only, so the envelope is pinned and the details are guessed",
    sources=S, dims=d,
    plausible=["plate and rod thicknesses", "the shape: hemiplate with three rib arms curving back", "ball joints in place of the dynamic spring articulations", "plate perforations"],
    pins_down=["overall envelope 147.36 x 180.14 x 128.30 mm (S1)", "three ribs (4-6) and a hemisternum (S1)", "EBM (S1), Ti-6Al-4V ELI in the later series (S2)"],
    still_guessed=["rod and plate sizes, rib curvature, articulation design"],
    min_wall=3.0, min_hole=3.0, section_axis="y",
    method="Perforated plate and three rods (cylinders and spheres along a curved path) fused, then scaled so the bounding box equals the stated envelope.",
    print_note="147 x 180 x 128 mm: far too big for FT-1; print at 0.11 scale or one rib arm with the plate end as a section.",
    section_suggestion="The plate end with the first 40 mm of one rib arm, flat.",
    role="Replaces the resected ribs 4-6 and half the breastbone after chest-wall sarcoma surgery; screws hold the plate to the remaining sternum and clips hold the rib arms to the ribs.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
