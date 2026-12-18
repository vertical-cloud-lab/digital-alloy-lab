"""Sprint prototype core top manifold (Oak Ridge National Laboratory (Transformational Challenge Reactor program)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
           'US-gov public domain', 'Fig. 16 rendering of the sprint core with the top manifold, Fig. 17 core cross section through the top manifold (coolant distribution channels, outlet nozzle), used for proportions'),
    Source('S3', 'Quality Procedures for TCR Metal Core Structure Advanced Manufacturing Processes Report (ORNL/TM-2020/1736, M2TC-20OR04020110)', 'Oak Ridge National Laboratory', '2020-09',
           'https://info.ornl.gov/sites/publications/Files/Pub147089.pdf',
           'US-gov public domain', 'standard 245 x 245 mm M2 build plate (stated), the scale reference carried over from the base manifold'),
    Source('S6', 'Conceptual design of the Transformational Challenge Reactor (Nuclear Science and Engineering, accepted manuscript)', 'Oak Ridge National Laboratory and Argonne National Laboratory', '2022-01-11',
           'https://www.osti.gov/biblio/1999105',
           'US-gov public domain', 'Table 1 reactor characteristics (3 MWt, He at 5 MPa, 350/550 C); fuel element 10.2 cm tall, 3.375 cm ID, 7.9 cm tip to tip; 8 elements per assembly, 130 cm assembly, 54 assemblies; ~75 cm OD x ~80 cm active core; Fig. 12 fuel assembly with top and bottom AM components; Fig. 16 top support plate'),
]
d = {
    'manifold_diameter': Dim(280, 'est.: sprint core scale comparable to the base manifold printed on the M2 (S1); X Line could print larger; refined: S2 Fig. 17 draws the top-manifold flange about 1.3x the base-manifold width, and the base manifold is about 220 mm across (scaled from S1 Fig. 14 against the 245 mm M2 plate, S3)', '+-40', unit='mm', note='flange outer diameter (the research row estimated 250 +-100 mm)'),
}
d.update({
    'flange_t': Dim(10, 'est.: S1 Fig. 16, S2 Fig. 17', '+-4', note='flange thickness'),
    'bolt_n': Dim(12, 'est.: S1 Fig. 16 shows several holes around the flange', '+-4', unit='count', note='flange bolt holes'),
    'bolt_d': Dim(10, 'est.', '+-3', note='flange bolt hole diameter'),
    'body_d': Dim(225, 'est.: S2 Fig. 17, the body above the flange is about as wide as the core main structure (about 0.8x the flange)', '+-30', note='body diameter'),
    'body_h': Dim(85, 'est.: S2 Fig. 17, body from flange to deck about 0.3x the flange diameter', '+-20', note='body height above the flange bottom'),
    'cell_af': Dim(16, 'est.: S1 Fig. 15-16, open hexagonal cells around the deck, about 14 across the body', '+-4', note='honeycomb cell across flats'),
    'cell_wall': Dim(2.0, 'est.: S1 Fig. 16', '+-0.8', note='honeycomb wall'),
    'cell_depth': Dim(26, 'est.: S1 Fig. 15 shows the cells already open at mid-build', '+-10', note='honeycomb cell depth'),
    'cell_r_in': Dim(58, 'est.: S1 Fig. 15-16, honeycomb ring outside the two large channels', '+-10', note='inner radius of the honeycomb ring'),
    'boss_l': Dim(160, 'est.: S1 Fig. 16, racetrack-shaped raised boss across the deck', '+-30', note='raised boss length'),
    'boss_w': Dim(80, 'est.: S1 Fig. 16', '+-15', note='raised boss width'),
    'boss_h': Dim(28, 'est.: S1 Fig. 16, S2 Fig. 17', '+-10', note='raised boss height above the deck'),
    'nozzle_od': Dim(45, 'est.: S2 Fig. 17 and S1 Fig. 16 (threaded outlet nozzle)', '+-10', note='outlet nozzle OD'),
    'nozzle_h': Dim(50, 'est.: S2 Fig. 17', '+-15', note='outlet nozzle height above the boss'),
    'nozzle_bore': Dim(32, 'est.', '+-8', note='outlet nozzle bore'),
    'inlet_d': Dim(36, 'est.: S1 Fig. 16, round port at the other end of the boss', '+-8', note='inlet port diameter'),
    'ring_r': Dim(55, 'est.: S2 Fig. 17, two large channel sections either side of the axis (a distribution ring); set under the inlet port at the end of the boss', '+-12', note='distribution ring channel radius'),
    'ring_w': Dim(34, 'est.: S2 Fig. 17 and the two large openings in S1 Fig. 15', '+-8', note='distribution ring channel width'),
    'feed_n': Dim(12, 'est.: down-flow feed holes from the ring to the core (S2 Fig. 17)', '+-6', unit='count', note='feed holes'),
    'feed_d': Dim(8, 'est.', '+-3', note='feed hole diameter'),
    'plenum_d': Dim(80, 'est.: S2 Fig. 17, central collection pocket on the underside', '+-15', note='central outlet plenum diameter'),

    'bolt_inset': Dim(10, 'est.: bolt circle 10 mm inside the flange edge', '+-4', note='flange bolt circle inset'),
    'deck_chamfer': Dim(4, 'est.: S1 Fig. 16, eased deck edge', '+-3', note='deck edge chamfer'),
    'nozzle_chamfer': Dim(2, 'est.', '+-1', note='nozzle end chamfer'),
    'ring_z': Dim(40, 'est.: S2 Fig. 17, channel sections at about mid-height of the body', '+-15', note='height of the distribution ring center above the underside'),
    'plenum_wall_h': Dim(12, 'est.: straight wall of the underside plenum below its conical roof', '+-6', note='plenum straight wall height'),
})
v = lambda k: float(d[k].value)

# ---- geometry ----
Df, tf = v('manifold_diameter'), v('flange_t')
body = cq.Workplane("XY").circle(Df / 2).extrude(tf)
from nf_shapes import bolt_circle  # noqa: E402
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(bolt_circle(Df / 2 - v('bolt_inset'), int(v('bolt_n')), 180.0 / v('bolt_n')))
                .circle(v('bolt_d') / 2).extrude(tf + 2))
Db, Hb = v('body_d'), v('body_h')
body = body.union(cq.Workplane("XY").circle(Db / 2).extrude(Hb))
# 45-degree chamfer where the body meets the flange top is not needed (flange is the build start); chamfer the deck edge
body = body.faces(">Z").edges().chamfer(v('deck_chamfer'))
# open hexagonal cells in a ring around the deck (S1 Fig. 15-16)
af, wall = v('cell_af'), v('cell_wall')
pitch = af + wall
cells = []
for i in range(-12, 13):
    for j in range(-12, 13):
        x = pitch * (i + 0.5 * (j % 2))
        y = pitch * math.sqrt(3) / 2 * j
        r = math.hypot(x, y)
        if v('cell_r_in') + af / 2 < r < Db / 2 - af / 2 - 3 and not (abs(y) < v('boss_w') / 2 + af / 2 and abs(x) < v('boss_l') / 2 + af / 2):
            cells.append((x, y))
body = body.cut(cq.Workplane("XY").workplane(offset=Hb - v('cell_depth')).pushPoints(cells)
                .polygon(6, af / math.cos(math.radians(30))).extrude(v('cell_depth') + 1))
# racetrack boss carrying the outlet nozzle and the inlet port
boss = cq.Workplane("XY").workplane(offset=Hb - 1).slot2D(v('boss_l'), v('boss_w')).extrude(v('boss_h') + 1)
body = body.union(boss)
xo = -v('boss_l') / 2 + v('boss_w') / 2
xi = -xo
ztop = Hb + v('boss_h')
noz = cq.Workplane("XY").workplane(offset=ztop - 0.5).center(xo, 0).circle(v('nozzle_od') / 2).extrude(v('nozzle_h') + 0.5)
noz = noz.faces(">Z").edges().chamfer(v('nozzle_chamfer'))
body = body.union(noz)
# internal: distribution ring with a 45-degree pointed roof (S1: downward faces within 45 deg of vertical)
zr = v('ring_z')
w = v('ring_w')
ring = (cq.Workplane("XZ").polyline([(v('ring_r'), zr - w / 2), (v('ring_r') + w / 2, zr), (v('ring_r'), zr + w / 2),
                                     (v('ring_r') - w / 2, zr)]).close().revolve(360, (0, 0, 0), (0, 1, 0)))
body = body.cut(ring)
# inlet port: vertical bore from the boss top down into the ring
body = body.cut(cq.Workplane("XY").workplane(offset=zr).center(xi, 0).circle(v('inlet_d') / 2).extrude(ztop - zr + 1))
# feed holes from the ring down through the underside
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(bolt_circle(v('ring_r'), int(v('feed_n')), 15))
                .circle(v('feed_d') / 2).extrude(zr + 1))
# central outlet plenum on the underside with a 45-degree conical roof, rising into the nozzle bore
rp = v('plenum_d') / 2
pl = (cq.Workplane("XZ").polyline([(0, -1), (rp, -1), (rp, v('plenum_wall_h')), (v('nozzle_bore') / 2, v('plenum_wall_h') + rp - v('nozzle_bore') / 2), (0, v('plenum_wall_h') + rp - v('nozzle_bore') / 2)])
      .close().revolve(360, (0, 0, 0), (0, 1, 0)))
body = body.cut(pl)
# outlet passage: 45-degree leg from the plenum apex to under the nozzle, then straight up the nozzle
zt = v('plenum_wall_h') + rp - v('nozzle_bore') / 2
leg = (cq.Workplane("XY").workplane(offset=zt - 1).circle(v('nozzle_bore') / 2).extrude(abs(xo) * math.sqrt(2) + 4)
       .rotate((0, 0, zt), (0, 1, zt), -45))
body = body.cut(leg)
zj = zt + abs(xo)
body = body.cut(cq.Workplane("XY").workplane(offset=zj - 4).center(xo, 0).circle(v('nozzle_bore') / 2).extrude(ztop + v('nozzle_h') - zj + 6))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='ornl-tcr-sprint-lpbf-in718-top-manifold', sources=S, dims=d,
    name='TCR sprint prototype core top manifold (LPBF Alloy 718)',
    catalog_id='ornl-tcr-sprint-lpbf-in718-top-manifold',
    material='Alloy 718',
    process='LPBF',
    grade='D',
    grade_reason='No dimension is published. The layout (bolted flange, body with open hexagonal cells around the deck, a raised racetrack boss with a threaded outlet nozzle and a round port, two large internal channel sections) is read from S1 Fig. 15-16 and the core section of S2 Fig. 17; the size is carried over from the base manifold, itself scaled against the M2 plate. Envelope and a plausible shape.',
    plausible=['internal distribution ring with a 45-degree pointed roof, fed by the inlet port and feeding twelve 8 mm down holes',
               'central underside plenum with a 45-degree conical roof and a 45-degree outlet leg up into the nozzle',
               'twelve flange bolt holes', 'honeycomb cell depth 26 mm'],
    pins_down=['bolted flange, open hexagonal cells around the deck, racetrack boss with a threaded outlet nozzle and a round port (S1 Fig. 16)',
               'two large internal channels in the mid-height section (S1 Fig. 15) that distribute coolant to the down-flow channels (S2 Fig. 17)',
               'downward-facing surfaces limited to 45 degrees from vertical to minimize supports (S1 sec. 4.3)',
               'printed in Alloy 718 on the X Line 2000R (S1 sec. 4.3)'],
    still_guessed=['every dimension (flange +-40 mm)', 'the real channel routing inside', 'thread form of the nozzle (drawn plain)',
                   'lifting bails drawn in S2 Fig. 16 are left out (not visible on the printed part in S1 Fig. 16)'],
    min_wall=2.0,
    min_hole=8.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.9),
    role='Upper manifold of the TCR sprint core: distributes incoming helium to the down-flow channels and collects the heated up-flow into the outlet nozzle [S1][S2]',
    method='Flange and body proportions from the core section of S2 Fig. 17, scaled to a base manifold about 220 mm across; the deck honeycomb, raised boss, threaded nozzle and port from S1 Fig. 16; the two large channel sections of S1 Fig. 15 and S2 Fig. 17 are drawn as one distribution ring. Internal passages follow the stated 45-degree rule: the ring has a pointed roof, the outlet plenum a conical roof and the outlet leg rises at 45 degrees.',
    section_suggestion='a full-size 35 mm patch of the honeycomb deck (a few 16 mm cells, 15 mm deep) on D40, or a 15 mm slice across the pointed-roof ring channel on T3',
    print_note='The 280 mm manifold prints only at about 0.17x on FT-1, which would close the 2 mm honeycomb walls to 0.35 mm. Better: a full-size 35 mm patch of honeycomb cells on the D40 plate, and an 11 mm slice across the 45-degree pointed-roof ring channel on T3; the second checks the self-supporting roof that the design depends on.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
