"""Stryker Triathlon Tritanium metal-backed patella (CP Ti porous back, UHMWPE dome, FDA 510(k) K132624).
Reconstruction for issue 579 (grade C). Envelope from the asymmetric 35 x 39 x 10 mm trial size (S2); three pegs (S1); dome radius and back-plate thickness are derived.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'CP Ti plus UHMWPE, porous face, three porous pegs', 'S2': 'asymmetric trial size 35 x 39 x 10 mm', 'S3': 'pore 458 um, porosity 64 %, layer 1.212 mm'})
d = {
    'SI': Dim(35.0, 'S2 asymmetric patella trial 5551-T-350 (trial size, est. for the implant)', '+-1', unit='mm'),
    'ML': Dim(39.0, 'S2 same trial', '+-1', unit='mm'),
    'T': Dim(10.0, 'S2 same trial (overall thickness, pegs excluded; est.)', '+-1', unit='mm'),
    't_back': Dim(3.0, 'est.: metal back plate and porous layer', '+-1', unit='mm'),
    'peg_d': Dim(6.0, 'est.: peg root diameter', '+-1.5', unit='mm'),
    'peg_len': Dim(7.0, 'est.: peg length', '+-2', unit='mm'),
    'peg_r': Dim(11.0, 'est.: peg circle radius on the back', '+-3', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
a, b = D["ML"] / 2, D["SI"] / 2
t, T = D["t_back"], D["T"]
base = cq.Workplane("XY").ellipse(a, b).extrude(t)
h = T - t
Rd = (a * a + h * h) / (2 * h)
sph = cq.Workplane("XY").sphere(Rd).translate((0, 0, T - Rd))
dome = cq.Workplane("XY").workplane(offset=t).ellipse(a, b).extrude(h + 0.5).intersect(sph)
shape = base.union(dome)
for k in range(3):
    ang = math.radians(90 + 120 * k)
    px, py = D["peg_r"] * math.cos(ang) * 1.0, D["peg_r"] * math.sin(ang) * 0.9
    peg = cq.Solid.makeCone(D["peg_d"] / 2, D["peg_d"] * 0.35, D["peg_len"], cq.Vector(px, py, 0.01), cq.Vector(0, 0, -1))
    shape = shape.union(cq.Workplane("XY").add(peg))

lat = medlib.Lattice('voronoi', {'pore_um': (458, 'S3 stated (est. transfer from the cones)'), 'porosity_pct': (64, 'S3 stated (est. transfer)'), 'porous_layer_mm': (1.212, 'S3 stated (est. transfer)')},
    'Tritanium is a randomized (stochastic) structure; a periodic Voronoi foam stands in for it (S3)', coupon={'shape': 'cylinder', 'dia': 8.0, 'height': 2.2, 'base': 1.0})

part = Part(
    slug=SLUG, name='Stryker Triathlon Tritanium metal-backed patella, asymmetric 35 x 39 x 10 mm',
    catalog_id=SLUG, material='CP Ti', process='AMagine laser powder bed fusion (Tritanium) for the back; UHMWPE dome molded on', grade='C',
    grade_reason='the overall size is a published trial size (S2) rather than the implant, the pegs are stated by count only, and the dome shape is derived; a figure-grade envelope',
    sources=S, dims=d,
    plausible=['dome radius (spherical cap over the ellipse)', 'back plate thickness', 'peg size and circle', 'oval outline as a plain ellipse', 'the porous face is drawn solid'],
    pins_down=['35 x 39 x 10 mm size (S2, trial)', 'three pegs (S1)', 'pore 458 um, porosity 64 % (S3)'],
    still_guessed=['apex offset of the asymmetric dome', 'peg dimensions', 'back plate thickness'],
    min_wall=0.4, min_hole=0.4, section_axis='y',
    method='Elliptical disc plus a spherical-cap dome (cap height from the stated thickness) and three tapered pegs on the bone side.',
    print_note='39 x 35 x 17 mm: too tall for D40 (15 mm) at full size; print at 85 % on D40, dome up on a raft with the pegs up, or full size flat-side-down on T3 if the 11 mm height is relaxed.',
    section_suggestion='the dome and disc without pegs (39 x 35 x 10 mm) fit D40 at full size',
    role='Resurfaces the underside of the kneecap in a total knee: the porous back and pegs grow into the cut patella while the polyethylene dome glides in the femoral trochlear groove.',
    view=(1, -1.3, 0.6),
)
medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
