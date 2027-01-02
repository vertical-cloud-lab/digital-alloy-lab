"""Multi-blade (forward-curved, sirocco-type) cooling fan impeller for the generator circuit breaker (Korea Hydro & Nuclear Power (KHNP) Central Research Institute, with KEPCO KPS, Daegun Tech and Taeil Blower [S2]). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', "KHNP Achieves 18-Month Successful Operation of Korea's First 3D-Printed Nuclear Power Plant Component", 'Asia Economy (asiae.co.kr), from a KHNP announcement', '2026-08-26',
           'https://view.asiae.co.kr/en/article/2026082611003320444',
           'copyrighted, cited only', 'function, one-piece design, tests, January 2025 installation, 18 months to July 2026; photo (KHNP) of the silver impeller on its motor flange'),
    Source('S2', 'KHNP develops first domestic nuclear plant part made by metal 3D printing (impeller) (Korean)', 'Breaknews (dk.breaknews.com), from a KHNP announcement', '2024-10-21',
           'https://dk.breaknews.com/192505',
           'copyrighted, cited only', '316L, powder bed fusion, heat treatment, airflow test, partners KEPCO KPS, Daegun Tech, Taeil Blower; previously imported; photo (KHNP)'),
    Source('S3', "Daegun Tech's AM impeller completes 18 months in nuclear plant", 'Metal AM magazine (Inovar Communications)', '2026-09',
           'https://www.metal-am.com/daegun-techs-am-impeller-completes-18-months-in-nuclear-plant/',
           'copyrighted, cited only', "Metal AM, October 8, 2026: Daegun Tech (Changwon) printed a multi-blade 316L impeller by PBF-LB on one of its own machines for the cooling system of Saeul Unit 1's generator circuit breaker, blades and plate in one piece, with KHNP and other Korean companies; it completed 18 months of operation (read through the lab's network)"),
    Source('S4', 'Korea Hydro & Nuclear Power to Manufacture Nuclear Power Plant Parts Using 3D Printers', 'Asia Economy (asiae.co.kr)', '2022-05-27',
           'https://view.asiae.co.kr/en/article/2022052709560305108',
           'copyrighted, cited only', 'KHNP-KINGS impeller R&D since 2020; mechanical tests similar to conventional'),
]
d = {
    'wheel_outer_diameter': Dim(250, 'est.: S1 photo; wheel spans ~20x the head of the socket screws on the motor flange (assumed M8, 13 mm head)', '+-60', unit='mm', note='wheel outer diameter'),
    'wheel_axial_width': Dim(180, 'est.: S1 photo, width ~0.7 of diameter after perspective', '+-50', unit='mm', note='wheel axial width (front ring to back plate)'),
    'blade_count': Dim(40, 'est.: ~19-20 blades visible on the near half in S1 photo', '+-6', unit='count', note='blade count'),
    'blade_radial_depth': Dim(25, 'est.: S1 photo, ~0.1 of diameter, typical of forward-curved fans', '+-8', unit='mm', note='blade radial depth (chord in plan)'),
    'front_ring_radial_width': Dim(12, 'est.: S1 photo', '+-5', unit='mm', note='front (inlet) ring radial width'),
    'inlet_ring_inner_diameter': Dim(200, 'est.: S1 photo, equals blade inner diameter', '+-50', unit='mm', note='inlet ring inner diameter'),
}
v = lambda k: float(d[k].value)

# the photo gives the blade-row inner diameter (200) and the blade depth (25) consistently: 250 - 2 x 25 = 200
d['inlet_ring_inner_diameter'].note = 'blade-row inner diameter (the researcher read the inlet as equal to it); the front ring itself is 12 mm wide, so its inner edge is at 226 mm'
d.update({
    'plate_t': Dim(3.0, 'est.: thin printed back plate and front ring for a 250 mm low-pressure fan wheel', '+-1', note='back plate and front ring thickness'),
    'blade_t': Dim(1.5, 'est.: researcher shape notes (thin uniform blades, ~1-1.5 mm, from the S1 photo)', '+-0.5', note='blade thickness'),
    'beta1': Dim(70.0, 'est.: typical forward-curved (sirocco) fan blade inlet angle to the tangent', '+-15', unit='deg', note='blade inlet angle'),
    'beta2': Dim(160.0, 'est.: typical forward-curved fan blade outlet angle to the tangent (over 90 deg = forward-curved)', '+-15', unit='deg', note='blade outlet angle'),
    'hub_od': Dim(50.0, 'est.: boss around the motor-shaft bore with ~13 mm wall', '+-10', note='hub boss diameter'),
    'hub_len': Dim(35.0, 'est.: hub boss length behind the back plate, toward the motor flange (S1 photo shows the wheel mounted directly on the motor)', '+-15', note='hub boss length'),
    'bore_d': Dim(24.0, 'est.: shaft of a small flange-mounted motor (IEC 90 frame shaft 24 mm)', '+-6', note='shaft bore'),
    'keyway_w': Dim(8.0, 'est.: DIN 6885 key for a 22-30 mm shaft', '+-2', note='keyway width'),
    'keyway_d': Dim(3.3, 'est.: DIN 6885 hub keyway depth for an 8 x 7 key', '+-0.5', note='keyway depth into the hub'),
})

# ---- geometry ----
from nf_shapes import radial_impeller  # noqa: E402
D2 = v('wheel_outer_diameter')
ring_id = D2 - 2 * v('front_ring_radial_width')
body = radial_impeller(D2=D2, D_eye=ring_id, b2=v('wheel_axial_width') - 2 * v('plate_t'),
                       n_blades=int(v('blade_count')), blade_t=v('blade_t'), hub_d=v('hub_od'), bore_d=v('bore_d'),
                       shroud_t=v('plate_t'), hub_len=v('hub_len'), beta1=v('beta1'), beta2=v('beta2'),
                       r1=v('inlet_ring_inner_diameter') / 2.0, closed=True,
                       keyway_w=v('keyway_w'), keyway_d=v('keyway_d'))
SHAPE = cq.Workplane("XY").add(body.val())
assert abs((D2 - 2 * v('blade_radial_depth')) - v('inlet_ring_inner_diameter')) < 1e-6

part = Part(
    slug='khnp-daegun-am-gcb-cooling-fan-impeller-saeul-1', sources=S, dims=d,
    name='Multi-blade (forward-curved, sirocco-type) cooling fan impeller for the generator circuit breaker',
    catalog_id='khnp-daegun-am-gcb-cooling-fan-impeller-saeul-1',
    material='316L',
    process='LPBF (powder bed fusion)',
    grade='D',
    grade_reason='No dimension is published. The type (forward-curved multi-blade wheel with a back plate and a front ring, one piece) and its proportions come from KHNP\'s photo of the printed wheel on its motor flange (S1); the absolute size rests on an assumed M8 socket-screw head on that flange (+-25 %).',
    plausible=['40 forward-curved blades, 1.5 mm thick, 70 to 160 deg to the tangent (count scaled from the photo, shape typical of sirocco fans)',
               'hub boss 50 mm across and 35 mm long on the motor side, 24 mm keyed bore',
               'flat 3 mm back plate and front ring'],
    pins_down=['forward-curved multi-blade (sirocco) wheel, single inlet, back plate plus front ring, blades and plate printed as one piece (S1, S2)',
               'proportions: axial width ~0.7 of the diameter, blade row inner diameter ~0.8 of the outer (S1 photo)',
               '316L, powder bed fusion, heat treated (S2, S3)'],
    still_guessed=['absolute size (250 mm diameter +-60, from an assumed screw size)', 'blade count (+-6), angles and thickness',
                   'hub, bore and keyway', 'whether the back plate is flat or dished'],
    min_wall=1.5,
    min_hole=14.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='Fan wheel that moves cooling air through the generator circuit breaker of Saeul Unit 1, in service since January 2025 [S1][S2]',
    method='No drawing or dimension is published. KHNP\'s photo of the printed wheel on its motor flange (S1) fixes the type: a forward-curved multi-blade (sirocco) wheel with a solid back plate and a flat front ring. The researcher scaled it from the socket-screw heads on the motor flange (assumed M8, 13 mm heads), which gives about 250 mm across and 180 mm wide, with ~40 blades 25 mm deep. The wheel is built with the field\'s `radial_impeller()` (nf_shapes.py) as a closed wheel: 40 thin blades whose angle to the tangent runs from 70 deg at the inlet to 160 deg at the rim (forward-curved), between a 3 mm back plate and a 12 mm-wide front ring, with a keyed hub boss behind the back plate.',
    section_suggestion='an 11 mm-tall slice at the inlet: the 3 mm front ring plus 8 mm of blades, as a ~105 x 45 mm arc segment holding about eight blades, on the T3 plate',
    print_note='The 250 mm wheel does not fit FT-1 whole: at the best scale (about 0.07x, on the D40 plate) the 1.5 mm blades fall far below the laser\'s resolution. Print a full-size arc segment of the blade row instead (front ring down, blades growing up, 11 mm tall on T3): it tests 1.5 mm free-standing curved blades at the real pitch, which is the hard feature of this part.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
