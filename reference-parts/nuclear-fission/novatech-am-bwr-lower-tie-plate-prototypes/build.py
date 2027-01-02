"""Monolithic AM BWR lower tie plate (nose piece + tie plate with debris filter + channel seal), six prototypes (NovaTech (Lynchburg, Virginia)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Additive Manufacturing of BWR Lower Tie Plates (AMM Technical Review Meeting webinar, Dec 17-18, 2019)', 'NovaTech / US DOE Office of Nuclear Energy', '2020-04-23',
           'https://www.energy.gov/sites/default/files/2020/05/f74/ne-additituve-manufacturing-bwr-042320.pdf',
           'US-gov public domain', 'objectives, GE14 basis, concepts A-C, CFD, debris capture'),
    Source('S2', 'Additive Manufacturing of BWR Lower Tie Plates (AMM Technical Review Meeting, Dec 2-3, 2020)', 'NovaTech / US DOE Office of Nuclear Energy', '2021-03-02',
           'https://www.energy.gov/sites/default/files/2021/03/f83/ne-amm-lauren-perhala-gramlich-030221.pdf',
           'US-gov public domain', 'six printed, concept table A-E, flow loops, debris test table, TRL 4'),
    Source('S3', 'US 5,519,746 A, Large BWR fuel channel design (background)', 'General Electric Co.', '1996-05-21',
           'https://patents.google.com/patent/US5519746A/en',
           'US patent (public domain drawings)', 'background: typical BWR fuel assembly (channel) size 5.518 x 5.518 in square by 166.9 in long'),
]
d = {
    'rod_lattice_ge14': Dim(10, 'S1 (10x10, stated)', '+-0', unit='rods per side', note='rod lattice (GE14 basis, Concept A)'),
    'lower_tie_plate_width': Dim(132, 'est.: fits inside a BWR channel (~134.5 mm inner width, est. from [S3])', '+-4', unit='mm', note='lower tie plate width'),
    'overall_height_incl_nose_piece': Dim(200, 'est.: typical BWR lower tie plate with nose piece', '+-60', unit='mm', note='overall height incl. nose piece'),
    'debris_ball_diameter_fully_captured': Dim(3, 'S2: 3-5 mm balls captured 10/10', '+-0', unit='mm', note='debris ball diameter fully captured (E1); the drawn filter holes must be smaller'),
    'typical_bwr_assembly_channel_outer_width': Dim(140.16, "S3 (5.518 in, stated as typical for BWR assemblies; not specific to this plant's fuel)", '+-1', unit='mm', note='typical BWR assembly / channel outer width'),
    'channel_inner_width': Dim(134.5, 'est.: 140.16 mm outer [S3] minus two walls of ~2.5-3 mm', '+-2', unit='mm', note='channel inner width (est.)'),
    'rod_pitch': Dim(12.95, 'est.: 10 rods inside the ~134.5 mm channel less edge gaps (not from an opened source)', '+-0.3', note='rod pitch'),
    'nose_od': Dim(90.0, 'est.: plausible nose piece seated in the fuel support (not in any source)', '+-15', note='nose piece outer diameter'),
    'nose_h': Dim(45.0, 'est.', '+-15', note='nose piece height'),
    'transition_h': Dim(80.0, 'est.: round-to-square transition (S1, S2 slides show a tapered body; sizes not stated)', '+-25', note='transition height'),
    'grid_t': Dim(15.0, 'est.: grid plate with the rod seats', '+-5', note='grid plate thickness'),
    'wall': Dim(3.5, 'est.: printed body wall', '+-1.5', note='body wall thickness'),
    'seat_d': Dim(7.0, 'est.: lower end plug shank seat', '+-1.5', note='rod seat hole'),
    'flow_hole': Dim(6.0, 'est.: flow holes at the nodes between rods', '+-1.5', note='grid flow hole'),
    'water_rod_d': Dim(25.0, 'est.: GE14 has two large water rods, each in a 2 x 2 rod space (general knowledge; not from an opened source)', '+-3', note='water rod seat diameter'),
    'hump_h': Dim(22.0, 'est.: S2 lists Concept A as a single-hump tortuous path; hump height not stated', '+-10', note='filter hump rise'),
    'hump_t': Dim(3.0, 'est.', '+-1', note='filter plate thickness'),
    'filter_hole': Dim(2.6, 'est.: below the 3 mm balls that Concept E1 captured 10/10 (S2)', '+-0.5', note='filter hole diameter'),
    'filter_pitch': Dim(5.0, 'est.', '+-1', note='filter hole pitch'),
    'tear_r': Dim(4.0, 'est.: teardrop bypass hole (Concept A, S2), round end radius', '+-2', note='bypass hole round-end radius'),
    'tear_h': Dim(14.0, 'est.: teardrop length', '+-4', note='bypass hole length'),
    'seal_w': Dim(90.0, 'est.: flat cantilever channel-seal spring (Concept A, S2) across most of each face', '+-20', note='seal spring width'),
    'seal_h': Dim(26.0, 'est.', '+-8', note='seal spring free length'),
    'seal_t': Dim(1.2, 'est.: thin printed spring', '+-0.4', note='seal spring thickness'),
    'seal_gap': Dim(1.5, 'est.: spring stands off the wall so it bears on the channel (132 + 2 x 2.7 = 137.4 mm > 134.5 mm channel)', '+-0.5', note='spring stand-off'),
}
v = lambda k: float(d[k].value)
refpart.DENSITY.setdefault('not stated for Concept A (Concept E: one Alloy 718 and one stainless steel unit, S2; Alloy 718 density used)', 8.19)

# ---- geometry: nose at the bottom (z = 0), round-to-square transition, filter box, grid plate on top ----
W, Htot, wl = v('lower_tie_plate_width'), v('overall_height_incl_nose_piece'), v('wall')
Dn, Hn, Ht, Hg = v('nose_od'), v('nose_h'), v('transition_h'), v('grid_t')
z_t0, z_box0, z_grid = Hn, Hn + Ht, Htot - Hg
nose = cq.Workplane("XY").circle(Dn / 2).circle(Dn / 2 - wl).extrude(Hn + 0.5)
nose = nose.faces("<Z").edges().chamfer(1.5)
outer = cq.Workplane("XY").workplane(offset=z_t0).circle(Dn / 2).workplane(offset=Ht).rect(W, W).loft(combine=True)
inner = (cq.Workplane("XY").workplane(offset=z_t0 - 0.5).circle(Dn / 2 - wl).workplane(offset=Ht + 1.0)
         .rect(W - 2 * wl, W - 2 * wl).loft(combine=True))
body = nose.union(outer.cut(inner))
box = cq.Workplane("XY").workplane(offset=z_box0).rect(W, W).rect(W - 2 * wl, W - 2 * wl).extrude(z_grid - z_box0 + 0.5)
body = body.union(box)
# grid plate: 10 x 10 rod seats, two water-rod seats (2 x 2 rod spaces on the diagonal), flow holes at the nodes
p, n = v('rod_pitch'), int(v('rod_lattice_ge14'))
pos = {(i, j): ((i - (n - 1) / 2) * p, (j - (n - 1) / 2) * p) for i in range(n) for j in range(n)}
wr = [(-p, p), (p, -p)]  # water-rod centers (nodes), each replacing 4 rods
wr_pos = {(i, j) for (i, j), q in pos.items() if min(math.dist(q, c) for c in wr) < p}
rods = [q for k, q in pos.items() if k not in wr_pos]
nodes = [((i - (n - 2) / 2) * p, (j - (n - 2) / 2) * p) for i in range(n - 1) for j in range(n - 1)]
nodes = [q for q in nodes if min(math.dist(q, c) for c in wr) > p]
grid = cq.Workplane("XY").workplane(offset=z_grid).rect(W, W).extrude(Hg)
grid = grid.cut(cq.Workplane("XY").workplane(offset=z_grid - 1).pushPoints(rods).circle(v('seat_d') / 2).extrude(Hg + 2))
grid = grid.cut(cq.Workplane("XY").workplane(offset=z_grid - 1).pushPoints(wr).circle(v('water_rod_d') / 2).extrude(Hg + 2))
grid = grid.cut(cq.Workplane("XY").workplane(offset=z_grid - 1).pushPoints(nodes).circle(v('flow_hole') / 2).extrude(Hg + 2))
body = body.union(grid)
# single-hump filter: a perforated arch across the box (axis along y), crown up
hh, ht = v('hump_h'), v('hump_t')
a = (W - 2 * wl) / 2 + 0.5
zf = z_box0 + 8.0
Rh = (a * a + hh * hh) / (2 * hh)  # arc through (-a, zf), (0, zf + hh), (a, zf)
zc = zf + hh - Rh
N = 40
arc_o = [(x, zc + math.sqrt(Rh ** 2 - x * x)) for x in [(-a + 2 * a * i / N) for i in range(N + 1)]]
arc_i = [(x, zc + math.sqrt((Rh - ht) ** 2 - x * x)) for x, _ in arc_o[::-1]]
hump = cq.Workplane("XZ").polyline(arc_o + arc_i).close().extrude(a, both=True)
fp, fh = v('filter_pitch'), v('filter_hole')
m = int(2 * a / fp)
fpts = [(-a + fp / 2 + i * fp, -a + fp / 2 + j * fp) for i in range(m) for j in range(m)]
hump = hump.cut(cq.Workplane("XY").workplane(offset=zf - ht - 2).pushPoints(fpts).circle(fh / 2).extrude(hh + 2 * ht + 4))
body = body.union(hump)
# teardrop bypass holes, two per face, round end down
tr, tl = v('tear_r'), v('tear_h')
th = math.acos(tr / (tl - tr))
# arc around the round end from the right tangent point to the left one, then the tip (apex) on +z
tear = [(tr * math.cos(t), tr * math.sin(t)) for t in [(math.pi / 2 - th) - (2 * math.pi - 2 * th) * i / 30 for i in range(31)]]
tear = tear + [(0.0, tl - tr)]
zb = z_box0 + 4 + tr
for ang in (0, 90, 180, 270):
    for xo in (-W / 4, W / 4):
        cutter = (cq.Workplane("YZ").workplane(offset=W / 2 - wl - 1).center(xo, zb).polyline(tear).close().extrude(wl + 2)
                  .rotate((0, 0, 0), (0, 0, 1), ang))
        body = body.cut(cutter)
# flat cantilever channel-seal springs, one per face, rooted at the bottom and standing off the wall
sw, sh, st, sg = v('seal_w'), v('seal_h'), v('seal_t'), v('seal_gap')
zs = z_grid - sh - 8.0
for ang in (0, 90, 180, 270):
    leaf = cq.Workplane("XY").workplane(offset=zs).center(W / 2 + sg + st / 2, 0).rect(st, sw).extrude(sh)
    foot = cq.Workplane("XY").workplane(offset=zs).center(W / 2 + (sg + st) / 2 - 0.25, 0).rect(sg + st + 0.5, sw).extrude(3.0)
    body = body.union(leaf.union(foot).rotate((0, 0, 0), (0, 0, 1), ang))
SHAPE = cq.Workplane("XY").add(body.val())
assert fh < v('debris_ball_diameter_fully_captured')

part = Part(
    slug='novatech-am-bwr-lower-tie-plate-prototypes', sources=S, dims=d,
    name='Monolithic AM BWR lower tie plate (nose piece, tie plate with debris filter, channel seal), Concept A on the GE14 10x10 basis (NovaTech)',
    catalog_id='novatech-am-bwr-lower-tie-plate-prototypes',
    material='not stated for Concept A (Concept E: one Alloy 718 and one stainless steel unit, S2; Alloy 718 density used)',
    process='AM (process not stated; LPBF likely, est.) [S2]',
    grade='D',
    grade_reason='No dimension is public. The concept features (single-hump tortuous path, teardrop bypass holes, flat cantilever seal springs; GE14 10x10 basis) are stated in the concept table (S2); the envelope is a typical BWR lower tie plate inside a ~134.5 mm channel (S3), and every size is an estimate.',
    plausible=['single hump drawn as a perforated circular arch (2.6 mm holes on a 5 mm grid) across the filter box',
               'nose, transition and box proportions; the 10 x 10 grid plate with two diagonal water-rod seats and node flow holes',
               'two teardrop bypass holes per face and one flat cantilever seal spring per face'],
    pins_down=['a monolithic printed lower tie plate: nose piece, tie plate with debris filter and channel seal in one part (S1, S2)',
               'Concept A: GE14 10x10 basis, single-hump tortuous path, teardrop bypass hole, flat cantilever seal (S2)',
               'six prototypes printed; Concept E in one Inconel 718 and one stainless steel unit; 3-5 mm balls captured 10/10 (S2)'],
    still_guessed=['every size: width (+-4 mm), height (+-60 mm), nose and transition', 'filter hole size and hump shape', 'seal spring size and stand-off'],
    min_wall=1.2,
    min_hole=2.6,
    section_axis='y',
    section_at=2.5,
    view=(1, -1, 0.6),
    role='Bottom end of a BWR fuel assembly: seats in the fuel support, carries the fuel rods and water rods, filters debris from the inlet flow and seals the gap to the channel (S1, S2).',
    method='Built bottom-up: a round nose piece, a lofted round-to-square transition, a square box that holds the filter and carries the channel-seal springs, and a grid plate with the 10 x 10 rod seats (two 2 x 2 water-rod seats on the diagonal, as in GE14) and node flow holes. Concept A\'s single hump is a perforated arch; the teardrop bypass holes are cut through the box walls; the flat cantilever seals are thin plates rooted at their lower edge 1.5 mm off each face. All sizes are estimates (S1 and S2 show photos and cross-sections without dimensions).',
    section_suggestion='a full-size corner of the grid plate and box with one seal spring and part of the hump (about 45 x 40 x 15 mm) on D40',
    print_note='The part is about 137 x 137 x 200 mm, far beyond FT-1. Full-size test pieces: (1) a strip of the perforated hump (2.6 mm holes in a 3 mm arch) on T3, which is the debris-capture feature; (2) a corner of the box with a 1.2 mm cantilever seal spring standing 1.5 mm off the wall, to check that the gap prints open. Print the spring upright so its free edge is at the top.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
