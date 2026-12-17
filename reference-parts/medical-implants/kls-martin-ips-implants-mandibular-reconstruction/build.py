"""KLS Martin Individual Patient Solutions mandibular reconstruction plate (AM Ti, FDA 510(k) K163579).
Reconstruction for issue 579 (grade B). Ranges are stated in the 510(k) comparison table (S1); a representative plate inside them: 100 mm long, 8 mm wide, 2.5 mm thick, 8 mm hole pitch, 120 deg arc,
with round ends and twelve 2.4 mm clearance holes (est.) that keep at least 3 mm of metal to the ends.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'thickness 1-3 mm, width 7-8.5 mm, length 31-320 mm, hole pitch >= 8 mm, screws 2.0-3.2 mm, in-plane curvature 90-180 deg'})
d = {
    'length': Dim(100.0, 'S1 stated range 31-320 mm; value chosen inside it', 'range', unit='mm'),
    'width': Dim(8.0, 'S1 stated range 7-8.5 mm', 'range', unit='mm'),
    'thick': Dim(2.5, 'S1 stated range 1.0-3.0 mm', 'range', unit='mm'),
    'pitch': Dim(8.0, 'S1 stated (hole pitch 8 mm or greater)', 'min', unit='mm'),
    'arc': Dim(120.0, 'S1 stated range 90-180 deg in plane', 'range', unit='deg'),
    'hole_d': Dim(2.4, 'est.: clearance hole for the 2.0 mm screws at the low end of S1 (screws 2.0-3.2 mm)', '+-0.3', unit='mm'),
    'end_metal': Dim(3.0, 'est.: least metal between an end hole and the plate end', 'min', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
import numpy as _np
# centerline: a constant-curvature arc whose length (tip to tip, with the round ends) is `length` and whose total turn is `arc`
R = D["length"] / math.radians(D["arc"])
w = D["width"]
te = (D["length"] - w) / 2 / R  # half-angle of the arc part; a half-round cap of radius w/2 closes each end
n = 48


def cpt(a, off):
    """Point at angle a on the centerline, offset `off` outward (radially)."""
    return ((R + off) * math.sin(a), (R + off) * math.cos(a) - R)


ang = [te * (2 * i / n - 1) for i in range(n + 1)]
pts = [cpt(a, w / 2) for a in ang]  # outer edge
for k in range(1, 24):  # cap at +te: from the outer edge round the tip to the inner edge
    f = math.pi * k / 24
    cx, cy = cpt(te, 0)
    ux, uy = math.sin(te), math.cos(te)
    tx, ty = math.cos(te), -math.sin(te)
    pts.append((cx + w / 2 * (math.cos(f) * ux + math.sin(f) * tx), cy + w / 2 * (math.cos(f) * uy + math.sin(f) * ty)))
pts += [cpt(a, -w / 2) for a in reversed(ang)]  # inner edge
for k in range(1, 24):  # cap at -te
    f = math.pi * k / 24
    cx, cy = cpt(-te, 0)
    ux, uy = math.sin(-te), math.cos(-te)
    tx, ty = math.cos(-te), -math.sin(-te)
    pts.append((cx + w / 2 * (-math.cos(f) * ux - math.sin(f) * tx), cy + w / 2 * (-math.cos(f) * uy - math.sin(f) * ty)))
# holes at the stated 8 mm pitch, as many as fit with at least end_metal of metal between the end holes and the ends
nh = int((D["length"] - 2 * (D["end_metal"] + D["hole_d"] / 2)) // D["pitch"]) + 1
END_METAL = (D["length"] - (nh - 1) * D["pitch"]) / 2 - D["hole_d"] / 2  # along the centerline, hole edge to tip
assert END_METAL >= D["end_metal"], END_METAL
holes = [cpt((k - (nh - 1) / 2) * D["pitch"] / R, 0) for k in range(nh)]
shape = medlib.curved_plate(pts, D["thick"], R=None, holes=holes, hole_d=D["hole_d"])


part = Part(
    slug=SLUG, name='KLS Martin IPS mandibular reconstruction plate, 100 x 8 x 2.5 mm, 120 deg in-plane arc',
    catalog_id=SLUG, material='CP Ti', process='laser sintering (powder bed fusion; machine not named) or subtractive', grade='B',
    grade_reason='the main envelope ranges (thickness, width, length, pitch, curvature) are stated in the 510(k) comparison table (S1); the representative values are picked inside them',
    sources=S, dims=d,
    plausible=['a plain constant-curvature arc', 'half-round ends with no lobes', 'hole size (2.4 mm clearance for 2.0 mm screws, est.) and count', 'no countersinks or threads', 'flat (no out-of-plane bend)'],
    pins_down=['thickness 1-3 mm, width 7-8.5 mm, hole pitch >= 8 mm, in-plane curvature 90-180 deg (S1)'],
    still_guessed=["real patient shape (the plate follows the patient's jaw)", 'hole positions and any thinning between holes'],
    min_wall=1.0, min_hole=2.4, section_axis='z',
    method='Curved bar (polyline outline: an annular sector closed by half-round ends) extruded to thickness, with 2.4 mm clearance holes at the stated 8 mm pitch along the centerline; as many holes as leave at least 3 mm of metal between the end holes and the ends (twelve on a 100 mm plate).',
    print_note='{fit} Lay it flat on the plate face.',
    section_suggestion='the whole plate fits FT-1',
    role='Bridges the gap left after a segment of the lower jaw is removed: screws hold it to the remaining bone on either side while the graft heals.',
    view=(0.5, -1.5, 1.2),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
