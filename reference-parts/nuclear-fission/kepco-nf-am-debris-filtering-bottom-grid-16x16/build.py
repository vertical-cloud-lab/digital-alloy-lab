"""3D-printed debris filtering bottom grid (DFBG), full-size 16x16 prototype (KEPCO Nuclear Fuel (KNF)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Pressure Drop Performances of 3D Printed Debris Filtering Bottom Grid (Transactions of the Korean Nuclear Society Virtual Autumn Meeting, Oct 21-22, 2021)', 'KEPCO Nuclear Fuel', '2021-10-21',
           'https://www.kns.org/files/pre_paper/46/21A-045-류주영.pdf',
           'copyrighted, cited only', 'design features, PBF Inc-718 prototype photo, dimensional and roughness results, pressure drop'),
    Source('S2', 'Dynamic Impact Characteristic of an Additively Manufactured Debris Filtering Bottom Grid (Transactions of the KNS Virtual Autumn Meeting, Oct 21-22, 2021)', 'KEPCO Nuclear Fuel', '2021-10-21',
           'https://www.kns.org/files/pre_paper/46/21A-201-우한길.pdf',
           'copyrighted, cited only', 'dynamic impact test at 600 F vs HIPER16 top grid'),
]
d = {
    'rod_array': Dim(16, 'S1 (16x16, stated)', '+-0', unit='rods per side', note='rod array'),
    'cell_size_tolerance_band': Dim(0.25, 'S1 Fig. 3 (histogram limits -0.25/+0.25)', '+-0', unit='mm', note='cell size tolerance band (measured on the printed prototype; not used in the geometry)'),
    'cell_pitch_tolerance_band': Dim(0.17, 'S1 Fig. 3 (histogram limits -0.17/+0.17)', '+-0', unit='mm', note='cell pitch tolerance band (measured; not used in the geometry)'),
    'fuel_rod_pitch': Dim(12.85, 'est.: typical Korean 16x16 (PLUS7-type) lattice, not from an opened source', '+-0.1', unit='mm', note='fuel rod pitch'),
    'grid_outer_width': Dim(206, 'est.: 16 x 12.85 mm minus edge clearance', '+-3', unit='mm', note='grid outer width'),
    'grid_height': Dim(35, 'est.: typical bottom grid height; [S1] says AM allows a lower height', '+-10', unit='mm', note='grid height (walls)'),
    'wall_t': Dim(0.5, 'est.: thin enough for the walls to act as springs (S1); not stated', '+-0.2', note='diamond cell wall thickness'),
    'strap_t': Dim(0.8, 'est.: continuous outer strap, a little thicker than the inner walls', '+-0.3', note='outer strap thickness'),
    'rod_od': Dim(9.5, 'est.: typical 16x16 PWR rod (not from an opened source); larger than the 8.6 mm drawn diamond, so the walls flex on the rods', '+-0.1', note='fuel rod diameter (context)'),
    'n_guide_tubes': Dim(5, 'est.: large guide tubes, each replacing 2 x 2 rods, in the standard Korean 16x16 lattice (row note; not from an opened source)', '+-0', unit='count', note='guide tubes'),
    'gt_od': Dim(24.9, 'est.: a large guide tube fills a 2 x 2-rod space (about 2 pitches less clearance)', '+-1', note='guide tube outer diameter'),
    'gt_offset': Dim(4.0, 'est.: guide tubes at the center and at the center of each quadrant (pitches from the center along x and y); not from an opened source', '+-1', unit='pitches', note='guide tube offset'),
    'sleeve_t': Dim(0.8, 'est.', '+-0.3', note='guide tube sleeve wall'),
    'cone_r': Dim(4.6, 'est.: cone base just wider than the 4.3 mm inscribed radius of a flow cell, so it sits on the cell walls', '+-0.5', note='conical filter base radius'),
    'cone_h': Dim(8.0, 'est.: S1 shows conical mesh filters on top of the small cells; height not stated', '+-3', note='conical filter height'),
    'cone_t': Dim(0.4, 'est.', '+-0.15', note='conical filter shell thickness'),
    'slot_w': Dim(1.0, 'est.: drawn slots stand in for the filter mesh', '+-0.5', note='filter slot width'),
}
v = lambda k: float(d[k].value)

# ---- geometry: grid z = 0 .. H; rods at ((i - 7.5) p, (j - 7.5) p); walls on the diagonals x +- y = (m + 1/2) p ----
n, p, W, H, t = int(v('rod_array')), v('fuel_rod_pitch'), v('grid_outer_width'), v('grid_height'), v('wall_t')
R = (p - t * math.sqrt(2)) / 2  # diamond circumradius
half = W / 2
# cell centers of the diagonal mesh: x + y = a p and x - y = b p. With a + b odd they are the rods at
# ((i - 7.5) p, (j - 7.5) p); with a + b even they are the flow cells (nodes between four rods).
M = int(W / p) + 3
centers = [((a + b) * p / 2, (a - b) * p / 2) for a in range(-M, M + 1) for b in range(-M, M + 1)]
centers = [(x, y) for x, y in centers if abs(x) <= half + R and abs(y) <= half + R]
rod0 = (-(n - 1) / 2 * p, -(n - 1) / 2 * p)
assert any(math.dist(rod0, c) < 1e-6 for c in centers)  # rods are cell centers
grid = cq.Workplane("XY").rect(W, W).extrude(H)
grid = grid.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(centers).polygon(4, 2 * R).extrude(H + 2))
grid = grid.union(cq.Workplane("XY").rect(W, W).rect(W - 2 * v('strap_t'), W - 2 * v('strap_t')).extrude(H))
# guide tubes: a sleeve in place of each 2 x 2 rod group (centered on a node)
go = v('gt_offset') * p
gts = [(0.0, 0.0), (go, go), (-go, go), (go, -go), (-go, -go)][:int(v('n_guide_tubes'))]
gro, gri = v('gt_od') / 2 + v('sleeve_t') + 0.5, v('gt_od') / 2 + 0.5
grid = grid.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(gts).circle(gri).extrude(H + 2))
grid = grid.union(cq.Workplane("XY").pushPoints(gts).circle(gro).circle(gri).extrude(H))
# conical mesh filters on top of the flow cells (the nodes between four rods), one slotted cone copied to each node
rc, hc, tc = v('cone_r'), v('cone_h'), v('cone_t')
# blunt tip (0.8 mm top radius, closed by a 0.4 mm cap) so the mesh has no degenerate apex
cone = cq.Workplane("XY").add(cq.Solid.makeCone(rc, 0.8, hc)).cut(
    cq.Workplane("XY").add(cq.Solid.makeCone(rc - tc, 0.8 - tc, hc - tc, pnt=cq.Vector(0, 0, -0.01))))
for ang in (0, 90):
    cone = cone.cut(cq.Workplane("XY").workplane(offset=1.5).rect(2 * rc + 2, v('slot_w')).extrude(hc - 3.5)
                    .rotate((0, 0, 0), (0, 0, 1), ang + 45))
nodes = [((i - 7) * p, (j - 7) * p) for i in range(n - 1) for j in range(n - 1)]
nodes = [q for q in nodes if min(math.dist(q, g) for g in gts) > gro + 1]
sink = 0.5  # cones start 0.5 mm into the wall tops so they fuse with them
comp = cq.Compound.makeCompound([cone.val().moved(cq.Location(cq.Vector(x, y, H - sink))) for x, y in nodes])
body = grid.union(cq.Workplane("XY").add(comp))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='kepco-nf-am-debris-filtering-bottom-grid-16x16', sources=S, dims=d,
    name='3D-printed debris filtering bottom grid (DFBG), full-size 16x16 prototype, Alloy 718 (KEPCO Nuclear Fuel)',
    catalog_id='kepco-nf-am-debris-filtering-bottom-grid-16x16',
    material='Alloy 718',
    process='PBF (powder bed fusion; laser or electron beam not stated, LPBF likely, est.) [S1]',
    grade='D',
    grade_reason='Only the 16 x 16 array and the design ideas are stated (S1): diamond cells whose walls act as springs, mixed large and small cells, and conical mesh filters on the small cells. The pitch, envelope, height, wall thickness and guide-tube layout are estimates for a Korean 16x16 lattice, not from an opened source.',
    plausible=['rod and flow cells drawn as equal diamonds of a 45-degree mesh (the walls run on the diagonals between rods); the paper mixes large and small cells',
               'one slotted cone (8 mm tall, 0.4 mm shell, two crossed slots) on every flow cell stands in for the conical mesh filters',
               'five large guide tubes at the center and the quadrant centers, each a sleeve in place of a 2 x 2 rod group'],
    pins_down=['a full-size 16 x 16 monolithic grid printed in Alloy 718 by powder bed fusion (S1)',
               'diamond (rhombus) cells whose walls act as springs on the rods; conical mesh filters on the small cells (S1)',
               'measured cell size within +-0.25 mm and cell pitch within +-0.17 mm of design (S1 Fig. 3)',
               'dynamic impact tested at 600 F against the HIPER16 top grid (S2)'],
    still_guessed=['pitch (+-0.1 mm), envelope (+-3 mm) and height (+-10 mm)', 'wall thickness and the cell mix', 'cone size and mesh', 'guide-tube positions'],
    min_wall=0.4,
    min_hole=1.0,
    section_axis='y',
    section_at=3.855,
    view=(1, -1, 1.0),
    role='Lowest grid of a 16x16 PWR fuel assembly: supports the rods laterally just above the bottom nozzle and, with its cones, traps debris before it reaches the rod bundle (S1).',
    method='The rods sit on a square lattice (16 x 16 at an estimated 12.85 mm pitch). The walls run on the diagonals x +- y = (m + 1/2) p, so each rod sits in a diamond whose 8.6 mm inscribed circle is smaller than the rod (the walls flex: the springs of S1), and the diamonds between rods are flow cells. The grid is one box with one boolean cut of all diamond prisms, plus an outer strap. Each flow cell carries a slotted cone (one cone built once and copied, one union). Guide tubes are sleeves at the center and the quadrant centers (est.).',
    section_suggestion='a full-size 3 x 3-rod corner with its strap and four cones (about 40 x 40 mm, cut to 15 mm tall) on D40, or a 8 x 3-rod strip on T3 at 11 mm tall',
    print_note='The grid is 206 mm square, beyond FT-1. A full-size 3 x 3-rod corner patch (about 40 x 40 mm) shows what makes the part: 0.5 mm diagonal spring walls and 0.4 mm slotted cones in Alloy 718. Both are at FT-1\'s resolution limit; print the cells vertical, cut the grid to 15 mm (D40) or 11 mm (T3) tall, and check the cone slots for powder.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
