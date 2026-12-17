"""Centrifugal pump impeller (working wheel) for the uranium conversion (sublimate) plant (Rosatom Fuel Division (TVEL), additive technologies business line [S1][S2]). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', "V Rosatome vpervye na 3D-printere napechatana detal' dlya yadernogo ob'ekta (press release, Russian)", 'Rosatom Fuel Division (TVEL), via Atommedia', '2024-11-06',
           'https://atommedia.online/wp-content/uploads/2024/11/koleso-6-11-10.00.docx',
           'copyrighted, cited only', 'SLM on RusMelt-300, impeller for SCC sublimate plant, planned use, 10 reference parts'),
    Source('S2', 'Rosatom 3D-prints first part for use in a nuclear facility', 'World Nuclear News', '2024-11-06',
           'https://world-nuclear-news.org/articles/rosatom-3d-prints-first-part-for-use-in-a-nuclear-facility',
           'copyrighted, cited only', 'summary, 10 reference samples incl. anti-debris filter and VVER-TOI baffle'),
    Source('S3', 'Rosatom 3D prints first part for nuclear facility', 'Nuclear Engineering International', '2024-11-07',
           'https://neimagazine.com/?p=91293',
           'copyrighted, cited only', 'uranium conversion facility in Seversk, centrifugal pump circulating water through an internal heat exchanger, HF production, RusMelt-300 by NPO Centrotech'),
    Source('S4', "Rosatom vpervye ispol'zuet na atomnom ob'ekte detal', napechatannuyu na 3D-printere", 'Interfax', '2024-11-06',
           'https://www.interfax.ru/russia/990364',
           'copyrighted, cited only', 'pump duty (water circulation through an internal heat exchanger, HF production area)'),
]
d = {
    'impeller_outer_diameter': Dim(200, 'est.: typical closed impeller of a process cooling-water pump; RusMelt-300 build plate (~300 mm class by its name) bounds it', '+-80', unit='mm', note='impeller outer diameter'),
    'blade_count': Dim(6, 'est.: typical closed centrifugal impeller', '+-2', unit='count', note='blade count'),
}
v = lambda k: float(d[k].value)

MAT = 'metal (alloy not stated; 316L density used)'
refpart.DENSITY.setdefault(MAT, 7.95)
# no dimension or photo of the part is published (S1-S4): typical proportions of a closed single-suction impeller
d.update({
    'eye_d': Dim(84.0, 'est.: eye ~0.42 x D2, typical of a low-specific-speed closed impeller', '+-20', note='eye (inlet) diameter'),
    'b2': Dim(12.0, 'est.: outlet width ~0.06 x D2', '+-5', note='outlet width'),
    'b1': Dim(20.0, 'est.: inlet width ~1.6 x b2', '+-6', note='blade height at the inlet'),
    'shroud_t': Dim(5.0, 'est.: typical shroud thickness at this size', '+-2', note='back and front shroud thickness'),
    'blade_t': Dim(4.5, 'est.: typical blade thickness at this size', '+-1.5', note='blade thickness'),
    'beta1': Dim(18.0, 'est.: typical inlet blade angle to the tangent', '+-5', unit='deg', note='blade inlet angle'),
    'beta2': Dim(24.0, 'est.: typical outlet blade angle to the tangent', '+-5', unit='deg', note='blade outlet angle'),
    'hub_d': Dim(50.0, 'est.: hub boss around a 32 mm bore', '+-10', note='hub boss diameter'),
    'hub_len': Dim(18.0, 'est.: hub boss length behind the back shroud', '+-8', note='hub boss length'),
    'bore_d': Dim(32.0, 'est.: typical shaft of a ~200 mm process-pump impeller', '+-8', note='shaft bore'),
    'neck_h': Dim(14.0, 'est.: eye neck (wear-ring land) height', '+-5', note='eye neck height above the front shroud'),
    'neck_t': Dim(6.0, 'est.: eye neck wall', '+-2', note='eye neck wall thickness'),
    'keyway_w': Dim(10.0, 'est.: DIN 6885 key for a 30-38 mm shaft', '+-2', note='keyway width'),
    'keyway_d': Dim(3.3, 'est.: DIN 6885 hub keyway depth for a 10 x 8 key', '+-0.5', note='keyway depth into the hub'),
})

# ---- geometry ----
from nf_shapes import radial_impeller  # noqa: E402
body = radial_impeller(D2=v('impeller_outer_diameter'), D_eye=v('eye_d'), b2=v('b2'), n_blades=int(v('blade_count')), blade_t=v('blade_t'),
                       hub_d=v('hub_d'), bore_d=v('bore_d'), shroud_t=v('shroud_t'), hub_len=v('hub_len'),
                       beta1=v('beta1'), beta2=v('beta2'), closed=True, b1=v('b1'), eye_neck_h=v('neck_h'),
                       eye_neck_t=v('neck_t'), keyway_w=v('keyway_w'), keyway_d=v('keyway_d'))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='tvel-rusmelt-am-pump-impeller-siberian-chemical-combine', sources=S, dims=d,
    name='Centrifugal pump impeller (working wheel) for the uranium conversion (sublimate) plant',
    catalog_id='tvel-rusmelt-am-pump-impeller-siberian-chemical-combine',
    material=MAT,
    process='LPBF (selective laser melting, RusMelt-300)',
    grade='D',
    grade_reason='Rosatom publishes no dimension, blade count or photo of the part; it says only that the impeller has a strictly defined shape with bends (S1). The model is a typical closed single-suction impeller of a ~200 mm process cooling-water pump, within the RusMelt-300 class.',
    plausible=['the whole geometry: a 200 mm closed impeller with six backward-curved blades, coned front shroud, eye neck and keyed hub (2D-curved blades stand in for the 3D-twisted ones)'],
    pins_down=['a centrifugal pump impeller for the pump that circulates water through an internal heat exchanger in the HF production area of the Seversk conversion plant (S3, S4)',
               'printed by SLM on a RusMelt-300 in November 2024 for planned use (S1)'],
    still_guessed=['size, blade count and shape', 'alloy', 'whether it was installed'],
    min_wall=4.5,
    min_hole=12.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='Impeller of a centrifugal pump that circulates water through an internal heat exchanger at the Siberian Chemical Combine\'s uranium conversion plant [S1][S3]',
    method='No geometry is published (S1-S4). The part is drawn with the field\'s `radial_impeller()` (nf_shapes.py) as a typical closed single-suction impeller of a process cooling-water pump: 200 mm across (the researcher\'s estimate, bounded by the RusMelt-300 build volume), eye 0.42 x D2, outlet width 0.06 x D2, six log-spiral blades, a coned front shroud, an eye neck and a keyed hub. Treat every number as a placeholder for the class of part.',
    section_suggestion='an 11 mm slice of the back shroud with blade roots, as a ~100 x 47 mm rim sector on T3, or the 50 mm hub with its keyed bore on D40 at 0.7x',
    print_note='A 200 mm impeller does not fit FT-1 whole (best about 0.18x). As a coupon for this class of part, print a full-size rim sector on T3 (back shroud down, blade roots up), or the whole impeller at the best scale as a shape demonstrator.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
