"""LayerWise / Xilloc total mandible (laser-melted titanium with bioceramic coating, custom made, Belgium, 2012).
Reconstruction for issue 579 (grade D). A press report gives the mass (107 g) and layer density (S1); the shape is a plausible adult mandible with a U-shaped body, two rami and condyles.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'case, mass 107 g, 33 layers per mm'})
d = {
    'ax': Dim(40.0, 'est.: half outer width of the body at the chin curve; adult male mandible about 100-110 mm bigonial', '+-8', unit='mm'),
    'ay': Dim(36.0, 'est.: outer semi-axis front to back of the body arc', '+-8', unit='mm'),
    'wall': Dim(9.0, 'est.: body thickness (cheek to tongue side)', '+-3', unit='mm'),
    'body_h': Dim(24.0, 'est.: body height at the chin (symphysis); adult about 28-32 mm', '+-5', unit='mm'),
    'ramus_len': Dim(30.0, 'est.: ramus front to back width', '+-6', unit='mm'),
    'ramus_h': Dim(45.0, 'est.: ramus height above the body', '+-8', unit='mm'),
    'ramus_t': Dim(8.0, 'est.: ramus thickness', '+-2', unit='mm'),
    'ext': Dim(30.0, 'est.: body straight run behind the arc', '+-8', unit='mm'),
    'cond_r': Dim(6.0, 'est.: condyle head radius', '+-1.5', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
ax, ay, w, h = D["ax"], D["ay"], D["wall"], D["body_h"]
ext = D["ext"]
outer = cq.Workplane("XY").ellipse(ax, ay).extrude(h)
inner = cq.Workplane("XY").ellipse(ax - w, ay - w).extrude(h)
ring = outer.cut(inner)
front = ring.intersect(cq.Workplane("XY").box(2 * ax + 4, ay + 2, h + 2, centered=(True, False, False)).translate((0, -ay - 1, -1)).translate((0, 0, 0)))
# straight runs behind the arc (the body toward the angle of the jaw), splayed outward slightly
body = front
for sgn in (1, -1):
    run = cq.Workplane("XY").polyline([(sgn * ax, 0), (sgn * (ax - w), 0), (sgn * (ax - w + 6), ext), (sgn * (ax + 6), ext)]).close().extrude(h)
    body = body.union(run)
    # ramus rising from the back of the run
    xr = sgn * (ax + 3)
    ramus = (cq.Workplane("XY").box(D["ramus_t"], D["ramus_len"], D["ramus_h"] + h, centered=(True, False, False))
             .translate((xr, ext - D["ramus_len"] + 2, 0)))
    body = body.union(ramus)
    cond = cq.Workplane("XY").sphere(D["cond_r"]).translate((xr, ext - 6, h + D["ramus_h"]))
    cor = cq.Workplane("XY").box(D["ramus_t"], 8, 16, centered=(True, False, False)).translate((xr, ext - D["ramus_len"] + 2, h + D["ramus_h"] - 6))
    body = body.union(cond).union(cor)
shape = body


part = Part(
    slug=SLUG, name='LayerWise / Xilloc custom total mandible, adult-size (representative envelope)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='LPBF (laser melting of titanium powder, 33 layers per mm per press)', grade='D',
    grade_reason="only the mass and layer density are published (S1); the shape is a typical adult mandible, not this patient's",
    sources=S, dims=d,
    plausible=['elliptical body arc', 'straight rami', 'spherical condyles', 'no teeth sockets or ceramic coating', 'solid; the real part was lighter (107 g) so was partly hollow or lattice'],
    pins_down=['mass 107 g, 33 layers per mm (S1)'],
    still_guessed=['every dimension', 'internal structure'],
    min_wall=1.0, min_hole=1.0, section_axis='x',
    method='Elliptical ring body, front half only, with straight runs and rectangular rami topped with condyle spheres.',
    print_note='Does not fit FT-1 at full size (about 62 mm wide at the body, 80 mm tall); print at 50 %.',
    section_suggestion='a 36 mm slice through the chin (body only) fits D40 at full size',
    role='Replaces the whole lower jaw: it carries the teeth (or dentures), connects to the skull at the condyles and is attached to muscle and soft tissue.',
    view=(1, -1.3, 0.8),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
