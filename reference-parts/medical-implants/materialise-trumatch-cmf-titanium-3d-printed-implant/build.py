"""Materialise TruMatch CMF titanium 3D printed implant (patient-specific, FDA 510(k) K173039, K170272).
Reconstruction for issue 579 (grade C). Thickness ranges (orbital 0.4-1.5 mm, midface up to 10 mm) and a 294 mm maximum length are stated (S1); the 0.8 mm, 40 x 30 mm mesh is a typical case.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'thickness and length ranges, AM statement', 'S2': 'TruMatch listed as SLM, thickness 0.4-10 mm'})
d = {
    'length': Dim(40.0, 'est.: typical orbital/midface plate; S1 states only the maximum 294 mm', '+-15', unit='mm'),
    'width': Dim(30.0, 'est.: typical', '+-10', unit='mm'),
    'thick': Dim(0.8, 'S1 stated orbital range 0.4-1.5 mm; value chosen inside it', 'range', unit='mm'),
    'corner': Dim(7.0, 'est.: rounded corner radius', '+-3', unit='mm'),
    'R': Dim(60.0, 'est.: orbital / midface curvature radius; patient specific', '+-25', unit='mm'),
    'mesh_pitch': Dim(4.0, 'est.: repeating elementary pattern; dimensions unpublished (S1)', '+-1.5', unit='mm'),
    'mesh_hole': Dim(2.0, 'est.: perforation and screw-hole diameter', '+-0.4', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
import numpy as _np
corner = D["corner"]
hl, hw = D["length"] / 2, D["width"] / 2
pts = []
for cx, cy, a0 in [(hl - corner, hw - corner, 0), (-hl + corner, hw - corner, 90), (-hl + corner, -hw + corner, 180), (hl - corner, -hw + corner, 270)]:
    for i in range(9):
        a = math.radians(a0 + 90 * i / 8)
        pts.append((cx + corner * math.cos(a), cy + corner * math.sin(a)))
holes = []
m = D["mesh_pitch"]
nx, ny = int(hl // m), int(hw // m)
for i in range(-nx, nx + 1):
    for j in range(-ny, ny + 1):
        x, y = i * m, j * m
        if abs(x) < hl - 4 and abs(y) < hw - 4:
            holes.append((x, y))
shape = medlib.curved_plate(pts, D["thick"], R=D["R"], holes=holes, hole_d=D["mesh_hole"])


part = Part(
    slug=SLUG, name='Materialise TruMatch CMF-type mesh plate, 40 x 30 x 0.8 mm, curved (representative)',
    catalog_id=SLUG, material='CP Ti', process='selective laser melting (S2)', grade='C',
    grade_reason='only thickness and length ranges are stated (S1); the outline, curvature and mesh pattern are typical-case estimates',
    sources=S, dims=d,
    plausible=['rounded rectangle outline', 'single sphere curvature', 'uniform perforation grid in place of the unpublished repeating pattern'],
    pins_down=['orbital thickness 0.4-1.5 mm, midface up to 10 mm, length up to 294 mm (S1)'],
    still_guessed=['outline', 'curvature', 'mesh pattern'],
    min_wall=0.8, min_hole=2.0, section_axis='y',
    method='Rounded-rectangle outline wrapped on a sphere shell (medlib.curved_plate) with a perforation grid.',
    print_note='Fits FT-1 at full size; 0.8 mm sheet needs supports under the curved edges.',
    section_suggestion='the whole plate fits FT-1',
    role="Rebuilds the floor or wall of the orbit or a section of the midface from the patient's CT; screws hold it to the surrounding bone.",
    view=(1, -1.3, 1.0),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
