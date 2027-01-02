"""Fire-protection water pump impeller (108 mm, reverse-engineered replacement) (Siemens (reverse engineering and printing); plant operator NEK (Nuklearna elektrarna Krško)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Siemens sets milestone: first 3D printed part operating in nuclear power plant', 'Siemens AG (press release PR2017030221PSEN)', '2017-03-09',
           'https://press.siemens.com/global/en/pressrelease/siemens-sets-milestone-first-3d-printed-part-operating-nuclear-power-plant',
           'copyrighted, cited only', '108 mm diameter, fire protection pump in constant rotation, testing and CT scan, infographic'),
    Source('S2', 'Siemens prints part for Krško plant', 'World Nuclear News', '2017-03-09',
           'https://www.world-nuclear-news.org/articles/siemens-prints-part-for-krsko-plant',
           'copyrighted, cited only', '108 mm, original from 1981, OEM out of business, Finspång printing, operating since January'),
    Source('S3', 'First 3D-printed part in nuclear plant', 'The Chemical Engineer (IChemE)', '2017-03',
           'https://www.thechemicalengineer.com/news/first-3d-printed-part-in-nuclear-plant/',
           'copyrighted, cited only', 'stainless steel, 30 h print, sandblasted, machined and balanced (page returned 403 to the fetcher; facts taken from the search-engine extract of the page)'),
    Source('S4', 'Siemens nuclear power plant part (3D-printed impeller at Krško)', '3DPrint.com', '2017-03',
           'https://3dprint.com/167384/siemens-nuclear-power-plant-part/',
           'copyrighted, cited only', 'photo (Image: Siemens) of original impeller, polymer prototype and printed metal replacement side by side'),
    Source('S5', "Siemens first 3D printed part installed in Slovenia's Krško nuclear power plant", 'Power Technology', '2017-03-09',
           'https://www.power-technology.com/news/newssiemens-first-3d-printed-part-installed-in-slovenias-krko-nuclear-power-plant-5760138',
           'copyrighted, cited only', 'metallic 108 mm impeller, fire protection water pump, constant rotation'),
    Source('S6', 'NRC Activities in Advanced Manufacturing Technologies (LWRS Spring Meeting)', 'US NRC Office of Nuclear Reactor Regulation', '2025-04-29',
           'https://lwrs.inl.gov/content/uploads/11/2025/04/17_AMT-NRC.pdf',
           'US-gov public domain', "slide 6: 'Installation of AM water impeller - Slovenia' listed among international developments"),
]
d = {
    'impeller_outer_diameter': Dim(108, 'S1, S2, S5 (stated)', '+-0.5', unit='mm', note='impeller outer diameter'),
    'eye_neck_outer_diameter': Dim(52, 'est.: scaled from S4 photo, neck ~0.48 of OD measured horizontally on the metal part', '+-6', unit='mm', note='eye neck (suction wear-ring land) outer diameter'),
    'shaft_bore_diameter': Dim(23, 'est.: scaled from S4 photo, bore ~0.21 of OD', '+-4', unit='mm', note='shaft bore diameter'),
    'eye_inner_diameter': Dim(42, 'est.: S4 photo, inner edge of raised neck ~0.39 of OD', '+-6', unit='mm', note='eye (inlet) inner diameter'),
    'eye_neck_axial_height_above_front_shroud': Dim(8, 'est.: S4 oblique photo', '+-4', unit='mm', note='eye neck axial height above front shroud'),
    'overall_axial_length': Dim(30, 'est.: S4 oblique photo, shroud-to-shroud plus neck and hub', '+-8', unit='mm', note='overall axial length'),
    'outlet_width': Dim(7, 'est.: S4 photo, outlet slots narrow relative to OD', '+-3', unit='mm', note='outlet width (between shrouds)'),
    'blade_count': Dim(6, 'est.: ~3 outlets visible on the near half in S4 photo', '+-2', unit='count', note='blade count'),
    'keyway_width': Dim(6, 'est.: typical DIN 6885 key for ~22-25 mm shaft; keyway notch visible in S4', '+-2', unit='mm', note='keyway width'),
}
# dimensions the photo does not show directly (estimates for a small single-suction fire-pump impeller)
d.update({
    'shroud_t': Dim(3.0, 'est.: typical cast/printed shroud for a 108 mm impeller', '+-1', note='back and front shroud thickness'),
    'inlet_width': Dim(10.0, 'est.: front shroud cones down from the eye to the 7 mm outlet; fills the 30 mm overall length', '+-3', note='blade height at the inlet (b1)'),
    'hub_od': Dim(36.0, 'est.: hub around the 23 mm bore with a 6.5 mm wall, inside the 42 mm eye', '+-5', note='hub boss diameter'),
    'hub_len': Dim(6.0, 'est.: closes the 30 mm overall length (30 = hub 6 + shroud 3 + inlet 10 + shroud 3 + neck 8)', '+-4', note='hub boss length behind the back shroud'),
    'blade_t': Dim(3.0, 'est.: typical blade thickness at this size', '+-1', note='blade thickness'),
    'beta1': Dim(20.0, 'est.: typical inlet blade angle for a low-specific-speed fire pump', '+-5', unit='deg', note='blade inlet angle to the tangent'),
    'beta2': Dim(25.0, 'est.: typical outlet blade angle', '+-5', unit='deg', note='blade outlet angle to the tangent'),
    'keyway_depth': Dim(2.8, 'est.: DIN 6885 hub keyway depth for a 6 mm key', '+-0.5', note='keyway depth into the hub'),
})
v = lambda k: float(d[k].value)
refpart.DENSITY.setdefault('stainless steel (grade not stated; 316L density used)', 7.95)

# ---- geometry ----
from nf_shapes import radial_impeller  # noqa: E402
neck_t = (v('eye_neck_outer_diameter') - v('eye_inner_diameter')) / 2.0
body = radial_impeller(D2=v('impeller_outer_diameter'), D_eye=v('eye_inner_diameter'), b2=v('outlet_width'),
                       n_blades=int(v('blade_count')), blade_t=v('blade_t'), hub_d=v('hub_od'),
                       bore_d=v('shaft_bore_diameter'), shroud_t=v('shroud_t'), hub_len=v('hub_len'),
                       beta1=v('beta1'), beta2=v('beta2'), closed=True, b1=v('inlet_width'),
                       eye_neck_h=v('eye_neck_axial_height_above_front_shroud'), eye_neck_t=neck_t,
                       keyway_w=v('keyway_width'), keyway_d=v('keyway_depth'))
SHAPE = cq.Workplane("XY").add(body.val())

# shape notes: Closed (fully shrouded) single-suction radial pump impeller. Flat-ish back shroud disk of 108 mm OD; front shroud of the same OD that rises toward a raised cylindrical eye neck (suction wear-ring land) around the inlet. Inside the neck: annular eye opening around a central hub; hub has a through shaft bore with one keyway. Backward-curved blades (count ~6, est.) between the shrouds, visible only as narrow rectangular outlets at the periphery. No balance holes visible on the front side. Printed surface left as-blasted except machined bore, neck and faces (machined and balanced [S3]).
# grade hint: C: one stated dimension (108 mm OD) plus a clear Siemens photo of the part next to the original, from which neck, eye and bore can be scaled; blade count and widths are estimates
part = Part(
    slug='siemens-am-fire-pump-impeller-krsko', sources=S, dims=d,
    name='Fire-protection water pump impeller (108 mm, reverse-engineered replacement)',
    catalog_id='siemens-am-fire-pump-impeller-krsko',
    material='stainless steel (grade not stated; 316L density used)',
    process='metal powder bed fusion (LPBF assumed)',
    grade='C',
    grade_reason='The 108 mm outer diameter is stated (S1, S2, S5); the eye, neck, bore and length are scaled from Siemens\' photo of the original, a polymer prototype and the printed impeller side by side (S4). Blade count, angles and thickness are hidden between the shrouds and estimated.',
    plausible=['six backward-curved blades with 20-25 deg angles, 3 mm thick', 'front shroud coned from a 10 mm inlet width to the 7 mm outlet', 'hub boss 36 mm across and 6 mm long behind the back shroud'],
    pins_down=['108 mm outer diameter (stated)', 'closed single-suction impeller with a raised eye neck and a keyed bore (photo S4)', 'proportions of neck, eye and bore relative to the 108 mm diameter (photo S4)'],
    still_guessed=['blade count, shape and thickness', 'shroud thicknesses and the axial length (+-8 mm)', 'exact alloy (stainless, grade not stated)'],
    min_wall=3.0,
    min_hole=7.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role="Rotating impeller of a fire protection pump that is in constant rotating operation and provides water pressure for the plant's fire protection system [S1]",
    method='The press release gives only the 108 mm diameter. Siemens\' photo (S4) shows the original 1981 impeller, a blue polymer prototype and the printed metal impeller side by side; the neck, eye and bore were scaled from it against the 108 mm diameter (+-10 % in the plane). The closed impeller is built with the field\'s shared `radial_impeller()` builder (nf_shapes.py): back shroud and hub, six log-spiral blades, a coned front shroud and a raised eye neck, then the keyed bore.',
    section_suggestion='a 36 mm core of the impeller (hub, eye neck and blade roots) on the D40 plate, or the whole impeller at 0.33x',
    print_note='The 108 mm impeller does not fit FT-1 whole (the T3 plate is 51 mm deep). Print it at about 0.42x on T3 (45 mm across, 13 mm tall would exceed 11 mm, so lay it hub-down at 0.36x), or print the full-size 36 mm core on the D40 plate to test the blade roots and eye neck. The closed blade passages need powder removal through the outlets; leave them open by printing the back shroud and blades only (an open-impeller coupon).',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
