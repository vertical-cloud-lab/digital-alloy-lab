"""KLS Martin Individual Patient Solutions mandibular reconstruction plate (AM Ti, FDA 510(k) K163579).
Reconstruction for issue 579 (grade B). Ranges are stated in the 510(k) comparison table (S1); a representative plate inside them: 100 mm long, 8 mm wide, 2.5 mm thick, 8 mm hole pitch, 120 deg arc.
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
    'hole_d': Dim(2.0, 'S1 stated screw diameter 2.0-3.2 mm; the smallest used as the hole', 'range', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
import numpy as _np
R = D["length"] / math.radians(D["arc"])
n = 48
ang = [math.radians(D["arc"]) * (i / n - 0.5) for i in range(n + 1)]
ro, ri = R + D["width"] / 2, R - D["width"] / 2
pts = [(ro * math.sin(a), ro * math.cos(a) - R) for a in ang] + [(ri * math.sin(a), ri * math.cos(a) - R) for a in reversed(ang)]
holes = []
nh = int(D["length"] // D["pitch"])
for i in range(nh + 1):
    a = (i - nh / 2) * D["pitch"] / R
    holes.append((R * math.sin(a), R * math.cos(a) - R))
shape = medlib.curved_plate(pts, D["thick"], R=None, holes=holes, hole_d=D["hole_d"])


part = Part(
    slug=SLUG, name='KLS Martin IPS mandibular reconstruction plate, 100 x 8 x 2.5 mm, 120 deg in-plane arc',
    catalog_id=SLUG, material='CP Ti', process='laser sintering (powder bed fusion; machine not named) or subtractive', grade='B',
    grade_reason='the main envelope ranges (thickness, width, length, pitch, curvature) are stated in the 510(k) comparison table (S1); the representative values are picked inside them',
    sources=S, dims=d,
    plausible=['a plain constant-curvature arc', 'round ends with no lobes', 'no countersinks or threads', 'flat (no out-of-plane bend)'],
    pins_down=['thickness 1-3 mm, width 7-8.5 mm, hole pitch >= 8 mm, in-plane curvature 90-180 deg (S1)'],
    still_guessed=["real patient shape (the plate follows the patient's jaw)", 'hole positions and any thinning between holes'],
    min_wall=1.0, min_hole=2.0, section_axis='z',
    method='Annular sector (polyline outline) extruded to thickness with 2 mm holes at 8 mm pitch along the arc.',
    print_note='Fits FT-1 at full size (100 x 33 mm footprint, flat on the plate).',
    section_suggestion='the whole plate fits FT-1',
    role='Bridges the gap left after a segment of the lower jaw is removed: screws hold it to the remaining bone on either side while the graft heals.',
    view=(0.5, -1.5, 1.2),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
