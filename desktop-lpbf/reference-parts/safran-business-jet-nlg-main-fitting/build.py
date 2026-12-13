"""Business-jet nose-landing-gear main fitting (Safran Landing Systems with SLM Solutions, titanium LPBF). Reconstruction for issue 430 (grade D). Every number is a Dim with its source; run with the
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
    Source('S1', 'Safran 3D prints a titanium nose landing gear component for a business jet', '3Dnatives', '2021-04-07', 'https://www.3dnatives.com/en/safran-3d-prints-a-titanium-nose-landing-gear-component-070420216/amp/', "copyrighted, cited only", 'context and stated facts only; no image committed'),
]
d = {
    'env_x': Dim(455, 'S1 (stated, 455 mm)', '+-1 mm'),
    'env_y': Dim(295, 'S1 (stated, 295 mm)', '+-1 mm'),
    'env_z': Dim(805, 'S1 (stated, 805 mm)', '+-1 mm'),
    'tube_od': Dim(190, 'est.: plausible, no published value', '+-20 %'),
    'tube_wall': Dim(9, 'est.: plausible, no published value', '+-50 %'),
    'trunnion_od': Dim(90, 'est.: plausible, no published value', '+-25 %'),
    'trunnion_wall': Dim(8, 'est.: plausible, no published value', '+-50 %'),
    'trunnion_z': Dim(560, 'est.: plausible, no published value', '+-15 %'),
    'lug_t': Dim(24, 'est.: plausible, no published value', '+-40 %'),
    'lug_gap': Dim(50, 'est.: plausible, no published value', '+-40 %'),
    'lug_od': Dim(80, 'est.: plausible, no published value', '+-30 %'),
    'lug_bore': Dim(36, 'est.: plausible, no published value', '+-40 %'),
    'web_t': Dim(10, 'est.: plausible, no published value', '+-50 %'),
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


X, Y, Z = v("env_x"), v("env_y"), v("env_z")
R, w = v("tube_od") / 2, v("tube_wall")
# main tube along Z, y centered so its front is at y = 0
yc = R
tube = cq.Workplane("XY").center(0, yc).circle(R).extrude(Z)
tube = tube.cut(cq.Workplane("XY").workplane(offset=w).center(0, yc).circle(R - w).extrude(Z - 2 * w + 0.01))
# trunnion cross tube along X, spanning the full width, at z = trunnion_z
tr, tw, tz = v("trunnion_od") / 2, v("trunnion_wall"), v("trunnion_z")
trun = cq.Workplane("YZ").workplane(offset=-X / 2).center(yc, tz).circle(tr).extrude(X)
body = tube.union(trun)
# hollow the trunnion arms outside the main tube
for s in (-1, 1):
    x0 = s * (R - 2) if s > 0 else -X / 2 - 1
    L = X / 2 - R + 3
    arm = cq.Workplane("YZ").workplane(offset=(R - 2) if s > 0 else -X / 2 - 1).center(yc, tz).circle(tr - tw).extrude(L)
    body = body.cut(arm)
# rear actuator lug pair, reaching to y = env_y, at upper tube
lt, gap = v("lug_t"), v("lug_gap")
lz = Z - 130
for s in (-1, 1):
    x = s * (gap / 2 + lt / 2)
    plate = (cq.Workplane("YZ").workplane(offset=x - lt / 2).polyline([(yc + R - 20, lz - 70), (Y - v("lug_od") / 2, lz - 40), (Y - v("lug_od") / 2, lz + 40), (yc + R - 20, lz + 70)]).close().extrude(lt))
    plate = plate.union(cq.Workplane("YZ").workplane(offset=x - lt / 2).center(Y - v("lug_od") / 2, lz).circle(v("lug_od") / 2).extrude(lt))
    plate = plate.cut(cq.Workplane("YZ").workplane(offset=x - lt / 2 - 1).center(Y - v("lug_od") / 2, lz).circle(v("lug_bore") / 2).extrude(lt + 2))
    body = body.union(plate)
# top cap lug (shock strut attachment) and the lower fork bosses
for zz in (Z - 40,):
    body = body.union(cq.Workplane("XY").workplane(offset=Z - 20).center(0, yc).circle(R).extrude(20))
# gusset webs between tube and trunnion arms (hollow-friendly, 10 mm)
for s in (-1, 1):
    web = (cq.Workplane("XZ").polyline([(s * R, tz - 80), (s * (X / 2 - 60), tz - tr), (s * R, tz - tr)]).close().extrude(-v("web_t")).translate((0, yc - v("web_t") / 2 - 0, 0)))
    body = body.union(web)
assy = body

part = Part(
    slug="safran-business-jet-nlg-main-fitting",
    name='Business-jet nose landing gear main fitting (455 x 295 x 805 mm envelope, hollow tube with trunnions and lugs)',
    catalog_id="safran-business-jet-nlg-main-fitting",
    material='Ti-6Al-4V',
    process='LPBF',
    grade="D",
    grade_reason='S1 states the overall bounding box 455 x 295 x 805 mm; the internal form is a plausible hollow tubular fitting with trunnion arms and lugs, redesigned (15 % lighter than the forged aluminum part) by Safran.',
    sources=S,
    dims=d,
    plausible=['tube diameter and wall, trunnion size and position, lug pair, webs: all drawn from the stated envelope and the function of a nose gear main fitting'],
    pins_down=['overall envelope 455 x 295 x 805 mm (S1); built on an SLM Solutions SLM 800 (S1); about 15 % lighter than the forged part and printed in a few days against months for a forging'],
    still_guessed=['wall thicknesses, the lug and trunnion layout, internal bores, ribbing'],
    min_wall=8.0,
    min_hole=36.0,
    section_axis='y',
    view=(1.1, -1.0, 0.5),
    role="Main structural fitting of a business jet's nose landing gear: carries wheel loads into the airframe and retracts after takeoff; a test article printed in 2021 on an SLM 800.",
    method='Only the bounding box (455 x 295 x 805 mm) is stated. A hollow 190 mm tube (the strut housing), a 455 mm trunnion cross tube at 560 mm height, a rear pair of actuator lugs reaching the stated 295 mm depth, a top cap and gusset webs are drawn to reproduce the envelope exactly.',
    section_suggestion='a 100 x 50 mm, 11 mm-high window of the 9 mm tube wall with a gusset web, at full size on T3, to test large-diameter thin-wall build',
    print_note='At 805 mm tall the fitting needs about 0.04 scale on D40, too small for 9 mm walls. The useful FT-1 print is a window of the main tube wall, a trunnion arm segment (90 mm OD, 8 mm wall), or a lug pair (24 mm leaves, 36 mm bore) at full size on T3, to test wall and large-bore behavior in titanium. Titanium is not an FT-1 alloy yet.',
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.5, angtol=0.3)
