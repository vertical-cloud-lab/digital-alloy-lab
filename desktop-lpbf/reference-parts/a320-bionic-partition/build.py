"""Airbus A320 bionic cabin partition (Airbus, APWorks, Autodesk and The Living; Scalmalloy LPBF). Grade D. The shape
now follows Autodesk's exploded render (S4): a full-height panel with a straight aisle edge, a curved outboard edge
that follows the fuselage, a short top edge, a cross member at seat height for the fold-down cabin attendant seat,
and a generative lattice of struts fanning up from the floor line. No dimension is published (S1, S2, S4 give the
mass saving only), so the outline size is estimated. Reconstruction for issue 430; run with the CadQuery env.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible, no published value"
R4 = "est.: proportion read from S4's exploded render (no scale)"
S = [
    Source('S1', 'Pioneering bionic 3D printing', 'Airbus', '2016-03-03', 'https://www.airbus.com/en/newsroom/news/2016-03-pioneering-bionic-3d-printing', "copyrighted, cited only", 'Scalmalloy; 45 % (30 kg) lighter than current designs; photos (not reachable from the runner)'),
    Source('S2', 'Search summaries (Autodesk Research, Aircraft Interiors International)', 'various', '2016', 'https://www.research.autodesk.com/projects/bionic-partition/', "copyrighted, cited only", 'a cutout for emergency stretcher access and a fold-down seat for cabin attendants; mass figures'),
    Source('S3', 'Bionic Partition by Bucher Leichtbau installed by Airbus in A320', 'Bucher Leichtbau / AviationPros', '2018', 'https://www.aviationpros.com/aircraft-maintenance-technology/engines-parts/aircraft-airframe-accessories/interiors/press-release/21219379/bucher-leichtbau-bionic-partition-by-bucher-leichtbau-installed-successfully-by-airbus-in-a320', "copyrighted, cited only", 'context and stated facts only; no image committed'),
    Source('S4', 'Autodesk and Airbus show the future of aerospace design and manufacture in pioneering generatively designed 3D printed partition', 'Autodesk', '2015-12-01', 'https://adsknews.autodesk.com/en/news/autodesk-and-airbus-show-the-future-of-aerospace-design-and-manufacture-in-pioneering-generatively-d/', "copyrighted, cited only", 'exploded render of the partition structure, cover and cabin attendant seat (the outline, cross member and lattice pattern; private copy, not committed); 45 % (30 kg) lighter'),
]
d = {
    'height': Dim(1950, "est.: floor to about the overhead-bin line of an A320 cabin; S4's render shows a full-height panel", '+-15 %'),
    'width': Dim(1400, "est.: the double cabin attendant seat (about 0.9 m, est.) covers about two thirds of the width in S4's render", '+-20 %'),
    'top_w': Dim(0.42, R4 + ': top edge as a fraction of the width', '+-25 %', unit='fraction'),
    'curve_mid_x': Dim(0.86, R4 + ': a point on the curved outboard edge, fraction of the width', '+-0.08', unit='fraction'),
    'curve_mid_z': Dim(0.60, R4 + ': the same point, fraction of the height', '+-0.08', unit='fraction'),
    'curve_low': Dim(0.12, R4 + ': height (fraction) where the curved edge meets the short vertical outboard edge', '+-0.06', unit='fraction'),
    'seat_beam_z': Dim(0.42, R4 + ': cross member at seat height (fraction of height)', '+-0.06', unit='fraction'),
    'depth': Dim(30, EST, '+-30 %'),
    'rim_w': Dim(40, EST, '+-30 %'),
    'beam_h': Dim(60, EST + ': seat cross member', '+-30 %'),
    'strut_r': Dim(7, EST, '+-40 %'),
    'struts': Dim(25, R4 + ': about 25 main struts drawn (the render shows many smaller members, not drawn)', '+-30 %', unit='count'),
}
v = lambda k: d[k].value
H, W, Dp, rw = float(v('height')), float(v('width')), float(v('depth')), float(v('rim_w'))
cm = (v('curve_mid_x'), v('curve_mid_z'))
zl = v('curve_low') * H
top_x = -v('top_w') * W


def outline(wp, e=0.0):
    """Aisle edge at x = 0, outboard edge at x = -W, floor at z = 0 (XZ workplane: local y is global z);
    e > 0 gives the same outline inset by about e (the rim's inner edge)."""
    return (wp.moveTo(-e, e).lineTo(-e, H - e).lineTo(top_x + 0.4 * e, H - e)
            .threePointArc((-cm[0] * W + e, cm[1] * H), (-W + e, zl)).lineTo(-W + e, e).close())


def xz(y0):
    return cq.Workplane("XZ", origin=(0, y0, 0))


outer = outline(xz(Dp / 2)).extrude(Dp)                    # y from -Dp/2 to +Dp/2
inner = outline(xz(Dp / 2 + 1), rw).extrude(Dp + 2)
frame = outer.cut(inner)
zb = v('seat_beam_z') * H
beam = cq.Workplane("XY").box(W + 10, Dp, float(v('beam_h'))).translate((-W / 2, 0, zb)).intersect(outer)


def edge_pt(t):
    """Point on the inner rim, t in [0, 1] from the aisle top corner along the top and the curved edge."""
    if t < 0.25:
        return (top_x * t / 0.25, H - rw)
    s = (t - 0.25) / 0.75
    # sample the arc through the three outline points by a quadratic through them (good enough for strut ends)
    p0, p1, p2 = (top_x, H), (-cm[0] * W, cm[1] * H), (-W, zl)
    x = (1 - s) ** 2 * p0[0] + 2 * s * (1 - s) * (2 * p1[0] - 0.5 * (p0[0] + p2[0])) + s ** 2 * p2[0]
    z = (1 - s) ** 2 * p0[1] + 2 * s * (1 - s) * (2 * p1[1] - 0.5 * (p0[1] + p2[1])) + s ** 2 * p2[1]
    return (x + rw * 0.9, z - rw * 0.5)


r = float(v('strut_r'))
anchors = [(-0.18 * W, rw), (-0.42 * W, rw), (-0.66 * W, rw), (-0.88 * W, rw)]   # floor-line nodes
targets = [edge_pt(i / 11) for i in range(12)]
beam_nodes = [(-f * W, zb) for f in (0.12, 0.34, 0.56, 0.78)]
pairs = []
for i, a in enumerate(anchors):                       # fan from the floor nodes up to the seat beam
    for b in beam_nodes[max(0, i - 1):i + 1]:
        pairs.append((a, b))
for i, b in enumerate(beam_nodes):                    # fan from the beam up to the top and curved edge
    for t in targets[min(11, 3 * (3 - i)):min(12, 3 * (3 - i) + 4)]:
        pairs.append((b, t))
pairs += [((0.0, zb + 0.45 * (H - zb)), targets[2]), ((0.0, zb + 0.2 * (H - zb)), targets[5]),
          ((-0.10 * W, rw), (0.0, 0.25 * zb))]
pairs = pairs[:int(v('struts')) + 6]
st = []
for (x0, z0), (x1, z1) in pairs:
    p, q = cq.Vector(x0, 0, z0), cq.Vector(x1, 0, z1)
    st.append(cq.Solid.makeCylinder(r, (q - p).Length, p, q - p))
lattice = cq.Workplane("XY").add(cq.Compound.makeCompound(st)).intersect(outer)
assy = frame.union(beam).union(lattice)

part = Part(
    slug="a320-bionic-partition",
    name='A320 bionic cabin partition (outline and lattice from the Autodesk render, size estimated)',
    catalog_id="a320-bionic-partition",
    material='Scalmalloy',
    process='LPBF',
    grade="D",
    grade_reason="the outline (straight aisle edge, curved outboard edge, short top edge), the seat-height cross "
                 "member and the fanning strut pattern follow Autodesk's exploded render (S4), but no dimension is "
                 "published and the render has no scale; height and width are estimates for an A320 cabin.",
    sources=S,
    dims=d,
    plausible=['overall size (1.95 x 1.4 m assumed)', 'strut count, layout and cross-sections (about 25 main struts '
               'of 14 mm drawn; the render shows many smaller members)', 'rim width and panel depth',
               'the stretcher cutout (S2) is not located in the render and is not drawn'],
    pins_down=["full-height panel with a straight aisle edge, a curved outboard edge and a short top edge; a cross "
               "member at seat height carrying the fold-down cabin attendant seat; struts fanning up from the floor "
               "line (S4)", '45 % (30 kg) lighter than current designs; Scalmalloy (S1, S4)'],
    still_guessed=['height and width', 'strut sizes and the exact generative pattern', 'connector and cover details'],
    min_wall=2 * float(v('strut_r')),
    min_hole=None,
    section_axis='z',
    section_at=float(v('seat_beam_z')) * float(v('height')),
    view=(0.35, -1, 0.35),
    role='Cabin partition between the passenger cabin and the galley of an A320, carrying a fold-down seat for two '
         'cabin attendants and leaving a cutout for emergency stretcher access (S2); printed in Scalmalloy in many '
         'pieces and about 45 % (30 kg) lighter than the standard partition (S1, S4).',
    method="1. Outline, cross member and strut pattern from Autodesk's exploded render (S4): the structure is a "
           "full-height panel with a straight aisle edge, a convex curved outboard edge following the fuselage and "
           "a short top edge; a cross member at about 0.42 of the height; struts fan up from floor-line nodes to the "
           "cross member and from it to the top and curved edges. 2. Proportions read from the render (foreshortened, "
           "about +-25 %). 3. Size assumed: 1.95 m tall and 1.4 m wide for an A320 cabin (no published value). "
           "4. Mass check: 35 kg of Scalmalloy is 13.1 L, more than this rim-and-strut model holds, so the published "
           "mass includes the cover, connectors and smaller members.",
    section_suggestion='a 100 x 45 mm patch where two struts meet the rim, 11 mm deep, at full size on T3',
    print_note='The partition is about 1.4 x 1.95 m, so a whole print would be about 0.03 scale (14 mm struts become '
               '0.4 mm): pointless. Print a full-size rim-and-strut node cut from the model on T3. Scalmalloy is not '
               'an FT-1 alloy; AlSi10Mg stands in.',
)
if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.3, angtol=0.3)
