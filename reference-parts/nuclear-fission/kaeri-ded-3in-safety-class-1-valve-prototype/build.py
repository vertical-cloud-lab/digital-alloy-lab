"""3-inch nuclear safety class 1 valve (body, bonnet and cage) made by laser DED, prototype (Korea Atomic Energy Research Institute (KAERI), with Seoul National University [S1]). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Additive manufacture of 3 inch nuclear safety class 1 valve by laser directed energy deposition (J. Nucl. Mater. 547, 152812)', 'Korea Atomic Energy Research Institute and Seoul National University, Journal of Nuclear Materials', '2021-01-22',
           'https://doi.org/10.1016/j.jnucmat.2021.152812',
           'copyrighted, cited only', 'abstract: 30 kg body, 300 mm length, internal flow path, L-DED five-axis plus CNC, tests; photos of the valve and printed parts (open access; full text blocked to the fetcher); Crossref lists the version of record as CC BY-NC-ND 4.0'),
    Source('S2', 'Korean researchers 3D print highly resistant large format nuclear safety valve', '3D Printing Industry', '2021-01-28',
           'https://3dprintingindustry.com/news/korean-researchers-3d-print-highly-resistant-large-format-nuclear-safety-valve-183362/',
           'copyrighted, cited only', 'three printed parts (body, bonnet, cage), 300 mm and 30 kg, HIP at 1100 C, photo captions'),
    Source('S3', 'A Review of the Latest Developments in the Field of Additive Manufacturing Techniques for Nuclear Reactors', 'Nuclear Power Institute of China, Crystals 12(7) 918', '2022-06-28',
           'https://doi.org/10.3390/cryst12070918',
           'CC BY 4.0', 'fatigue limit ~202.6 MPa at 10^7 cycles for the KAERI L-DED valve material'),
    Source('S4', 'NRC Activities in Advanced Manufacturing Technologies (LWRS Spring Meeting)', 'US NRC Office of Nuclear Reactor Regulation', '2025-04-29',
           'https://lwrs.inl.gov/content/uploads/11/2025/04/17_AMT-NRC.pdf',
           'US-gov public domain', 'slide 6: \'L-DED fabrication of a 3" class 1 valve - Korea\' listed among international developments, with a photo of the valve'),
]
d = {
    'valve_body_length': Dim(300, 'S1 abstract (stated)', '+-5', unit='mm', note='valve body length'),
    'valve_body_mass': Dim(30, 'S1 abstract (stated)', '+-1', unit='kg', note='valve body mass'),
    'nominal_pipe_size': Dim(76.2, 'S1 (stated 3 inch)', 'nominal', unit='mm', note='nominal pipe size'),
    'flow_bore_diameter': Dim(66, 'est.: NPS 3 schedule 160 bore ~66.6 mm for a class 1 primary line', '+-10', unit='mm', note='flow bore diameter'),
    'body_height': Dim(200, 'est.: typical NPS 3 globe valve body proportions and 30 kg mass', '+-50', unit='mm', note='body height (to bonnet flange)'),
}
v = lambda k: float(d[k].value)

MAT = 'austenitic Cr-Ni stainless steel (grade not stated; 316L density used)'
refpart.DENSITY.setdefault(MAT, 7.95)
d.update({
    'end_od': Dim(88.9, 'est.: NPS 3 pipe OD at butt-weld ends (end type not stated)', '+-10', note='end hub outer diameter'),
    'globe_d': Dim(200.0, 'est.: spherical center body that encloses the chambers with ~15 mm walls; with the neck and flange it gives a ~30 kg body', '+-30', note='center (globe) body diameter'),
    'neck_od': Dim(150.0, 'est.: neck between the globe and the body flange', '+-20', note='body neck outer diameter'),
    'flange_od': Dim(210.0, 'est.: body-bonnet flange', '+-25', note='body and bonnet flange diameter'),
    'flange_t': Dim(30.0, 'est.: body flange thickness', '+-8', note='body flange thickness'),
    'upper_bore': Dim(100.0, 'est.: trim bore that takes the cage, about 1.5 x the flow bore', '+-15', note='upper chamber (cage) bore'),
    'seat_port': Dim(60.0, 'est.: seat port about 0.9 x the flow bore', '+-8', note='seat port diameter'),
    'deck_t': Dim(20.0, 'est.: seat deck (bridge) thickness', '+-6', note='seat deck thickness'),
    'lower_chamber_d': Dim(100.0, 'est.: inlet chamber under the seat deck', '+-20', note='lower (inlet) chamber diameter'),
    'lower_chamber_depth': Dim(45.0, 'est.: inlet chamber depth below the deck', '+-15', note='lower chamber depth'),
    'cage_id': Dim(76.0, 'est.: cage bore that guides the plug, a little above the seat port', '+-8', note='cage inner diameter'),
    'cage_window_w': Dim(28.0, 'est.: four flow windows in the cage', '+-8', note='cage window width'),
    'cage_window_h': Dim(30.0, 'est.: window height, level with the outlet gallery', '+-10', note='cage window height'),
    'bonnet_t': Dim(35.0, 'est.: bonnet plate thickness', '+-10', note='bonnet thickness'),
    'spigot_h': Dim(20.0, 'est.: bonnet spigot that enters the body bore and clamps the cage', '+-8', note='bonnet spigot height'),
    'stem_boss_d': Dim(70.0, 'est.: stem/packing boss on the bonnet', '+-15', note='stem boss diameter'),
    'stem_boss_h': Dim(60.0, 'est.: stem boss height', '+-20', note='stem boss height'),
    'stem_bore': Dim(30.0, 'est.: stem and packing bore', '+-8', note='stem bore'),
    'bolt_n': Dim(8, 'est.: body-bonnet studs', '+-4', unit='count', note='body-bonnet bolt count'),
    'bolt_hole': Dim(22.0, 'est.: clearance for M20 studs', '+-4', note='body-bonnet bolt hole'),
    'bolt_pcd': Dim(175.0, 'est.: bolt circle between the upper bore and the flange rim', '+-15', note='body-bonnet bolt circle'),
})

# ---- geometry ----
L, bore, H = v('valve_body_length'), v('flow_bore_diameter'), v('body_height')
Rg = v('globe_d') / 2.0
z_bot = -Rg
z_joint = z_bot + H                          # body-bonnet joint face (body height measured from the bottom of the globe)
tf = v('flange_t')
dk = v('deck_t') / 2.0
ub = v('upper_bore') / 2.0
# body: globe, end hubs, neck and flange
body = cq.Workplane("XY").sphere(Rg)
body = body.union(cq.Workplane("YZ").workplane(offset=-L / 2.0).circle(v('end_od') / 2.0).extrude(L))
body = body.union(cq.Workplane("XY").circle(v('neck_od') / 2.0).extrude(z_joint - tf))
body = body.union(cq.Workplane("XY").workplane(offset=z_joint - tf).circle(v('flange_od') / 2.0).extrude(tf))
# S-shaped flow path: inlet bore -> gallery down -> chamber under the deck -> seat port -> cage bore -> gallery up -> outlet
x_in = -(ub + 10.0)                          # inlet bore stops 10 mm short of the cage bore
voids = [
    cq.Workplane("YZ").workplane(offset=-L / 2.0 - 1).circle(bore / 2.0).extrude(L / 2.0 + 1 + x_in),
    cq.Workplane("YZ").workplane(offset=-x_in).circle(bore / 2.0).extrude(L / 2.0 + 1 + x_in),
    cq.Workplane("XY").box(25.0, bore, bore / 2.0 - dk, centered=(False, True, False)).translate((x_in - 5.0, 0, -bore / 2.0)),
    cq.Workplane("XY").box(25.0, bore, bore / 2.0 - dk, centered=(False, True, False)).translate((ub - 10.0, 0, dk)),
    cq.Workplane("XY").workplane(offset=-dk - v('lower_chamber_depth')).center(-15.0, 0).circle(v('lower_chamber_d') / 2.0).extrude(v('lower_chamber_depth')),
    cq.Workplane("XY").workplane(offset=-dk - 1).circle(v('seat_port') / 2.0).extrude(2 * dk + 2),
    cq.Workplane("XY").workplane(offset=dk).circle(ub).extrude(z_joint - dk + 1),
]
for vd in voids:
    body = body.cut(vd)
holes = cq.Workplane("XY").workplane(offset=z_joint - tf - 1).polarArray(v('bolt_pcd') / 2.0, 360.0 / 16, 360, int(v('bolt_n'))) \
    .circle(v('bolt_hole') / 2.0).extrude(tf + 2)
body = body.cut(holes)
m_body = body.val().Volume() / 1e6 * 7.95
# cage: sits on the seat deck, clamped by the bonnet spigot; four flow windows level with the outlet gallery
z_sp = z_joint - v('spigot_h')
cage = cq.Workplane("XY").workplane(offset=dk).circle(ub - 0.5).circle(v('cage_id') / 2.0).extrude(z_sp - dk)
zw = dk + 4.0
for ang in (0, 90):
    cage = cage.cut(cq.Workplane("XY").box(2 * ub + 10, v('cage_window_w'), v('cage_window_h'), centered=(True, True, False))
                    .rotate((0, 0, 0), (0, 0, 1), ang).translate((0, 0, zw)))
# bonnet: plate with spigot and stem boss
bon = cq.Workplane("XY").workplane(offset=z_joint).circle(v('flange_od') / 2.0).extrude(v('bonnet_t'))
bon = bon.union(cq.Workplane("XY").workplane(offset=z_sp).circle(ub - 0.5).extrude(v('spigot_h') + 0.01))
bon = bon.union(cq.Workplane("XY").workplane(offset=z_joint + v('bonnet_t') - 0.01).circle(v('stem_boss_d') / 2.0).extrude(v('stem_boss_h') + 0.01))
bon = bon.cut(cq.Workplane("XY").workplane(offset=z_sp - 1).circle(v('stem_bore') / 2.0).extrude(z_joint + v('bonnet_t') + v('stem_boss_h') - z_sp + 2))
bon = bon.cut(cq.Workplane("XY").workplane(offset=z_joint - 1).polarArray(v('bolt_pcd') / 2.0, 360.0 / 16, 360, int(v('bolt_n')))
              .circle(v('bolt_hole') / 2.0).extrude(v('bonnet_t') + 2))
m_bon, m_cage = bon.val().Volume() / 1e6 * 7.95, cage.val().Volume() / 1e6 * 7.95
asm = body.union(cage).union(bon)
SHAPE = cq.Workplane("XY").add(asm.val())
print('mass check: body %.1f kg (stated 30 kg), bonnet %.1f kg, cage %.1f kg' % (m_body, m_bon, m_cage))

part = Part(
    slug='kaeri-ded-3in-safety-class-1-valve-prototype', sources=S, dims=d,
    name='3-inch nuclear safety class 1 valve (body, bonnet and cage) made by laser DED, prototype',
    catalog_id='kaeri-ded-3in-safety-class-1-valve-prototype',
    material=MAT,
    process='laser DED (powder, five-axis) plus CNC machining',
    grade='D',
    grade_reason='Two numbers are stated (body length 300 mm, body mass 30 kg) plus the nominal 3 in size and the three printed parts (body, bonnet, cage) (S1, S2). The paper\'s photos were not readable here, so the layout is a typical cage-guided globe valve sized to those numbers.',
    plausible=['cage-guided globe layout: S-shaped path from the inlet bore down under a seat deck, up through the seat port and cage, and out at the top of the outlet',
               'spherical 200 mm center body, 210 mm body-bonnet flange with eight M20 studs, 100 mm cage bore, 60 mm seat port',
               'bonnet and cage modeled in place and fused to the body at their contact faces (they are separate printed parts)',
               'butt-weld NPS 3 ends (end type not stated)'],
    pins_down=['3 in nominal size, nuclear safety class 1 (S1)', 'body 300 mm long and 30 kg (S1 abstract)', 'three printed parts: body, bonnet and cage, so a cage-guided globe-type valve (S2)',
               'laser DED with five-axis motion, then CNC machining and HIP at 1100 C (S1, S2)'],
    still_guessed=['every internal dimension and the wall thicknesses', 'end connections, bonnet joint and bolting', 'stainless grade'],
    min_wall=10.0,
    min_hole=22.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='Prototype pressure-boundary valve (body, bonnet, cage) for a nuclear safety class 1 line, made by laser DED at KAERI [S1][S2][S4]',
    method='The paper\'s abstract states a 3 in valve whose DED body is 300 mm long and weighs 30 kg, with an internal flow path (S1); the press summary names the three printed parts, body, bonnet and cage (S2), so the valve is drawn as a cage-guided globe valve. The body is a 200 mm sphere with NPS 3 butt-weld hubs to the 300 mm length, a 150 mm neck and a 210 mm flange, its joint face 200 mm above the bottom. Inside, the 66 mm inlet bore drops through a gallery into a chamber under a 20 mm seat deck, rises through a 60 mm seat port into the 100 mm cage bore, and leaves through a gallery into the outlet bore. The cage (four windows) stands on the deck and the bonnet (spigot, plate, stem boss) clamps it; both are fused to the body at their contact faces in this model. build.py prints the body mass (~30 kg target) and the bonnet and cage masses.',
    section_suggestion='an 11 mm slab through the seat deck and seat port, trimmed to 108 x 47 mm, on the T3 plate; or the cage alone at 0.4x on D40',
    print_note='The valve is about 300 x 210 x 300 mm, so FT-1 takes it only as a ~0.07x shape model. The DED-specific features are the thick pressure walls and the internal S-path; a full-size slab through the seat deck shows the deck, port and chamber walls, printed flat on T3.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
