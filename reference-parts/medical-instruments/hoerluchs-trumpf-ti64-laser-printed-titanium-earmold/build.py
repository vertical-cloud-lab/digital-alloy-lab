"""Custom titanium canal earmold or CIC shell (Hoerluchs, TRUMPF TruPrint 1000, Ti-6Al-4V). Reconstruction for
digital-alloy-lab issue 580 (medical instruments). Makers state a 0.4 to 0.5 mm wall; each earmold is patient-specific,
so the outline is a generic canal earmold. Grade D.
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
    Source('S1', 'Titanium earmoulds',
           'Hörluchs (maker page)', '2026',
           'https://hoerluchs.com/en/?p=24184', 'copyrighted',
           'product lines, in-house 3D laser production, wall thickness, ISO 13485, lead time; 0.4 and 0.5 mm wall values used'),
    Source('S2', 'Titan-Otoplastiken (product flyer)',
           'Hörluchs, distributed via EUHA', '2021',
           'https://www.euha.org/content/uploads/2022/03/horlichs-titan-otoplastiken.pdf?x72458', 'copyrighted',
           'wall thickness, in-house titanium line, CIC shells for Signia Active Pro, titanium ITE power shells, Smart Socket'),
    Source('S3', 'Custom earmoulds (example part)',
           'TRUMPF', '',
           'https://www.trumpf.com/en_GB/solutions/example-parts/custom-earmoulds/', 'copyrighted',
           'read on 2026-12-18 in the Wayback copy of 2025-09-07 (the live page blocks the runner): Ti6Al4V, created by '
           'Hörluchs, TruPrint 1000, printed walls half as thick as plastic earmolds'),
]
d = {
    "wall": Dim(0.45, "S1, S2 (stated): walls of 0.4 mm (CIC shells) to 0.5 mm (generally); 0.45 mm used", "+-0.05 mm"),
    "len": Dim(20.0, "est.: canal plus concha length of a typical canal earmold", "+-8 mm"),
    "bore": Dim(1.5, "est.: sound bore", "+-0.5 mm"),
    "tip_a": Dim(3.0, "est.: canal tip semi-axis, long (a 6 x 5 mm second-bend section of a typical adult canal)",
                 "+-0.6 mm"),
    "tip_b": Dim(2.5, "est.: canal tip semi-axis, short", "+-0.5 mm"),
    "mid_a": Dim(4.0, "est.: semi-axis at the canal's first bend (8 x 6 mm)", "+-0.8 mm"),
    "mid_b": Dim(3.0, "est.: semi-axis at the first bend, short", "+-0.6 mm"),
    "bowl_a": Dim(7.0, "est.: semi-axis of the concha bowl (14 x 10 mm)", "+-2 mm"),
    "bowl_b": Dim(5.0, "est.: semi-axis of the concha bowl, short", "+-1.5 mm"),
}
v = lambda k: float(d[k].value)

w = v("wall")
# stations: (z, axis x-shift, semi-axis a (along Y), semi-axis b (along X))
st = [(0.0, 0.0, v("tip_a"), v("tip_b")),
      (0.5, 0.05, v("tip_a") + 0.05, v("tip_b") + 0.04),
      (7.0, 1.0, v("mid_a"), v("mid_b")),
      (13.0, 2.5, 0.5 * (v("mid_a") + v("bowl_a")), 0.5 * (v("mid_b") + v("bowl_b"))),
      (17.0, 3.5, v("bowl_a"), v("bowl_b")),
      (20.0, 3.8, v("bowl_a") - 0.8, v("bowl_b") - 0.6),
      (21.0, 3.9, v("bowl_a") - 0.9, v("bowl_b") - 0.7)]


# coarse stations, then densified by linear interpolation (and smoothed) so the loft cannot overshoot
import numpy as np
zs0 = [s_[0] for s_ in st]
zs = [0.0, 0.5, 2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 21.0]
cols = [np.interp(zs, zs0, [s_[i] for s_ in st]) for i in (1, 2, 3)]
st = [(z, float(cols[0][i]), float(cols[1][i]), float(cols[2][i])) for i, z in enumerate(zs)]


def section(z, x, a, b, k, slope):
    n = cq.Vector(slope, 0, 1).normalized()
    return cq.Wire.makeEllipse(a - k, b - k, cq.Vector(x, 0, z), n, cq.Vector(0, 1, 0))


def slopes(S):
    out = []
    for i in range(len(S)):
        j0, j1 = max(i - 1, 0), min(i + 1, len(S) - 1)
        out.append(-(S[j1][1] - S[j0][1]) / (S[j1][0] - S[j0][0]))  # tilt keeps the section normal to the axis
    return out


sl = slopes(st)
# the same stations build both lofts (so the spline cannot overshoot differently); the outer is trimmed at z = 20 and
# the cavity starts at z = 0.5 (a 0.5 mm closed tip) and runs out through the open concha end
outer = cq.Workplane("XY").add(cq.Solid.makeLoft([section(z, x, a, b, 0.0, -s) for (z, x, a, b), s in zip(st, sl)]))
outer = outer.intersect(cq.Workplane("XY").box(40, 40, 20.0, centered=(True, True, False)).translate((0, 0, 0.0)))
inner = cq.Workplane("XY").add(cq.Solid.makeLoft([section(z, x, a, b, w, -s) for (z, x, a, b), s in list(zip(st, sl))[1:]]))
body = outer.cut(inner)
bore = cq.Workplane("XY").add(cq.Solid.makeCylinder(v("bore") / 2, 3.0, cq.Vector(0, 0, -1.0), cq.Vector(0, 0, 1)))
body = body.cut(bore)
shape = body
assert len(shape.solids().vals()) == 1, len(shape.solids().vals())

part = Part(
    slug="hoerluchs-trumpf-ti64-laser-printed-titanium-earmold",
    name="Custom titanium canal earmold / CIC shell, 0.45 mm wall (Hoerluchs, Ti-6Al-4V)",
    catalog_id="hoerluchs-trumpf-ti64-laser-printed-titanium-earmold", material="Ti-6Al-4V",
    process="LPBF",
    grade="D",
    grade_reason="S1 and S2 state wall thicknesses of 0.4 to 0.5 mm, S3 says Ti-6Al-4V on a TRUMPF "
                 "TruPrint 1000; every earmold is patient-specific. The outline here is a typical adult canal earmold "
                 "(about 20 mm long) with a 0.45 mm wall, a 1.5 mm sound bore and an open concha end, all estimates: D.",
    sources=S, dims=d,
    plausible=["a bent, tapering canal with elliptical sections, widening into a concha bowl",
               "a closed canal tip with a 1.5 mm sound bore", "an open large end where the receiver or tubing enters"],
    pins_down=["wall thickness 0.4 to 0.5 mm in titanium (S1, S2)", "Ti-6Al-4V on a TruPrint 1000 (S3)"],
    still_guessed=["every outer dimension, as each earmold is made from the patient's ear scan",
                   "the bore size and any vent or tubing socket"],
    min_wall=w, min_hole=v("bore"), section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.6),
    role="Seals and holds a hearing-aid receiver or sound tube in the ear canal; the 0.4 to 0.5 mm titanium wall leaves "
         "more room for the receiver than a resin earmold (S1, S2).",
    method="""
1. S1 and S2 give the wall (0.4 to 0.5 mm), S3 the alloy; the shape of a real earmold comes from each ear scan.
2. A generic canal is lofted through elliptical sections (five stations, densified to 13) along a gently bent axis (6 x 5 mm tip, 8 x 6 mm first
   bend, widening to a 14 x 10 mm concha bowl at 17 mm, 20 mm long).
3. The cavity is a second loft of the same sections 0.45 mm smaller, which leaves the large end open; a 1.5 mm bore
   goes through the closed tip.
""",
    section_suggestion="the whole earmold, about 11 x 14 x 20 mm, at full size on the D25 sleeve",
    print_note="""
A 0.45 mm wall is just above FT-1's near-resolution limit of 0.40 mm and the 1.5 mm bore is above the 0.8 mm
hole limit, so this is a good thin-wall test. Print with the open end up (tip down) so the hollow needs no
supports; the cavity must be cleared of powder through the open end.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
