"""LPBF 17-4PH pressure-retaining hydraulic manifold (obsolescence replacement demonstrator) (Kinectrics (a BWX Technologies division), with Burloak Technologies (a Samuel, Son & Co. division)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Suitability for metal additive manufacturing in nuclear applications (project case study)', 'Kinectrics', '2025',
           'https://www.kinectrics.com/projects/suitability-for-metal-additive-manufacturing-in-nuclear-applications',
           'copyrighted, cited only', '17-4PH, EOS M290, NADCAP heat treatment (its capabilities include HIP), CNC, 2,812 psig proof test, density, photo of printed vs conventional manifold'),
    Source('S2', 'Kinectrics and Burloak Technologies demonstrate suitability for metal additive manufacturing in nuclear applications', 'Kinectrics', '2025-09-18',
           'https://www.kinectrics.com/media-center/news-releases/2025-kinectrics-burloak-technologies-demonstrate-suitability-for-metal-additive-manufacturing-in-nuclear-applications',
           'copyrighted, cited only', 'pressure-retaining manifold, CANDU obsolescence focus, partnership since 2021'),
    Source('S3', 'Kinectrics and Burloak address obsolescence with nuclear-grade AM parts', 'Metal AM magazine (Inovar Communications)', '2025-09-22',
           'https://www.metal-am.com/kinectrics-and-burloak-address-obsolescence-with-nuclear-grade-am-parts/',
           'copyrighted, cited only', "17-4 PH on an EOS M290 PBF-LB machine at Burloak's AS9100 and ISO 9001 certified facility; internal passageways; NADCAP heat treatment, five-axis CNC machining, ISO 17025 lab testing and metrology; CANDU obsolescence first, SMRs later; photo of the printed and conventional manifolds (read through the lab's network on 2026-12-18)"),
]
d = {
    'body_outer_diameter': Dim(100, 'est.: S1 Fig. 2, large threaded ports are about one third of the body width; assuming ~1 in. class hydraulic ports', '+-30', unit='mm', note='body outer diameter'),
    'body_length': Dim(240, 'est.: S1 Fig. 2 length/diameter about 2.2-2.5; must fit the EOS M290 build height (325 mm)', '+-70', unit='mm', note='body length'),
    'large_side_ports': Dim(2, 'S1 Fig. 2 (two stacked ports on one milled flat)', 'exact', unit='count', note='large side ports'),
    'proof_test_pressure': Dim(19.39, 'S1 (stated 2,812 psig)', '+-0.01', unit='MPa', note='proof test pressure'),
    'design_pressure': Dim(15.51, 'est.: S1 test pressure / 1.25 = 2,250 psig', '+-0.1', unit='MPa', note='design pressure'),
}
v = lambda k: float(d[k].value)

d.update({
    'flat_depth': Dim(12.0, 'est.: S1 Fig. 2, the milled flat with the two large ports is set well into the round body', '+-5', note='depth of the milled flat'),
    'flat_z0': Dim(45.0, 'est.: S1 Fig. 2, the flat starts above the lower grooved band', '+-15', note='flat lower end above the base'),
    'flat_z1': Dim(205.0, 'est.: S1 Fig. 2, the flat runs up to just under the top head', '+-20', note='flat upper end'),
    'port_d': Dim(27.0, 'est.: ~1 in class hydraulic port (SAE 1-1/16-12 UN thread minor diameter ~25.6 mm), about a quarter of the body width in S1 Fig. 2', '+-6', note='large port bore'),
    'port_spot_d': Dim(40.0, 'est.: spot face around each large port (S1 Fig. 2)', '+-8', note='large port spot-face diameter'),
    'port_spot_depth': Dim(2.0, 'est.', '+-1', note='spot-face depth'),
    'port_reach': Dim(5.0, 'est.: the large ports are drilled just past the body axis to meet the gallery', '+-5', note='large port depth past the axis'),
    'port_z1': Dim(90.0, 'est.: S1 Fig. 2, lower large port', '+-20', note='lower large port height'),
    'port_z2': Dim(135.0, 'est.: S1 Fig. 2, upper large port about 1.7 port diameters above the lower', '+-20', note='upper large port height'),
    'window_w': Dim(18.0, 'est.: S1 Fig. 2, long milled window above the ports', '+-6', note='upper window width'),
    'window_z0': Dim(160.0, 'est.: S1 Fig. 2', '+-20', note='upper window lower end'),
    'window_z1': Dim(200.0, 'est.: S1 Fig. 2', '+-20', note='upper window upper end'),
    'window_depth': Dim(25.0, 'est.: S1 Fig. 2 shows a deep window', '+-10', note='upper window depth from the flat'),
    'head_step': Dim(30.0, 'est.: S1 Fig. 2, the D-shaped top plate stands above the cut-down front half', '+-10', note='height of the D-shaped head above the step'),
    'gallery_d': Dim(12.0, 'est.: drilled internal gallery joining the top port and the two side ports (not visible; typical of hydraulic manifolds)', '+-4', note='internal gallery bore'),
    'gallery_x': Dim(-12.0, 'est.: gallery set behind the axis so it lies inside the D-shaped head', '+-6', note='gallery position (x)'),
    'top_port_d': Dim(16.0, 'est.: S1 Fig. 2, largest of the three ports on the D-shaped top', '+-5', note='top main port'),
    'top_port_depth': Dim(25.0, 'est.', '+-10', note='top main port depth'),
    'top_small_port_d': Dim(10.0, 'est.: S1 Fig. 2, two smaller ports on the top', '+-4', note='top small ports'),
    'top_small_port_depth': Dim(20.0, 'est.', '+-8', note='top small port depth'),
    'top_small_port_x': Dim(-30.0, 'est.: S1 Fig. 2 layout on the D-shaped top', '+-8', note='top small ports, x'),
    'top_small_port_y': Dim(22.0, 'est.: S1 Fig. 2 layout on the D-shaped top', '+-8', note='top small ports, +-y'),
    'top_bolt_d': Dim(6.6, 'est.: M6 clearance holes on the top plate (S1 Fig. 2)', '+-2', note='top bolt holes'),
    'top_bolt_depth': Dim(15.0, 'est.', '+-5', note='top bolt hole depth'),
    'top_bolt_x': Dim(-40.0, 'est.: S1 Fig. 2 layout', '+-6', note='top bolt holes, x'),
    'top_bolt_y': Dim(15.0, 'est.: S1 Fig. 2 layout', '+-6', note='top bolt holes, +-y'),
    'groove_z': Dim(30.0, 'est.: S1 Fig. 2, annular groove band near the lower end', '+-10', note='lower groove position'),
    'groove_w': Dim(8.0, 'est.: S1 Fig. 2', '+-4', note='lower groove width'),
    'groove_depth': Dim(5.0, 'est.: S1 Fig. 2', '+-3', note='lower groove depth'),
})

# ---- geometry ----
R, Lb = v('body_outer_diameter') / 2.0, v('body_length')
yf = -(R - v('flat_depth'))                        # the milled flat faces -y
body = cq.Workplane("XY").circle(R).extrude(Lb)
body = body.cut(cq.Workplane("XY").box(2 * R + 2, yf + R + 1, v('flat_z1') - v('flat_z0'), centered=(True, False, False))
                .translate((0, -R - 1, v('flat_z0'))))
# "XZ" workplanes face -y: offset -yf puts them on the flat; negative extrusions go into the body
for zp in (v('port_z1'), v('port_z2')):
    body = body.cut(cq.Workplane("XZ").workplane(offset=-yf).center(0, zp).circle(v('port_spot_d') / 2.0).extrude(-v('port_spot_depth')))
    body = body.cut(cq.Workplane("XZ").workplane(offset=-yf).center(0, zp).circle(v('port_d') / 2.0).extrude(yf - v('port_reach')))
win = (cq.Workplane("XZ").workplane(offset=-yf).center(0, (v('window_z0') + v('window_z1')) / 2.0)
       .slot2D(v('window_z1') - v('window_z0'), v('window_w'), angle=90).extrude(-v('window_depth')))
body = body.cut(win)
# cut-down front half at the top leaves the D-shaped head (x < 0)
zs = Lb - v('head_step')
body = body.cut(cq.Workplane("XY").box(R + 1, 2 * R + 2, v('head_step') + 1, centered=(False, True, False)).translate((0, 0, zs)))
# ports and bolt holes in the D-shaped head; the gallery runs from the top port down to the side ports
xg = v('gallery_x')
body = body.cut(cq.Workplane("XY").workplane(offset=Lb - v('top_port_depth')).center(xg, 0).circle(v('top_port_d') / 2.0).extrude(v('top_port_depth') + 1))
body = body.cut(cq.Workplane("XY").workplane(offset=v('port_z1') - v('port_d') / 2.0).center(xg, 0).circle(v('gallery_d') / 2.0)
                .extrude(Lb - v('top_port_depth') + 1 - (v('port_z1') - v('port_d') / 2.0)))
sx, sy = v('top_small_port_x'), v('top_small_port_y')
body = body.cut(cq.Workplane("XY").workplane(offset=Lb - v('top_small_port_depth')).pushPoints([(sx, sy), (sx, -sy)])
                .circle(v('top_small_port_d') / 2.0).extrude(v('top_small_port_depth') + 1))
bx, by = v('top_bolt_x'), v('top_bolt_y')
body = body.cut(cq.Workplane("XY").workplane(offset=Lb - v('top_bolt_depth')).pushPoints([(bx, by), (bx, -by)])
                .circle(v('top_bolt_d') / 2.0).extrude(v('top_bolt_depth') + 1))
# lower groove band
gz, gw = v('groove_z'), v('groove_w')
body = body.cut(cq.Workplane("XY").workplane(offset=gz - gw / 2.0).circle(R + 1).circle(R - v('groove_depth')).extrude(gw))
SHAPE = cq.Workplane("XY").add(body.val())
print('mass check: %.1f kg in 17-4PH' % (SHAPE.val().Volume() / 1e6 * 7.80))

part = Part(
    slug='burloak-kinectrics-am-hydraulic-manifold-candu', sources=S, dims=d,
    name='LPBF 17-4PH pressure-retaining hydraulic manifold (obsolescence replacement demonstrator)',
    catalog_id='burloak-kinectrics-am-hydraulic-manifold-candu',
    material='17-4PH',
    process='LPBF (PBF-LB, EOS M290), heat treatment and CNC machining',
    grade='D',
    grade_reason='No dimension is published; only the proof pressure (2,812 psig) is stated (S1). Kinectrics\' photo of the printed and conventional manifolds side by side (S1 Fig. 2) fixes the features (round body, milled flat with two stacked ports, window, D-shaped head with three ports, grooved lower band), but the scale rests on an assumed ~1 in port size (+-30 %).',
    plausible=['internal gallery joining the top port and the two side ports (the galleries are not visible)', 'port sizes and depths, hole layout on the head',
               'only the main features are drawn: the photo shows further small holes, pockets and slots around the body'],
    pins_down=['cylindrical machined-bar style body, length about 2.2-2.5 x diameter (S1 Fig. 2)', 'a milled flat carrying two stacked large ports, a long window above them, a D-shaped head with three ports and bolt holes, and a grooved band near the base (S1 Fig. 2)',
               '17-4PH by PBF-LB on an EOS M290, heat-treated, machined; hydrostatic proof test at 2,812 psig for 10 min (S1)'],
    still_guessed=['absolute size (100 mm diameter, 240 mm long, from an assumed port size)', 'all internal passages', 'which CANDU system it serves (not named)'],
    min_wall=6.0,
    min_hole=6.6,
    section_axis='x',
    section_at=v('gallery_x'),
    view=(1, -1, 0.8),
    role='Pressure-retaining hydraulic manifold for a CANDU plant system, printed as an obsolescence replacement demonstrator [S1][S2]',
    method='Kinectrics\' case study shows the printed manifold beside the conventionally made one (S1 Fig. 2) but gives no dimensions; the researcher sized it from the ports (assumed ~1 in class hydraulic ports, about a quarter of the body width) to ~100 mm across and ~240 mm long, which fits the EOS M290 (325 mm build height). The model is a 100 mm round body with a 12 mm-deep milled flat carrying two spot-faced 27 mm ports and a slotted window, the front half cut down 30 mm at the top to leave a D-shaped head with a main port, two small ports and two bolt holes, a drilled gallery from the head port down to the side ports, and an annular groove near the base. The section plane runs through the gallery.',
    section_suggestion='an 11 mm slab through the two large ports and the gallery, trimmed to 108 x 47 mm, on the T3 plate',
    print_note='At about 100 x 100 x 240 mm the manifold is beyond FT-1 (best about 0.14x, on the D40 plate). The drilled-gallery junctions are what an AM manifold changes: print the full-size slab through the ports and gallery on T3 (bores lying flat need a teardrop roof or supports), or the D-shaped head (100 x 50 mm) as a coupon.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
