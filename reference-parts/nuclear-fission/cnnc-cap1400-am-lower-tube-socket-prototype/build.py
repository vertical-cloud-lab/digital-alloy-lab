"""3D-printed lower tube socket (bottom nozzle) prototype for CAP1400 fuel (China National Nuclear Corporation (CNNC)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import nf_common  # noqa: E402
refpart = nf_common.setup()
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source('S1', '3D printing debuts in nuclear fuel elements manufacturing', 'CNNC (China Daily CNNC site)', '2016-01-12',
           'https://subsites.chinadaily.com.cn/cnnc/2016-01/12/c_1022876.htm',
           'copyrighted, cited only', 'CAP1400 prototype component printed Jan 9, 2016 at China North Nuclear Fuel'),
    Source('S2', "China's CNNC Uses 3D Printing To Produce Fuel Assembly Component", 'NucNet', '2016-01-18',
           'https://www.nucnet.org/news/china-s-cnnc-uses-3d-printing-to-produce-fuel-assembly-component',
           'copyrighted, cited only', 'lower tube socket, pre-acceptance, BLT printer'),
    Source('S3', 'Eplus3D project page on the CAP1400 lower tube base', 'DirectIndustry e-magazine', '',
           'https://trends.directindustry.com/eplus3d/project-235666-1127878.html',
           'copyrighted, cited only', 'NOT OPENED in full (JS page); search summary says SLM at plant 202'),
    Source('S4', 'AP1000 Design Control Document, Tier 2 Chapter 4 Reactor, Rev. 16, Table 4.1-1 (ADAMS ML071580895)', 'Westinghouse Electric Company / US NRC', '2007',
           'https://www.nrc.gov/docs/ML0715/ML071580895.pdf',
           'copyrighted, cited only', '17x17 overall 8.426 x 8.426 in, rod pitch 0.496 in'),
    Source('S5', 'US 4,900,507 A, Nuclear fuel assembly debris filter bottom nozzle', 'Westinghouse Electric Corp.', '1990-02-13',
           'https://patents.google.com/patent/US4900507A/en',
           'US patent (public domain drawings)', 'conventional DFBN: flow holes about 0.190 +-0.008 in diameter at about 16 per square inch, with short inlet chamfers'),
]
d = {
    'nozzle_envelope': Dim(214.02, 'S4 Table 4.1-1 (AP1000 17x17 overall 8.426 in, stated); CAP1400 lattice assumed equal (est.: CAP1400 is an enlarged AP1000, S2)', '+-2', unit='mm', note='nozzle envelope (square)'),
    'rod_pitch': Dim(12.598, 'S4 Table 4.1-1 (0.496 in, stated)', '+-0.01', note='rod pitch (sets the hole and boss pattern)'),
    'flow_hole': Dim(4.83, 'S5 (0.190 in, stated for the conventional DFBN); the AP1000 bottom nozzle is a DFBN (S4)', '+-0.2', note='flow hole diameter'),
    'hole_pitch': Dim(6.299, 'S5 (about 16 holes per square inch) drawn as four holes per rod cell on half the rod pitch (16.3 per square inch)', '+-0.3', note='flow hole pitch'),
    'height': Dim(68.0, 'est.: typical 17x17 bottom nozzle height (not stated for CAP1400)', '+-15', note='overall height including legs'),
    'plate_t': Dim(15.0, 'est.: adapter (top) plate of a DFBN', '+-5', note='top plate thickness'),
    'skirt_t': Dim(6.0, 'est.', '+-2', note='skirt wall'),
    'leg': Dim(30.0, 'est.: corner pad size typical of 17x17 bottom nozzles', '+-8', note='corner leg size'),
    'leg_h': Dim(12.0, 'est.', '+-6', note='leg height below the skirt'),
    'pin_hole': Dim(13.0, 'est.: lower core plate alignment-pin hole in two diagonal legs', '+-3', note='alignment pin hole'),
    'chamfer': Dim(8.0, 'est.: chamfered vertical corners, as on Westinghouse-type nozzles', '+-3', note='corner chamfer'),
    'gt_hole': Dim(10.0, 'est.: thimble-screw hole at each guide-thimble and the instrument position', '+-2', note='guide-thimble screw hole'),
    'gt_cbore': Dim(16.0, 'est.: counterbore for the thimble-screw head on the underside', '+-3', note='screw head counterbore'),
    'gt_cbore_d': Dim(6.0, 'est.', '+-2', note='counterbore depth'),
}
v = lambda k: float(d[k].value)
refpart.DENSITY.setdefault('not stated (stainless steel assumed; 316L density used)', 7.95)

# ---- geometry: conventional 17x17 DFBN: legs z = 0 .. leg_h, skirt, perforated top plate up to `height` ----
import nf_common as nfc  # noqa: E402
W, P, H = v('nozzle_envelope'), v('rod_pitch'), v('height')
gt = [nfc.lattice_xy(rc, P) for rc in nfc.GT_17x17] + [nfc.lattice_xy(nfc.INSTRUMENT_17x17, P)]


def sq(w, z0, h):
    return cq.Workplane("XY").workplane(offset=z0).rect(w, w).extrude(h).edges("|Z").chamfer(v('chamfer'))


zt = H - v('plate_t')
ch = v('chamfer')
skirt = sq(W, v('leg_h'), zt - v('leg_h') + 0.5).cut(sq(W - 2 * v('skirt_t'), v('leg_h') - 1, zt - v('leg_h') + 2))
# flow holes: four per rod cell, at (+-hole_pitch/2, +-hole_pitch/2) from each rod, none in the guide-thimble cells.
# The perforated plate is one face (chamfered-square outline with the holes as inner wires) extruded once; holes are
# 16-sided polygons, because a face with ~1,000 circular holes exhausts the 3 GB cap when it is meshed.
cells = [((c - 9) * P, (9 - r) * P) for r in range(1, 18) for c in range(1, 18)]
gts = {(round(x, 3), round(y, 3)) for x, y in gt}
hp = v('hole_pitch')
holes = [(x + dx, y + dy) for x, y in cells if (round(x, 3), round(y, 3)) not in gts for dx in (-hp / 2, hp / 2) for dy in (-hp / 2, hp / 2)]
a_, b_ = W / 2, W / 2 - ch
outline = [(b_, -a_), (a_, -b_), (a_, b_), (b_, a_), (-b_, a_), (-a_, b_), (-a_, -b_), (-b_, -a_)]
outer = cq.Wire.makePolygon([cq.Vector(x, y, zt) for x, y in outline], close=True)
rh = v('flow_hole') / 2 / math.cos(math.pi / 16)  # circumradius: the polygon's flats are at the stated diameter
inners = [cq.Wire.makePolygon([cq.Vector(x + rh * math.cos(2 * math.pi * k / 16), y + rh * math.sin(2 * math.pi * k / 16), zt)
                               for k in range(16)], close=True) for x, y in holes]
plate = cq.Workplane("XY").add(cq.Solid.extrudeLinear(cq.Face.makeFromWires(outer, inners), cq.Vector(0, 0, v('plate_t'))))
# thimble-screw holes with counterbores on the underside of the plate
plate = plate.cut(cq.Workplane("XY").workplane(offset=zt - 1).pushPoints(gt).circle(v('gt_hole') / 2).extrude(v('plate_t') + 2))
plate = plate.cut(cq.Workplane("XY").workplane(offset=zt - 1).pushPoints(gt).circle(v('gt_cbore') / 2).extrude(v('gt_cbore_d') + 1))
# corner legs with alignment-pin holes in two diagonal legs
L = v('leg')
c = W / 2 - L / 2
legs = cq.Workplane("XY").pushPoints([(c, c), (-c, c), (c, -c), (-c, -c)]).rect(L, L).extrude(v('leg_h') + 1)
legs = legs.intersect(sq(W, -1, v('leg_h') + 3))
legs = legs.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints([(c, c), (-c, -c)]).circle(v('pin_hole') / 2).extrude(v('leg_h') + 3))
body = skirt.union(legs).union(plate)
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='cnnc-cap1400-am-lower-tube-socket-prototype', sources=S, dims=d,
    name='3D-printed lower tube socket (bottom nozzle) prototype for CAP1400 fuel (CNNC, China North Nuclear Fuel)',
    catalog_id='cnnc-cap1400-am-lower-tube-socket-prototype',
    material='not stated (stainless steel assumed; 316L density used)',
    process='LPBF (selective laser melting per a trade-page search summary, unverified) [S3]',
    grade='D',
    grade_reason='No image or dimension of the printed part was examined. The model is a conventional 17x17 debris filter bottom nozzle in the AP1000 envelope (S4: 8.426 in, 0.496 in pitch; the AP1000 bottom nozzle is a DFBN), with flow holes sized from the conventional DFBN patent (S5); CAP1400 is assumed to keep the AP1000 17x17 assembly (est.).',
    plausible=['the whole shape: a typical Westinghouse-type 17x17 DFBN (perforated top plate on a skirt with four corner legs), not the CNNC prototype itself',
               'height, plate thickness, skirt, legs and pin holes', 'thimble-screw holes and counterbores at the 25 guide-thimble and instrument positions'],
    pins_down=['a CAP1400 lower tube socket (bottom nozzle) prototype printed on 2016-01-09 at China North Nuclear Fuel (S1, S2)',
               'AP1000 17x17 envelope 8.426 in square and 0.496 in rod pitch (S4); the AP1000 bottom nozzle is a debris filter bottom nozzle whose flow passages limit debris size (S4)',
               'conventional DFBN flow holes about 0.190 in at about 16 per square inch (S5)'],
    still_guessed=['everything specific to the CNNC prototype: material, hole layout, height, legs', 'whether the CAP1400 assembly keeps the AP1000 envelope'],
    min_wall=1.47,
    min_hole=4.83,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.9),
    role='Bottom end fitting of a CAP1400 (17x17 PWR) fuel assembly: seats the assembly on the lower core plate, anchors the guide thimbles and, through its small flow holes, limits the size of debris entering the bundle (S2, S4).',
    method='A conventional 17x17 debris filter bottom nozzle in the AP1000 envelope (S4): a chamfered square box with a 15 mm perforated top plate, a skirt and four corner legs, two with alignment-pin holes. Flow holes are 4.83 mm (0.190 in, S5) on half the rod pitch, four per rod cell (16.3 per square inch, S5 says about 16), left out of the 25 guide-thimble and instrument cells, which get counterbored thimble-screw holes on the 17x17 pattern (`nf_common.GT_17x17`). The perforated plate is one face (outline plus 1,056 hole wires) extruded once; the holes are drawn as 16-sided polygons (flats at the stated 4.83 mm) to keep the mesh within the 3 GB cap.',
    section_suggestion='a full-size 3 x 3-cell corner of the top plate with one leg (about 40 x 40 x 15 mm, cut down from 68 mm) on D40',
    print_note='The nozzle is 214 mm square: far beyond FT-1. A full-size corner (3 x 3 cells with a leg and its pin hole, about 40 x 40 mm, cut to 15 mm) fits D40 and carries the 4.83 mm flow holes with 1.5 mm ligaments, the feature that sets the debris cut-off. Print the plate face down on the build plate is not possible with the legs; print legs down and let the plate bridge the skirt, or print the plate alone.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
