"""3D-printed anti-vibration pipe supports (Ringhals AB (Vattenfall)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Expanding nuclear power layer by layer', 'RISE Research Institutes of Sweden', '2024',
           'https://www.ri.se/en/expanding-nuclear-power-layer-by-layer',
           'copyrighted, cited only', 'supports printed at RISE installed in Ringhals 3 and 4 spring-summer 2024; PBF-LB and 316L qualification; photos credited to Ringhals'),
    Source('S2', '3D-Druck haelt schwedische Kernkraftwerke in Schuss', '3Dnatives', '2025-05-19',
           'https://www.3dnatives.com/de/3d-druck-haelt-schwedische-kernkraftwerke-in-schuss-190520251/',
           'copyrighted, cited only', 'photo caption: 3D-printed pipe holders before installation at Ringhals 3; low-pressure parts only'),
    Source('S3', '3D-printade delar ska saekra framtiden foer Ringhals', 'SVT Nyheter Halland', '2025-05-23',
           'https://www.svt.se/nyheter/lokalt/halland/3d-printade-delar-ska-sakra-framtiden-for-ringhals',
           'copyrighted, cited only', 'metal parts printed with RISE; own spare-part production; video of printer'),
    Source('S4', '3D-printed components secure the future of nuclear power', 'Vattenfall', '2025-04-28',
           'https://group.vattenfall.com/press-and-media/newsroom/2025/3d-printed-components-secure-the-future-of-nuclear-power/',
           'copyrighted, cited only', "photo caption: 3D-printed pipe supports before installation at Ringhals 3; AM components installed in all three Swedish plants, so far only where not exposed to high pressure; Ringhals co-financed a RISE-managed printer in 2017; plans virtual stores of CAD models (read through the lab's network on 2026-12-18)"),
    Source('S5', '3-D Printing Nuclear Reactors', 'The Breakthrough Institute (Breakthrough Journal No. 20)', '2024',
           'https://thebreakthrough.org/journal/no-20-spring-2024/3-d-printing-nuclear-reactors',
           'copyrighted, cited only', 'attributes Ringhals anti-vibration supports to Framatome (conflicts with S1)'),
]
d = {
    'run_pipe_outer_diameter': Dim(114, 'est.: S1 installed photo, run pipe ~160 px vs hand wheel ~435 px, assuming a ~280 mm hand wheel (typical for a small globe valve); nearest size NPS 4', '+-25', unit='mm', note='run pipe outer diameter'),
    'branch_pipe_outer_diameter': Dim(60, 'est.: S1 installed photo, branch ~80 px with the same scale; nearest size NPS 2', '+-15', unit='mm', note='branch pipe outer diameter'),
    'support_height': Dim(350, 'est.: S1 installed photo, ~545 px with the same scale', '+-100', unit='mm', note='support height (run-pipe clamps to branch clamp)'),
    'support_width_across_the_two_run_pipe_cl': Dim(300, 'est.: S1 installed photo, ~460 px with the same scale', '+-90', unit='mm', note='support width across the two run-pipe clamps'),
    'arm_count': Dim(2, 'S1 photos (two curved arms per support)', 'exact', unit='count', note='arm count'),
}
v = lambda k: float(d[k].value)

d['support_width'] = d.pop('support_width_across_the_two_run_pipe_cl')
d.update({
    'band_t': Dim(10.0, 'est.: radial thickness of the bolted clamp bands (S1 installed photo shows bands thinner than the arms)', '+-4', note='clamp band radial thickness'),
    'band_w': Dim(40.0, 'est.: axial width of each clamp band, about the arm thickness', '+-15', note='clamp band width'),
    'arm_d_top': Dim(40.0, 'est.: researcher shape notes, arms about 25-40 mm thick, thickest at the run-pipe bands', '+-10', note='arm diameter at the run-pipe band'),
    'arm_d_bot': Dim(28.0, 'est.: arms taper toward the branch clamp (S1 photo)', '+-8', note='arm diameter at the branch clamp'),
    'branch_clamp_h': Dim(40.0, 'est.: height of the split clamp around the branch, about the arm thickness', '+-15', note='branch clamp height'),
    'lug_len': Dim(24.0, 'est.: bolted lug projecting from each clamp (hex nuts visible in S1)', '+-8', note='bolt lug projection'),
    'lug_h': Dim(30.0, 'est.: bolt lug height', '+-10', note='bolt lug height'),
    'bolt_hole_run': Dim(14.0, 'est.: clearance hole for M12 clamp bolts', '+-3', note='bolt hole, run-pipe bands'),
    'bolt_hole_branch': Dim(11.0, 'est.: clearance hole for M10 clamp bolts', '+-3', note='bolt hole, branch clamp'),
    'arm_drop': Dim(0.55, 'est.: S1 photo, the arms run nearly straight down for about half the height before turning inward', '+-0.15', unit='fraction of the height', note='Bezier control point: straight-down part of the arm'),
})

# ---- geometry ----
# run pipe along x at z = 0, branch pipe straight down (-z) at x = y = 0; the support is a single printed piece
R_run, R_br = v('run_pipe_outer_diameter') / 2.0, v('branch_pipe_outer_diameter') / 2.0
bt, bw = v('band_t'), v('band_w')
H, W = v('support_height'), v('support_width')
z_top = R_run + bt
z_bot = z_top - H                      # bottom of the branch clamp
hb = v('branch_clamp_h')
zc_br = z_bot + hb / 2.0               # branch clamp mid-height
xb = W / 2.0 - bw / 2.0                # run-pipe band centers at +-xb


def band_run(x0):
    b = cq.Workplane("YZ").workplane(offset=x0 - bw / 2.0).circle(R_run + bt).circle(R_run).extrude(bw)
    for s in (1, -1):
        y = s * (R_run + bt + v('lug_len') / 2.0 - 2.0)
        lug = cq.Workplane("XY").box(bw, v('lug_len'), v('lug_h')).translate((x0, y, 0))
        lug = lug.cut(cq.Workplane("XY").circle(v('bolt_hole_run') / 2.0).extrude(v('lug_h') + 2)
                      .translate((x0, s * (R_run + bt + v('lug_len') / 2.0), -v('lug_h') / 2.0 - 1)))
        b = b.union(lug)
    return b


def band_branch():
    b = cq.Workplane("XY").workplane(offset=z_bot).circle(R_br + bt).circle(R_br).extrude(hb)
    for s in (1, -1):
        y = s * (R_br + bt + v('lug_len') / 2.0 - 2.0)
        lug = cq.Workplane("XY").box(v('lug_h'), v('lug_len'), hb).translate((0, y, zc_br))
        lug = lug.cut(cq.Workplane("YZ").circle(v('bolt_hole_branch') / 2.0).extrude(v('lug_h') + 2)
                      .translate((-v('lug_h') / 2.0 - 1, s * (R_br + bt + v('lug_len') / 2.0), zc_br)))
        b = b.union(lug)
    return b


def bezier(p0, p1, p2, p3, n):
    out = []
    for i in range(n + 1):
        t = i / n
        a, b_, c, e = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        out.append(tuple(a * p0[k] + b_ * p1[k] + c * p2[k] + e * p3[k] for k in range(3)))
    return out


def arm(s):
    """Tapered arm as a chain of cone frustums with spheres at the joints, from a run-pipe band down and inward
    to the branch clamp."""
    p0 = (s * xb, 0.0, -R_run - 0.5 * bt)
    p3 = (s * (R_br + 0.5 * bt), 0.0, zc_br)
    p1 = (s * xb, 0.0, p0[2] - v('arm_drop') * (p0[2] - p3[2]))
    p2 = (s * (R_br + 0.5 * bt + 0.6 * (xb - R_br)), 0.0, zc_br)
    pts = bezier(p0, p1, p2, p3, 10)
    r0, r1 = v('arm_d_top') / 2.0, v('arm_d_bot') / 2.0
    rad = [r0 + (r1 - r0) * i / (len(pts) - 1) for i in range(len(pts))]
    solid = None
    for i in range(len(pts) - 1):
        a, b_ = cq.Vector(*pts[i]), cq.Vector(*pts[i + 1])
        L = (b_ - a).Length
        seg = cq.Solid.makeCone(rad[i], rad[i + 1], L, a, (b_ - a).normalized())
        sph = cq.Solid.makeSphere(rad[i], a)
        solid = seg.fuse(sph) if solid is None else solid.fuse(seg).fuse(sph)
    solid = solid.fuse(cq.Solid.makeSphere(rad[-1], cq.Vector(*pts[-1])))
    return cq.Workplane("XY").add(solid.clean())


body = band_run(xb).union(band_run(-xb)).union(band_branch()).union(arm(1)).union(arm(-1))
# clear the pipe bores (the arm ends reach into them)
body = body.cut(cq.Workplane("YZ").workplane(offset=-W).circle(R_run).extrude(2 * W))
body = body.cut(cq.Workplane("XY").workplane(offset=z_bot - 10).circle(R_br).extrude(H))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='ringhals-rise-am-anti-vibration-pipe-supports-ringhals-3-4', sources=S, dims=d,
    name='3D-printed anti-vibration pipe supports',
    catalog_id='ringhals-rise-am-anti-vibration-pipe-supports-ringhals-3-4',
    material='316L',
    process='LPBF (PBF-LB; est.: the AM route Ringhals qualified, S1)',
    grade='D',
    grade_reason='No dimension is published. Ringhals\' photo of the installed support (S1) fixes the layout (two tapered arms from bolted bands on a horizontal run pipe, merging into a clamp on the vertical branch above a hand-wheel valve); its size rests on an assumed ~280 mm hand wheel, so every length is +-25-30 %.',
    plausible=['arm sections (40 tapering to 28 mm round) and their Bezier paths', 'clamp bands 10 mm thick and 40 mm wide with bolted lugs (M12 and M10 clearance holes)',
               'the split of each band into two halves is not modeled (bands and lugs drawn as one piece)'],
    pins_down=['two arms per support, from two bands on the run pipe (one each side of the branch) to one clamp on the branch (S1 photos)',
               'run pipe ~NPS 4 and branch ~NPS 2, support ~350 mm tall and ~300 mm wide (scaled from S1 with an assumed hand-wheel size)',
               'installed in Ringhals 3 and 4 in 2024, printed by RISE (S1)'],
    still_guessed=['absolute scale (from an assumed hand-wheel diameter)', 'arm cross-sections and paths (topology-optimized in reality)',
                   'clamp and lug details', 'alloy and process (316L by PBF-LB is the route Ringhals qualified, S1; not stated for the supports)'],
    min_wall=10.0,
    min_hole=11.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.6),
    role='Anti-vibration support that ties a small branch line (with its hand-wheel valve) to the run pipe it branches from, in service at Ringhals 3 and 4 since 2024 [S1]',
    method='No drawing or dimension is published. The researcher scaled Ringhals\' photo of the installed support (S1) from the valve hand wheel (assumed ~280 mm): run pipe ~114 mm (NPS 4), branch ~60 mm (NPS 2), ~350 mm tall and ~300 mm across. The model puts a 40 mm-wide bolted band on the run pipe each side of the branch, and a 40 mm-tall bolted clamp on the branch 350 mm below the top of the bands. Each arm is a chain of cone frustums with spheres at the joints along a cubic Bezier curve that drops straight down from its band for about half the height and then turns inward to the branch clamp, tapering from 40 to 28 mm. The pipe bores are cut through everything last. The real arms are topology-optimized and organic; this is their layout, not their shape.',
    section_suggestion='an 11 mm-thick slice through one arm where it joins a run-pipe band (about 100 x 47 mm), on the T3 plate',
    print_note='The support is about 300 x 180 x 350 mm, far beyond FT-1 (best about 0.08x, on the D40 plate). Print a full-size slice of the arm-to-band junction on T3 to test the thick organic section and its fillet, or the whole support at small scale as a shape model (thin lugs will be lost).',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
