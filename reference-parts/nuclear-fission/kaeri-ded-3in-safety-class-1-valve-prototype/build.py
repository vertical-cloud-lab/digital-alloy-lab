"""3-inch nuclear safety class 1 valve (body, bonnet and cage) made by laser DED, prototype (Korea Atomic Energy Research Institute (KAERI), with Seoul National University [S1]). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env).

The body is scaled from the paper's Fig. 9 photo (reproduced in S2): a side view of the printed body, butt-welded
to two test end caps, with "2500 / 3 / UNS S31603" and a flow arrow on the neck. Pixel numbers below are on the
1387 x 1243 px copy of that figure; the scale is the stated 300 mm body length (S1) over the 1145 px between the two
weld-bead centers, 0.262 mm/px. The NPS 3 ends then measure 91.7 mm against the 88.9 mm pipe OD, 3% high.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import nf_common  # noqa: E402
refpart = nf_common.setup()
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source('S1', 'Additive manufacture of 3 inch nuclear safety class 1 valve by laser directed energy deposition (J. Nucl. Mater. 547, 152812)', 'Korea Atomic Energy Research Institute and Seoul National University, Journal of Nuclear Materials', '2021-01-22',
           'https://doi.org/10.1016/j.jnucmat.2021.152812',
           'CC BY-NC-ND 4.0 (cited only)', 'abstract: 30 kg body, 300 mm length, internal flow path, L-DED five-axis plus CNC, tests; Fig. 9, the photo of the printed body (seen as reproduced in S2; the full text was blocked to the fetcher); Crossref lists the version of record as CC BY-NC-ND 4.0'),
    Source('S2', 'Korean researchers 3D print highly resistant large format nuclear safety valve', '3D Printing Industry', '2021-01-28',
           'https://3dprintingindustry.com/news/korean-researchers-3d-print-highly-resistant-large-format-nuclear-safety-valve-183362/',
           'copyrighted, cited only', 'three printed parts (body, bonnet, cage), 300 mm and 30 kg, HIP at 1100 C; reproduces S1 Fig. 9 (file 1-s2.0-S0022311521000350-gr9_lrg.jpg, 1387 x 1243 px): the body marked 2500 / 3 / UNS S31603, welded to test caps, used here for scaling'),
    Source('S3', 'A Review of the Latest Developments in the Field of Additive Manufacturing Techniques for Nuclear Reactors', 'Nuclear Power Institute of China, Crystals 12(7) 918', '2022-06-28',
           'https://doi.org/10.3390/cryst12070918',
           'CC BY 4.0', 'fatigue limit ~202.6 MPa at 10^7 cycles for the KAERI L-DED valve material'),
    Source('S4', 'NRC Activities in Advanced Manufacturing Technologies (LWRS Spring Meeting)', 'US NRC Office of Nuclear Reactor Regulation', '2025-04-29',
           'https://lwrs.inl.gov/content/uploads/11/2025/04/17_AMT-NRC.pdf',
           'US-gov public domain', 'slide 6: \'L-DED fabrication of a 3" class 1 valve - Korea\' listed among international developments, linked to S1 (the slide\'s photo is of a facility visit, not the valve)'),
]
PX = 300.0 / 1145.0   # mm per pixel on S1 Fig. 9: stated body length over the weld-bead-center distance
d = {
    'valve_body_length': Dim(300, 'S1 abstract (stated); spans the 1145 px between the weld-bead centers in S1 Fig. 9 (via S2)', '+-5', unit='mm', note='valve body length, end to end'),
    'valve_body_mass': Dim(30, 'S1 abstract (stated)', '+-1', unit='kg', note='valve body mass (checked against the model below)'),
    'pressure_class': Dim(2500, 'marked "2500" on the body in S1 Fig. 9 (via S2)', 'stated', unit='class', note='ASME pressure class'),
    'end_od': Dim(88.9, 'NPS 3 pipe OD (ASME B36.10M) for the "3" marked on the body (S1 Fig. 9 via S2); the ends scale to 91.7 mm (350 px), 3% high', '+-3', note='butt-weld end OD'),
    'neck_od': Dim(155.0, 'scaled: 592 px across the neck in S1 Fig. 9 (via S2)', '+-8', note='neck (bonnet boss) OD'),
    'neck_top': Dim(139.0, 'scaled: top rim 532 px above the end centerline', '+-7', note='neck top above the end centerline'),
    'neck_x': Dim(5.5, 'scaled: neck axis 22 px from the body center, toward the outlet', '+-4', note='neck axis offset along the run'),
    'neck_round': Dim(12.0, 'scaled: top-rim corner about 45 px', '+-4', note='top rim round'),
    'bowl_x': Dim(-10.0, 'scaled: lowest point of the bowl about 40 px from the body center, toward the inlet', '+-6', note='bowl axis offset along the run'),
    'bowl_r': Dim(59.0, 'scaled: vertical right wall of the bowl at x_px 870-875, 59 mm from the bowl axis; drawn round in plan (est.)', '+-6', note='bowl radius'),
    'bowl_bottom': Dim(79.0, 'scaled: bowl bottom 302 px below the end centerline', '+-5', note='bowl bottom below the end centerline'),
    'bowl_crown_r': Dim(120.0, 'fit to the bottom outline in S1 Fig. 9: -76 mm at x=+18, -72 at x=+31, -71 at x=-61', '+-25', note='bowl bottom crown radius'),
    'bowl_knuckle_r': Dim(12.0, 'scaled: corner between the bowl wall and bottom', '+-5', note='bowl knuckle radius'),
    'inlet_h_100': Dim(97.0, 'scaled: inlet silhouette 370 px tall at x=-100 mm, center 4.5 mm below the end centerline', '+-5', note='inlet height at x=-100'),
    'inlet_h_74': Dim(98.0, 'scaled: inlet silhouette 375 px tall at x=-74 mm, center 14 mm below the end centerline', '+-5', note='inlet height at x=-74'),
    'outlet_h_96': Dim(99.6, 'scaled: outlet silhouette 380 px tall at x=+96 mm, center 4 mm above the end centerline', '+-5', note='outlet height at x=+96'),
    'outlet_h_70': Dim(110.0, 'scaled: outlet silhouette 420 px tall at x=+70 mm, center 12 mm above the end centerline', '+-6', note='outlet height at x=+70'),
    'flow_bore_diameter': Dim(58.4, 'est.: NPS 3 Schedule XXS bore (15.2 mm wall) at the weld ends, for Class 2500; not visible in the photo', '+-8', note='flow bore diameter'),
    'bonnet_bore': Dim(85.0, 'est.: bore for a pressure-seal bonnet and the cage (no bonnet flange or studs show on the neck); 35 mm walls on the 155 mm neck for Class 2500', '+-10', note='bonnet and cage bore'),
    'seat_port': Dim(52.0, 'est.: seat port about 0.9 x the flow bore', '+-8', note='seat port diameter'),
    'deck_z': Dim(10.0, 'est.: seat deck 20 mm thick, centered on the end centerline', '+-6', note='seat deck half thickness'),
    'lower_chamber_r': Dim(34.0, 'est.: inlet chamber under the deck, leaving ~25 mm side and ~24 mm bottom walls in the bowl', '+-8', note='lower chamber radius'),
    'cage_id': Dim(62.0, 'est.: cage bore that guides the plug, a little above the seat port', '+-8', note='cage inner diameter'),
    'cage_window_h': Dim(35.0, 'est.: window height, level with the outlet bore', '+-10', note='cage window height'),
    'bonnet_h': Dim(44.0, 'est.: pressure-seal bonnet plug, flush with the neck top (nothing stands above the rim in the photo)', '+-10', note='bonnet plug height'),
    'stem_bore': Dim(30.0, 'est.: stem and packing bore', '+-8', note='stem bore'),
}
v = lambda k: float(d[k].value)

MAT = '316L'   # the body is marked UNS S31603 (S1 Fig. 9 via S2)

L = v('valve_body_length')
xn, Rn, ztop = v('neck_x'), v('neck_od') / 2.0, v('neck_top')
xb, Rb, zb = v('bowl_x'), v('bowl_r'), -v('bowl_bottom')
Rc = v('bowl_crown_r')


def tube(sections, x_end_pad=0.0):
    """Smooth loft through circular sections (x, z_center, diameter) in YZ planes, ordered along +x."""
    wp = None
    for i, (x, zc, dia) in enumerate(sections):
        if wp is None:
            wp = cq.Workplane("YZ").workplane(offset=x).center(0, zc).circle(dia / 2.0)
        else:
            prev_x, prev_zc = sections[i - 1][0], sections[i - 1][1]
            wp = wp.workplane(offset=x - prev_x).center(0, zc - prev_zc).circle(dia / 2.0)
    return wp.loft(ruled=False, combine=True)


# ---- outer body ----
neck = cq.Workplane("XY").workplane(offset=-5.0).center(xn, 0).circle(Rn).extrude(ztop + 5.0)
neck = neck.faces(">Z").edges().fillet(v('neck_round'))
# transition from the neck down to the narrower bowl (hidden behind the pipes in the photo)
skirt = (cq.Workplane("XY").workplane(offset=-35.0).center(xb, 0).circle(Rb)
         .workplane(offset=30.0).center(xn - xb, 0).circle(Rn).loft(ruled=True))
# bowl: round wall with a shallow crowned bottom (torispherical), knuckle filleted
bowl_cyl = cq.Workplane("XY").workplane(offset=zb - 5.0).center(xb, 0).circle(Rb).extrude(-zb + 5.0 - 30.0)
crown = cq.Workplane("XY").sphere(Rc).translate((xb, 0, zb + Rc))
bowl = bowl_cyl.intersect(crown)
try:
    bowl = bowl.edges(cq.selectors.BoxSelector((xb - Rb - 2, -Rb - 2, zb - 2), (xb + Rb + 2, Rb + 2, -50.0))).edges('%CIRCLE').fillet(v('bowl_knuckle_r'))
except Exception as e:  # keep the sharp knuckle if the kernel refuses
    print('knuckle fillet skipped:', type(e).__name__)
# inlet drops toward the bowl, outlet rises into the neck (section centers and heights scaled from the photo)
inlet = tube([(-L / 2.0, 0.0, v('end_od')), (-126.0, 0.0, 92.0), (-100.0, -4.5, v('inlet_h_100')),
              (-74.0, -14.0, v('inlet_h_74')), (-45.0, -24.0, 98.0)])
outlet = tube([(40.0, 16.0, 112.0), (v('neck_x') + 52.5, 14.5, 113.0), (70.0, 12.0, v('outlet_h_70')),
               (96.0, 4.0, v('outlet_h_96')), (122.5, 0.0, 92.5), (L / 2.0, 0.0, v('end_od'))])
body = neck.union(skirt).union(bowl).union(inlet).union(outlet)

# ---- flow path (internal; not visible in the photo, all est.) ----
fb = v('flow_bore_diameter')
dz = v('deck_z')
bore_in = tube([(-L / 2.0 - 1.0, 0.0, fb), (-126.0, 0.0, fb), (-100.0, -5.0, fb), (-74.0, -16.0, 58.4), (-40.0, -33.0, 52.0)])
bore_out = tube([(40.0, 20.0, fb), (70.0, 12.0, fb), (96.0, 4.0, fb), (122.5, 0.0, fb), (L / 2.0 + 1.0, 0.0, fb)])
lower = (cq.Workplane("XY").workplane(offset=zb + 24.0).center(xb, 0).circle(v('lower_chamber_r')).extrude(-dz - (zb + 24.0)))
port = cq.Workplane("XY").workplane(offset=-dz - 1.0).center(xn, 0).circle(v('seat_port') / 2.0).extrude(2 * dz + 2.0)
upper = cq.Workplane("XY").workplane(offset=dz).center(xn, 0).circle(v('bonnet_bore') / 2.0).extrude(ztop - dz + 1.0)
for cut in (bore_in, bore_out, lower, port, upper):
    body = body.cut(cut)
m_body = body.val().Volume() / 1e6 * refpart.DENSITY[MAT]

# ---- trim, est.: cage on the deck, pressure-seal bonnet plug flush with the rim ----
z_bon = ztop - v('bonnet_h')
Rcg = v('bonnet_bore') / 2.0 - 0.5
cage = cq.Workplane("XY").workplane(offset=dz).center(xn, 0).circle(Rcg).circle(v('cage_id') / 2.0).extrude(z_bon - dz)
for ang in (0, 90):
    cage = cage.cut(cq.Workplane("XY").box(2 * Rcg + 10, 26.0, v('cage_window_h'), centered=(True, True, False))
                    .rotate((0, 0, 0), (0, 0, 1), ang).translate((xn, 0, dz + 8.0)))
bon = (cq.Workplane("XY").workplane(offset=z_bon).center(xn, 0).circle(Rcg).extrude(v('bonnet_h') - 0.5)
       .faces(">Z").workplane().center(0, 0).hole(v('stem_bore')))
m_cage = cage.val().Volume() / 1e6 * refpart.DENSITY[MAT]
m_bon = bon.val().Volume() / 1e6 * refpart.DENSITY[MAT]
asm = body.union(cage).union(bon)
SHAPE = cq.Workplane("XY").add(asm.val())
print('mass check: body %.1f kg (stated 30 kg), cage %.1f kg, bonnet %.1f kg' % (m_body, m_cage, m_bon))

part = Part(
    slug='kaeri-ded-3in-safety-class-1-valve-prototype', sources=S, dims=d,
    name='3-inch nuclear safety class 1 valve (body, bonnet and cage) made by laser DED, prototype',
    catalog_id='kaeri-ded-3in-safety-class-1-valve-prototype',
    material=MAT,
    process='laser DED (powder, five-axis) plus CNC machining',
    grade='C',
    grade_reason='The body\'s outside is scaled from the paper\'s side photo of the printed body (S1 Fig. 9, seen as reproduced in S2) using the stated 300 mm body length (S1); the NPS 3 ends then measure 91.7 mm against the 88.9 mm pipe OD, a 3% check. The photo is a single side view, so the plan shape (round neck and bowl) and everything inside (bores, chambers, cage and bonnet) are estimated. The model body comes to 25.4 kg against the stated 30 kg (15% low) and the three model parts to 28.5 kg (S2 gives 30 kg as the total), so the real body is likely fuller in plan or thicker inside than drawn.',
    plausible=['round neck and bowl in plan (only the side view is published)',
               'internal path: inlet bore down into a chamber under a 20 mm seat deck, 52 mm seat port, 85 mm bonnet and cage bore, outlet bore from the upper chamber',
               'pressure-seal bonnet plug flush with the rim, and a four-window cage on the deck (the photo shows no bonnet flange or studs); cage and bonnet fused to the body in this model',
               'NPS 3 Schedule XXS bore at the weld ends'],
    pins_down=['3 in nominal size, nuclear safety class 1 (S1); "2500 / 3 / UNS S31603" and a flow arrow on the body, so Class 2500, NPS 3, 316L (S1 Fig. 9 via S2)',
               'body 300 mm long and 30 kg (S1 abstract)', 'three printed parts: body, bonnet and cage (S2)',
               'outside shape from the side photo: 155 mm neck rising 139 mm above the end centerline, a bowl 118 mm across with a crowned bottom 79 mm below it, an inlet that drops into the bowl and an outlet that rises into the neck (S1 Fig. 9 via S2)',
               'laser DED with five-axis motion, then CNC machining; HIP at 1100 C studied (S1, S2)'],
    still_guessed=['plan shape (depth) of the neck, bowl and pipe transitions', 'every internal dimension', 'bonnet joint and trim'],
    min_wall=12.0,
    min_hole=30.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.6),
    role='Prototype pressure-boundary valve (body, bonnet, cage) for a nuclear safety class 1 line, made by laser DED at KAERI [S1][S2][S4]',
    method='The paper\'s Fig. 9 (reproduced in S2) is a side photo of the printed body, butt-welded to two test end caps, with "2500 / 3 / UNS S31603" on the neck. The stated 300 mm body length (S1) spans the 1145 px between the weld-bead centers, 0.262 mm/px; at that scale the ends measure 91.7 mm, 3% over the 88.9 mm NPS 3 OD used here. The outside is built from the scaled outline: a 155 mm neck with a 12 mm rounded rim, 139 mm above the end centerline and 5.5 mm toward the outlet; a 118 mm bowl 10 mm toward the inlet whose crowned bottom (120 mm crown, fit to three points of the outline) reaches 79 mm below the centerline; an inlet lofted through circles that drop to 14 mm below the centerline and grow to 98 mm where it meets the bowl; and an outlet that rises 12-14 mm and grows to 110-113 mm where it meets the neck. Inside (est.), a 58.4 mm bore runs down into a chamber under a 20 mm seat deck, up through a 52 mm port into an 85 mm bonnet bore, and out through the outlet bore; a four-window cage stands on the deck under a pressure-seal bonnet plug flush with the rim. build.py prints the masses: body 25.4 kg against the stated 30 kg, cage 1.4 kg, bonnet 1.7 kg.',
    section_suggestion='an 11 mm slab through the seat deck and seat port, 107 x 46 mm, on the T3 plate (estimated interior only; the cut print piece is the body at 0.21x)',
    print_note='The body is about 300 x 155 x 218 mm, so FT-1 takes it whole only as a ~0.1x shape model. The useful print is the body at 0.21x as the slab behind its axis plane (63 x 46 x 11 mm on T3): its cut face shows the S-shaped flow path and the thick Class 2500 walls inside the scaled outline. A full-size piece would test only the estimated interior.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
