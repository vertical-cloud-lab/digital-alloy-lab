"""NAVAIR V-22 Osprey engine nacelle link and fitting assembly, titanium AM (first flight of a safety-critical printed part, 2016). Grade D: plausible clevis link and fitting. Issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source('S1', 'NAVAIR marks first flight with 3-D printed, safety-critical parts', 'DSIAC (reprint of US Navy article)', '2016-08-02',
           'https://dsiac.dtic.mil/articles/navair-marks-first-flight-with-3-d-printed-safety-critical-parts',
           'US-gov public domain (Navy release)', 'names the assembly: one of four that attach the engine nacelle to the primary wing structure; titanium; no dimensions'),
    Source('S2', 'NAWCAD members enable Osprey flight with 3D-printed parts', 'Joint Base McGuire-Dix-Lakehurst (US DoD)', '2016',
           'https://www.jbmdl.jb.mil/News/Article-Display/Article/883173/nawcad-members-enable-osprey-flight-with-3d-printed-parts/',
           'US-gov public domain', 'printed at NAWCAD Lakehurst; link and fitting assembly'),
]
d = {
    'link_len': Dim(180.0, 'est.: nacelle-to-wing tension/compression link', '+-60 mm', unit='mm', note=''),
    'link_od': Dim(26.0, 'est.', '+-8 mm', unit='mm', note=''),
    'link_bore': Dim(14.0, 'est.: hollow link', '+-6 mm', unit='mm', note=''),
    'eye_od': Dim(40.0, 'est.', '+-10 mm', unit='mm', note=''),
    'eye_w': Dim(22.0, 'est.', '+-6 mm', unit='mm', note=''),
    'pin': Dim(12.0, 'est.', '+-4 mm', unit='mm', note=''),
    'fit_l': Dim(110.0, 'est.', '+-40 mm', unit='mm', note=''),
    'fit_w': Dim(70.0, 'est.', '+-25 mm', unit='mm', note=''),
    'fit_h': Dim(55.0, 'est.', '+-20 mm', unit='mm', note=''),
    'fit_t': Dim(8.0, 'est.', '+-3 mm', unit='mm', note=''),
    'bolt': Dim(9.0, 'est.', '+-3 mm', unit='mm', note=''),
}
v = lambda k: d[k].value
Ll, Ro, Ri = v("link_len"), v("link_od") / 2, v("link_bore") / 2
R, W, P = v("eye_od") / 2, v("eye_w"), v("pin") / 2
# link along X: tube with an eye (axis Y) at each end
tube = cq.Workplane("YZ").circle(Ro).circle(Ri).extrude(Ll - 2 * R).translate((R, 0, 0))
eyes = None
for x in (0, Ll - 0):
    e = cq.Workplane("XZ").workplane(offset=-W / 2).center(x if x == 0 else x - 0, 0).circle(R).extrude(W)
for xs in (0, Ll):
    e = cq.Workplane("XZ").workplane(offset=-W / 2).center(xs, 0).circle(R).extrude(W)
    tube = tube.union(e)
link = tube.cut(cq.Workplane("XZ").workplane(offset=-W).center(0, 0).circle(P).extrude(2 * W)).cut(
    cq.Workplane("XZ").workplane(offset=-W).center(Ll, 0).circle(P).extrude(2 * W))
# fitting: base plate with two clevis ears at the link end, placed below the link
fx0 = -R - 5
plate = cq.Workplane("XY").box(v("fit_l"), v("fit_w"), v("fit_t"), centered=(False, True, False)).translate((fx0 - v("fit_l") + 2 * R + 10, 0, -v("fit_h")))
ear = lambda y: cq.Workplane("XY").box(2 * R + 10, v("fit_t"), v("fit_h"), centered=(True, True, False)).translate((0, y, -v("fit_h")))
body = plate
for y in (-W / 2 - v("fit_t") / 2 - 1, W / 2 + v("fit_t") / 2 + 1):
    e = cq.Workplane("XZ").workplane(offset=y - v("fit_t") / 2).center(0, 0).circle(R).extrude(v("fit_t")).union(ear(y))
    body = body.union(e)
body = body.cut(cq.Workplane("XZ").workplane(offset=-W - 12).center(0, 0).circle(P).extrude(2 * W + 24))
px = plate.val().BoundingBox()
body = body.cut(cq.Workplane("XY").workplane(offset=-v("fit_h") - 1).pushPoints([(px.xmin + 15, -22), (px.xmin + 15, 22), (px.xmin + 45, -22), (px.xmin + 45, 22)]).circle(v("bolt") / 2).extrude(v("fit_t") + 2))
SHAPE = cq.Workplane("XY").add(cq.Compound.makeCompound([link.val(), body.val()]))

part = Part(
    slug='v22-nacelle-link-and-fitting', sources=S, dims=d,
    name='V-22 Osprey nacelle link and fitting assembly (titanium)',
    catalog_id='v22-nacelle-link-and-fitting',
    material='Titanium (Ti-6Al-4V assumed)',
    process='Powder-bed AM (process not stated)',
    grade='D',
    grade_reason='S1 and S2 name the assembly and its role only; no dimension, drawing or usable photo was reviewed (the NAVAIR photo page returned HTTP 403).',
    plausible=['a hollow link with an eye at each end and a base-plate fitting with two clevis ears', 'all dimensions and the pin and bolt layout'],
    pins_down=['it is one of four link-and-fitting assemblies attaching the V-22 engine nacelle to the wing; titanium'],
    still_guessed=['every dimension'],
    min_wall=8.0,
    min_hole=9.0,
    section_axis='y',
    view=(1, -1, 0.7),
    role='One of four link and fitting assemblies that attach a V-22 engine nacelle to the primary wing structure; the first safety-critical printed part to fly on a Navy aircraft, July 2016 (S1).',
    method="Only the assembly name and role are published. A 180 mm hollow link with a 40 mm eye at each end and a 110 x 70 mm base fitting with two clevis ears around the link's first eye stand in; sizes are guesses for a load path of this class.",
    section_suggestion='the clevis end of the link (one 40 mm eye with 40 mm of tube) at full size on the T3 plate',
    print_note="The assembly is about 285 x 70 x 75 mm, far beyond FT-1 at full size. Print the **link's eye and first 50 mm of tube** (40 x 22 x 40 mm, lying down) full size on the T3 plate: it checks the hollow tube and pin bore. The 12 mm pin bore and 12 mm wall are well above the resolution limits. Titanium is not an FT-1 alloy yet.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.15, angtol=0.2)
