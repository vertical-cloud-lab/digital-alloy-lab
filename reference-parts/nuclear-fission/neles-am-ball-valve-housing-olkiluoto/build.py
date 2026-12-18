"""3D-printed pressure-retaining valve housing (body) for a T5-series ball valve (Neles (Neles Finland Oy / Neles Oy), with Teollisuuden Voima (TVO) and Fortum). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Fortum involved in testing a valve produced using 3D printing technology at Olkiluoto', 'Fortum', '2021-05-05',
           'https://www.fortum.com/media/2021/05/fortum-involved-testing-valve-produced-using-3d-printing-technology-olkiluoto',
           'copyrighted, cited only', 'housing 20 x 40 cm, T5 ball valve, Neles supplier, TVO installed, photo'),
    Source('S2', 'Valve Created Using 3D Printing Technology', 'Valve World Americas', '2021-05-17',
           'https://valve-world-americas.com/?p=61553',
           'copyrighted, cited only', 'housing 20 x 40 cm, pressure-retaining, tensile and impact tests, SUV-size printer'),
    Source('S3', '3D printed valve body tested at Olkiluoto NPP', 'Nuclear Engineering International', '2021-05-06',
           'https://www.neimagazine.com/news/3d-printed-valve-body-tested-at-olkiluoto-npp-8726009/',
           'copyrighted, cited only', 'test at Olkiluoto, T5 ball valve inside'),
    Source('S4', 'Neles has delivered its first valve with 3D printed valve body for field testing', 'Neles (via POWER Magazine press releases)', '2021-05-05',
           'https://www.powermag.com/press-releases/neles-has-delivered-its-first-valve-with-3d-printed-valve-body-for-field-testing/',
           'copyrighted, cited only', 'body pressure-retaining, material tests, first non-pressure-retaining printed metal parts 2018'),
    Source('S5', 'TVO and Fortum tested the first valve featuring a 3D printed housing', 'European Nuclear Society', '2021-05-06',
           'https://www.euronuclear.org/news/tvo-fortum-test-valve-3d-printed-housing-olkiluoto/',
           'copyrighted, cited only', 'photo of the flanged valve with gear operator and hand wheel'),
]
d = {
    'overall_long_dimension': Dim(400, "S1/S2 (stated '20 x 40 centimeters'; est.: likely the valve with its gear operator, since the S5 photo shows a short body)", '+-10', unit='mm', note='overall long dimension'),
    'overall_short_dimension': Dim(200, 'S1/S2 (stated)', '+-10', unit='mm', note='overall short dimension'),
    'flange_bolt_holes': Dim(4, 'S5 photo', 'exact', unit='count per flange', note='flange bolt holes'),
    'bore_flange_od_ratio': Dim(0.18, 'S5 photo (bore ~35 px, flange ~190 px)', '+-0.04', unit='ratio', note='bore / flange OD ratio'),
    'flange_outer_diameter': Dim(150, 'est.: S5 photo, flange about 0.75 x the 200 mm short dimension if that is the face-to-face', '+-40', unit='mm', note='flange outer diameter'),
    'face_to_face_length': Dim(200, 'est.: S5 photo shows face-to-face about 1.2-1.3 x flange OD; matched to the stated 20 cm', '+-40', unit='mm', note='face-to-face length'),
}
v = lambda k: float(d[k].value)

MAT = 'stainless steel (grade not stated; 316L density used)'
refpart.DENSITY.setdefault(MAT, 7.95)
d.update({
    'flange_t': Dim(28.0, 'est.: ASME B16.5 NPS 1 Class 900/1500 flange thickness (1.12 in, recalled, not read from the standard); a 150 mm OD with four holes and a ~27 mm bore matches that flange', '+-8', note='flange thickness'),
    'raised_face_d': Dim(51.0, 'est.: ASME B16.5 NPS 1 raised face (2.00 in, recalled); S5 photo shows raised faces', '+-6', note='raised-face diameter'),
    'raised_face_h': Dim(6.4, 'est.: ASME B16.5 raised-face height for Class 400 and above (0.25 in, recalled)', '+-4', note='raised-face height'),
    'bolt_circle': Dim(101.6, 'est.: ASME B16.5 NPS 1 Class 900/1500 bolt circle (4.00 in, recalled)', '+-10', note='flange bolt circle'),
    'bolt_hole_d': Dim(25.4, 'est.: ASME B16.5 NPS 1 Class 900/1500 bolt hole (1.00 in for 7/8 in bolts, recalled)', '+-5', note='flange bolt hole'),
    'center_d': Dim(100.0, 'est.: S5 photo, the rounded center section is about two thirds of the flange OD', '+-20', note='center (ball chamber) section diameter'),
    'neck_d': Dim(52.0, 'est.: S5 photo, short necks between the center section and the flanges, about one third of the flange OD', '+-12', note='end neck outer diameter'),
    'cavity_d': Dim(60.0, 'est.: ball chamber for a ~27 mm full-bore ball with seats', '+-10', note='ball cavity diameter'),
    'stem_neck_d': Dim(50.0, 'est.: S5 photo, top neck carrying the stem and the gear-operator bracket', '+-12', note='stem neck outer diameter'),
    'stem_neck_top': Dim(85.0, 'est.: S5 photo, top neck rises a little above the center section', '+-20', note='stem neck top above the flow axis'),
    'stem_bore': Dim(16.0, 'est.: stem bore for an NPS 1 ball valve', '+-4', note='stem bore'),
    'mount_flange_d': Dim(90.0, 'est.: ISO 5211 F07-size top mounting flange for the gear-operator bracket', '+-15', note='top mounting flange diameter'),
    'mount_flange_t': Dim(12.0, 'est.', '+-4', note='top mounting flange thickness'),
    'mount_pcd': Dim(70.0, 'est.: ISO 5211 F07 bolt circle (70 mm, recalled)', '+-5', note='top mounting flange bolt circle'),
    'mount_hole_d': Dim(9.0, 'est.: M8 clearance (ISO 5211 F07 uses four M8)', '+-1', note='top mounting flange holes'),
})

# ---- geometry ----
FtF, Df = v('face_to_face_length'), v('flange_outer_diameter')
bore = v('bore_flange_od_ratio') * Df            # ~27 mm, about NPS 1
tf, rfd, rfh = v('flange_t'), v('raised_face_d'), v('raised_face_h')
x_face = FtF / 2.0                                # raised-face plane
x_fl = x_face - rfh                               # flange outer face


def flange(s):
    x0 = s * x_fl - (tf if s > 0 else 0.0)
    f = cq.Workplane("YZ").workplane(offset=x0).circle(Df / 2.0).extrude(tf)
    holes = cq.Workplane("YZ").workplane(offset=x0 - 1).polarArray(v('bolt_circle') / 2.0, 45, 360, int(v('flange_bolt_holes'))) \
        .circle(v('bolt_hole_d') / 2.0).extrude(tf + 2)
    f = f.cut(holes)
    rf0 = s * x_fl if s > 0 else -x_face
    return f.union(cq.Workplane("YZ").workplane(offset=rf0).circle(rfd / 2.0).extrude(rfh))


body = cq.Workplane("XY").sphere(v('center_d') / 2.0)
body = body.union(cq.Workplane("YZ").workplane(offset=-x_fl + 1).circle(v('neck_d') / 2.0).extrude(2 * x_fl - 2))
body = body.union(flange(1)).union(flange(-1))
zt = v('stem_neck_top')
body = body.union(cq.Workplane("XY").circle(v('stem_neck_d') / 2.0).extrude(zt - v('mount_flange_t')))
mf = (cq.Workplane("XY").workplane(offset=zt - v('mount_flange_t')).circle(v('mount_flange_d') / 2.0).extrude(v('mount_flange_t'))
      .cut(cq.Workplane("XY").workplane(offset=zt - v('mount_flange_t') - 1).polarArray(v('mount_pcd') / 2.0, 45, 360, 4)
           .circle(v('mount_hole_d') / 2.0).extrude(v('mount_flange_t') + 2)))
body = body.union(mf)
# internals: through bore, ball cavity, stem bore
body = body.cut(cq.Workplane("YZ").workplane(offset=-x_face - 1).circle(bore / 2.0).extrude(FtF + 2))
body = body.cut(cq.Workplane("XY").sphere(v('cavity_d') / 2.0))
body = body.cut(cq.Workplane("XY").circle(v('stem_bore') / 2.0).extrude(zt + 1))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='neles-am-ball-valve-housing-olkiluoto', sources=S, dims=d,
    name='3D-printed pressure-retaining valve housing (body) for a T5-series ball valve',
    catalog_id='neles-am-ball-valve-housing-olkiluoto',
    material=MAT,
    process='metal 3D printing (process not stated)',
    grade='D',
    grade_reason='Only the 20 x 40 cm overall size is stated (S1, S2), and it may include the gear operator. The layout (two 4-bolt raised-face flanges, short necks, a rounded center and a top stem neck) comes from the press photo (S5) without a scale object; the flange size and bore are estimates matched to an NPS 1 high-pressure-class flange.',
    plausible=['flanges sized as ASME B16.5 NPS 1 Class 900/1500 (150 mm OD, 4 holes on a 101.6 mm circle, 28 mm thick) from recalled table values',
               '100 mm rounded center, 52 mm necks, 60 mm ball cavity, 16 mm stem bore', 'ISO 5211 F07-size top mounting flange',
               'the body joint that lets the ball in (end piece or top entry) is not modeled'],
    pins_down=['a two-flange ball-valve housing with 4-bolt raised-face flanges and a top stem neck carrying a gear operator (S5 photo)',
               'bore about 0.18 of the flange OD (S5 photo)', 'the valve with its housing is about 20 x 40 cm (S1, S2)',
               'pressure-retaining printed housing; T5 ball valve internals are standard stainless parts (S1, S4)'],
    still_guessed=['absolute size: the 200 mm face-to-face and 150 mm flange are matched to the stated 20 cm, which may mean something else',
                   'nominal size and pressure class', 'wall thicknesses and the internal cavity', 'alloy and printing process (not stated)'],
    min_wall=11.5,
    min_hole=9.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.7),
    role='Pressure-retaining housing of a ball valve field-tested at Olkiluoto in 2021, the first valve with a 3D-printed housing tested in a nuclear plant [S1][S3]',
    method='Fortum and Valve World state only that the printed housing is 20 x 40 cm (S1, S2); the researcher read the 40 cm as the valve with its gear operator and took the 20 cm as the face-to-face. The press photo (S5) shows a short rounded body between two 4-bolt raised-face flanges with a bore about 0.18 of the flange OD, and a top neck with a bracket for the gear operator. A 150 mm flange with four bolts and a ~27 mm bore matches an ASME B16.5 NPS 1 Class 900/1500 flange, whose recalled thickness, raised face and bolt circle are used. The body is a 100 mm sphere with 52 mm necks to the flanges and a 50 mm stem neck to an ISO 5211 F07-size mounting flange, with a 27 mm through bore, a 60 mm ball cavity and a 16 mm stem bore.',
    section_suggestion='an 11 mm slab through the flow and stem axes, trimmed to about 108 x 47 mm around the ball cavity and bore, on the T3 plate',
    print_note='The housing is about 200 x 150 x 160 mm, too big for FT-1 whole (best about 0.1x, on the D40 plate). The slab through the ball cavity, bore and stem bore at full size is the useful coupon: it holds the thick pressure wall around the cavity and the internal bores that would need support or a self-supporting (teardrop) roof when printed with the flow axis horizontal.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
