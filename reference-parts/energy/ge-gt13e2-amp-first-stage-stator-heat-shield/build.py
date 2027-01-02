"""GE GT13E2 first-stage stator heat shield (AMP upgrade), LPBF in a nickel superalloy, 40 shields per row, in service
at Vattenfall Berlin Mitte since 2018. Reconstruction for issue 578 (grade D): the GE report gives the count per row,
the temperature and the service claims; nothing about size or shape. This is a plausible curved cooled shield
segment on a ~1.4 m casing. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Hot off the press: 3D printing pushed turbine to new highs", "GE", "2018-06-19",
           "https://www.ge.com/news/reports/hot-off-press-3d-printing-pushed-turbine-new-highs",
           "copyrighted, cited only",
           "first-stage stator heat shield of the GT13E2 for the AMP upgrade at Vattenfall Berlin Mitte; casings above "
           "1,200 C; 40 shields per row, up to 20 printed at once; printed trial parts ran three years; up to 21 MW, "
           "2.1 % efficiency, 48,000 h service interval (catalog row; page not re-read)"),
    Source("S2", "Edison literature search: industrial and power-generation gas turbines", "this repository, "
           "edison/gas-turbines-power/answer.md", "2026-12-17", "edison/gas-turbines-power/answer.md",
           "search summary (ours)", "summary"),
]
d = {
    "per_row": Dim(40, "S1 (stated): 40 shields per row", "stated", unit="count"),
    "r_in": Dim(640.0, "est.: gas-path radius of a ~180 MW E-class (GT13E2) first stage", "+-20 %"),
    "axial": Dim(95.0, "est.: shield axial length", "+-30 %"),
    "plate": Dim(4.0, "plausible: hot-face plate thickness", "+-1.5"),
    "depth": Dim(14.0, "plausible: shield radial depth incl. back cavity", "+-5"),
    "rib": Dim(1.6, "plausible: rib / side wall thickness", "+-0.6"),
    "hole": Dim(0.8, "plausible: impingement and effusion holes", "unknown"),
}
N = int(d["per_row"].value)
R = d["r_in"].value
A = d["axial"].value
tp, dep, rb, hd = d["plate"].value, d["depth"].value, d["rib"].value, d["hole"].value
sec = 360.0 / N


def sector(r1, r2, a0, a1, z0, z1):
    ring = cq.Workplane("XY").workplane(offset=z0).circle(r2).circle(r1).extrude(z1 - z0)
    big = 3 * r2
    pts = [(0, 0)] + [(big * math.cos(math.radians(a)), big * math.sin(math.radians(a))) for a in (a0, (a0 + a1) / 2, a1)]
    return ring.intersect(cq.Workplane("XY").workplane(offset=z0 - 1).polyline(pts).close().extrude(z1 - z0 + 2))


h = sec / 2
body = sector(R, R + tp, -h, h, 0, A)                                  # hot-face plate (inner radius R is the gas side)
rr = R + tp
dl = rb * 360 / (2 * math.pi * R)
box = sector(rr - 0.1, rr + dep, -h, h, 0, A)
box = box.cut(sector(rr - 0.2, rr + dep - rb, -h + dl, h - dl, rb, A - rb))                  # hollow box, open nowhere
body = body.union(box)
# hooks front and rear on the cold side
body = body.union(sector(rr + dep - 0.1, rr + dep + 7.0, -h + 0.5, h - 0.5, 4.0, 4.0 + 3.0))
body = body.union(sector(rr + dep - 0.1, rr + dep + 7.0, -h + 0.5, h - 0.5, A - 7.0, A - 4.0))
# a cross rib and an impingement baffle plate splitting the cavity
body = body.union(sector(rr - 0.1, rr + dep, -h, h, A / 2 - rb / 2, A / 2 + rb / 2))
arc = R * math.radians(sec)
tools = []
ys = [(-arc / 2 + arc * (i + 0.5) / 6) for i in range(6)]
for y in ys:
    for z in (A * 0.16, A * 0.32, A * 0.68, A * 0.84):
        # radial hole through the plate at (x = R, y), z
        tools.append(cq.Solid.makeCylinder(hd / 2, tp + 2.0, cq.Vector(R - 1.0, y, z), cq.Vector(1, 0, 0)))
for y in (ys[0], ys[1], ys[3], ys[4]):
    for z in (A * 0.25, A * 0.75):                                    # feed holes through the cover plate
        tools.append(cq.Solid.makeCylinder(1.2, rb + 2.0, cq.Vector(R + dep + tp - rb - 1.0, y + arc / 12 + 0.37, z), cq.Vector(1, 0, 0)))
for z in (A * 0.5 - 4.0, ):
    tools.append(cq.Solid.makeCylinder(1.2, dep + 1.0, cq.Vector(R + tp - 0.9, ys[2] + 3.3, z), cq.Vector(1, 0, 0)))  # cross-rib crossover
for t in tools:
    body = body.cut(cq.Workplane().add(t))
body = body.translate((-R, 0, -A / 2))

part = Part(
    slug="ge-gt13e2-amp-first-stage-stator-heat-shield",
    name="GE GT13E2 first-stage stator heat shield (AMP upgrade), LPBF nickel superalloy",
    catalog_id="ge-gt13e2-amp-first-stage-stator-heat-shield",
    material="Ni-based (alloy not stated)",
    process="LPBF",
    grade="D",
    grade_reason="GE's report states only the 40 shields per row, the 1,200 C duty and the plant results (S1); no "
                 "dimension is public. Radius, size and cooling layout are typical for an E-class first stage.",
    sources=S,
    dims=d,
    plausible=["640 mm gas-path radius, 95 mm axial length, 9 deg arc (about 100 mm)", "4 mm hot-face plate on a 14 mm "
               "deep cooled box with a cross rib and two hooks", "0.8 mm impingement and effusion holes",
               "all cooling details", "alloy (S1 says nickel superalloy only)"],
    pins_down=["first-stage stator heat shield, laser powder bed AM, nickel superalloy (S1)", "40 shields per row; up to "
               "20 printed in one build (S1)", "casing temperature above 1,200 C (S1)", "in service at Vattenfall "
               "Berlin Mitte, June 2018; up to 21 MW, 2.1 % efficiency, 48,000 h interval (S1)"],
    still_guessed=["all dimensions", "the cooling design", "attachment features", "alloy"],
    min_wall=rb, min_hole=hd, section_axis="y", section_at=None, view=(1.0, -1.1, 0.8),
    role="Heat shield on the first-stage stator ring of the GE GT13E2 (E-class) gas turbine, protecting the casing "
         "where gas temperature exceeds 1,200 C. Vattenfall's Berlin Mitte plant fitted printed shields in the AMP "
         "upgrade (up to 21 MW, 2.1 % efficiency, 48,000 h service interval); 40 shields make a row (S1).",
    method="""
1. S1 gives the function, count (40 per row, 20 per build), process and plant results; no dimensions.
2. A 9 deg (360/40) ring segment at 640 mm radius, 95 mm axial, with a 4 mm hot-face plate and a 14 mm cooled box
   (1.6 mm walls, a cross rib, a cover plate with feed holes, 0.8 mm effusion holes) and two cold-side hooks.
""",
    section_suggestion="half of the shield cut across at mid-axial (about 100 mm arc x 14 mm deep), a 11 mm-tall slab "
                       "on the T3 plate with the cavity and effusion holes",
    print_note="""
The shield (about 100 x 95 x 28 mm) is just beyond the T3 plate in one direction; print an 11 mm axial slab at full
size. The 0.8 mm holes are at FT-1's limit; the 1.6 mm walls are fine.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
