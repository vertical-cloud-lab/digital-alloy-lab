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
           'copyrighted, cited only', "KKL small-bore piping bracket: goal of a high natural frequency; two separate printed pieces, a main bracket and a head bracket, plus clamps for the main-line pipe; topology optimization in nTopology inside the printer's build volume; stress and modal analysis; LPBF; support removal, surface finishing and machining of critical surfaces; bolted connections torqued at installation and a validation of function afterwards; photo captions 'Initial situation of the small-bore pipe with a drain valve, attached to the main line' and 'Final assembly mounted on the main line, small bore line and drain valve'. No dimension, pipe size, alloy or printer is stated"),
]
d = {
    'pipe_outer_diameter_supported': Dim(33.4, 'est.: the small-bore line with the drain valve (S1), assumed 1 in. NPS (0.5-2 in. range)', '+-25', unit='mm', note='small-bore (branch) pipe outer diameter'),
    'main_pipe_od': Dim(114.3, 'est.: main line assumed NPS 4; the main-line clamps were printed on one build plate with the head bracket (S1), so the line is at most a few inches', '+-55', unit='mm', note='main-line pipe outer diameter'),
    'bracket_envelope': Dim(250, 'est.: each piece was designed to fit the printer build volume (S1), which is not named; 250 mm is an EOS M 290-class plate', '+-75', unit='mm', note='largest piece must fit this build plate'),
}
v = lambda k: float(d[k].value)

MAT = 'not stated (stainless steel assumed; 316L density used)'
refpart.DENSITY.setdefault(MAT, 7.95)
# S1 gives the layout (a main bracket on the main line, a head bracket at the drain valve on the small-bore line, and
# clamps for the main line) but no dimension; everything below is a generic topology-optimized frame with that layout
d.update({
    'clamp_t': Dim(8.0, 'est.: saddle and clamp wall on the main line', '+-3', note='main-line saddle and clamp radial thickness'),
    'clamp_w': Dim(30.0, 'est.: saddle and clamp width along the main line', '+-10', note='main-line saddle and clamp width'),
    'saddle_x': Dim(60.0, 'est.: the two saddles straddle the branch connection on the main line', '+-25', note='saddle position along the main line, +-x from the branch'),
    'lug_len': Dim(16.0, 'est.: bolted lugs at the clamp split', '+-5', note='clamp lug projection'),
    'lug_h': Dim(12.0, 'est.', '+-4', note='clamp lug height'),
    'lug_bolt': Dim(9.0, 'est.: clearance for M8 bolts', '+-2', note='bolt hole diameter (clamps, pad, head bracket)'),
    'valve_drop': Dim(110.0, 'est.: from the main-line surface to the head bracket just above the drain valve', '+-50', note='head bracket height below the main-line surface'),
    'head_t': Dim(6.0, 'est.: head bracket ring wall', '+-2', note='head bracket ring wall'),
    'head_h': Dim(25.0, 'est.: head bracket ring height along the small-bore line', '+-10', note='head bracket ring height'),
    'pad_off': Dim(25.0, 'est.: the bolting pad stands off to one side of the small-bore line', '+-10', note='pad face offset from the small-bore pipe surface'),
    'pad_w': Dim(40.0, 'est.', '+-10', note='bolting pad width and height'),
    'pad_t': Dim(12.0, 'est.', '+-4', note='bolting pad thickness'),
    'strut_d_base': Dim(12.0, 'est.: struts from the saddles', '+-4', note='strut diameter at the saddles'),
    'strut_d_top': Dim(9.0, 'est.: struts at the pad', '+-3', note='strut diameter at the pad'),
    'foot_angle': Dim(35.0, 'est.: side feet on each saddle, either side of its bottom', '+-15', unit='deg', note='saddle foot angle from the bottom'),
    'node_x': Dim(32.0, 'est.: the struts from each saddle merge at one node', '+-10', note='strut node position, +-x'),
    'node_y': Dim(30.0, 'est.: nodes lean toward the pad side', '+-10', note='strut node position, y'),
    'node_z': Dim(-112.0, 'est.: about halfway from the saddles down to the pad', '+-25', note='strut node height (main-line axis at 0)'),
})

# ---- geometry: main-line axis along x at the origin; the small-bore line hangs from its bottom along -z ----
Rm, Rb = v('main_pipe_od') / 2.0, v('pipe_outer_diameter_supported') / 2.0
ct, cw, sx = v('clamp_t'), v('clamp_w'), v('saddle_x')
Ro = Rm + ct
lh, ll, lb = v('lug_h'), v('lug_len'), v('lug_bolt')
zh = -(Rm + v('valve_drop'))          # head bracket center
yp = Rb + v('pad_off')                # pad face toward the small-bore line
pw, pt = v('pad_w'), v('pad_t')
GAP = 0.5                             # the pieces are separate prints; leave a hairline between them


def half_ring(x0, upper):
    r = cq.Workplane("YZ").workplane(offset=x0 - cw / 2.0).circle(Ro).circle(Rm).extrude(cw)
    keep = cq.Workplane("XY").box(cw + 2, 2 * Ro + 2, Ro + 1, centered=(True, True, False)).translate((x0, 0, 0 if upper else -Ro - 1))
    r = r.intersect(keep)
    zc = lh / 2.0 if upper else -lh / 2.0
    for sy in (1, -1):
        lug = cq.Workplane("XY").box(cw, ll + 2.0, lh).translate((x0, sy * (Ro + ll / 2.0 - 1.0), zc))
        r = r.union(lug)
        r = r.cut(cq.Workplane("XY").circle(lb / 2.0).extrude(lh + 2).translate((x0, sy * (Ro + ll / 2.0), zc - lh / 2.0 - 1)))
    r = r.cut(cq.Workplane("YZ").workplane(offset=x0 - cw).circle(Rm).extrude(2 * cw))
    return r.translate((0, 0, GAP / 2.0 if upper else -GAP / 2.0))


def strut(p, q, r0, r1):
    a, b = cq.Vector(*p), cq.Vector(*q)
    if abs(r0 - r1) < 1e-6:
        sol = cq.Solid.makeCylinder(r0, (b - a).Length, a, (b - a).normalized())
    else:
        sol = cq.Solid.makeCone(r0, r1, (b - a).Length, a, (b - a).normalized())
    return sol.fuse(cq.Solid.makeSphere(r0, a)).fuse(cq.Solid.makeSphere(r1, b))


# main bracket: two saddles under the main line, a strut frame and a bolting pad beside the small-bore line
rb, rt = v('strut_d_base') / 2.0, v('strut_d_top') / 2.0
rm_ = (rb + rt) / 2.0
rmid = Rm + ct / 2.0
phi = math.radians(v('foot_angle'))
pad_c = (0.0, yp + GAP + pt / 2.0, zh)
pad = cq.Workplane("XY").box(pw, pt, pw).translate(pad_c)
main = half_ring(sx, False).union(half_ring(-sx, False)).union(pad)
solids = []
for s in (1, -1):
    node = (s * v('node_x'), v('node_y'), v('node_z'))
    for f in ((s * sx, rmid * math.sin(phi), -rmid * math.cos(phi)), (s * sx, -rmid * math.sin(phi), -rmid * math.cos(phi)), (s * sx, 0.0, -rmid)):
        solids.append(strut(f, node, rb, rm_))
    for dz in (pw / 2.0 - rt, -(pw / 2.0 - rt)):
        solids.append(strut(node, (s * (pw / 2.0 - rt), pad_c[1], zh + dz), rm_, rt))
solids.append(strut((v('node_x'), v('node_y'), v('node_z')), (-v('node_x'), v('node_y'), v('node_z')), rm_, rm_))
frame = solids[0]
for s_ in solids[1:]:
    frame = frame.fuse(s_)
main = main.union(cq.Workplane("XY").add(frame.clean()))
main = main.cut(cq.Workplane("YZ").workplane(offset=-2 * sx).circle(Rm).extrude(4 * sx))      # keep the main-line bore clear
for bx in (pw / 4.0, -pw / 4.0):
    main = main.cut(cq.Workplane("XZ").workplane(offset=-(yp + pt + 5)).center(bx, zh).circle(lb / 2.0).extrude(pt + 10))

# head bracket: a pinch ring on the small-bore line with a tab bolted to the pad
hr = Rb + v('head_t')
hh = v('head_h')
head = cq.Workplane("XY").workplane(offset=zh - hh / 2.0).circle(hr).circle(Rb).extrude(hh)
head = head.union(cq.Workplane("XY").box(pw - 10.0, yp - hr + 2.0, hh).translate((0, (hr - 2.0 + yp) / 2.0, zh)))
head = head.union(cq.Workplane("XY").box(16.0, 14.0, hh).translate((0, -(hr + 5.0), zh)))     # pinch lugs
head = head.cut(cq.Workplane("XY").box(2.0, hr + 20.0, hh + 2).translate((0, -(hr + 20.0) / 2.0, zh)))   # slit
head = head.cut(cq.Workplane("YZ").workplane(offset=-12).center(-(hr + 6.0), zh).circle(4.5).extrude(24))   # pinch bolt
head = head.cut(cq.Workplane("XY").workplane(offset=zh - hh).circle(Rb).extrude(2 * hh))
for bx in (pw / 4.0, -pw / 4.0):
    head = head.cut(cq.Workplane("XZ").workplane(offset=-(yp + 1)).center(bx, zh).circle(lb / 2.0).extrude(yp))

clamps = [half_ring(sx, True), half_ring(-sx, True)]
SHAPE = cq.Workplane("XY").add(cq.Compound.makeCompound([main.val(), head.val()] + [c.val() for c in clamps]))

part = Part(
    slug='kkl-am-topology-optimized-small-bore-piping-bracket-leibstadt', sources=S, dims=d,
    name='Topology-optimized LPBF small-bore piping bracket (main bracket, head bracket and main-line clamps)',
    catalog_id='kkl-am-topology-optimized-small-bore-piping-bracket-leibstadt',
    material=MAT,
    process='LPBF',
    grade='D',
    grade_reason='S1 gives the layout but no dimension: two printed pieces, a main bracket and a head bracket, with clamps for the main-line pipe, supporting a small-bore line and its drain valve off the main line. Pipe sizes, the strut layout and every dimension are assumed, and S1\'s photos were not used for scaling.',
    plausible=['a main bracket that saddles the main line either side of the branch and carries a strut frame down to a bolting pad beside the drain valve; a head bracket that pinches the small-bore line and bolts to the pad; two main-line clamp halves', 'pipe sizes: NPS 4 main line and NPS 1 small-bore line'],
    pins_down=['a small-bore piping bracket for KKL, designed by topology optimization (nTopology) for a high natural frequency, checked by stress and modal analysis and printed by LPBF (S1)', 'two printed pieces, a main bracket and a head bracket, plus clamps for the main-line pipe; supports removed, surfaces finished and critical surfaces machined (S1)', 'installed on a main line, a small-bore line and a drain valve at Leibstadt, bolts torqued, and validated after installation (S1)'],
    still_guessed=['every dimension, both pipe sizes and the strut layout', 'alloy and printer', 'the installation date'],
    min_wall=6.0,
    min_hole=9.0,
    section_axis='x',
    section_at=0.0,
    view=(1, -1.2, 0.5),
    role='Bracket that ties a small-bore drain line and its valve back to the main line at Leibstadt (KKL), raising the natural frequency of the branch against vibration fatigue [S1]',
    method='S1 (AM Chronicle) describes the KKL bracket in text and photo captions: a small-bore pipe with a drain valve attached to a main line; a new bracket made of two pieces (a main bracket and a head bracket) with clamps for the main-line pipe, topology-optimized in nTopology inside the printer build volume, verified by stress and modal analysis, printed by LPBF, then support-removed, surface-finished, machined on critical surfaces and installed with torqued bolts. No dimension or pipe size is stated, so the layout is drawn with assumed sizes: an NPS 4 main line with two 30 mm-wide saddles 60 mm either side of an NPS 1 branch hanging below it; from each saddle three tapered struts merge at a node, and each node sends two struts to a 40 x 12 x 40 mm bolting pad beside the branch 110 mm below the main line, with a cross strut between the nodes. The head bracket is a 6 mm pinch ring, 25 mm tall, on the branch, with a tab bolted to the pad by two M8 bolts; the clamps are the upper halves of the saddles, bolted through 16 mm lugs. The pieces are separate solids with a 0.5 mm gap.',
    section_suggestion='a strut node (three saddle struts merging) with 20 mm of each strut, about 50 x 40 x 11 mm, on the T3 plate; or the head bracket whole, which is about 40 x 85 x 25 mm',
    print_note='The assembly is about 150 x 160 x 250 mm, so FT-1 takes it whole only at a small scale. The strut nodes are the typical LPBF feature: print a node at full size on T3 to see whether the 9-12 mm struts hold their shape without support; the head bracket is the one piece near FT-1 size.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
