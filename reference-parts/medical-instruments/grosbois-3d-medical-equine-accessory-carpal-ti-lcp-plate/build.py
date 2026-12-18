"""Printed titanium 6-hole 3.5 mm locking-compression-type plate for equine accessory carpal bone fractures (Clinique
Equine de Grosbois, printed by 3D Medical). Reconstruction for digital-alloy-lab issue 580. Stated: six holes for
3.5 mm screws and a companion 4.7 mm headless compression screw; plate size, thickness and curvature are taken from the
class of 3.5 mm LCP plates, so they are estimated (grade D). Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D-printed 3.5 mm LCP titanium plate for accessory carpal bone fracture repair in horses (congress abstract)", "Vet Comp Orthop Traumatol 36(05):A1-A27 abstract supplement (Campos A, Rossignol F)", "2023-09", "https://doi.org/10.1055/s-0043-1775624", "copyrighted", "abstract only; quotes: a novel 3D-printed 6-hole 3.5 mm LCP titanium plate / 4.7 mm conical headless compression screw"),
    Source("S2", "Neck generation innovation: how metal 3D-printed implants are helping injured racehorses", "GE Additive",
           "2021-11", "https://web.archive.org/web/20231207165232/https://www.ge.com/additive/ja/node/1171", "copyrighted",
           "archived copy (2023-12-07; the ge.com page now returns 404), read in full: a company story on 3D Medical's "
           "equine neck implants, not this plate; photo caption: 3D-printed neck implants manufactured by 3D Medical in "
           "titanium alloy on GE Additive Mlab machines"),
]
d = {
    "n_holes": Dim(6, "S1 (stated): six screw holes", "exact", unit="count"),
    "screw_d": Dim(3.5, "S1 (stated): 3.5 mm screws", "exact"),
    "pitch": Dim(11.0, "est.: hole pitch; a standard 3.5 mm LCP is 13 mm, shortened here for a small bone", "+-2 mm"),
    "w": Dim(11.0, "est.: plate width; standard 3.5 mm LCP is about 10-11 mm", "+-1 mm"),
    "t": Dim(3.5, "est.: plate thickness; standard 3.5 mm LCP is about 3.3-4 mm", "+-0.5 mm"),
    "Rb": Dim(120.0, "est.: longitudinal radius of curvature, bent to the caudal accessory carpal surface", "+-50 %"),
    "hole_d": Dim(3.6, "est.: 3.5 mm threaded locking hole drawn as a plain 3.6 mm hole with a cone seat", "+-0.2 mm"),
    "slot_ext": Dim(2.5, "est.: elongation of each combination hole's compression half", "+-1 mm"),
    "hs_d": Dim(4.7, "S1 (stated): headless compression screw diameter (companion part, not in this model)", "exact"),
}
v = lambda k: float(d[k].value)
n, p, W, t, Rb = int(v("n_holes")), v("pitch"), v("w"), v("t"), v("Rb")
L = n * p + 8
hd, ext = v("hole_d"), v("slot_ext")
# x along the plate, y width, z up (outer face up); bent about the y axis, plate convex up
outer = cq.Workplane("XZ").circle(Rb).extrude(W / 2, both=True).translate((0, 0, -Rb + t))
inner = cq.Workplane("XZ").circle(Rb - t).extrude(W / 2 + 1, both=True).translate((0, 0, -Rb + t))
box = cq.Workplane("XY").box(L, W, 2 * t + 2 * Rb * (1 - math.cos(L / 2 / Rb)) + 4).translate((0, 0, 0))
plate = outer.cut(inner).intersect(box)
cut = []
for i in range(n):
    x0 = -((n - 1) / 2) * p + i * p
    for dx in (0.0, ext):  # combination hole = two overlapping circles
        xx = x0 + dx - ext / 2
        a = xx / Rb
        pos = cq.Vector(xx, 0, (-Rb + t) + Rb * math.cos(a))
        axis = cq.Vector(-math.sin(a), 0, -math.cos(a))  # toward the bend center
        start = pos - axis * 3
        cut.append(cq.Solid.makeCylinder(hd / 2, 8, start, axis))
        cut.append(cq.Solid.makeCone(hd / 2 + 1.2, hd / 2, 1.2, pos, axis))  # cone seat for the locking head
for c in cut:
    plate = plate.cut(cq.Workplane("XY").add(c))
shape = cq.Workplane("XY").add(plate.val())

part = Part(
    slug="grosbois-3d-medical-equine-accessory-carpal-ti-lcp-plate",
    name="Printed titanium 6-hole 3.5 mm LCP-type plate, equine accessory carpal bone (Grosbois / 3D Medical)",
    catalog_id="grosbois-3d-medical-equine-accessory-carpal-ti-lcp-plate", material="titanium (grade not stated; drawn as Ti-6Al-4V)",
    process="metal 3D printing (process not named)", grade="D",
    grade_reason="stated: six holes, 3.5 mm screws, LCP type, 4.7 mm headless screw as companion (S1). Length, width, "
                 "thickness and curvature are from the class of 3.5 mm LCP plates, not from the printed part.",
    sources=S, dims=d,
    plausible=["11 mm pitch, 11 mm width and 3.5 mm thickness from the standard 3.5 LCP class",
               "a single gentle longitudinal curvature (R 120 mm)", "combination holes as two overlapping 3.6 mm holes"],
    pins_down=["six holes for 3.5 mm screws; plate used with a 4.7 mm headless compression screw (S1)"],
    still_guessed=["length", "width", "thickness", "curvature", "hole geometry and threads"],
    min_wall=(W - hd) / 2, min_hole=hd, section_axis="y", view=(1, -1.3, 1.0),
    role="Fixes a displaced fracture of a horse's accessory carpal bone, a bone that takes tension from the flexor "
         "tendons at the back of the knee, together with a headless compression screw (S1).",
    method="""
1. S1 states six holes for 3.5 mm screws. The rest follows a standard 3.5 mm locking compression plate: 11 mm wide,
   3.5 mm thick, with a combination hole at each position (two overlapping 3.6 mm holes 2.5 mm apart).
2. The plate is bent about its width axis with a 120 mm radius, and each hole is drilled normal to the surface.
""",
    section_suggestion="the whole plate at full size",
    print_note="""
About 74 x 11 mm and slightly curved, so it fits FT-1 on the T3 plate when printed flat (or lying on its edge). The
3.6 mm holes are above the 0.8 mm line.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.03, angtol=0.1)
