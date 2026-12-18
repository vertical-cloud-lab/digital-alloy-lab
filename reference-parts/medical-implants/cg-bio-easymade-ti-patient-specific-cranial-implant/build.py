"""CG Bio EASYMADE TI (patient-specific LPBF Ti-6Al-4V ELI cranial implant, FDA 510(k) K252251).
Reconstruction for issue 579 (grade D). The implant is patient specific, mesh or solid, and the summary gives no
dimension (S1); a typical mesh-type cranial implant with four screw flanges is drawn (the summary's tests include
flange bending, so flanges are assumed).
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'LPBF Ti-6Al-4V ELI, mesh or solid type, predefined screw holes, flange bending test'})
d = {
    'length': Dim(80.0, 'est.: typical cranial mesh implant; S1 gives no size', '+-30', unit='mm'),
    'width': Dim(60.0, 'est.: typical', '+-20', unit='mm'),
    'thick': Dim(0.8, 'est.: typical printed Ti mesh; the primary predicate (Meticuly, K210099) is 0.4-0.9 mm', '+-0.3', unit='mm'),
    'R': Dim(85.0, 'est.: outer skull radius of curvature', '+-15', unit='mm'),
    'mesh_pitch': Dim(4.0, 'est.: perforation grid pitch; mesh pattern not published', '+-1.5', unit='mm'),
    'mesh_hole': Dim(2.0, 'est.: perforation diameter', '+-0.5', unit='mm'),
    'flange_len': Dim(8.0, 'est.: screw flange reach beyond the mesh edge', '+-3', unit='mm'),
    'flange_w': Dim(6.0, 'est.: screw flange width', '+-2', unit='mm'),
    'screw_hole': Dim(1.8, 'est.: hole for a cranial screw (tested with JEIL LeForte Neuro screws, S1)', '+-0.3', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
hl, hw = D["length"] / 2, D["width"] / 2
R, T = D["R"], D["thick"]
pts = [(hl * math.cos(2 * math.pi * i / 72), hw * math.sin(2 * math.pi * i / 72)) for i in range(72)]
holes = []
m = D["mesh_pitch"]
for i in range(-int(hl // m), int(hl // m) + 1):
    for j in range(-int(hw // m), int(hw // m) + 1):
        x, y = i * m, j * m
        if (x / (hl - 4)) ** 2 + (y / (hw - 4)) ** 2 < 1.0:
            holes.append((x, y))
shape = medlib.curved_plate(pts, T, R=R, holes=holes, hole_d=D["mesh_hole"])

# four screw flanges: stadium tabs on the same sphere shell, reaching past the mesh edge, each with one screw hole
shell = cq.Workplane("XY").sphere(R).cut(cq.Workplane("XY").sphere(R - T)).translate((0, 0, -R))
for ang in (45.0, 135.0, 225.0, 315.0):
    t = math.radians(ang)
    ex, ey = hl * math.cos(t), hw * math.sin(t)            # point on the mesh edge
    nrm = math.atan2(ey / hw ** 2, ex / hl ** 2)            # outward normal of the ellipse
    tip = (ex + D["flange_len"] * math.cos(nrm), ey + D["flange_len"] * math.sin(nrm))
    mid = ((ex + tip[0]) / 2 - 1.0 * math.cos(nrm), (ey + tip[1]) / 2 - 1.0 * math.sin(nrm))
    tab = (cq.Workplane("XY").pushPoints([mid]).slot2D(D["flange_len"] + 2.0 + D["flange_w"], D["flange_w"], math.degrees(nrm))
           .extrude(R, both=True))
    shape = shape.union(shell.intersect(tab))
    shape = shape.cut(cq.Workplane("XY").circle(D["screw_hole"] / 2).extrude(2 * R, both=True).translate((tip[0], tip[1], 0)))


part = Part(
    slug=SLUG, name='EASYMADE TI-type cranial mesh, 80 x 60 x 0.8 mm, four screw flanges (representative)',
    catalog_id=SLUG, material='Ti-6Al-4V ELI (grade 23)', process='LPBF (laser powder bed fusion)', grade='D',
    grade_reason='the implant is patient specific and the summary gives no dimension (S1); a typical mesh-type cranial implant is drawn',
    sources=S, dims=d,
    plausible=['mesh type is one of the two stated configurations (S1)', 'elliptical outline on a skull-radius sphere', 'screw flanges (flange bending is among the tests, S1)'],
    pins_down=['LPBF Ti-6Al-4V ELI (grade 23), ASTM F136 and F3001; mesh or solid; predefined screw holes (S1)'],
    still_guessed=['outline and size', 'thickness', 'curvature', 'mesh pattern', 'flange shape and count'],
    min_wall=0.8, min_hole=1.8, section_axis='y',
    method='Elliptical outline wrapped on a sphere shell (medlib.curved_plate) with a perforation grid, plus four stadium flanges on the same shell, each with a screw hole.',
    print_note='{fit} Print the full-size edge-flanges-11mm piece in `print/` on T3: one long edge of the curved mesh, 79 x 26 mm and 10.8 mm tall, with two screw flanges and the perforated 0.8 mm sheet; support the flanges.',
    section_suggestion='the edge-flanges-11mm piece (79 x 26 x 10.8 mm, two flanges) fits T3 at full size',
    role="Covers a hole in the skull or a non-load-bearing part of the face: it is designed on the patient's CT and screwed to the surrounding bone through its flanges.",
    view=(1, -1.3, 1.0),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
