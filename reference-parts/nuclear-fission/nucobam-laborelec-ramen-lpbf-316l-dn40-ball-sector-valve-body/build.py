"""DN40 PN40 ball sector valve body (demonstrator for an ex-core classified valve) (NUCOBAM consortium (Euratom H2020, coordinated by CEA); valve design by Ramén Valves, ENGIE Tractebel and ENGIE Laborelec [S1][S4]). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Performance assessment of an additive manufacturing valve component (Components for an ex-core nuclear user: valve component, NUCOBAM project), ASME PVP2024', 'NUCOBAM consortium (ENGIE Tractebel/Laborelec, Ramén Valves, EDF, CIEMAT, CEA)', '2024-07',
           'https://nucobam.eu/wp-content/uploads/2024/11/NUCOBAM_PVP_2024_Valve_Component.pdf',
           'copyrighted, cited only', 'valve parameters (DN40, PN40, 27 bar), printing, heat treatment, NDT, static and burst tests, Figures 1-12'),
    Source('S2', 'Non-Destructive Inspection of Additively Manufactured Classified Components in a Nuclear Installation', 'ENGIE Laborelec, NDT (MDPI) 2(3) 228-248', '2024-07-11',
           'https://doi.org/10.3390/ndt2030014',
           'CC BY 4.0', 'Figure 5 valve body CAD with seeded flaws and photos; body depth 36 mm, wall 8 mm; UT results'),
    Source('S3', 'NUCOBAM review: dispersion of characterization in process qualification (SMiRT 28, Toronto)', 'NUCOBAM consortium (CEA coordinator)', '2025-08',
           'https://nucobam.eu/wp-content/uploads/2025/12/2025_04_01_SMiRT28_Nucobam_review.pdf',
           'copyrighted, cited only', 'machines per partner (ENGIE Laborelec SLM500 quad laser); heat treatments and HIP 1150 C 3 h > 100 MPa'),
    Source('S4', 'NUCOBAM project overview, ASME PVP2024', 'NUCOBAM consortium (CEA)', '2024-07',
           'https://nucobam.eu/wp-content/uploads/2024/11/NUCOBAM_PVP_2024-General.pdf',
           'copyrighted, cited only', 'Figure 10 AM NUCOBAM components; demonstrator roles (valve body: simple shape, obsolescence, pressurized)'),
    Source('S5', 'NUCOBAM - Nuclear Components Based on Additive Manufacturing: results in brief / periodic reporting', 'European Commission CORDIS (project 945313)', '2024',
           'https://cordis.europa.eu/project/id/945313/reporting',
           'copyrighted, cited only', 'project dates, demonstrators meet in-service requirements, RCC-M and ASME III draft texts'),
    Source('S6', 'IOM Ramén Ball Sector Valve type KS/KSP DN 40-300', 'Ramén Valves AB', '',
           'https://products.ramenvalves.com/eur_en/mpattachments/file/viewonline/id/254',
           'copyrighted, cited only', 'ball sector bore ~80% of DN; PN40 pressure-temperature table; trunnion construction (generic product, not the AM body)'),
    Source('S7', 'NUCOBAM: Increasing nuclear industry profitability and improving safety', 'Innovation News Network (NUCOBAM coordinator article)', '2023-02-13',
           'https://www.innovationnewsnetwork.com/nucobam-increasing-nuclear-industry-profitability-improving-safety-2/29824/',
           'copyrighted, cited only', 'Fig. 3: photo and line drawing of the valve body demonstrator (vertical cylindrical chamber, tubular side nozzle, square 4-bolt flange)'),
]
d = {
    'nominal_size': Dim(40, 'S1 (stated DN40)', 'nominal', unit='mm (DN)', note='nominal size'),
    'design_pressure': Dim(2.7, 'S1 (stated 27 bar)', 'exact', unit='MPa', note='design pressure'),
    'body_depth': Dim(36, "S2 (stated 'valve body depth')", '+-1', unit='mm', note='body depth (between machined top and bottom faces, est. meaning)'),
    'body_wall_thickness': Dim(8, "S2 (stated 'valve body thickness')", '+-1', unit='mm', note='body wall thickness'),
    'ut_path_half_of_body': Dim(63, 'S2 (stated; meaning ambiguous)', 'n/a', unit='mm', note='UT path, half of body (inspection target)'),
    'ball_sector_port_diameter': Dim(32, 'S6: ~80% of DN for Ramén ball sector valves (DN40/32 variant)', '+-3', unit='mm', note='ball sector port diameter'),
    'flaw_diameters_seeded_in_ndt_body': Dim(4, 'S2 (stated 2, 3 or 4 mm, at 2 mm depth or mid-plane)', 'exact', unit='mm', note='flaw diameters seeded in NDT body'),
    'chamber_outer_diameter': Dim(96, 'est.: houses a DN40 ball sector (sphere ~65-70 mm) with clearance, plus the stated 8 mm wall [S2]; proportions checked against S7 drawing', '+-15', unit='mm', note='chamber outer diameter'),
    'chamber_height': Dim(63, 'est.: reading the 63 mm UT path in S2 as the body height; S7 drawing shows height ~0.6-0.7 of chamber OD', '+-15', unit='mm', note='chamber height'),
    'side_nozzle_outer_diameter': Dim(56, 'est.: DN40 bore + 2 x 8 mm wall [S2]; S7 drawing nozzle OD ~0.5-0.6 of chamber OD', '+-8', unit='mm', note='side nozzle outer diameter'),
    'side_nozzle_length_from_chamber_wall': Dim(45, 'est.: S7 drawing proportions', '+-15', unit='mm', note='side nozzle length from chamber wall'),
    'square_flange_plate_side': Dim(115, 'est.: square 4-bolt plate carrying an EN 1092-1 DN40 PN40 bolt circle of 110 mm (4 x M16)', '+-15', unit='mm', note='square flange plate side'),
    'square_flange_plate_thickness': Dim(16, 'est.: S7 drawing', '+-6', unit='mm', note='square flange plate thickness'),
}
v = lambda k: float(d[k].value)

# The researcher's chamber OD (96) and height (63) do not fit S7's line drawing once the nozzle (DN40 bore + 8 mm
# walls = 56 mm) and the square PN40 flange plate (115 mm) are drawn to it: in that drawing the chamber is ~2.6 x the
# nozzle OD across and ~0.75 x its own OD tall, and the plate is ~1.1 x the chamber height (isometric, verticals
# x 0.816). Both anchors give ~0.43 mm per pixel of the enlarged drawing, so the chamber is redrawn at ~145 x 109 mm.
d['chamber_outer_diameter'].note = 'researcher estimate, superseded by chamber_od (see below)'
d['chamber_height'].note = 'researcher estimate, superseded by chamber_h (see below)'
d.update({
    'chamber_od': Dim(145.0, 'S7 line drawing: chamber ellipse ~2.6 x the nozzle-end ellipse, with the nozzle OD taken as 56 mm (DN40 bore + 2 x the 8 mm wall stated in S2)', '+-15', note='chamber outer diameter'),
    'chamber_h': Dim(109.0, 'S7 line drawing: chamber height ~0.75 x its OD after the isometric 0.816 vertical scale; the same scale makes the plate ~120 mm, close to the 115 mm PN40 estimate', '+-15', note='chamber height'),
    'flow_bore': Dim(40.0, 'S1: DN40 (stated nominal size), taken as the body bore', '+-2', note='flow bore through nozzle, chamber and flange neck'),
    'top_opening': Dim(111.0, 'S7 drawing: inner edge of the thick top rim ~0.76 x the chamber OD', '+-8', note='top opening (bonnet seat) diameter'),
    'rim_depth': Dim(20.0, 'est.: thick top rim (S7 drawing) above an undercut chamber with the stated 8 mm wall', '+-8', note='top rim depth'),
    'floor_t': Dim(8.0, 'est.: chamber floor taken as the stated 8 mm wall (S2)', '+-3', note='chamber floor thickness'),
    'trunnion_bore': Dim(20.0, 'est.: lower trunnion bore of the ball sector (Ramen ball sector valves are trunnion-mounted, S6)', '+-6', note='lower trunnion bore'),
    'flow_axis_z': Dim(57.5, 'est.: flow axis set at half the plate side so the plate stands on the build plate with the chamber (bodies printed upright, S1); S7 drawing shows the nozzle a little below mid-height', '+-15', note='flow axis height above the chamber bottom'),
    'neck_len': Dim(30.0, 'est.: S7 drawing, short neck between the chamber and the square plate', '+-12', note='flange neck length from the chamber wall'),
    'plate_pcd': Dim(110.0, 'est.: EN 1092-1 DN40 PN40 bolt circle (110 mm, recalled), the researcher\'s basis for the 115 mm plate', '+-6', note='square plate bolt circle'),
    'plate_hole': Dim(18.0, 'est.: clearance holes for 4 x M16 (EN 1092-1 DN40 PN40)', '+-2', note='square plate bolt hole'),
    'cover_holes_pcd': Dim(128.0, 'est.: tapped holes in the top rim for the cover (two visible in the S7 drawing), on the rim mid-diameter', '+-8', note='cover screw circle'),
    'cover_hole_d': Dim(6.8, 'est.: M8 tap drill', '+-1.5', note='cover screw hole (tap drill)'),
    'plate_corner_r': Dim(6.0, 'est.: S7 drawing shows rounded plate corners', '+-3', note='square plate corner radius'),
    'cover_hole_depth': Dim(15.0, 'est.: M8 thread depth', '+-5', note='cover screw hole depth'),
})

# ---- geometry ----
Dc, Hc, w = v('chamber_od'), v('chamber_h'), v('body_wall_thickness')
zf = v('flow_axis_z')
Rc = Dc / 2.0
body = cq.Workplane("XY").circle(Rc).extrude(Hc)
# side nozzle (+x) and flange neck plus square plate (-x)
Ln = v('side_nozzle_length_from_chamber_wall')
body = body.union(cq.Workplane("YZ").workplane(offset=0).center(0, zf).circle(v('side_nozzle_outer_diameter') / 2.0).extrude(Rc + Ln))
x_plate_in = -(Rc + v('neck_len'))
tp, sp = v('square_flange_plate_thickness'), v('square_flange_plate_side')
body = body.union(cq.Workplane("YZ").workplane(offset=x_plate_in).center(0, zf).circle(v('side_nozzle_outer_diameter') / 2.0).extrude(-x_plate_in))
plate = cq.Workplane("YZ").workplane(offset=x_plate_in - tp).center(0, zf).rect(sp, sp).extrude(tp)
plate = plate.edges("|X").fillet(v('plate_corner_r'))
hp = v('plate_pcd') / 2.0 / math.sqrt(2.0)
plate = plate.cut(cq.Workplane("YZ").workplane(offset=x_plate_in - tp - 1).pushPoints([(sy * hp, zf + sz * hp) for sy in (1, -1) for sz in (1, -1)])
                  .circle(v('plate_hole') / 2.0).extrude(tp + 2))
body = body.union(plate)
# interior: undercut chamber with the stated 8 mm wall, thick top rim, floor with a trunnion bore, flow bore
zr = Hc - v('rim_depth')
body = body.cut(cq.Workplane("XY").workplane(offset=v('floor_t')).circle(Rc - w).extrude(zr - v('floor_t')))
body = body.cut(cq.Workplane("XY").workplane(offset=zr - 0.01).circle(v('top_opening') / 2.0).extrude(v('rim_depth') + 1))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(v('trunnion_bore') / 2.0).extrude(v('floor_t') + 2))
body = body.cut(cq.Workplane("YZ").workplane(offset=x_plate_in - tp - 1).center(0, zf).circle(v('flow_bore') / 2.0).extrude(2 * Rc + Ln + v('neck_len') + tp + 2))
body = body.cut(cq.Workplane("XY").workplane(offset=Hc - v('cover_hole_depth')).polarArray(v('cover_holes_pcd') / 2.0, 45, 360, 4)
                .circle(v('cover_hole_d') / 2.0).extrude(v('cover_hole_depth') + 1))
SHAPE = cq.Workplane("XY").add(body.val())
print('mass check: %.1f kg' % (SHAPE.val().Volume() / 1e6 * 7.95))

part = Part(
    slug='nucobam-laborelec-ramen-lpbf-316l-dn40-ball-sector-valve-body', sources=S, dims=d,
    name='DN40 PN40 ball sector valve body (demonstrator for an ex-core classified valve)',
    catalog_id='nucobam-laborelec-ramen-lpbf-316l-dn40-ball-sector-valve-body',
    material='316L',
    process='LPBF',
    grade='C',
    grade_reason='DN40, PN40, 27 bar and the 8 mm body wall are stated (S1, S2), and the NUCOBAM line drawing and photo of the demonstrator (S7 Fig. 3) fix the layout: a vertical chamber open at the top, a tubular nozzle on one side and a square 4-bolt flange plate on a short neck on the other. The envelope is scaled from that drawing using the DN40 nozzle and the PN40 plate as anchors (+-10 %); internal details are estimates.',
    plausible=['undercut chamber (8 mm wall) under a 20 mm top rim with four M8 cover holes', 'lower trunnion bore in an 8 mm floor',
               'EN 1092-1 DN40 PN40 bolt pattern (4 x M16 on 110 mm) on the square plate', 'flow axis at half the plate side; plain nozzle end (the drawing shows a threaded end)'],
    pins_down=['DN40, PN40 rating, 27 bar design pressure (S1)', '8 mm body wall (S2)',
               'layout: vertical cylindrical chamber open at the top with a thick rim, tubular side nozzle, square 4-bolt flange plate on a short neck opposite (S7 drawing and photo)',
               'LPBF 316L on an SLM500, four bodies printed upright, burst-tested to 270 bar without damage to the body (S1)'],
    still_guessed=['absolute scale (+-10 %, from two anchors) and the chamber height', 'internal cavity, seat and trunnion details', 'nozzle and neck lengths, plate thickness'],
    min_wall=8.0,
    min_hole=6.8,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='Pressure-retaining body of a DN40 ball sector valve, a NUCOBAM demonstrator for an obsolete ex-core classified valve [S1][S4]',
    method='NUCOBAM states DN40, PN40 and 27 bar (S1) and an 8 mm wall (S2). The demonstrator\'s line drawing and photo (S7 Fig. 3) show the layout; the drawing was enlarged and measured. Taking the nozzle as DN40 with the 8 mm wall (56 mm OD) and the square plate as a PN40 DN40 flange (115 mm, 4 x M16 on 110 mm) gives the same scale within ~8 %, so the chamber is drawn 145 mm across and 109 mm tall (the researcher\'s first estimate, 96 x 63 mm, is kept in the table but not used). The chamber is a cylinder open at the top with a thick 20 mm rim over an undercut cavity whose wall is the stated 8 mm; the DN40 flow bore runs from the nozzle through the chamber, the neck and the plate.',
    section_suggestion='an 11 mm slab through the chamber wall and the nozzle root (8 mm wall, rim and bore), trimmed to 108 x 47 mm, on the T3 plate',
    print_note='The body is about 236 x 145 x 115 mm, so FT-1 takes it whole only at about 0.13x (D40). The 8 mm pressure wall with the undercut under the rim and the nozzle junction are the features to test at full size: print the slab on T3, or the whole body at ~0.13x as a shape model.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
