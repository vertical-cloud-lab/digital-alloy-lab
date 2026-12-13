"""Airbus A320 bionic cabin partition (APWorks / Autodesk, Scalmalloy). Reconstruction for issue 430 (grade D). Every number is a Dim with its source; run with the
CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible, no published value"
S = [
    Source('S1', 'Pioneering bionic 3D printing', 'Airbus', '2016-03-03', 'https://www.airbus.com/en/newsroom/news/2016-03-pioneering-bionic-3d-printing', "copyrighted, cited only", 'context and stated facts only; no image committed'),
    Source('S2', 'Search summaries (Autodesk Research, Aircraft Interiors International)', 'various', '2016', 'https://www.research.autodesk.com/projects/bionic-partition/', "copyrighted, cited only", 'context and stated facts only; no image committed'),
    Source('S3', 'Bionic Partition by Bucher Leichtbau installed by Airbus in A320', 'Bucher Leichtbau / AviationPros', '2018', 'https://www.aviationpros.com/aircraft-maintenance-technology/engines-parts/aircraft-airframe-accessories/interiors/press-release/21219379/bucher-leichtbau-bionic-partition-by-bucher-leichtbau-installed-successfully-by-airbus-in-a320', "copyrighted, cited only", 'context and stated facts only; no image committed'),
]
d = {
    'width': Dim(1300, 'est.: A320 cabin partition, about 1.3 m (S2 gives no size)', '+-15 %'),
    'height': Dim(1000, 'est.: half-height partition with jump-seat mount, S2 gives no size', '+-20 %'),
    'depth': Dim(30, 'est.: plausible, no published value', '+-30 %'),
    'rim_w': Dim(35, 'est.: plausible, no published value', '+-30 %'),
    'strut_r': Dim(5, 'est.: plausible, no published value', '+-40 %'),
    'nodes_x': Dim(7, 'est.: plausible, no published value', '+-20 %'),
    'nodes_z': Dim(6, 'est.: plausible, no published value', '+-20 %'),
}
v = lambda k: float(d[k].value)


def strut(p, q, r):
    """Cylinder of radius r between points p and q (mm)."""
    p = cq.Vector(*p); q = cq.Vector(*q)
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, (q - p).Length, p, q - p))


def fuse(items):
    out = items[0]
    for i in items[1:]:
        out = out.union(i)
    return out


import random
random.seed(3)
Wd, Ht, Dp, rw = v("width"), v("height"), v("depth"), v("rim_w")
nx, nz = int(v("nodes_x")), int(v("nodes_z"))
frame = cq.Workplane("XY").box(Wd, Dp, Ht).cut(cq.Workplane("XY").box(Wd - 2 * rw, Dp + 2, Ht - 2 * rw))
pts = []
for i in range(nx + 1):
    for j in range(nz + 1):
        x = -Wd / 2 + rw + (Wd - 2 * rw) * i / nx
        z = -Ht / 2 + rw + (Ht - 2 * rw) * j / nz
        if 0 < i < nx and 0 < j < nz:
            x += random.uniform(-30, 30); z += random.uniform(-30, 30)
        pts.append(((i, j), (x, random.uniform(-4, 4), z)))
P = dict(pts)
st = []
for (i, j), p in P.items():
    for di, dj in ((1, 0), (0, 1), (1, 1) if (i + j) % 2 == 0 else (1, -1)):
        k = (i + di, j + dj)
        if k in P and not (j in (0, nz) and dj == 0) and not (i in (0, nx) and di == 0):
            st.append(strut(p, P[k], v("strut_r")))
assy = fuse([frame] + st)

part = Part(
    slug="a320-bionic-partition",
    name='A320 bionic cabin partition (lattice frame envelope)',
    catalog_id="a320-bionic-partition",
    material='Scalmalloy',
    process='LPBF',
    grade="D",
    grade_reason='the published figures are the mass (about 35 kg against about 65 kg) and the material; the outline is estimated from a standard A320 galley partition and the lattice is drawn to match the look of the Autodesk renders.',
    sources=S,
    dims=d,
    plausible=['the lattice topology (a randomized triangulated grid of 5 mm-radius struts), rim width and depth'],
    pins_down=['35 kg (printed partition with its panels and connectors) against about 65 kg standard; Scalmalloy; 112 or 122 printed pieces joined by about 40 titanium connectors (S2, counts differ)'],
    still_guessed=['overall size (a 1.3 x 1.0 m outline is assumed), strut cross-sections, node layout'],
    min_wall=5.0,
    min_hole=None,
    section_axis='y',
    view=(0.3, -1, 0.4),
    role='Cabin partition between the passenger cabin and the galley, in some layouts carrying crew jump seats. About 45 % lighter than the standard partition.',
    method='The stated mass gives a check: 35 kg in Scalmalloy (2.67 g/cm3) is 13.1 L of metal, which in a 1.3 x 1.0 x 0.03 m envelope would be a 34 % fill, far more than a lattice frame, so the 35 kg must include panels, titanium connectors and skins, and the printed Scalmalloy is a smaller part of it. The model is a rim and a lattice only, and its own mass is about 17 kg (see the model block), roughly half of the 35 kg.',
    section_suggestion='a 100 x 45 mm patch of the lattice (rim and four struts) at full size on T3, 11 mm deep, to test thin-strut printing',
    print_note='The full partition is 1.3 m wide, so it needs about 0.04 scale on T3, which makes 5 mm struts 0.2 mm: pointless. Print a lattice patch at full size (rim plus several nodes), cut from the model, instead. Scalmalloy is not an FT-1 alloy; AlSi10Mg stands in.',
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.3, angtol=0.3)
