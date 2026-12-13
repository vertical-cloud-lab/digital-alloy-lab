"""A350 XWB passenger-door latch (locking) shaft (Airbus Helicopters, LPBF titanium). Reconstruction for issue 430 (grade D). Every number is a Dim with its source; run with the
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
    Source('S1', 'Airbus Helicopters to start large-scale printing of A350 XWB components (via search summaries)', 'Airbus / EOS / 3DPrint.com', '2018-09', 'https://web.archive.org/web/20260722073433/https://www.airbus.com/en/newsroom/press-releases/2018-09-airbus-helicopters-to-start-large-scale-printing-of-a350-xwb', "copyrighted, cited only", 'context and stated facts only; no image committed'),
]
d = {
    'length': Dim(150, 'est.: plausible, no published value', '+-30 %'),
    'dia': Dim(22, 'est.: plausible, no published value', '+-30 %'),
    'cam_r': Dim(20, 'est.: plausible, no published value', '+-30 %'),
    'cam_t': Dim(14, 'est.: plausible, no published value', '+-30 %'),
    'lever_len': Dim(50, 'est.: plausible, no published value', '+-30 %'),
    'lever_t': Dim(12, 'est.: plausible, no published value', '+-30 %'),
    'bore': Dim(10, 'est.: plausible, no published value', '+-40 %'),
    'pin_dia': Dim(6, 'est.: plausible, no published value', '+-40 %'),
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


Ln, dd = v("length"), v("dia")
sh = cq.Workplane("YZ").circle(dd / 2).extrude(Ln)
for x0 in (30, 100):
    sh = sh.union(cq.Workplane("YZ").workplane(offset=x0).ellipse(v("cam_r"), v("cam_r") * 0.7).extrude(v("cam_t")))
lev = (cq.Workplane("XY").box(v("lever_t"), v("lever_len"), dd * 0.7, centered=(True, False, True)).translate((Ln - 12, 0, 0)))
lev = lev.edges("|X").fillet(5)
lev = lev.cut(cq.Workplane("YZ").workplane(offset=Ln - 30).center(v("lever_len") - 8, 0).circle(v("pin_dia") / 2).extrude(40))
sh = sh.union(lev)
sh = sh.cut(cq.Workplane("YZ").circle(v("bore") / 2).extrude(Ln))
for x in (6, 22, 75):
    sh = sh.cut(cq.Workplane("XZ").center(x, 0).circle(2.5).extrude(20, both=True))
assy = sh

part = Part(
    slug="a350-door-latch-shaft-airbus-helicopters",
    name='A350 XWB door latch locking shaft (shaft with cams and lever, envelope)',
    catalog_id="a350-door-latch-shaft-airbus-helicopters",
    material='Ti-6Al-4V',
    process='LPBF',
    grade="D",
    grade_reason='photos only (S1); no dimensions. A shaft with two cam lobes, a lever and a hollow core is a plausible latch-shaft form.',
    sources=S,
    dims=d,
    plausible=['hollow core, cam lobes, lever and cross holes (shape from the type of mechanism, not from the photo)'],
    pins_down=['Airbus Helicopters (Donauworth) announced in 2018 it would print the A350 XWB passenger-door locking shaft in titanium on EOS LPBF machines, about 3 years of development and qualification'],
    still_guessed=['all dimensions and the hollow core'],
    min_wall=4.0,
    min_hole=5.0,
    section_axis='y',
    view=(0.5, -1, 0.6),
    role='Locking shaft in the A350 XWB passenger-door latch mechanism; Airbus Helicopters prints it in titanium in series.',
    method='A 150 mm hollow shaft (22 mm OD, 10 mm bore) with two elliptical cam lobes, a lever with a pin hole and three cross holes stands in for the shaft, which was designed to print without supports.',
    section_suggestion='the 12 x 50 mm pinned lever with its pin hole and fillets, at full size on T3',
    print_note='The shaft is 150 x 70 x 28 mm with its lever, so the whole part goes on T3 at 0.39 scale (the 10 mm bore becomes 3.9 mm; cross holes 2 mm). A 40 mm length with one cam lobe (22 mm shaft, 28 mm lobe) is 28 mm tall, so even that needs 0.39 scale; the plain hollow shaft section (22 mm OD) on its side is also taller than 11 mm. Best full-size test: the lever (12 x 50 x 15 mm) on T3. Titanium is not an FT-1 alloy yet.',
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.1, angtol=0.3)
