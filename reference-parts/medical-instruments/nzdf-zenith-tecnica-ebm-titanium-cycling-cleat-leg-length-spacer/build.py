"""Titanium cycling cleat leg-length spacer (NZDF engineers, printed by Zenith Tecnica in EBM titanium).
Reconstruction for digital-alloy-lab issue 580. Only a press article was read (about one inch of lift, about 45 g, no
drawing), so this is a typical hollow cleat-footprint block. Grade D.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source('S1', 'Small step, big impact: 3D-printed part helps military vet compete',
           'GE Reports', '2020-11-10',
           'https://www.ge.com/news/reports/small-step-big-impact-3d-printed-part-helps-military-vet-compete', 'copyrighted',
           'part description, process, maker, mass, outcome; photos; the leg-length difference of about an inch sets the 25.4 mm height; the 45 g mass is a check'),
]
d = {
    "height": Dim(25.4, "S1 (stated): compensates a leg-length difference of nearly an inch; the height is taken as "
                        "that difference", "+-6 mm"),
    "len": Dim(70.0, "est.: typical road-cleat footprint length", "+-10 mm"),
    "wid": Dim(50.0, "est.: typical road-cleat footprint width", "+-10 mm"),
    "plate_t": Dim(1.5, "est.: top plate under the cleat, thin so the part comes near the stated 45 g", "+-0.5 mm"),
    "rim_w": Dim(5.0, "est.: width of the bottom rim on the pedal (the bottom is otherwise open)", "+-2 mm"),
    "wall_t": Dim(1.2, "est.: side wall thickness, thin for the same reason", "+-0.4 mm"),
    "bolt_d": Dim(5.3, "est.: M5 clearance for the cleat bolts", "+-0.3 mm"),
    "boss_d": Dim(8.0, "est.: tube around each bolt hole, from the top plate down to the pedal", "+-2 mm"),
    "pitch_x": Dim(28.0, "est.: the three bolt holes form a triangle: two rear holes 28 mm apart across the width; "
                         "Look-style road pattern, spacing from memory, not a drawing", "+-6 mm"),
    "pitch_y": Dim(24.0, "est.: the front hole sits 24 mm ahead of the rear pair on the centerline", "+-6 mm"),
    "mass": Dim(45.0, "S1 (stated): the spacer weighs about one-tenth of a pound (the earlier body-filler one about "
                      "half a pound); used as a check on the estimated walls", "+-10 g", unit="g"),
}
v = lambda k: float(d[k].value)

Lx, Wy, H, pt, wt, rw = v("len"), v("wid"), v("height"), v("plate_t"), v("wall_t"), v("rim_w")
# a shell: 1.5 mm top plate, 1.2 mm side walls with windows, a 5 mm rim at the bottom (open in the middle) and three
# bolt tubes from the top plate down to the pedal. Walls and plate are thin so the model comes near the stated 45 g.
body = cq.Workplane("XY").box(Lx, Wy, H, centered=(True, True, False))
body = body.cut(cq.Workplane("XY").box(Lx - 2 * wt, Wy - 2 * wt, H - pt - pt, centered=(True, True, False))
                .translate((0, 0, pt)))
body = body.cut(cq.Workplane("XY").box(Lx - 2 * rw, Wy - 2 * rw, pt + 0.2, centered=(True, True, False))
                .translate((0, 0, -0.1)))
holes = [(-12.0, -v("pitch_x") / 2), (-12.0, v("pitch_x") / 2), (-12.0 + v("pitch_y"), 0.0)]
for (hx, hy) in holes:
    body = body.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(v("boss_d") / 2, H - pt + 0.4,
                                                                   cq.Vector(hx, hy, 0.0))))
for (hx, hy) in holes:
    body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(v("bolt_d") / 2, H + 2, cq.Vector(hx, hy, -1.0))))
# lightening windows through the long walls and the end walls
wh = H - 2 * pt - 6.0
for sgn in (1, -1):
    body = body.cut(cq.Workplane("XY").box(50.0, wt + 1.0, wh, centered=(True, True, False))
                    .translate((0, sgn * (Wy / 2 - wt / 2), pt + 3.0)))
    body = body.cut(cq.Workplane("XY").box(wt + 1.0, 30.0, wh, centered=(True, True, False))
                    .translate((sgn * (Lx / 2 - wt / 2), 0, pt + 3.0)))
shape = body
assert len(shape.solids().vals()) == 1, len(shape.solids().vals())
mass_g = shape.val().Volume() * 4.43e-3
print(f"model mass {mass_g:.0f} g in Ti-6Al-4V (stated about 45 g)")

part = Part(
    slug="nzdf-zenith-tecnica-ebm-titanium-cycling-cleat-leg-length-spacer",
    name="EBM titanium cycling cleat leg-length spacer (NZDF engineers / Zenith Tecnica)",
    catalog_id="nzdf-zenith-tecnica-ebm-titanium-cycling-cleat-leg-length-spacer", material="Ti-6Al-4V",
    process="EBM",
    grade="D",
    grade_reason="S1 states: a slim EBM titanium spacer on the pedal, against the shoe's cleat, made to close a "
                 "leg-length difference of nearly an inch, weighing about 0.1 lb (45 g), with no drawing or "
                 "dimensions. The 25.4 mm height comes from that difference; the footprint (70 x 50 mm), walls, bolt "
                 "pattern and windows are estimates for a typical three-bolt road cleat, thinned until the model "
                 "weighs about what S1 states: D. The alloy grade is not stated (Ti-6Al-4V is an estimate).",
    sources=S, dims=d,
    plausible=["a 70 x 50 x 25.4 mm shell: a 1.5 mm top plate, 1.2 mm side walls and a 5 mm bottom rim, open "
               "underneath", "a three-hole bolt triangle (an estimate, Look-style) with tubes from the top plate to "
               "the pedal", "rectangular lightening windows in the sides"],
    pins_down=["a slim EBM titanium spacer on the pedal, against the cleat (S1)",
               "a height of about one inch from the stated leg-length difference (S1)", "a mass of about 45 g (S1)"],
    still_guessed=["the footprint, wall and plate thicknesses", "the real bolt pattern and any pedal-side recess",
                   "the alloy grade and the lightening topology"],
    min_wall=wt, min_hole=v("bolt_d"), section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.8),
    role="Raises the foot of the shorter leg on the pedal, between the shoe cleat and the pedal, so the rider keeps a "
         "steady pedaling rhythm with less pain (S1).",
    method="""
1. S1 gives the purpose, the process, a leg-length difference of nearly an inch and a mass of about 0.1 lb (45 g).
   Nothing else.
2. The body is a 70 x 50 x 25.4 mm shell: a 1.5 mm top plate, 1.2 mm side walls and a 5 mm rim on the pedal, open
   in the middle underneath.
3. Three 8 mm tubes run from the top plate to the pedal around the 5.3 mm bolt holes (a triangle: two holes 28 mm
   apart, one 24 mm ahead on the centerline; est.). Windows 50 mm long cut through the long walls and 30 mm wide
   through the ends.
4. The walls were thinned until the model weighs about 53 g in Ti-6Al-4V, near the stated 45 g.
""",
    section_suggestion="a 1:2 scale copy (35 x 25 x 12.7 mm) on the T3 plate, or a 10 mm-tall slice of the body at full size",
    print_note="""
The spacer is 70 x 50 mm in plan and 25.4 mm tall: it does not fit the D40 plate at full size and is taller than T3's
11 mm builds, so print at 1:2 on D40 or print a 10 mm-tall slice of the body. At full size the 1.2 mm walls and the
5.3 mm holes are well above FT-1's limits. The model weighs about 53 g in Ti-6Al-4V, near the 45 g S1 states, so its
wall and plate thicknesses are about right for its footprint.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
