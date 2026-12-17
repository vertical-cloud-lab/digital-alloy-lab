"""Topology-optimized LPBF small-bore piping bracket (Kernkraftwerk Leibstadt AG (KKL)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Transforming nuclear power: the game-changing potential of additive manufacturing', 'AM Chronicle', '2024',
           'https://amchronicle.com/insights/transforming-nuclear-power-the-game-changing-potential-of-additive-manufacturing',
           'copyrighted, cited only', 'KKL small-bore piping bracket, nTopology topology optimization, stress and modal analysis, LPBF (content via search summary; direct fetch 403)'),
]
d = {
    'pipe_outer_diameter_supported': Dim(33.4, 'est.: small-bore line, assumed 1 in. NPS (0.5-2 in. range)', '+-25', unit='mm', note='pipe outer diameter supported'),
    'bracket_envelope': Dim(150, 'est.: fits a typical LPBF build plate', '+-75', unit='mm', note='bracket envelope'),
}
v = lambda k: float(d[k].value)

MAT = 'not stated (stainless steel assumed; 316L density used)'
refpart.DENSITY.setdefault(MAT, 7.95)
# the article's figures were not readable (S1); everything below is a generic topology-optimized small-bore bracket
d.update({
    'plate_l': Dim(100.0, 'est.: base plate bolted to a stiff structure, within the 150 mm envelope', '+-30', note='base plate length (x)'),
    'plate_w': Dim(60.0, 'est.', '+-20', note='base plate width (y)'),
    'plate_t': Dim(10.0, 'est.', '+-4', note='base plate thickness'),
    'plate_bolt': Dim(11.0, 'est.: clearance for M10 anchor bolts', '+-2', note='base plate bolt hole'),
    'plate_bolt_x': Dim(38.0, 'est.', '+-10', note='bolt hole position, +-x'),
    'plate_bolt_y': Dim(18.0, 'est.', '+-8', note='bolt hole position, +-y'),
    'pipe_axis_z': Dim(120.0, 'est.: pipe axis height above the mounting face, so the clamp tops out near the 150 mm envelope', '+-40', note='pipe axis height'),
    'clamp_t': Dim(8.0, 'est.: clamp ring wall', '+-3', note='clamp ring radial thickness'),
    'clamp_w': Dim(30.0, 'est.: clamp ring width along the pipe', '+-10', note='clamp ring width'),
    'lug_len': Dim(16.0, 'est.: bolted lugs at the split of the clamp', '+-5', note='clamp lug projection'),
    'lug_h': Dim(12.0, 'est.', '+-4', note='clamp lug height'),
    'lug_bolt': Dim(9.0, 'est.: clearance for M8 clamp bolts', '+-2', note='clamp lug bolt hole'),
    'strut_d_base': Dim(12.0, 'est.: lower struts of a topology-optimized bracket for a ~1 in line', '+-4', note='strut diameter at the base'),
    'strut_d_top': Dim(9.0, 'est.: upper struts', '+-3', note='strut diameter at the clamp'),
    'foot_x': Dim(22.0, 'est.: strut feet inboard of the anchor bolts', '+-10', note='strut foot position, +-x'),
    'foot_y': Dim(15.0, 'est.', '+-8', note='strut foot position, +-y'),
    'node_x': Dim(12.0, 'est.: the two strut pairs merge at nodes under the clamp', '+-8', note='strut node position, +-x'),
    'node_z': Dim(70.0, 'est.', '+-20', note='strut node height'),
    'side_z': Dim(-5.0, 'est.: upper side struts meet the clamp ring just below its mid-height', '+-10', note='side strut attachment height, relative to the pipe axis'),
})

# ---- geometry ----
Rp = v('pipe_outer_diameter_supported') / 2.0
zc, ct, cw = v('pipe_axis_z'), v('clamp_t'), v('clamp_w')
Ro = Rp + ct
plate = cq.Workplane("XY").box(v('plate_l'), v('plate_w'), v('plate_t'), centered=(True, True, False))
bx, by = v('plate_bolt_x'), v('plate_bolt_y')
plate = plate.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints([(sx * bx, sy * by) for sx in (1, -1) for sy in (1, -1)])
                  .circle(v('plate_bolt') / 2.0).extrude(v('plate_t') + 2))
ring = cq.Workplane("YZ").workplane(offset=-cw / 2.0).center(0, zc).circle(Ro).extrude(cw)
for s in (1, -1):
    yl = s * (Ro + v('lug_len') / 2.0 - 2.0)
    lug = cq.Workplane("XY").box(cw, v('lug_len'), v('lug_h')).translate((0, yl, zc))
    lug = lug.cut(cq.Workplane("XY").circle(v('lug_bolt') / 2.0).extrude(v('lug_h') + 2).translate((0, s * (Ro + v('lug_len') / 2.0), zc - v('lug_h') / 2.0 - 1)))
    ring = ring.union(lug)


def strut(p, q, r0, r1):
    a, b = cq.Vector(*p), cq.Vector(*q)
    s = cq.Solid.makeCone(r0, r1, (b - a).Length, a, (b - a).normalized())
    return s.fuse(cq.Solid.makeSphere(r0, a)).fuse(cq.Solid.makeSphere(r1, b))


rb, rt = v('strut_d_base') / 2.0, v('strut_d_top') / 2.0
zt = v('plate_t')
nodes = [(sx * v('node_x'), 0.0, v('node_z')) for sx in (1, -1)]
solids = []
for sx, node in zip((1, -1), nodes):
    for sy in (1, -1):
        solids.append(strut((sx * v('foot_x'), sy * v('foot_y'), zt - rb / 2.0), node, rb, (rb + rt) / 2.0))     # base pair
        solids.append(strut(node, (sx * v('node_x') / 2.0, sy * (Ro - ct / 2.0), zc + v('side_z')), (rb + rt) / 2.0, rt))  # to the ring side
    solids.append(strut(node, (sx * v('node_x') / 2.0, 0.0, zc - Ro + ct / 2.0), (rb + rt) / 2.0, rt))           # to the ring bottom
frame = solids[0]
for s_ in solids[1:]:
    frame = frame.fuse(s_)
body = plate.union(ring).union(cq.Workplane("XY").add(frame.clean()))
body = body.cut(cq.Workplane("YZ").workplane(offset=-cw).center(0, zc).circle(Rp).extrude(2 * cw))   # pipe bore
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='kkl-am-topology-optimized-small-bore-piping-bracket-leibstadt', sources=S, dims=d,
    name='Topology-optimized LPBF small-bore piping bracket',
    catalog_id='kkl-am-topology-optimized-small-bore-piping-bracket-leibstadt',
    material=MAT,
    process='LPBF',
    grade='D',
    grade_reason='Nothing about the shape or size is readable: the article that shows the bracket (S1) refused direct fetches, and its content is known only from a search summary (topology-optimized with nTopology, verified by stress and modal analysis, printed by LPBF). The model is a generic strut bracket for a 1 in line in a 150 mm envelope.',
    plausible=['the whole geometry: a bolted base plate, branching tapered struts (four from the plate merging at two nodes, then to the clamp) and a split clamp ring with bolted lugs on a 1 in (33.4 mm) pipe'],
    pins_down=['a small-bore piping bracket for KKL, designed by topology optimization (nTopology), checked by stress and modal analysis and printed by LPBF (S1)'],
    still_guessed=['every dimension, the pipe size and the strut layout', 'alloy', 'whether it was installed'],
    min_wall=8.0,
    min_hole=9.0,
    section_axis='x',
    section_at=0.0,
    view=(1, -1, 0.6),
    role='Bracket that stiffens a small-bore pipe connection against vibration fatigue at Leibstadt (KKL) [S1]',
    method='The only source is a search summary of an AM Chronicle article (S1): a KKL small-bore piping bracket designed by topology optimization in nTopology, verified by stress and modal analysis, and printed by LPBF. With no figure, the bracket is drawn as a generic optimized strut frame in the researcher\'s 150 mm envelope for an assumed 1 in line: a 100 x 60 mm plate with four M10 holes, four tapered struts that merge in pairs at two nodes, and from each node three struts to the bottom and sides of a 30 mm-wide split clamp ring with M8 lugs. Struts are cone frustums with spherical joints.',
    section_suggestion='a strut node (two base struts merging) with 20 mm of each strut, about 50 x 40 x 11 mm, on the T3 plate',
    print_note='The bracket is about 100 x 82 x 145 mm, so FT-1 takes it whole only at about 0.19x (D40). Topology-optimized struts are the typical LPBF feature: print a node at full size on T3, or the whole bracket at the best scale to see whether the 9-12 mm struts hold their shape without supports.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
