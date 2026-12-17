"""3D-printed stainless steel pump impeller, 190 mm diameter (CEZ (Dukovany NPP operator), with SKODA JS as its 3D-printing partner). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Technici v jaderne elektrarne Dukovany prave montuji nahradni dil vyrobeny 3D tiskem (Dukovany technicians are installing a 3D-printed spare part)', 'CEZ', '2023-09-22',
           'https://www.cez.cz/cs/pro-media/tiskove-zpravy/technici-v-jaderne-elektrarne-dukovany-prave-montuji-nahradni-dil-vyrobeny-3d-tiskem-182015',
           'copyrighted, cited only', 'impeller diameter 190 mm, several kg, austenitic stainless steel, tests, photo gallery'),
    Source('S2', 'CEZ uses modern 3D technologies including metal 3D printing in nuclear and hydroelectric power plants', 'CEZ', '2023-02-22',
           'https://www.cez.cz/en/media/press-releases/cez-uses-modern-3d-technologies-including-metal-3d-printing-in-nuclear-and-hydroelectric-power-plants.-the-new-idea-saves-time-and-money-176551',
           'copyrighted, cited only', 'SKODA JS partnership, 600 kg capacity, 4,159 parts, non-nuclear use, lab testing'),
]
d = {
    'impeller_outer_diameter': Dim(190, 'S1 (stated)', '+-1', unit='mm', note='impeller outer diameter'),
    'eye_wear_ring_outer_diameter': Dim(90, "S1 photo 'obezne-kolo-vyrobene-3d-tiskem.jpg' scaled from the 190 mm OD (ring 543 px vs OD 1145 px, near-horizontal chords)", '+-6', unit='mm', note='eye wear-ring outer diameter'),
    'eye_inner_diameter': Dim(80, 'S1 same photo, scaled from OD', '+-6', unit='mm', note='eye (inlet) inner diameter'),
    'hub_nose_outer_diameter': Dim(34, 'S1 same photo, scaled from OD (hub sits deeper, perspective shrink ~5%)', '+-5', unit='mm', note='hub nose outer diameter'),
    'shaft_bore_diameter': Dim(17, 'S1 same photo, scaled from OD; keyway visible', '+-4', unit='mm', note='shaft bore diameter (keyed)'),
    'axial_thickness_at_periphery': Dim(21, 'S1 same photo; ellipse minor/major 0.74 gives ~47 deg view, vertical extents divided by cos(47 deg)', '+-5', unit='mm', note='axial thickness at periphery (both shrouds + passage)'),
    'outlet_width_b2': Dim(9, 'S1 same photo, outlet slot height corrected for view angle', '+-3', unit='mm', note='outlet width b2'),
    'blade_count': Dim(6, 'est.: 4 leading edges visible through the eye over about 3/4 of the circle in the S1 photos; 5 or 6 likely', '+-1', unit='count', note='blade count'),
    'mass': Dim(3.5, "est.: 'several kilograms' [S1]", '+-1.5', unit='kg', note='mass'),
}
v = lambda k: float(d[k].value)

d.update({
    'shroud_t': Dim(6.0, 'derived: (21 mm axial thickness at the periphery - 9 mm outlet width) / 2, both from the S1 photo', '+-2', note='back and front shroud thickness'),
    'eye_ring_height': Dim(17.0, 'S1 photo (researcher read the machined eye wear ring as ~15-20 mm tall)', '+-4', note='eye wear-ring height above the front shroud'),
    'inlet_width_b1': Dim(20.0, 'est.: the front shroud curves up from the 9 mm outlet toward the eye (S1 photo); typical b1/b2 ~2 for this size', '+-6', note='blade height at the inlet'),
    'hub_back_d': Dim(40.0, 'est.: hub boss behind the back shroud around the 17 mm bore', '+-8', note='rear hub boss diameter'),
    'hub_back_len': Dim(12.0, 'est.: short rear hub boss', '+-6', note='rear hub boss length'),
    'hub_nose_h': Dim(20.0, 'est.: hub nose rises from the back shroud to about the eye plane; S1 photo shows it sitting a little below the eye ring', '+-6', note='hub nose height above the back shroud'),
    'blade_t': Dim(4.0, 'est.: typical blade thickness for a 190 mm cast-style impeller', '+-1.5', note='blade thickness'),
    'beta1': Dim(20.0, 'est.: typical inlet blade angle to the tangent for a small process pump', '+-5', unit='deg', note='blade inlet angle'),
    'beta2': Dim(25.0, 'est.: typical outlet blade angle to the tangent', '+-5', unit='deg', note='blade outlet angle'),
    'keyway_w': Dim(5.0, 'est.: DIN 6885 key for a 12-17 mm shaft (keyway visible in the S1 photo)', '+-1', note='keyway width'),
    'keyway_d': Dim(2.3, 'est.: DIN 6885 hub keyway depth for a 5 x 5 key', '+-0.5', note='keyway depth into the hub'),
})

# ---- geometry ----
from nf_shapes import radial_impeller  # noqa: E402
st = v('shroud_t')
neck_t = (v('eye_wear_ring_outer_diameter') - v('eye_inner_diameter')) / 2.0
body = radial_impeller(D2=v('impeller_outer_diameter'), D_eye=v('eye_inner_diameter'), b2=v('outlet_width_b2'),
                       n_blades=int(v('blade_count')), blade_t=v('blade_t'), hub_d=v('hub_back_d'),
                       bore_d=v('shaft_bore_diameter'), shroud_t=st, hub_len=v('hub_back_len'),
                       beta1=v('beta1'), beta2=v('beta2'), closed=True, b1=v('inlet_width_b1'),
                       eye_neck_h=v('eye_ring_height'), eye_neck_t=neck_t)
# machined hub nose inside the eye (carries the shaft nut), then the keyed bore through hub and nose
nose = cq.Workplane("XY").workplane(offset=st - 0.01).circle(v('hub_nose_outer_diameter') / 2.0).extrude(v('hub_nose_h') + 0.01)
body = body.union(nose)
zlo, ztop = -v('hub_back_len') - 1, st + v('hub_nose_h') + 1
body = body.cut(cq.Workplane("XY").workplane(offset=zlo).circle(v('shaft_bore_diameter') / 2.0).extrude(ztop - zlo))
kd = v('keyway_d')
body = body.cut(cq.Workplane("XY").workplane(offset=zlo).center(v('shaft_bore_diameter') / 2.0 + kd / 2.0 - 0.5, 0)
                .rect(kd + 1.0, v('keyway_w')).extrude(ztop - zlo))
SHAPE = cq.Workplane("XY").add(body.val())
print('mass check: %.2f kg (stated: several kilograms)' % (SHAPE.val().Volume() / 1e6 * 7.95))

part = Part(
    slug='cez-am-chemical-water-treatment-pump-impeller-dukovany', sources=S, dims=d,
    name='3D-printed stainless steel pump impeller, 190 mm diameter',
    catalog_id='cez-am-chemical-water-treatment-pump-impeller-dukovany',
    material='austenitic stainless steel (grade not stated; 316L density used)',
    process='metal 3D printing (process not stated)',
    grade='C',
    grade_reason='The 190 mm diameter and "several kilograms" are stated (S1). The eye wear ring, eye, hub nose, keyed bore, periphery thickness and outlet width were scaled from CEZ\'s oblique press photos against that diameter (+-5 mm). Blade count and shape, inlet width and the rear hub are estimates.',
    plausible=['six backward-curved blades, 4 mm thick, 20-25 deg to the tangent (4 leading edges seen through the eye)',
               'front shroud coned from a 20 mm inlet width to the 9 mm outlet', 'rear hub boss 40 mm across and 12 mm long'],
    pins_down=['190 mm outer diameter, austenitic stainless, several kilograms (S1, stated)',
               'closed single-suction impeller with a machined eye wear ring, hub nose and keyed bore (S1 photos)',
               'eye ring ~90/80 mm, hub nose ~34 mm, bore ~17 mm, 21 mm thick at the rim with ~9 mm outlets (scaled from S1 photos)'],
    still_guessed=['blade count (+-1), angles and thickness', 'inlet width and the shape of the front shroud',
                   'rear hub and keyway size', 'alloy grade and printing process (not stated)'],
    min_wall=4.0,
    min_hole=9.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='Impeller of a pump in the chemical water treatment system at Dukovany, installed September 2023 [S1]',
    method='CEZ states the 190 mm diameter, the austenitic stainless steel and "several kilograms" (S1). The researcher scaled the eye wear ring, eye, hub nose, bore, rim thickness and outlet width from CEZ\'s two oblique gallery photos, correcting the vertical extents for the ~47 deg view. The closed impeller is built with the field\'s `radial_impeller()` (nf_shapes.py): 6 mm back and front shrouds (half of the 21 mm rim less the 9 mm outlet), six log-spiral blades, a front shroud coned up from the 9 mm outlet to a 20 mm inlet width, and a 17 mm eye wear ring; then a 34 mm hub nose inside the eye and the 17 mm keyed bore. The model weighs about 3.0 kg in 316L, consistent with "several kilograms".',
    section_suggestion='an 11 mm slice of the rim (the 6 mm back shroud with 5 mm of blade roots) as a ~100 x 47 mm sector on T3, or the 34 mm hub nose with its keyed bore on D40',
    print_note='At 190 mm across and ~61 mm tall the impeller does not fit FT-1 whole (best about 0.19x on the D40 plate, which puts the blades near 0.75 mm). Print full-size sections instead: a rim sector on T3 (back shroud down, blade roots up) to check the 4 mm blades and their fillets, or the hub nose with its keyed 17 mm bore on D40. The closed passages of the whole impeller need powder removal through the 9 mm outlets.',
)
refpart.DENSITY.setdefault(part.material, 7.95)  # 316L density for an unstated austenitic grade
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
