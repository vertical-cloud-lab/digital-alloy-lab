"""Lufthansa Technik roller-shutter assembly latch (Materialise, LPBF Ti-6Al-4V). Reconstruction for issue 430 (grade D). Every number is a Dim with its source; run with the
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
    Source('S1', 'Materialise produces certified titanium latch for Lufthansa Technik', '3D Printing Industry', '2026-08-24', 'https://3dprintingindustry.com/news/materialise-produces-certified-titanium-latch-for-lufthansa-technik-254014/', "copyrighted, cited only", 'context and stated facts only; no image committed'),
]
d = {
    'body_l': Dim(34, 'est.: plausible, no published value; palm-sized part in the press photos', '+-40 %'),
    'body_w': Dim(14, 'est.: plausible, no published value', '+-40 %'),
    'body_t': Dim(6, 'est.: plausible, no published value', '+-50 %'),
    'hook_r': Dim(7, 'est.: plausible, no published value', '+-40 %'),
    'hook_gap': Dim(4.5, 'est.: plausible, no published value', '+-40 %'),
    'pin_dia': Dim(4.2, 'est.: plausible, no published value; M4 clearance pin hole', '+-30 %'),
    'tab_l': Dim(12, 'est.: plausible, no published value', '+-40 %'),
    'tab_t': Dim(1.5, 'est.: plausible, no published value; thin spring tab', '+-50 %'),
    'rib_t': Dim(1.6, 'est.: plausible, no published value', '+-50 %'),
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


L, W, T = v("body_l"), v("body_w"), v("body_t")
body = cq.Workplane("XY").box(L, W, T, centered=(True, True, False)).edges("|Z").fillet(3)
# hook at the +X end: a C-shaped jaw
hr, hg = v("hook_r"), v("hook_gap")
jaw = cq.Workplane("XY").center(L / 2, 0).circle(hr).extrude(T)
jaw = jaw.cut(cq.Workplane("XY").center(L / 2 + 2, 0).circle(hg / 2 + 1).extrude(T)).cut(
    cq.Workplane("XY").box(hr + 2, hg, T, centered=(False, True, False)).translate((L / 2 + 2, 0, 0)))
body = body.union(jaw)
body = body.faces(">Z").workplane().center(-L / 2 + 6, 0).hole(v("pin_dia"))
# spring tab at the -X end, thin and bent up 
tab = cq.Workplane("XY").box(v("tab_l"), W - 4, v("tab_t"), centered=(False, True, False)).translate((-L / 2 - v("tab_l") + 3, 0, 0))
tab = tab.union(cq.Workplane("XY").box(v("tab_t"), W - 4, 8, centered=(False, True, False)).translate((-L / 2 - v("tab_l") + 3, 0, 0)))
# stiffening ribs on the back
rib = cq.Workplane("XY").box(L - 8, v("rib_t"), 3, centered=(True, True, False)).translate((-2, 0, T))
assy = fuse([body, tab, rib])

part = Part(
    slug="lufthansa-technik-roller-shutter-latch",
    name='Roller shutter assembly latch (retaining hook with pin bore and spring tab)',
    catalog_id="lufthansa-technik-roller-shutter-latch",
    material='Ti-6Al-4V',
    process='LPBF',
    grade="D",
    grade_reason='photos only (S1, no dimensions). A small hook-and-tab latch in the 20 to 40 mm range is plausible for a galley roller-shutter brake and endcap latch; shape and size are estimates.',
    sources=S,
    dims=d,
    plausible=['all geometry'],
    pins_down=["Materialise printed a certified titanium latch for Lufthansa Technik's roller-shutter assembly, replacing a polymer latch that repeatedly failed (2026)"],
    still_guessed=['every dimension'],
    min_wall=1.5,
    min_hole=4.2,
    section_axis='y',
    section_at=None,
    view=(0.6, -1, 0.8),
    role='Latch that holds the roller brake and endcap of a cabin or galley roller shutter; replaced a polymer part that kept failing.',
    method='A 34 x 14 mm body with a hook jaw, a 4.2 mm pin hole, a 1.5 mm spring tab and a stiffening rib is a size-class placeholder for the latch.',
    section_suggestion='the whole latch, full size on T3',
    print_note="At about 48 x 14 x 9 mm the latch fits T3 at full size, printed lying flat (9 mm tall). Its 1.5 mm tab and 1.6 mm rib are inside FT-1's resolution, so this is a good complete test print in 316L or AlSi10Mg (Ti-6Al-4V is not an FT-1 alloy yet).",
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.1, angtol=0.3)
