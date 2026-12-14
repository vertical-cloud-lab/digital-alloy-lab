"""A350 flap active differential gearbox flex shaft (Liebherr, titanium AM). Reconstruction for issue 430 (grade D). Every number is a Dim with its source; run with the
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
    Source('S1', 'Airbus approves serialized 3D printing of complex A350 flex shaft from Liebherr', '3DPrint.com', '2024-06-17', 'https://3dprint.com/310529/airbus-approves-serialized-3d-printing-of-complex-a350-flex-shaft-from-liebherr/', "copyrighted, cited only", 'context and stated facts only; no image committed'),
]
d = {
    'length': Dim(180, 'est.: plausible, no published value', '+-40 %'),
    'end_dia': Dim(14, 'est.: plausible, no published value', '+-30 %'),
    'end_len': Dim(25, 'est.: plausible, no published value', '+-40 %'),
    'shaft_dia': Dim(9, 'est.: plausible, no published value', '+-30 %'),
    'bore': Dim(5, 'est.: plausible, no published value', '+-40 %'),
    'slot_pitch': Dim(4, 'est.: plausible, no published value', '+-30 %'),
    'slot_w': Dim(1.2, 'est.: plausible, no published value; slot width of the flexible section', '+-40 %'),
    'slot_depth': Dim(6.5, 'est.: plausible, no published value', '+-30 %'),
    'key_w': Dim(3.0, 'est.: plausible, no published value', '+-30 %'),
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


Ln, ed, el, sd = v("length"), v("end_dia"), v("end_len"), v("shaft_dia")
core = cq.Workplane("YZ").circle(sd / 2).extrude(Ln)
for x0 in (0, Ln - el):
    core = core.union(cq.Workplane("YZ").workplane(offset=x0).circle(ed / 2).extrude(el))
core = core.cut(cq.Workplane("YZ").circle(v("bore") / 2).extrude(Ln))
n = int((Ln - 2 * el - 10) / v("slot_pitch"))
for i in range(n):
    x = el + 5 + i * v("slot_pitch")
    ang = 90 * (i % 2)
    cutter = cq.Workplane("XY").box(v("slot_w"), sd * 3, v("slot_depth") * 2, centered=(True, True, False)).translate((x, 0, sd / 2 - v("slot_depth") + 0)).rotate((0, 0, 0), (1, 0, 0), ang + 0)
    core = core.cut(cutter)
    core = core.cut(cutter.rotate((0, 0, 0), (1, 0, 0), 180))
assy = core

part = Part(
    slug="liebherr-a350-flap-flex-shaft",
    name='A350 flap flex shaft (slotted-tube flexible coupling envelope)',
    catalog_id="liebherr-a350-flap-flex-shaft",
    material='Ti-6Al-4V',
    process='LPBF',
    grade="D",
    grade_reason='photos only (S1); the length and diameter are not published. A slotted hollow shaft with end drives, sized for a sensor drive, is a plausible stand-in.',
    sources=S,
    dims=d,
    plausible=['slotted-tube flexible section and its slot pattern (the Liebherr design is a printed flexible coupling; its true geometry is not public)'],
    pins_down=['Liebherr: the flex shaft transmits rotary motion to a position sensor and compensates angle and axis misalignment between the active differential gearbox and the sensor (S1)'],
    still_guessed=['length, diameters, slot or helix pattern, end-drive form'],
    min_wall=1.2,
    min_hole=5.0,
    section_axis='y',
    view=(0.4, -1, 0.5),
    role='Flexible shaft on the A350 flap system: drives a position sensor from the active differential gearbox and absorbs misalignment. Airbus approved serial AM production in 2024.',
    method='A 180 mm hollow shaft with 14 mm end drives and a 9 mm flexible section cut with alternating transverse slots (1.2 mm wide, every 4 mm) is the stand-in.',
    section_suggestion='a 100 mm flexible section on T3 (lying flat) at full size, to test the slot clearance and bending',
    print_note='At 180 mm long the whole shaft does not fit T3 (112 x 51) flat, so print it at 0.6 scale (slots 0.72 mm, near the resolution) or print the 100 mm, 9 mm-diameter flexible section only, which lies flat on T3 at full size (the 14 mm ends do not fit the 11 mm height). Upright on D40 it is 180 mm, too tall.',
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.1, angtol=0.3)
