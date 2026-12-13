"""A320ceo wingtip fence, printed spare (Satair, Airbus Reference Manufacturing, Filton, titanium LPBF). Reconstruction for issue 430 (grade D). Every number is a Dim with its source; run with the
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
    Source('S1', 'Satair provided metal printed flying spare part', 'Airbus / Satair', '2020-10-27', 'https://aircraft.airbus.com/en/newsroom/press-releases/2020-10-satair-provided-metal-printed-flying-spare-part', "copyrighted, cited only", 'context and stated facts only; no image committed'),
]
d = {
    'chord_root': Dim(520, 'est.: plausible, no published value', '+-30 %'),
    'chord_tip': Dim(260, 'est.: plausible, no published value', '+-30 %'),
    'height': Dim(480, 'est.: plausible, no published value', '+-30 %'),
    'thick_max': Dim(30, 'est.: plausible, no published value; a fin of 6 % thickness ratio at the root', '+-40 %'),
    'skin': Dim(1.5, 'est.: plausible, no published value', '+-50 %'),
    'rib_t': Dim(2.0, 'est.: plausible, no published value', '+-50 %'),
    'ribs': Dim(6, 'est.: plausible, no published value', '+-30 %'),
    'sweep': Dim(180, 'est.: plausible, no published value', '+-40 %'),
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


cr, ct, hh, th, sk = v("chord_root"), v("chord_tip"), v("height"), v("thick_max"), v("skin")
sw = v("sweep")
# outer: two tapered airfoil-like (lens) sections lofted from root to tip
def lens(c, t, x0, z):
    return (cq.Workplane("XY").workplane(offset=z).moveTo(x0, 0).threePointArc((x0 + c / 2, t / 2), (x0 + c, 0))
            .threePointArc((x0 + c / 2, -t / 2), (x0, 0)).close())
outer = lens(cr, th, 0, 0).workplane(offset=hh).moveTo(sw, 0).threePointArc((sw + ct / 2, th * 0.25), (sw + ct, 0)).threePointArc((sw + ct / 2, -th * 0.25), (sw, 0)).close().loft(combine=True)
inner = lens(cr - 2 * sk * 3, th - 2 * sk, sk * 3, sk).workplane(offset=hh - 2 * sk).moveTo(sw + sk * 3, 0).threePointArc((sw + ct / 2, th * 0.25 - sk), (sw + ct - sk * 3, 0)).threePointArc((sw + ct / 2, -th * 0.25 + sk), (sw + sk * 3, 0)).close().loft(combine=True)
shell = outer.cut(inner)
# ribs: thin plates across the cavity at stations along the height
n = int(v("ribs"))
for i in range(1, n + 1):
    z = hh * i / (n + 1)
    xm = sw * i / (n + 1)
    c = cr + (ct - cr) * i / (n + 1)
    shell = shell.union(cq.Workplane("XY").box(c * 0.97, th, v("rib_t"), centered=(False, True, True)).translate((xm + 3, 0, z)).intersect(outer))
# root plate with 4 attachment holes
plate = cq.Workplane("XY").box(cr, th + 30, 6, centered=(False, True, False)).translate((0, 0, -6))
plate = plate.faces(">Z").workplane().pushPoints([(cr * 0.15 + 0, 0)]).rarray(cr * 0.7, th + 14, 2, 2).hole(8).translate((0, 0, 0))
assy = shell.union(plate)

part = Part(
    slug="satair-a320ceo-wingtip-fence",
    name='A320ceo wingtip fence (hollow shell with ribs, envelope)',
    catalog_id="satair-a320ceo-wingtip-fence",
    material='Ti-6Al-4V',
    process='LPBF',
    grade="D",
    grade_reason='S1 gives only that a titanium AM spare replaced a cast fence; no dimensions. The planform and size are estimates for the small fin at the A320ceo wing tip.',
    sources=S,
    dims=d,
    plausible=['planform (520 mm root chord, 260 mm tip chord, 480 mm high), thickness, skin 1.5 mm and rib layout; the cast original is solid or lightly cored and its drawing is not public'],
    pins_down=['Satair and Airbus announced a titanium printed A320ceo wingtip fence as a flying spare for a cast part no longer supplied; printed at Airbus Reference Manufacturing in Filton (2020)'],
    still_guessed=['planform, thickness, internal structure, attachment pattern'],
    min_wall=1.5,
    min_hole=8.0,
    section_axis='y',
    view=(1, -1.2, 0.6),
    role='Wingtip fence of the A320ceo, a small vertical fin that reduces wing-tip vortex drag; the first flying titanium AM spare supplied through Satair.',
    method="Envelope only: a lofted lens-section fin 520 mm at the root tapering to 260 mm, 480 mm tall, as a 1.5 mm-skin shell with six internal ribs and a root plate. The printed spare's true size is not published.",
    section_suggestion="a 100 x 30 mm window of the shell's skin and one rib, 11 mm tall, at full size on T3",
    print_note="At about 560 x 520 mm the fence needs about 0.1 scale on T3 (best bed), where the 1.5 mm skin becomes 0.15 mm, below FT-1's resolution. Print a window of skin plus one rib (about 100 mm of chord and 11 mm of height) at full size on T3 to test thin 1.5 mm walls and overhangs. Titanium is not an FT-1 alloy yet.",
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.3, angtol=0.3)
