"""One-piece additively manufactured fuel assembly holddown spring (replacement for the 3-leaf Westinghouse-style spring pack), prototypes (NovaTech, Lynchburg, Virginia). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Additive Manufacturing of SMR Holddown Springs and Upper Nozzle Interfaces: Research Performance Progress Report (AMM Program Review Meeting, December 2020; DOE award DE-SC0017990)', 'NovaTech (Lynchburg, Virginia) / US DOE Office of Nuclear Energy, Advanced Methods for Manufacturing program review', '2020-12',
           'https://www.energy.gov/ne/articles/fy-2020-advanced-methods-manufacturing-program-review-meeting',
           'copyrighted, cited only', "Deck linked from this DOE meeting page (posted 2021-03-02): slide 3 objectives (one-piece AM replacement for a Westinghouse-style fuel assembly holddown spring; fewer parts; match the load-deflection curve; keep interfaces; LCF and SCC performance); slide 4 accomplishments (several one-piece designs, multiple prototype springs fabricated, orientation optimization); slide 5 load-deflection plot 'AM holddown spring prototypes' (standard spring vs. laser prototypes A and B, load in lbf vs. displacement in inches); slides 6-11 low-cycle-fatigue rig, 1/8 x 3/4 x 5 in specimen, surface-finish variants; slide 12 SCC tests (ASTM G38 C-rings in a simulated PWR autoclave; ASTM E647 constant strain); slide 15 milestones; slide 18 adoption (3-leaf and 4-leaf, 15x15 and 17x17, TRL 5). The deck carries a 'NovaTech proprietary information' banner but is posted publicly by DOE; only summary facts are used."),
    Source('S2', 'AP1000 Design Control Document, Tier 2 Chapter 4 Reactor, Rev. 16, Table 4.1-1 (ADAMS ML071580895)', 'Westinghouse Electric Company / US NRC', '2007',
           'https://www.nrc.gov/docs/ML0715/ML071580895.pdf',
           'copyrighted, cited only', '17x17 fuel assembly: overall dimensions 8.426 x 8.426 in; rod pitch 0.496 in; top and bottom grids Alloy 718 (context for the top nozzle envelope)'),
    Source('S3', 'Additive Manufacturing of Nuclear Fuel Assembly End Fittings and Associated Components (Advanced Methods for Manufacturing Newsletter, Issue 12, pp. 27-28)', 'NovaTech (Innovative Technologies International, Inc.) / US DOE Office of Nuclear Energy AMM program', '2020-09',
           'https://www.energy.gov/sites/default/files/2021/02/f82/ne-amm-newletter-sep-2020.pdf',
           'copyrighted, cited only', 'SMR hold-down spring section: single-piece replacement for the 3-leaf Westinghouse-style spring; laser and EB powder bed processes evaluated; shot peening and grinding; multiple prototypes fabricated to pick process and orientation; load tests used to tune ANSYS and LS-Dyna models; Fig. 2 prototype load-deflection curves; Fig. 3 LCF data; AM service providers acknowledged for awards DE-SC0015902, DE-SC0017990, DE-SC0018799'),
]
d = {
    'nozzle_width': Dim(214.0, 'S2 Table 4.1-1: 17x17 assembly 8.426 in square (stated); the top nozzle is taken as the same envelope (est.)', '+-2', note='top nozzle envelope (record: bounds the spring length along one side)'),
    'leaf_t': Dim(3.175, 'est.: S1 slide 7, the 1/8 in thick fatigue specimen is "designed to simulate actual spring geometry"', '+-1', note='leaf thickness'),
    'leaf_w': Dim(19.05, 'est.: S1 slide 7, the 3/4 in wide fatigue specimen', '+-4', note='leaf width'),
    'n_leaves': Dim(3, 'S1 slide 3 and S3: one-piece replacement for the 3-leaf Westinghouse-style spring', '+-0', unit='count', note='leaves'),
    'spring_len': Dim(150.0, 'est.: a spring runs along most of one side of the 214 mm top nozzle from its clamp corner', '+-30', note='spring length, clamp end to the top-leaf tip'),
    'free_height': Dim(40.0, 'est.: S1 slide 5 shows about 1.5 in (38 mm) of working deflection, so the tip stands about 40 mm above the nozzle top', '+-10', note='free height of the top-leaf tip above the nozzle top'),
}
d.update({
    'clamp_len': Dim(30.0, 'est.: clamped length under the clamp and spring screw', '+-10', note='clamp block length'),
    'clamp_hole': Dim(10.5, 'est.: clearance for a 3/8 in spring (clamp) screw', '+-3', note='clamp screw hole'),
    'leaf_gap': Dim(1.0, 'est.: gap that keeps printed leaves apart so they flex separately (the stacked leaves of the conventional pack touch)', '+-0.5', note='gap between printed leaves'),
    'mid_leaf_len': Dim(110.0, 'est.: shorter leaves under the top leaf stiffen the root, as in a conventional leaf pack', '+-25', note='middle leaf length (from the clamp end)'),
    'low_leaf_len': Dim(70.0, 'est.', '+-20', note='bottom leaf length (from the clamp end)'),
})
v = lambda k: float(d[k].value)
MAT = 'Alloy 718 (assumed; alloy not stated)'
refpart.DENSITY.setdefault(MAT, 8.19)

# ---- geometry: spring along +x from the clamp end at x = 0, nozzle top at z = 0, width along y ----
t, g, n = v('leaf_t'), v('leaf_gap'), int(v('n_leaves'))
Lc, L = v('clamp_len'), v('spring_len')
Hc = n * t + (n - 1) * g
zc0 = Hc - t / 2                        # top-leaf centerline at the clamp
rise = (v('free_height') - t / 2) - zc0  # top-leaf centerline rise to the tip
run = L - Lc
R = (run ** 2 + rise ** 2) / (2 * rise)  # circular arc, tangent to the clamp face, through the tip
cz = zc0 + R                            # arc center (above the spring)
lengths = [L, v('mid_leaf_len'), v('low_leaf_len')][:n]


def leaf(k, x_end, m=40):
    Rk = R + k * (t + g)
    phi_end = math.asin(min((x_end - Lc) / Rk, 0.999))
    lo = [(Lc + (Rk + t / 2) * math.sin(p), cz - (Rk + t / 2) * math.cos(p)) for p in [phi_end * i / m for i in range(m + 1)]]
    hi = [(Lc + (Rk - t / 2) * math.sin(p), cz - (Rk - t / 2) * math.cos(p)) for p in [phi_end * (m - i) / m for i in range(m + 1)]]
    pts = [(Lc - 2.0, lo[0][1])] + lo + hi + [(Lc - 2.0, hi[-1][1])]
    return cq.Workplane("XZ").polyline(pts).close().extrude(v('leaf_w') / 2, both=True)


body = cq.Workplane("XZ").rect(Lc, Hc, centered=False).extrude(v('leaf_w') / 2, both=True)
for k, xe in enumerate(lengths):
    body = body.union(leaf(k, xe))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(Lc / 2, 0).circle(v('clamp_hole') / 2).extrude(Hc + 2))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='novatech-am-one-piece-pwr-fuel-holddown-spring-prototypes', sources=S, dims=d,
    name='One-piece additively manufactured PWR fuel-assembly holddown spring (replaces the 3-leaf Westinghouse-style spring pack), prototype',
    catalog_id='novatech-am-one-piece-pwr-fuel-holddown-spring-prototypes',
    material=MAT,
    process='powder bed fusion (laser prototypes A and B; EB also evaluated)',
    grade='D',
    grade_reason='No drawing or photo of the printed spring is public (S1, S3). The model is a plausible one-piece three-leaf spring sized from the 17x17 top-nozzle envelope (S2), the 1/8 x 3/4 in fatigue specimen that S1 says simulates the spring section, and the roughly 1.5 in working deflection on S1 slide 5.',
    plausible=['three leaves fused into one clamp block and separated by 1 mm gaps beyond it',
               'circular-arc leaves of 150, 110 and 70 mm, the top one rising to 40 mm',
               'a 10.5 mm clamp-screw hole through the block; no hooked tip (the conventional top leaf is captured at the far corner)'],
    pins_down=['one printed piece replacing the 3-leaf (or 4-leaf) Westinghouse-style spring pack, same interfaces and load-deflection curve (S1, S3)',
               'target load about 600 lbf at about 1.5 in deflection (S1 slide 5)',
               'leaf section simulated by a 1/8 x 3/4 in fatigue specimen (S1 slide 7)'],
    still_guessed=['the whole form: NovaTech designed several one-piece springs and published none',
                   'length, curvature, leaf count in the printed design and how the leaves join',
                   'alloy (not stated; conventional springs are Alloy 718)'],
    min_wall=3.175,
    min_hole=1.0,
    section_axis='y',
    section_at=0.0,
    view=(0.35, -1, 0.3),
    role='Holds the fuel assembly down against hydraulic lift on its top nozzle while allowing axial growth; one of the spring sets of a 17x17 top nozzle, pressed by the upper core plate (S1)',
    method='One spring set, built as a side profile extruded across the leaf width: a clamp block holding three leaves, each a circular arc tangent to the clamp face; the top leaf rises from the block to a free tip 40 mm above the nozzle top at 150 mm, and two shorter leaves under it follow concentric arcs 1 mm apart. Every size is an estimate from the envelope and the test data in S1; the printed design itself is unpublished.',
    section_suggestion='the clamp block and the first 70 mm of all three leaves, full size, cut to 11 mm wide and printed on its side on T3 (100 x 40 x 11 mm)',
    print_note='At 150 x 19 x 40 mm the spring fits FT-1 whole only at about 0.58x on T3, printed on its side. A full-size piece is more useful: the clamp block and the root of all three leaves, cut to 11 mm wide and laid on its side on T3, which shows whether FT-1 keeps the 1 mm gaps between leaves open. Spring performance depends on surface finish (S1 tested peening, grinding and polishing), so plan on finishing the leaves.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
