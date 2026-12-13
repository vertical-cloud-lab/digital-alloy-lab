"""Boeing 787 RPD titanium structural components (access-door latch back-up fitting and others, Norsk Titanium). Reconstruction for issue 430 (grade D). Every number is a Dim with its source; run with the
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
    Source('S1', "Norsk Titanium to deliver the world's first FAA-approved 3D-printed structural titanium components to Boeing", 'Norsk Titanium (Business Wire)', '2017-04-10', 'https://businesswire.com/news/home/20170410005330/en/Norsk-Titanium-Deliver-World%E2%80%99s-FAA-Approved-3D-Printed-Structural', "copyrighted, cited only", 'context and stated facts only; no image committed'),
    Source('S2', 'Norsk Titanium delivers 3D printed titanium components for Boeing 787 Dreamliner (Leonardo)', '3DPrint.com', '2021-01-11', 'https://3dprint.com/277658/norsk-titanium-delivers-3d-printed-titanium-components-for-boeing-787-dreamliner/', "copyrighted, cited only", 'context and stated facts only; no image committed'),
    Source('S3', 'Norsk Titanium starts qualification of 3D printed production at Spirit', '3D Printing Industry', '2018', 'https://3dprintingindustry.com/news/norsk-titanium-starts-qualification-of-3d-printed-production-at-spirit-136380/', "copyrighted, cited only", 'context and stated facts only; no image committed'),
]
d = {
    'len': Dim(260, 'est.: plausible, no published value; same class as the 33 cm galley fitting (S3)', '+-40 %'),
    'wid': Dim(110, 'est.: plausible, no published value', '+-40 %'),
    'plate_t': Dim(12, 'est.: plausible, no published value', '+-50 %'),
    'boss_od': Dim(48, 'est.: plausible, no published value', '+-40 %'),
    'boss_h': Dim(30, 'est.: plausible, no published value', '+-40 %'),
    'boss_bore': Dim(18, 'est.: plausible, no published value', '+-40 %'),
    'rib_t': Dim(8, 'est.: plausible, no published value', '+-50 %'),
    'rib_h': Dim(22, 'est.: plausible, no published value', '+-50 %'),
    'stock': Dim(3.0, 'RPD net shape leaves 2 to 4 mm machining stock (typical, est.)', '+-50 %'),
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


L, Wd, T = v("len"), v("wid"), v("plate_t")
pl = cq.Workplane("XY").box(L, Wd, T, centered=(True, True, False)).edges("|Z").fillet(18)
bosses = []
for x in (-L / 2 + 50, L / 2 - 50):
    b = cq.Workplane("XY").workplane(offset=T).center(x, 0).circle(v("boss_od") / 2).extrude(v("boss_h"))
    b = b.cut(cq.Workplane("XY").workplane(offset=T).center(x, 0).circle(v("boss_bore") / 2).extrude(v("boss_h")))
    bosses.append(b)
ribs = [cq.Workplane("XY").box(L - 100, v("rib_t"), v("rib_h"), centered=(True, True, False)).translate((0, s * (Wd / 2 - 20), T)) for s in (-1, 1)]
ribs.append(cq.Workplane("XY").box(L - 100, v("rib_t"), v("rib_h"), centered=(True, True, False)).translate((0, 0, T)))
assy = fuse([pl] + bosses + ribs)

part = Part(
    slug="norsk-787-structural-titanium-fittings",
    name='787 forward-fuselage access-door latch back-up fitting (RPD near-net preform, envelope)',
    catalog_id="norsk-787-structural-titanium-fittings",
    material='Ti-6Al-4V',
    process='DED-wire-plasma',
    grade="D",
    grade_reason='no drawing or size is published; only that the aft galley floor fitting is about 33 cm (S3) and that these are RPD preforms machined at Spirit AeroSystems. A near-net back-up fitting plate with bosses is an estimated envelope.',
    sources=S,
    dims=d,
    plausible=['all geometry'],
    pins_down=['Norsk Titanium delivered RPD Ti-6Al-4V structural parts for the Boeing 787, the first FAA-approved AM structural titanium parts (2017); one is a back-up fitting for a forward-fuselage access-door latch machined by Spirit AeroSystems'],
    still_guessed=['actual shape and dimensions; machining stock'],
    min_wall=8.0,
    min_hole=18.0,
    section_axis='y',
    section_at=None,
    view=(1, -1, 0.8),
    role='787 forward-fuselage access-door latch back-up fitting, one of the first AM structural titanium parts on a commercial aircraft (RPD, a wire-plasma deposition).',
    method='A 260 x 110 mm preform plate (12 mm) with two bored bosses and three ribs is drawn as a generic back-up fitting; the process leaves machining stock (3 mm assumed) that is not drawn.',
    section_suggestion='an 80 x 50 mm, 11 mm tall piece of the plate with one boss, at full size on T3',
    print_note='At 260 x 110 x 42 mm the fitting needs about 0.26 scale on T3 as a whole (boss bores 4.7 mm, ribs 2 mm). Print one boss with its rib stub at full size on T3 instead. RPD is a wire process, so LPBF output is a geometry stand-in.',
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.1, angtol=0.3)
