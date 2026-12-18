"""Two-thirds-scale SMR reactor pressure vessel lower head (PM-HIP halves, EB-welded) with diode-laser-clad interior (EPRI (prime), NuScale Power (design owner)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'SMR Pressure Vessel Manufacturing and Fabrication (DOE-NE Advanced Methods for Manufacturing review webinar slides; project DE-NE0008629)', 'Electric Power Research Institute (EPRI), photos courtesy of EPRI and NuScale Power', '2019-12-18',
           'https://www.energy.gov/sites/default/files/2020/05/f74/ne-smr-pressure-vessel-manuf-042320.pdf',
           'copyrighted, cited only', "Lower Head Article 1 HIP model; capsule and custom frame for the one-half lower head; one-half lower head HIP'd and dimensioned (deviation color maps vs design); 44%-scale A508 top head (27 penetrations, 1,270 mm); EB weld of lower flange shell mockup (~1.82 m, 47 min); Charpy of PM-HIP A508 test blocks; status through November 2019"),
    Source('S2', 'Demonstration of Advanced Manufacturing to Enable an Alternative US Supply Chain for SMR Components (DOE-NE award abstract FKD-22-28731)', 'EPRI with NuScale Power, Dubose National Energy, Synertech PM, Lincoln Electric (US DOE Office of Nuclear Energy)', '2023-05',
           'https://www.energy.gov/sites/default/files/2023-05/ne-abstract-FKD-22-28731.pdf',
           'copyrighted, cited only', 'follow-on plan: PM-HIP inlet/outlet header and a GMA-DED 316L main steam isolation branch reducer for a NuScale reactor, ASME Section III Class 1 qualification with material upgrading under NQA-1'),
    Source('S3', 'SMR Reactor Vessel Manufacture/Fabrication Demonstration Project (DOE workshop slides)', 'EPRI', '2016-10',
           'https://www.energy.gov/sites/prod/files/2016/10/f34/02%20-%20EPRI%20SMR%20Reactor%20Vessel%20Manufacture-Fabrication-Demonstration%20Project_0.pdf',
           'copyrighted, cited only', 'project plan: 2/3-scale NuScale RPV via PM-HIP, EB welding and diode laser cladding; up to 40% RPV cost and <12 month schedule goals (not read in full; cited for the plan)'),
]
d = {
    'lower_head_outer_diameter': Dim(1820, 'est.: must fit a 1.67 m (66 in) diameter US HIP furnace standing upright as a half section [S1]; check S1 dimension maps; refined: the head is EB-welded to the lower flange shell, whose mockup S1 gives as about 6 ft (1.82 m) in diameter, and a half head of that size stands upright within the 1.67 m furnace (its plan is a half ring about 0.91 m deep)', '+-100', unit='mm', note='lower head outer diameter (2/3 scale)'),
    'one_half_head_mass': Dim(2950, 'S1 (stated)', '+-50', unit='kg', note='one-half head mass (final)'),
    '44_scale_top_head_diameter': Dim(1270, 'S1 (stated)', '+-5', unit='mm', note='44%-scale top head diameter (companion part)'),
    'head_wall_thickness': Dim(150, 'est.: 2,950 kg for half a ~1.6 m dome at 7.85 g/cm3; refined: with the skirt and boss proportions of the S1 HIP model, a 150 mm skirt wall and 170 mm at the apex bring the model within about 5 % of the stated half-head mass', '+-40', unit='mm', note='head wall thickness'),
}
d.update({
    'skirt_h': Dim(470, 'S1 slide "Lower Head - Article 1" (HIP model cross section), scaled against the 1.82 m diameter: straight skirt about 0.26x the diameter', '+-80', note='straight skirt height above the dome equator'),
    'dome_rise': Dim(250, 'S1 HIP model cross section, scaled: shallow dome rising about 0.14x the diameter from the skirt to the boss', '+-60', note='outer dome rise (equator to apex)'),
    'apex_wall': Dim(170, 'est.: thicker toward the apex in the S1 HIP model section; closes the mass with the skirt wall', '+-40', note='wall thickness at the dome apex'),
    'boss_d': Dim(360, 'S1 HIP model and the HIP-ed half-head photo: central boss about 0.2x the diameter', '+-60', note='central boss diameter'),
    'boss_h': Dim(135, 'S1 HIP model cross section, scaled', '+-40', note='central boss height'),
})
v = lambda k: float(d[k].value)
MAT = 'SA508 Grade 3 Class 1 (PM-HIP low-alloy steel)'
refpart.DENSITY.setdefault(MAT, 7.85)

# ---- geometry: in-service orientation, dome down, axis z, boss bottom at z = 0 ----
Ro = v('lower_head_outer_diameter') / 2
t = v('head_wall_thickness')
bh, br = v('boss_h'), v('boss_d') / 2
ze = bh + v('dome_rise')            # dome equator height
ztop = ze + v('skirt_h')
ai, bi = Ro - t, v('dome_rise') - v('apex_wall')


def ell(a, b, r0, r1, n=24):
    """points (r, z) on the ellipse r^2/a^2 + (z - ze)^2/b^2 = 1, below the equator, from r0 to r1"""
    out = []
    for i in range(n + 1):
        r = r0 + (r1 - r0) * i / n
        out.append((r, ze - b * math.sqrt(max(0.0, 1 - (r / a) ** 2))))
    return out


outer = ell(Ro, v('dome_rise'), br, Ro * 0.999)
inner = ell(ai, bi, ai * 0.999, 0.0)
prof = (cq.Workplane("XZ").moveTo(0, 0).lineTo(br, 0).lineTo(br, outer[0][1] + 0.01).spline(outer[1:], includeCurrent=True)
        .lineTo(Ro, ze).lineTo(Ro, ztop).lineTo(ai, ztop).lineTo(ai, ze).spline(inner[1:], includeCurrent=True).close())
body = prof.revolve(360, (0, 0, 0), (0, 1, 0))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='epri-nuscale-pm-hip-smr-rpv-lower-head-diode-laser-clad', sources=S, dims=d,
    name='Two-thirds-scale SMR reactor pressure vessel lower head (PM-HIP halves, EB-welded; laser-clad interior planned)',
    catalog_id='epri-nuscale-pm-hip-smr-rpv-lower-head-diode-laser-clad',
    material=MAT,
    process='PM-HIP (not AM) halves, EB-welded; diode laser cladding (DED overlay) planned',
    grade='D',
    grade_reason='Only masses (2,950 kg per finished half), the HIP furnace limit and the 1.82 m lower flange shell it welds to are stated (S1); the profile is scaled from the small HIP-model cross section and photos in the same slides, and the walls are closed on the stated mass. Envelope and a plausible shape.',
    plausible=['ellipsoidal dome with a straight skirt and a central boss, revolved (the real halves are non-symmetric, S1)',
               'walls 150 mm in the skirt and 170 mm at the apex, chosen to match the stated mass',
               'the EB weld between the halves, the thicker lower band seen in the HIP-ed photo and the laser-clad overlay are not modeled'],
    pins_down=['one-half lower head at 2/3 scale, about 2,950 kg finished, 3,134 kg as HIP-ed and dimensioned (S1)',
               'stood upright in a custom frame to fit a 1.67 m diameter HIP furnace (S1)',
               'EB girth weld to a lower flange shell about 1.82 m in diameter (S1 mockup)',
               'SA508 Grade 3 Class 1 powder, PM-HIP; two halves EB-welded (S1)'],
    still_guessed=['diameter (+-100 mm), skirt height, dome rise and boss size (scaled from small slide figures)', 'wall thicknesses (closed on mass)', 'non-symmetric features of each half'],
    min_wall=150.0,
    min_hole=None,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, -0.7),
    role='Pressure-boundary bottom head of a 2/3-scale integral PWR SMR vessel, a demonstration of near-net-shape PM-HIP plus EB welding and laser cladding aimed at cutting reactor vessel cost by up to 40 % [S1]',
    method='Revolved profile (dome down, as in service): a central boss, an ellipsoidal dome and a straight skirt up to the weld land, with the diameter taken from the 1.82 m lower flange shell it is welded to. Skirt, dome rise and boss are scaled from the HIP-model cross section in S1. The walls (150 mm skirt, 170 mm at the apex) are set so the model weighs about 5,650 kg whole, about 2,830 kg per half against the stated 2,950 kg. The part is PM-HIP, not AM; it is in the set as the context for the planned laser-clad (DED) interior.',
    section_suggestion='none at full size (150 mm walls); a 0.02x model fits D40, which shows only the form',
    print_note='This is a 1.8 m PM-HIP forging substitute, not an AM part, and FT-1 can only print it as a tiny form model (about 0.02x on D40). A more useful FT-1 coupon is a laser-clad overlay sample: stainless (308L/309L class) on a low-alloy steel disc, standing in for the planned diode-laser-clad interior.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
