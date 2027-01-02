"""Cusmedi PRIMARY SYSTEM (PRIMARY, PRIMARY-Z, PRIMARY-O; patient-specific LPBF Ti6Al4V ELI cranial and craniofacial
implants, FDA 510(k) K254222). Reconstruction for issue 579 (grade C). The summary's table gives customizing sizes
A, B, C and D for each model (S1); their labels are only in pictures and are read here as length, width, height and
thickness. A PRIMARY CP mesh inside the stated ranges, with four fixing flanges, is drawn; on an 85 mm skull radius
its height (C) comes to about 15 mm without the flanges (17 mm with them), inside the stated 1.6-55 mm.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'LPBF Ti6Al4V ELI; PRIMARY CP mesh sizes A 20-135, B 20-135, C 1.6-55, D 1.6-3.0 mm; customized flanges and fixing holes'})
d = {
    'A_length': Dim(90.0, 'S1 (stated): PRIMARY CP mesh A 20-135 mm, read as length; value inside the range', 'range', unit='mm'),
    'B_width': Dim(70.0, 'S1 (stated): B 20-135 mm, read as width; value inside the range', 'range', unit='mm'),
    'D_thick': Dim(1.6, 'S1 (stated): D 1.6-3.0 mm for mesh, read as thickness; the minimum is drawn', 'range', unit='mm'),
    'R': Dim(85.0, 'est.: skull radius of curvature; gives a height (C) of about 15 mm, inside the stated 1.6-55 mm (S1)', '+-15', unit='mm'),
    'mesh_pitch': Dim(5.0, 'est.: perforation grid pitch; mesh pattern not published', '+-1.5', unit='mm'),
    'mesh_hole': Dim(2.5, 'est.: perforation diameter', '+-0.7', unit='mm'),
    'flange_len': Dim(8.0, 'est.: flange reach beyond the mesh edge (customized flanges are stated, S1)', '+-3', unit='mm'),
    'flange_w': Dim(6.0, 'est.: flange width', '+-2', unit='mm'),
    'screw_hole': Dim(1.8, 'est.: fixing hole for a commercially available titanium screw', '+-0.3', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
hl, hw = D["A_length"] / 2, D["B_width"] / 2
R, T = D["R"], D["D_thick"]
pts = [(hl * math.cos(2 * math.pi * i / 72), hw * math.sin(2 * math.pi * i / 72)) for i in range(72)]
holes = []
m = D["mesh_pitch"]
for i in range(-int(hl // m), int(hl // m) + 1):
    for j in range(-int(hw // m), int(hw // m) + 1):
        x, y = i * m + (m / 2 if j % 2 else 0.0), j * m * math.sqrt(3) / 2   # staggered (hexagonal) grid
        if (x / (hl - 4.5)) ** 2 + (y / (hw - 4.5)) ** 2 < 1.0:
            holes.append((x, y))
shape = medlib.curved_plate(pts, T, R=R, holes=holes, hole_d=D["mesh_hole"])

# four fixing flanges: stadium tabs on the same sphere shell, reaching past the mesh edge, each with one fixing hole
shell = cq.Workplane("XY").sphere(R).cut(cq.Workplane("XY").sphere(R - T)).translate((0, 0, -R))
for ang in (60.0, 120.0, 240.0, 300.0):
    t = math.radians(ang)
    ex, ey = hl * math.cos(t), hw * math.sin(t)
    nrm = math.atan2(ey / hw ** 2, ex / hl ** 2)
    tip = (ex + D["flange_len"] * math.cos(nrm), ey + D["flange_len"] * math.sin(nrm))
    mid = ((ex + tip[0]) / 2 - 1.0 * math.cos(nrm), (ey + tip[1]) / 2 - 1.0 * math.sin(nrm))
    tab = (cq.Workplane("XY").pushPoints([mid]).slot2D(D["flange_len"] + 2.0 + D["flange_w"], D["flange_w"], math.degrees(nrm))
           .extrude(R, both=True))
    shape = shape.union(shell.intersect(tab))
    shape = shape.cut(cq.Workplane("XY").circle(D["screw_hole"] / 2).extrude(2 * R, both=True).translate((tip[0], tip[1], 0)))


part = Part(
    slug=SLUG, name='Cusmedi PRIMARY CP-type cranial mesh, 90 x 70 x 1.6 mm, four fixing flanges (representative)',
    catalog_id=SLUG, material='Ti-6Al-4V ELI (grade 23)', process='LPBF (laser powder bed fusion, SLM)', grade='C',
    grade_reason='the summary states size ranges A-D per model (S1), but their labels are only in pictures and the outline, curvature, mesh and flanges are patient specific; a case inside the ranges is drawn',
    sources=S, dims=d,
    plausible=['mesh structure (PRIMARY CP model, S1)', 'elliptical outline on a skull-radius sphere', 'customized flanges with fixing holes (S1)'],
    pins_down=['PRIMARY CP mesh A 20-135 mm, B 20-135 mm, C 1.6-55 mm, D 1.6-3.0 mm (S1)'],
    still_guessed=['meaning of A-D (read as length, width, height, thickness)', 'outline', 'curvature', 'mesh pattern', 'flange count and shape'],
    min_wall=1.6, min_hole=1.8, section_axis='y',
    method='Elliptical outline wrapped on a sphere shell (medlib.curved_plate) with a staggered perforation grid, plus four stadium flanges on the same shell, each with a fixing hole.',
    print_note='{fit} Print the full-size edge-flanges-11mm piece in `print/` on T3: one long edge of the curved mesh, 89 x 36 mm and 10.8 mm tall, with two fixing flanges and the perforated 1.6 mm sheet; support the flanges.',
    section_suggestion='the edge-flanges-11mm piece (89 x 36 x 10.8 mm, two flanges) fits T3 at full size',
    role="Replaces a missing piece of skull, or of the cheekbone or orbit in the -Z and -O models: it is designed on the patient's CT and screwed to the surrounding bone through its flanges.",
    view=(1, -1.3, 1.0),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
