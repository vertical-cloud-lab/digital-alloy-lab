"""Titanium beak (jaw) prosthesis for the loggerhead sea turtle Akut-3 (BTech Innovation with the Pamukkale University
sea turtle center). Reconstruction for digital-alloy-lab issue 580: an upper-beak shell with a hooked tip and a rear
flange with 18 bolt holes. The 18 bolts are the only reported number; the size is estimated from a 45 kg loggerhead
(grade D). Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Robo-turtle receives species' first 3D printed jaw implant", "3D Printing Industry", "2015-05-14", "https://3dprintingindustry.com/news/robo-turtle-receives-species-1st-3d-printed-jaw-implant-49051/", "copyrighted", "text; quotes: the 45-kg turtle / medical-grade titanium"),
    Source("S2", "Injured sea turtle gets his bite back", "NBC News", "2015-05", "https://www.nbcnews.com/tech/innovation/injured-sea-turtle-gets-his-bite-back-3-d-printed-n362251", "copyrighted", "read in full on 2026-12-18: CT scans of the skull, a custom-fitted titanium jaw and beak (quote: printed a custom-fitted jaw and beak out of titanium). The 18-bolt count is not in it: it came from a search snippet across other 2015 coverage"),
    Source("S3", "3-D Printer Used To Create Titanium Turtle Jaw", "Scuba Diving", "2015-09-16",
           "https://www.scubadiving.com/3-d-printer-used-to-create-titanium-turtle-jaw", "copyrighted",
           "read on 2026-12-18 in the Wayback copy of 2025-08-21: a series of 18 titanium bolts fixes the "
           "prosthesis to the remaining jaw bone; two-and-a-half hour surgery"),
]
d = {
    "len": Dim(55.0, "est.: beak length of a 45 kg loggerhead (head about 100 mm wide)", "+-25 %"),
    "wid": Dim(80.0, "est.: beak width at the base", "+-25 %"),
    "height": Dim(32.0, "est.: beak height", "+-25 %"),
    "wall": Dim(3.0, "est.: shell wall", "+-1 mm"),
    "n_bolts": Dim(18, "S3 (stated): a series of 18 titanium bolts connects the prosthesis to the remaining bone", "exact", unit="count"),
    "bolt_hole": Dim(3.0, "est.: bolt hole diameter", "+-0.8 mm"),
    "flange_t": Dim(5.0, "est.: rear flange thickness", "+-1.5 mm"),
}
v = lambda k: float(d[k].value)
a, b, c, w = v("len"), v("wid") / 2, v("height"), v("wall")
# x forward (tip at +x), y across, z up. Upper beak = half spheroid, open below and behind
def spheroid(ra, rb, rc):
    sp = cq.Workplane("XY").sphere(1.0)
    m = cq.Matrix([[ra, 0, 0, 0], [0, rb, 0, 0], [0, 0, rc, 0]])
    return cq.Workplane("XY").add(sp.val().transformGeometry(m))

outer = spheroid(a, b, c)
inner = spheroid(a - w, b - w, c - w)
half = cq.Workplane("XY").box(2 * a + 10, 2 * b + 10, c + 10).translate((a / 2 + 0.0, 0, (c + 10) / 2))
back = cq.Workplane("XY").box(a + 10, 2 * b + 10, c + 10).translate(((a + 10) / 2, 0, (c + 10) / 2))
shell = outer.cut(inner).intersect(half).intersect(back)
# hooked tip: a downward cone-like prong at the front
hook = cq.Workplane("XY").add(cq.Solid.makeCone(7.0, 2.0, 12.0, cq.Vector(a - 2.0, 0, 3.0), cq.Vector(0.2, 0, -1)))
# rear flange: half-elliptic ring 5 mm thick behind x = 0 with the bolt holes
ft = v("flange_t")
fl_out = cq.Workplane("YZ").ellipse(b + 6, c + 6).extrude(-ft)
fl_in = cq.Workplane("YZ").ellipse(b - w - 1, c - w - 1).extrude(-ft)
flange = fl_out.cut(fl_in).intersect(cq.Workplane("XY").box(ft * 2 + 1, 2 * b + 30, c + 20).translate((-ft / 2, 0, (c + 20) / 2)))
body = shell.union(flange).union(hook)
n = int(v("n_bolts"))
rm = (b - w / 2 + b + 6) / 2
cut = []
for i in range(n):
    ang = math.pi * (i + 0.5) / n  # 0..180 degrees over the upper half
    cut.append(cq.Solid.makeCylinder(v("bolt_hole") / 2, ft + 4,
               cq.Vector(-ft - 2, rm * math.cos(ang), (c + 3) / (b + 3) * rm * math.sin(ang)), cq.Vector(1, 0, 0)))
for cc in cut:
    body = body.cut(cq.Workplane("XY").add(cc))
shape = cq.Workplane("XY").add(body.val())

part = Part(
    slug="btech-innovation-akut3-loggerhead-titanium-jaw",
    name="3D-printed titanium beak prosthesis, loggerhead sea turtle Akut-3 (BTech Innovation; typical 45 kg turtle)",
    catalog_id="btech-innovation-akut3-loggerhead-titanium-jaw", material="titanium (grade not stated; drawn as Ti-6Al-4V)",
    process="metal 3D printing (process not named)", grade="D",
    grade_reason="stated: medical-grade titanium, 18 bolts (S3), CT-based design, 45 kg turtle (S1). No dimension "
                 "was published; beak size, wall and flange are estimated, and the real implant replaces both jaws.",
    sources=S, dims=d,
    plausible=["a half-spheroid shell with a hooked tip standing in for the upper beak (the real implant also has a "
               "lower jaw)", "a rear half-ring flange carrying the 18 bolt holes",
               "3 mm shell, 55 x 80 x 32 mm size"],
    pins_down=["titanium; fixed to the remaining jaw bone with 18 bolts (S3)"],
    still_guessed=["size", "wall", "bolt position and diameter", "tip shape", "lower jaw"],
    min_wall=w, min_hole=v("bolt_hole"), section_axis="y", section_at=0.4, view=(1.2, 1.2, 0.7),
    role="Replaces the beak a loggerhead lost to a boat propeller so it can bite and feed itself again; it bolts to the "
         "remaining jaw bone and moves with the skull (S1).",
    method="""
1. S3 gives the fixation (18 titanium bolts) and S1 the material and the turtle's mass (45 kg); a loggerhead of that size has
   a head about 100 mm wide, so a 55 x 80 x 32 mm upper beak is drawn.
2. The beak is a 3 mm half-spheroid shell with a 12 mm hooked tip and a 5 mm half-ring flange at the rear holding 18 holes
   of 3 mm.
""",
    section_suggestion="the whole beak at full size",
    print_note="""
About 65 x 92 x 47 mm; it does not fit FT-1 at full size (print at 0.32x on the D40 plate, or a
half beak). The 3 mm wall and 3 mm holes are above the 0.40 and 0.8 mm lines. Print open side down on supports.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.03, angtol=0.1)
