"""Sprint prototype core base manifold (LPBF), including hybrid LPBF base plus DED cladding and a monolithic base-manifold/cladding build (Oak Ridge National Laboratory (Transformational Challenge Reactor program)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Application of Laser Powder Bed Fusion for Transformational Challenge Reactor Core (ORNL/TM-2019/1323)', 'Oak Ridge National Laboratory, DOE-NE Crosscutting Technology Development', '2019-09-13',
           'https://info.ornl.gov/sites/publications/Files/Pub132300.pdf',
           'US-gov public domain', 'Fig. 2-5 sprint core renderings and cross sections; Table 1 LPBF machines; Fig. 11 hex and wye fuel cans with caps; Fig. 12 24 cans as built and stacked on an LPBF base manifold; Fig. 13 base manifolds in two orientations; Fig. 14 four base manifolds for DED; Fig. 15-16 Inconel 718 top manifold in the X Line; Fig. 17 monolithic base manifold/cladding; Fig. 18-19 laser-marked QR codes on cans'),
    Source('S2', 'Application of Directed Energy Deposition for Transformational Challenge Reactor Core (ORNL/TM-2019/1316, M3CT-19OR06090125)', 'Oak Ridge National Laboratory', '2019-09-13',
           'https://info.ornl.gov/sites/publications/Files/Pub132191.pdf',
           'US-gov public domain', 'Fig. 16-19 scaled sprint core and main-structure cross section; Fig. 26-27 DED main structures; Fig. 28-31 DED cladding built on an LPBF base manifold segment; Fig. 32-33 cap before and after DED seal weld; reflector size 0.7 m ID x 1.5 m OD x ~0.8 m (planned WAAM)'),
    Source('S3', 'Quality Procedures for TCR Metal Core Structure Advanced Manufacturing Processes Report (ORNL/TM-2020/1736, M2TC-20OR04020110)', 'Oak Ridge National Laboratory', '2020-09',
           'https://info.ornl.gov/sites/publications/Files/Pub147089.pdf',
           'US-gov public domain', 'TCR quality procedures for Concept Laser M2 and X Line 2000 builds (setup, job design and slicing, powder sampling, metallography); M2 plate sizes 245 x 245 mm and 150 x 150 mm'),
    Source('S5', 'Mechanical Properties of Additively Manufactured 316L Stainless Steel Before and After Neutron Irradiation: FY21 (ORNL/TM-2021/2121)', 'Oak Ridge National Laboratory', '2021-08',
           'https://www.osti.gov/biblio/1828253',
           'US-gov public domain', 'LPBF 316L miniature tensile specimens irradiated in HFIR to 0.2, 2, 8 and 10 dpa at 300 and 600 C; 0.2 and 2 dpa results'),
    Source('S6', 'Conceptual design of the Transformational Challenge Reactor (Nuclear Science and Engineering, accepted manuscript)', 'Oak Ridge National Laboratory and Argonne National Laboratory', '2022-01-11',
           'https://www.osti.gov/biblio/1999105',
           'US-gov public domain', 'Table 1 reactor characteristics (3 MWt, He at 5 MPa, 350/550 C); fuel element 10.2 cm tall, 3.375 cm ID, 7.9 cm tip to tip; 8 elements per assembly, 130 cm assembly, 54 assemblies; ~75 cm OD x ~80 cm active core; Fig. 12 fuel assembly with top and bottom AM components; Fig. 16 top support plate'),
]
d = {
    'manifold_outer_diameter': Dim(220, 'est.: must fit the ~250 mm M2 plate with the core axis vertical (S1 Fig. 13b); refined: in the near-orthographic top views of S1 Fig. 14b-d the round body spans about 0.9 of the square it sits on, taken as the standard 245 x 245 mm M2 plate (S3 sec. 5, stated)', '+-20', unit='mm', note='manifold outer diameter (the research row estimated 200 +-50 mm)'),
}
d.update({
    'square_base': Dim(232, 'est.: S1 Fig. 13b and 14, S2 Fig. 16 and 18: the round body stands on a square base with a mounting hole in each corner, about as wide as the body plus a margin (if the square is the 245 mm build plate itself, the base is that plate)', '+-13', note='square base flange width'),
    'base_t': Dim(8, 'est.: S1 Fig. 13b', '+-4', note='square base flange thickness'),
    'corner_hole_d': Dim(12, 'est.: S1 Fig. 13b, corner holes', '+-4', note='corner mounting hole diameter'),
    'height': Dim(42, 'est.: S2 Fig. 17 (core section) draws the base manifold about 0.19x as tall as it is wide', '+-10', note='overall manifold height'),
    'rim_wall': Dim(10, 'est.: S1 Fig. 14b-d, the rim is about 1/20 of the diameter', '+-4', note='rim wall thickness'),
    'pocket_depth': Dim(14, 'est.: S1 Fig. 13b, can seats recessed below the rim', '+-6', note='depth of the can-seat pocket below the rim'),
    'floor_t': Dim(4, 'est.: floor between the can-seat pocket and the plenum below', '+-2', note='pocket floor thickness'),
    'plenum_h': Dim(16, 'est.: S2 Fig. 17 shows coolant turning around inside the base manifold (flow reversal plenum, drawn with a lattice infill)', '+-6', note='internal plenum height'),
    'pin_d': Dim(5, 'est.: support pins standing in for the internal lattice of S2 Fig. 17', '+-2', note='plenum support pin diameter'),
    'pin_pitch': Dim(24, 'est.', '+-6', note='support pin grid pitch'),
    'hex_ac': Dim(48, 'est.: S1 Fig. 14b-d and S2 Fig. 18: seven hexagonal moderator seats, each about 0.2x the body diameter', '+-8', note='moderator seat hexagon, across corners'),
    'hex_ring_r': Dim(75, 'est.: S1 Fig. 14b-d, outer six seats close to the rim', '+-8', note='radius of the ring of six outer seats'),
    'hex_hole_d': Dim(10, 'est.: S1 Fig. 14b-d, a central hole in each hexagonal seat', '+-3', note='hole in each seat'),
    'rib_t': Dim(3, 'est.: S1 Fig. 14b-d, thin radial webs between the seats', '+-1', note='rib thickness'),
    'coolant_hole_d': Dim(3, 'est.: S1 Fig. 14b-d, rows of small holes in the floor of each cell', '+-1', note='coolant hole diameter'),
    'drain_d': Dim(6, 'est.: S1 Fig. 14b shows a radial channel; drawn as a powder-removal port into the plenum (plugged in service, est.)', '+-3', note='radial port diameter'),

    'base_corner_r': Dim(22, 'est.: S1 Fig. 13b and S2 Fig. 18, rounded corners of the square base', '+-8', note='square base corner radius'),
    'corner_hole_inset': Dim(14, 'est.: S1 Fig. 13b', '+-5', note='corner hole center inset from each edge'),
    'plenum_floor': Dim(6, 'est.: bottom wall under the plenum', '+-3', note='plenum floor height above the base'),
    'plenum_side_wall': Dim(4, 'est.: extra wall between the plenum and the rim', '+-2', note='plenum side wall beyond the rim thickness'),
    'seat_hole_floor': Dim(2, 'est.: seat holes are blind, stopping above the pocket floor', '+-1', note='seat hole stop above the pocket floor'),
})
v = lambda k: float(d[k].value)

# ---- geometry ----
D = v('manifold_outer_diameter')
H = v('height')
sq, bt = v('square_base'), v('base_t')
base = cq.Workplane("XY").rect(sq, sq).extrude(bt).edges("|Z").fillet(v('base_corner_r'))
hp = sq / 2 - v('corner_hole_inset')
base = base.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints([(sx * hp, sy * hp) for sx in (-1, 1) for sy in (-1, 1)])
                .circle(v('corner_hole_d') / 2).extrude(bt + 2))
body = base.union(cq.Workplane("XY").circle(D / 2).extrude(H))
# internal plenum with support pins (stands in for the lattice of S2 Fig. 17)
z_pl = v('plenum_floor')
Rpl = D / 2 - v('rim_wall') - v('plenum_side_wall')
plenum = cq.Workplane("XY").workplane(offset=z_pl).circle(Rpl).extrude(v('plenum_h'))
p = v('pin_pitch')
n = int(Rpl // p) + 1
pins = [(i * p + p / 2, j * p + p / 2) for i in range(-n - 1, n + 1) for j in range(-n - 1, n + 1)
        if math.hypot(i * p + p / 2, j * p + p / 2) < Rpl - 6]
plenum = plenum.cut(cq.Workplane("XY").workplane(offset=z_pl - 1).pushPoints(pins).circle(v('pin_d') / 2).extrude(v('plenum_h') + 2))
body = body.cut(plenum)
# can-seat pocket above the plenum floor
z_pk = H - v('pocket_depth')
body = body.cut(cq.Workplane("XY").workplane(offset=z_pk).circle(D / 2 - v('rim_wall')).extrude(v('pocket_depth') + 1))
# seven hexagonal moderator seats, back up to the rim height, each with a central hole
centers = [(0.0, 0.0)] + [(v('hex_ring_r') * math.cos(math.radians(30 + 60 * k)), v('hex_ring_r') * math.sin(math.radians(30 + 60 * k)))
                          for k in range(6)]
seats = cq.Workplane("XY").workplane(offset=z_pk - 0.01).pushPoints(centers).polygon(6, v('hex_ac')).extrude(v('pocket_depth') + 0.01)
body = body.union(seats)
body = body.cut(cq.Workplane("XY").workplane(offset=z_pk + v('seat_hole_floor')).pushPoints(centers).circle(v('hex_hole_d') / 2).extrude(v('pocket_depth')))
# radial ribs: six between neighboring outer seats (to the rim) and six from the center seat to each outer seat
ribs = None
Rin = D / 2 - v('rim_wall') + 0.5
for k in range(6):
    for ang, r0, r1 in ((60 * k, v('hex_ac') / 2 - 1, Rin), (30 + 60 * k, v('hex_ac') / 2 - 1, v('hex_ring_r') - v('hex_ac') / 2 + 1)):
        rb = (cq.Workplane("XY").box(r1 - r0, v('rib_t'), v('pocket_depth'), centered=(False, True, False))
              .translate((r0, 0, z_pk)).rotate((0, 0, 0), (0, 0, 1), ang))
        ribs = rb if ribs is None else ribs.union(rb)
body = body.union(ribs)
# coolant holes through the pocket floor into the plenum: four per cell, on two radii
holes = []
for k in range(6):
    for a_off in (15, 45):
        a = math.radians(60 * k + a_off)
        for r in (0.5 * v('hex_ring_r'), 0.5 * (v('hex_ring_r') + Rin)):
            for da in (-5, 5):
                holes.append((r * math.cos(a + math.radians(da) * 60 / r), r * math.sin(a + math.radians(da) * 60 / r)))
body = body.cut(cq.Workplane("XY").workplane(offset=z_pl + v('plenum_h') - 1).pushPoints(holes).circle(v('coolant_hole_d') / 2)
                .extrude(z_pk - z_pl - v('plenum_h') + 2))
# radial powder-removal port into the plenum
body = body.cut(cq.Workplane("YZ").workplane(offset=Rpl - 5).center(0, z_pl + v('plenum_h') / 2).circle(v('drain_d') / 2).extrude(D))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='ornl-tcr-sprint-lpbf-316l-base-manifold', sources=S, dims=d,
    name='TCR sprint prototype core base manifold (LPBF 316L, core axis vertical)',
    catalog_id='ornl-tcr-sprint-lpbf-316l-base-manifold',
    material='316L',
    process='LPBF',
    grade='D',
    grade_reason='No dimension is published. The layout (round body on a square base, seven hexagonal moderator seats, radial webs, small floor holes) is read from the top views of S1 Fig. 14 and the photo of S1 Fig. 13b, and the size from the square they stand on, taken as the stated 245 mm M2 plate (S3); the internal plenum is only drawn schematically in S2 Fig. 17. Envelope and a plausible shape.',
    plausible=['internal flow-reversal plenum 16 mm tall with a grid of 5 mm support pins standing in for the lattice drawn in S2 Fig. 17',
               'four 3 mm coolant holes per cell through the pocket floor',
               'twelve radial ribs 3 mm thick',
               'radial 6 mm powder-removal port into the plenum'],
    pins_down=['round body on a square base with corner holes (S1 Fig. 13b, S2 Fig. 16, 18)',
               'seven hexagonal moderator seats, one central and six on a ring, each with a central hole (S1 Fig. 14, S2 Fig. 18)',
               'can seats between the moderator seats, 24 cans per manifold (S1 Fig. 12b)',
               'coolant reverses direction inside the base manifold (S2 Fig. 17)',
               'built on the M2 with the core axis vertical, one of two demonstrated orientations (S1 sec. 4.2, Fig. 13b)'],
    still_guessed=['diameter (+-20 mm), height (+-10 mm) and every wall',
                   'the internal channel layout (only the flow reversal is described)',
                   'the later variants with DED interface features (S1 Fig. 14, S2 Fig. 28-31) and the monolithic base manifold/cladding (S1 Fig. 17) are not modeled'],
    min_wall=3.0,
    min_hole=3.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 1.0),
    role='Lower structure of the TCR sprint core: seats the 24 fuel cans and seven moderator blocks and turns the helium coolant around between the down-flow and up-flow channels [S1][S2]',
    method='Round cup on a square base (S1 Fig. 13b; S2 Fig. 16, 18). A can-seat pocket inside the rim holds seven hexagonal seats (one central, six on a ring, S1 Fig. 14) joined by radial ribs; cells between them carry small coolant holes into a closed plenum below, where the coolant turns (S2 Fig. 17). The lattice that S2 Fig. 17 draws in the plenum is represented by a grid of support pins. Size from S1 Fig. 14b-d against the 245 mm M2 plate (S3).',
    section_suggestion='a 35 mm core cut around the central seat (seat, rib roots, floor holes and a pin-supported patch of the plenum), 15 mm tall from the plenum floor up, on the D40 plate',
    print_note='At 220 mm across it is twice FT-1\'s largest plate; the whole part prints only at about 0.2x, where the 3 mm holes and ribs fall to 0.6 mm. Print a full-size 35 mm core instead: the hexagonal seat, ribs, floor holes and a pin-supported patch of plenum roof, which is the overhang that decides whether the plenum prints without internal supports.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
