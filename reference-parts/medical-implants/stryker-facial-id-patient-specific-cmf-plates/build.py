"""Stryker Facial iD Plating System / Facial iD System (patient-specific printed CP-Ti CMF plates, FDA 510(k) K182305,
K193143, K232350). Reconstruction for issue 579 (grade C). The plates are patient specific; K182305 states the plate
shapes (straight, L, Y, interconnected), a 20 mm maximum bar length, and bar widths and profile heights by region (S1).
A midface L-plate at the stated maximum bar length, inside the stated width and thickness ranges, is drawn.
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
S = medlib.sources_from_catalog(SLUG, used_for={
    'S1': 'AM statement; plate shapes, 20 mm maximum bar length, midface bar width 2.5-4.5 mm and profile height 0.8-1.5 mm, 1.7/2.0 mm screws',
    'S2': 'AM statement (software update, plates unchanged)',
    'S3': 'AM statement for the orbital implants (not modeled)'})
d = {
    'bar_len': Dim(20.0, 'S1 (stated): 20 mm maximum bar length; the maximum is drawn for both bars', 'range', unit='mm'),
    'bar_w': Dim(4.0, 'S1 (stated): midface bar widths 2.5-4.5 mm; value inside the range', 'range', unit='mm'),
    'thick': Dim(1.2, 'S1 (stated): midface plate profile height 0.8-1.5 mm; value inside the range', 'range', unit='mm'),
    'hole_d': Dim(1.8, 'est.: clearance for the stated 1.7 mm screw system (S1)', '+-0.2', unit='mm'),
    'n_holes_bar': Dim(4, 'est.: four holes per bar, the corner hole shared', '+-1', unit='count'),
    'R': Dim(60.0, 'est.: anterior maxilla curvature; patient specific', '+-25', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
L, W, T, R = D["bar_len"], D["bar_w"], D["thick"], D["R"]
n = int(D["n_holes_bar"])

# L-plate: two bars meeting at the origin (the dome apex), one along +x, one along +y
segments = [((0.0, 0.0), (L, 0.0)), ((0.0, 0.0), (0.0, L))]
holes = [(L * i / (n - 1), 0.0) for i in range(n)] + [(0.0, L * i / (n - 1)) for i in range(1, n)]

prof = None
for (p0, p1) in segments:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx))
    s = (cq.Workplane("XY").pushPoints([((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)])
         .slot2D(ln + W, W, ang).extrude(R, both=True))
    prof = s if prof is None else prof.union(s)
shell = cq.Workplane("XY").sphere(R).cut(cq.Workplane("XY").sphere(R - T)).translate((0, 0, -R))
shape = shell.intersect(prof)
for (x, y) in holes:
    shape = shape.cut(cq.Workplane("XY").circle(D["hole_d"] / 2).extrude(2 * R, both=True).translate((x, y, 0)))


part = Part(
    slug=SLUG, name='Stryker Facial iD-type midface L-plate, two 20 mm bars, 4.0 mm wide, 1.2 mm thick (representative)',
    catalog_id=SLUG, material='CP Ti', process='additive manufacturing (process not named in S1-S3)', grade='C',
    grade_reason='S1 states the plate shapes, the maximum bar length and the bar width and thickness ranges; the patient-specific layout, hole positions and curvature are estimates',
    sources=S, dims=d,
    plausible=['L-plate is one of the stated shapes (S1)', 'bars at the stated 20 mm maximum length', 'uniform bar width with in-line screw holes'],
    pins_down=['20 mm maximum bar length, midface bars 2.5-4.5 mm wide and 0.8-1.5 mm thick, 1.7/2.0 mm screws (S1)'],
    still_guessed=['plate layout (patient specific)', 'hole count and positions', 'curvature', 'hole diameter'],
    min_wall=1.1, min_hole=1.8, section_axis='x',
    method='Two stadium bars wrapped on a sphere shell (the medlib.curved_plate method, with a bar outline) and drilled with in-line screw holes.',
    print_note='{fit} Print it convex side up; the 1.2 mm bars need light supports under the curved ends.',
    section_suggestion='the whole plate fits FT-1',
    role="Holds the upper jaw in its planned position after an orthognathic (Le Fort I) cut, or bridges a midface fracture: it is designed on the patient's CT and screwed to the bone on both sides.",
    view=(1, -1.3, 1.0),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
