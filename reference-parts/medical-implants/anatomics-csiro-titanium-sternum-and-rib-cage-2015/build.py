"""Anatomics / CSIRO titanium sternum and rib cage (2015, EBM, custom-made device, Spain).
Reconstruction for issue 579 (grade D): S1 says a rigid sternal core with semi-flexible titanium rods as ribs; the press says four ribs. No dimensions
are published: a perforated sternal plate (est. adult sternum, 170 mm long, 45 mm wide) with four rods (two per side) is drawn.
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
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "project page: rigid sternal core with semi-flexible titanium rods as ribs, EBM", "S2": "press: four ribs (est.), Arcam"})
d = {
    "plate_L": Dim(150.0, "est.: sternal core length (adult sternum 150-190 mm)", "+-20"),
    "plate_w": Dim(45.0, "est.: sternal core width", "+-8"),
    "plate_t": Dim(3.0, "est.: plate thickness", "+-1"),
    "rod_d": Dim(4.0, "est.: semi-flexible rod diameter", "+-1"),
    "reach": Dim(120.0, "est.: rib rod reach to each side", "+-20"),
    "depth": Dim(90.0, "est.: rib rod curve back (depth)", "+-20"),
    "n_ribs": Dim(4, "S2 press (est.): four ribs, two per side", "+-1", unit="count"),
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

plate = cq.Workplane("XY").box(D["plate_w"], D["plate_L"], D["plate_t"]).edges("|Z").fillet(10.0)
for k in range(6):
    plate = plate.cut(cq.Workplane("XY").slot2D(18, 6, 90).extrude(D["plate_t"] + 2).translate((0, -55 + k * 22, -D["plate_t"] / 2 - 1)))
parts = [plate.val()]
for side in (1, -1):
    for y0 in (-25, 25):
        pts = rib(y0, side, D["reach"], D["depth"], 25, x0=D["plate_w"] / 2 - 2)
        parts += rod_path(pts, D["rod_d"] / 2)
shape = cq.Workplane("XY").add(parts[0].fuse(*parts[1:]).clean())
part = Part(
    slug=SLUG, name="Anatomics / CSIRO titanium sternum and rib cage, 2015 (perforated sternal core, four rib rods)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="EBM (electron beam melting; Arcam reported)", grade="D",
    grade_reason="the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one",
    sources=S, dims=d,
    plausible=["plate and rod sizes", "rod curvature and attachment", "perforations", "the whole shape"],
    pins_down=["rigid sternal core with semi-flexible rods as ribs, EBM (S1)", "four ribs (press, est.)"],
    still_guessed=["everything dimensional; material grade not stated (Ti-6Al-4V assumed)"],
    min_wall=3.0, min_hole=3.0, section_axis="y",
    method="Perforated plate with four rods built from cylinders and spheres along curved paths, fused.",
    print_note="About 284 x 150 x 92 mm: far too big for FT-1; print at 0.12 scale or the plate end with 40 mm of two rods, flat.",
    section_suggestion="The lower 60 mm of the plate with the first 40 mm of two rods, flat.",
    role="Replaces the breastbone and part of the rib cage after chest-wall sarcoma resection: the rigid core takes the sternum's place and the flexible rods are fixed to the remaining ribs.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
