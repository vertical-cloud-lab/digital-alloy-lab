"""Fuel-assembly debris filter plate (in-core demonstrator) (Framatome (design), within the EU NUCOBAM consortium coordinated by CEA [S1][S2]). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'NUCOBAM European project: NUclear COmponents based on additive manufacturing', 'CEA and NUCOBAM consortium, EPJ Nuclear Sci. Technol. 11 (2025)', '2025',
           'https://doi.org/10.1051/epjn/2025031',
           'CC BY 4.0', 'abstract (via DOAJ API); full text blocked by captcha'),
    Source('S2', 'NUCOBAM: Increasing nuclear industry profitability and improving safety', 'Innovation News Network (NUCOBAM coordinator article)', '2023-02-13',
           'https://www.innovationnewsnetwork.com/nucobam-increasing-nuclear-industry-profitability-improving-safety-2/29824/',
           'copyrighted, cited only', 'Fig. 3: debris filter photo, cross-section and drawing callouts; valve body photo and drawing'),
    Source('S3', 'NUCOBAM periodic reporting / results', 'European Commission CORDIS (project 945313)', '2024',
           'https://cordis.europa.eu/project/id/945313/reporting',
           'copyrighted, cited only', 'debris filter chosen for its complicated shape; meets irradiation and geometric conformity requirements'),
    Source('S4', 'NUCOBAM project overview, ASME PVP2024', 'NUCOBAM consortium (CEA)', '2024-07',
           'https://nucobam.eu/wp-content/uploads/2024/11/NUCOBAM_PVP_2024-General.pdf',
           'copyrighted, cited only', 'debris filter: complex shape, not pressurized, irradiated; heat treatments; BR2 irradiation 0.5-4.5 dpa'),
    Source('S5', 'NUCOBAM review: dispersion of characterization in process qualification (SMiRT 28)', 'NUCOBAM consortium (CEA)', '2025-08',
           'https://nucobam.eu/wp-content/uploads/2025/12/2025_04_01_SMiRT28_Nucobam_review.pdf',
           'copyrighted, cited only', 'debris filter grid as in-core demonstrator; HIP 1150 C 3 h > 100 MPa'),
]
d = {
    'rib_thickness': Dim(0.45, 'S2 Fig. 3 drawing callout (stated 0.45 +-0.1)', '+-0.1', unit='mm', note='rib (web) thickness'),
    'max_fillet_radius': Dim(0.5, 'S2 Fig. 3 drawing callout (R0.5 MAXI)', 'max', unit='mm', note='max fillet radius'),
    'plate_width': Dim(214, 'est.: PWR 17x17 fuel-assembly bottom nozzle envelope (~214 mm); demonstrator may be reduced size', '+-40', unit='mm', note='plate width (square)'),
    'plate_thickness': Dim(10, 'est.: S2 cross-section photo, two lattice layers', '+-5', unit='mm', note='plate thickness'),
    'cell_size': Dim(3.5, 'est.: S2 photo, ~50-60 cells across the plate', '+-1.5', unit='mm', note='cell size (square cell opening)'),
    'large_through_hole_diameter': Dim(12, 'est.: S2 photo, ~3x cell size, matches guide-tube screw holes', '+-4', unit='mm', note='large through-hole diameter'),
    'number_of_large_holes': Dim(7, 'S2 photo (counted)', '+-0', unit='count', note='number of large holes'),
}
v = lambda k: float(d[k].value)

d.update({
    'patch_cells': Dim(11, 'modeling choice: an 11 x 11-cell representative patch around one large hole (the full ~214 mm plate has ~2,600 cells per layer)', 'n/a', unit='count', note='cells per side of the modeled patch'),
    'lower_layer_h': Dim(5.0, 'est.: S2 cross-section photo, square-cell layer about half the plate thickness', '+-2', note='square-cell layer height'),
    'boss_wall': Dim(1.5, 'est.: S2 photo, a thin solid ring around each large hole', '+-1', note='ring wall around a large hole'),
})

# ---- geometry ----
w, o = v('rib_thickness'), v('cell_size')
p = o + w
n = int(v('patch_cells'))
W = n * p + w
T, hl = v('plate_thickness'), v('lower_layer_h')
x0 = -W / 2.0 + w + o / 2.0
centers = [(x0 + i * p, x0 + j * p) for i in range(n) for j in range(n)]
blk = cq.Workplane("XY").box(W, W, T, centered=(True, True, False))
# lower layer: square cells
blk = blk.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(centers).rect(o, o).extrude(hl + 1))
# upper layer: each cell split into four triangles by an X of ribs of the same thickness
s = (w / 2.0) * math.sqrt(2.0)
a = o / 2.0
tris = []
for cx, cy in centers:
    for k in range(4):
        base = [(-a + s, a), (a - s, a), (0.0, s)]
        c, sn = math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)
        pts = [cq.Vector(cx + c * x - sn * y, cy + sn * x + c * y, hl) for x, y in base]
        tris.append(cq.Solid.extrudeLinear(cq.Wire.makePolygon(pts, close=True), [], cq.Vector(0, 0, T - hl + 1)))
blk = blk.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(tris)))
# one large through-hole with its solid ring, at the patch center
rh = v('large_through_hole_diameter') / 2.0
blk = blk.cut(cq.Workplane("XY").workplane(offset=-1).circle(rh + v('boss_wall')).extrude(T + 2))
blk = blk.union(cq.Workplane("XY").circle(rh + v('boss_wall')).circle(rh).extrude(T))
SHAPE = cq.Workplane("XY").add(blk.val())

part = Part(
    slug='nucobam-framatome-lpbf-316l-debris-filter-demonstrator', sources=S, dims=d,
    name='Fuel-assembly debris filter plate (in-core demonstrator)',
    catalog_id='nucobam-framatome-lpbf-316l-debris-filter-demonstrator',
    material='316L',
    process='LPBF',
    grade='C',
    grade_reason='The rib thickness (0.45 +-0.1 mm) and maximum fillet (R0.5) are toleranced callouts on the published drawing excerpt, and the photos show the two-layer lattice (square cells under an X-rib layer) and the seven large holes (S2 Fig. 3). Cell size and plate thickness are scaled from the photos; the plate size (~214 mm, a 17x17 bottom-nozzle envelope) is an estimate and is not modeled: the model is a representative 11 x 11-cell patch.',
    plausible=['5 mm square-cell layer under a 5 mm X-rib layer (split of the 10 mm thickness estimated)', '1.5 mm solid ring around the large hole',
               'R0.5 fillets at the rib junctions are not modeled'],
    pins_down=['ribs 0.45 +-0.1 mm, fillets R0.5 max (S2 Fig. 3 drawing callouts)', 'a square-cell layer under a layer of X (triangular) ribs (S2 cross-section photo)',
               'seven large round holes in the plate (S2 photo)', 'LPBF 316L in-core demonstrator; material irradiated in BR2 (S2, S4)'],
    still_guessed=['cell size (3.5 mm opening, +-1.5) and plate thickness (10 mm, +-5)', 'outer size of the plate (~214 mm est.), the frame band and the hole layout',
                   'heat treatment route'],
    min_wall=0.45,
    min_hole=1.0,
    section_axis='y',
    section_at=x0 + (n // 2 - 2) * p,
    view=(1, -1, 1.2),
    role='Debris filter at the bottom of a PWR fuel assembly: a fine lattice that stops debris before it reaches the fuel rods; NUCOBAM\'s in-core LPBF demonstrator [S2][S3][S4]',
    method='NUCOBAM\'s coordinator article (S2 Fig. 3) shows the printed plate, a cut view and a drawing excerpt with two callouts: ribs 0.45 +-0.1 mm and fillets R0.5 max. The cut view shows square cells below and X ribs above. The full plate (~214 mm across if it matches a 17x17 bottom nozzle, est.) would have about 2,600 cells per layer, so the model is a representative 11 x 11-cell patch (43.9 mm square, 10 mm thick) around one of the large holes: square cells with 0.45 mm walls in the lower 5 mm, and in the upper 5 mm each cell split into four triangles by an X of 0.45 mm ribs; the 12 mm hole has a 1.5 mm solid ring. The section plane runs through a row of cell centers.',
    section_suggestion='the modeled patch itself (43.9 x 43.9 x 10 mm) fits the T3 plate at full size',
    print_note='The patch prints at full size on T3 (43.9 x 43.9 x 10 mm), with the cells vertical. Its 0.45 mm ribs are near FT-1\'s resolution and the X layer leaves ~1 mm triangular openings to clear of powder: a direct test of whether FT-1 can make this filter. The whole ~214 mm plate would need ~0.2x, which would put the ribs far below the resolution.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.02, angtol=0.2)
