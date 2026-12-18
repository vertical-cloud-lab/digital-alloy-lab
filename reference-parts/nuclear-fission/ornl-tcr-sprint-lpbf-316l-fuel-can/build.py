"""Sprint prototype fuel cans (hex and wye cross sections) with printed caps (Oak Ridge National Laboratory (Transformational Challenge Reactor program)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S4', 'Scientists building 3D-printed nuclear reactor core use HFIR to test novel materials', 'Oak Ridge National Laboratory (news release)', '2020-08-25',
           'https://www.ornl.gov/news/scientists-building-3d-printed-nuclear-reactor-core-use-hfir-test-novel-materials',
           'US-gov public domain', 'printed 316L for the lattice structure that holds the fuel in place, and for bristles and springs; HFIR irradiation at 300-600 C'),
    Source('S5', 'Mechanical Properties of Additively Manufactured 316L Stainless Steel Before and After Neutron Irradiation: FY21 (ORNL/TM-2021/2121)', 'Oak Ridge National Laboratory', '2021-08',
           'https://www.osti.gov/biblio/1828253',
           'US-gov public domain', 'LPBF 316L miniature tensile specimens irradiated in HFIR to 0.2, 2, 8 and 10 dpa at 300 and 600 C; 0.2 and 2 dpa results'),
    Source('S6', 'Conceptual design of the Transformational Challenge Reactor (Nuclear Science and Engineering, accepted manuscript)', 'Oak Ridge National Laboratory and Argonne National Laboratory', '2022-01-11',
           'https://www.osti.gov/biblio/1999105',
           'US-gov public domain', 'Table 1 reactor characteristics (3 MWt, He at 5 MPa, 350/550 C); fuel element 10.2 cm tall, 3.375 cm ID, 7.9 cm tip to tip; 8 elements per assembly, 130 cm assembly, 54 assemblies; ~75 cm OD x ~80 cm active core; Fig. 12 fuel assembly with top and bottom AM components; Fig. 16 top support plate'),
]
d = {
    # research-row dims, refined against the photos (the row's estimates are kept in each note)
    'can_across_corners': Dim(44, 'est.: 24 cans arranged on one manifold printed in a ~250 mm M2 plate (S1 Fig. 12) implies roughly 30-45 mm per can; refined: S1 Fig. 12a shows five can columns across the standard 245 x 245 mm M2 plate (S3 sec. 5, plate size stated), about 47 mm pitch with small gaps', '+-6', unit='mm', note='wye can across the hexagon corners (the research row estimated 40 mm across flats)'),
    'can_length': Dim(250, 'est.: from S1 Fig. 11-12 photos relative to the plate; not stated; refined: the cans were built upright on the M2 (S1 Fig. 12a), whose build height is about 280 mm (S1 Table 1, 250 x 250 x 280 mm row; the row labels appear swapped), and S2 Fig. 17 draws the can about 1.4x as long as the base manifold is wide', '+-40', unit='mm', note='can length (the research row estimated 150 +-75 mm)'),
}
d.update({
    'notch_radius_ratio': Dim(0.5, 'est.: S1 Fig. 12a can tops and S2 Fig. 18 plan view; three V notches cut into alternate hexagon sides leave three flat-ended arms', '+-0.1', unit='ratio', note='radius of the notch vertex / hexagon corner radius'),
    'outer_wall': Dim(1.0, 'est.: thin printed wall; S1 Fig. 11b and 12a show a double wall much thinner than the coolant gap', '+-0.4', note='outer wall thickness'),
    'coolant_gap': Dim(3.0, 'est.: S1 Fig. 12a, gap between the two walls about 1/15 of the can width', '+-1', note='gap between the double walls (coolant passage)'),
    'inner_wall': Dim(1.0, 'est.: same as the outer wall', '+-0.4', note='inner wall thickness'),
    'web_t': Dim(0.8, 'est.: zigzag webs between the walls (S1 Fig. 11b, "double walled structure with structural support material separating the two walls")', '+-0.3', note='zigzag web thickness'),
    'floor_t': Dim(3.0, 'est.: closed bottom under the fuel cavity; the coolant gap is left open at both ends', '+-2', note='bottom floor thickness'),
    'cap_t': Dim(5.0, 'est.: lattice cap fitted into the top of the can (S1 sec. 4.1 and Fig. 12a)', '+-2', note='cap thickness'),
    'cap_cell': Dim(4.0, 'est.: S1 Fig. 12a, about ten lattice cells across a can arm pair', '+-1', note='cap lattice pitch'),
    'cap_bar': Dim(1.0, 'est.: lattice bar width', '+-0.4', note='cap lattice bar width'),
    'cup_od': Dim(14.0, 'est.: S1 Fig. 12a, conical cup on the cap about 1/3 of the can width', '+-4', note='conical cup top diameter'),
    'cup_h': Dim(7.0, 'est.: S1 Fig. 12a', '+-3', note='conical cup height'),
    'tab_h': Dim(10.0, 'est.: S1 Fig. 12a, spring tabs in columns on the outer faces', '+-4', note='spring tab length'),
    'tab_w': Dim(6.0, 'est.: S1 Fig. 12a', '+-2', note='spring tab width'),
    'tab_slit': Dim(0.8, 'est.: slit cut through the outer wall around each tab', '+-0.3', note='spring tab slit width'),
    'tab_rows': Dim(6, 'est.: S1 Fig. 12a shows rows of tabs along the whole can', '+-2', unit='count', note='spring tab rows per face'),

    'web_end_margin': Dim(1.5, 'est.: webs stop short of the corners by the gap plus this margin', '+-1', note='zigzag web end margin'),
    'cap_rim': Dim(0.8, 'est.: solid rim between the lattice holes and the inner wall', '+-0.4', note='cap rim width'),
    'cup_taper': Dim(2.5, 'est.: S1 Fig. 12a, the cup narrows toward the cap', '+-1', note='cup radius reduction from top to bottom'),
    'cup_wall': Dim(1.2, 'est.', '+-0.4', note='cup lip wall'),
    'cup_bore': Dim(4.0, 'est.: S1 Fig. 12a, a small hole in the bottom of each cup', '+-2', note='cup bottom bore'),
    'cup_floor': Dim(1.5, 'est.', '+-0.5', note='cup floor thickness'),
})
v = lambda k: float(d[k].value)

# ---- geometry ----
R = v('can_across_corners') / 2.0
rn = v('notch_radius_ratio') * R
L = v('can_length')
to, g, ti, tw = v('outer_wall'), v('coolant_gap'), v('inner_wall'), v('web_t')


def wye(R, rn):
    """CCW outline: hexagon corners at 0, 60, ... deg; V notches at 90, 210, 330 deg (three flat-ended arms)."""
    pts = []
    for k in range(6):
        a = math.radians(60 * k)
        pts.append((R * math.cos(a), R * math.sin(a)))
        if k % 2 == 1:
            an = math.radians(60 * k + 30)
            pts.append((rn * math.cos(an), rn * math.sin(an)))
    return pts


def offset(poly, dist):
    """Miter offset of a CCW polygon, inward by dist."""
    n = len(poly)
    lines = []
    for i in range(n):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
        L_ = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / L_, (by - ay) / L_
        nx, ny = -uy, ux
        lines.append(((ax + nx * dist, ay + ny * dist), (ux, uy)))
    out = []
    for i in range(n):
        (p1, u1), (p2, u2) = lines[i - 1], lines[i]
        det = u1[0] * (-u2[1]) - u1[1] * (-u2[0])
        t = ((p2[0] - p1[0]) * (-u2[1]) - (p2[1] - p1[1]) * (-u2[0])) / det
        out.append((p1[0] + u1[0] * t, p1[1] + u1[1] * t))
    return out


def inside(pt, poly):
    x, y = pt
    c = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i - 1], poly[i]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


P = wye(R, rn)
sk = (cq.Sketch().polygon(P + [P[0]]).polygon(offset(P, to) + [offset(P, to)[0]], mode='s')
      .polygon(offset(P, to + g) + [offset(P, to + g)[0]], mode='a')
      .polygon(offset(P, to + g + ti) + [offset(P, to + g + ti)[0]], mode='s'))
# zigzag webs in the coolant gap, edge by edge
for i in range(len(P)):
    (ax, ay), (bx, by) = P[i], P[(i + 1) % len(P)]
    el = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / el, (by - ay) / el
    nx, ny = -uy, ux
    m0 = g + v('web_end_margin')
    k = int((el - 2 * m0) // g)
    if k < 1:
        continue
    s0 = (el - k * g) / 2
    q = []
    for j in range(k + 1):
        dd = (to - 0.3) if j % 2 == 0 else (to + g + 0.3)
        s = s0 + j * g
        q.append((ax + ux * s + nx * dd, ay + uy * s + ny * dd))
    for j in range(k):
        (x1, y1), (x2, y2) = q[j], q[j + 1]
        sl = math.hypot(x2 - x1, y2 - y1)
        px, py = -(y2 - y1) / sl * tw / 2, (x2 - x1) / sl * tw / 2
        quad = [(x1 + px, y1 + py), (x2 + px, y2 + py), (x2 - px, y2 - py), (x1 - px, y1 - py)]
        sk = sk.polygon(quad + [quad[0]], mode='a')
body = cq.Workplane("XY").placeSketch(sk.clean()).extrude(L)
# closed floor under the fuel cavity (coolant gap stays open)
Pin = offset(P, to + g)
body = body.union(cq.Workplane("XY").polyline(Pin).close().extrude(v('floor_t')))
# lattice cap in the top of the cavity
Pc = offset(P, to + g + ti)
cap = cq.Workplane("XY").workplane(offset=L - v('cap_t')).polyline(Pc).close().extrude(v('cap_t'))
Pm = offset(P, to + g + ti + v('cap_rim'))
pitch, hole = v('cap_cell'), v('cap_cell') - v('cap_bar')
holes = []
nmax = int(R // pitch) + 2
for ix in range(-nmax, nmax + 1):
    for iy in range(-nmax, nmax + 1):
        cx, cy = ix * pitch, iy * pitch
        if math.hypot(cx, cy) < v('cup_od') / 2 + 1.0:
            continue
        cs = [(cx + sx * hole / 2, cy + sy * hole / 2) for sx in (-1, 1) for sy in (-1, 1)]
        if all(inside(c, Pm) for c in cs):
            holes.append((cx, cy))
cap = cap.cut(cq.Workplane("XY").workplane(offset=L - v('cap_t') - 1).pushPoints(holes).rect(hole, hole)
              .extrude(v('cap_t') + 2))
body = body.union(cap)
# conical cup on the cap
ro, rb, h = v('cup_od') / 2, v('cup_od') / 2 - v('cup_taper'), v('cup_h')
cup = (cq.Workplane("XZ").polyline([(rb, 0), (ro, h), (ro - v('cup_wall'), h), (v('cup_bore') / 2, v('cup_floor')), (v('cup_bore') / 2, 0)]).close()
       .revolve(360, (0, 0, 0), (0, 1, 0)).translate((0, 0, L)))
body = body.union(cup)
# spring tabs: U-shaped slits through the outer wall on the three flat arm ends
cuts = None
ae = R * math.cos(math.radians(30))
nrow = int(v('tab_rows'))
for ang in (30, 150, 270):
    for r_ in range(nrow):
        z0 = L * (r_ + 0.5) / nrow - v('tab_h') / 2
        for dx, w, hh, dz in ((-v('tab_w') / 2, v('tab_slit'), v('tab_h'), 0), (v('tab_w') / 2, v('tab_slit'), v('tab_h'), 0),
                              (0, v('tab_w') + v('tab_slit'), v('tab_slit'), v('tab_h') - v('tab_slit'))):
            b = (cq.Workplane("XY").box(2 * to + 0.6, w, hh, centered=(True, True, False))
                 .translate((ae, dx, z0 + dz)).rotate((0, 0, 0), (0, 0, 1), ang))
            cuts = b if cuts is None else cuts.union(b)
body = body.cut(cuts)
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='ornl-tcr-sprint-lpbf-316l-fuel-can', sources=S, dims=d,
    name='TCR sprint prototype fuel can (wye cross section, double wall, lattice cap)',
    catalog_id='ornl-tcr-sprint-lpbf-316l-fuel-can',
    material='316L',
    process='LPBF',
    grade='D',
    grade_reason='No dimension of the cans is published. The cross section is scaled from S1 Fig. 12a against the stated 245 mm M2 plate (S3), but the photo is a perspective view and the length is only bounded by the M2 build height and the proportions of S2 Fig. 17, so the model is the stated envelope class with a plausible shape.',
    plausible=['zigzag webs between the double walls, 0.8 mm thick at a 3 mm pitch',
               'closed 3 mm floor under the fuel cavity with the coolant gap open at both ends',
               'square-grid lattice cap 5 mm thick and the conical cup on it',
               'spring tabs drawn as U-shaped slits in columns on the three flat arm ends only'],
    pins_down=['wye (three-armed) cross section of the 24 sprint-core cans (S1 Fig. 12, S2 Fig. 18)',
               'double wall with structural webs between the walls (S1 sec. 4.1, Fig. 11b)',
               'printed caps with an internal lattice, fitted into the can top (S1 sec. 4.1, Fig. 11-12)',
               'spring features on the outside faces (S1 sec. 4.1)',
               'cans printed upright on the 245 mm M2 plate, 24 on one plate (S1 Fig. 12a, S3)'],
    still_guessed=['can size (+-14 %) and length (+-40 mm)', 'wall, gap and web thicknesses',
                   'the wavy conduction fins inside the hex cans of S1 Fig. 11a are not modeled (the wye cans are capped)',
                   'QR-code markings (S1 Fig. 18-19) are not modeled'],
    min_wall=0.8,
    min_hole=0.8,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 2.0),
    role='One of 24 placeholder fuel housings of the TCR sprint core: double-walled can that holds the fuel, with coolant passages between the walls, external spring tabs that center it during loading and a printed cap welded on after fuel insertion [S1]',
    method='Wye can of the sprint core (S1 Fig. 12, S2 Fig. 18), not the earlier simple hex cans of S1 Fig. 11a. The outline is a hexagon whose three alternate sides carry V notches. The 2D section (outer wall, coolant gap with zigzag webs, inner wall) is one CadQuery sketch extruded to the can length. A floor closes the fuel cavity, a square-grid lattice cap and a conical cup sit at the top, and U-shaped slits cut spring tabs into the three flat arm ends. Size is scaled from S1 Fig. 12a against the 245 mm M2 plate (S3); the length is set below the M2 build height.',
    section_suggestion='a 10 mm tall slice of the full-size cross section (double wall, zigzag webs, one row of spring-tab slits) on the T3 plate (44 x 38 mm footprint)',
    print_note='The 250 mm can is far taller than any FT-1 bed. Print a 10 mm slice of the full-size cross section upright on the T3 plate (the 44 x 38 mm wye is too wide for the D40 plate): it tests the 1 mm double wall, the 0.8 mm zigzag webs and the spring-tab slits, which are the features that matter for the real part. The coolant gap is open at both ends, so it clears of powder.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
