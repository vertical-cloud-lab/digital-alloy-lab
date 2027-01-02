"""Closed pump impeller made by hybrid laser metal deposition and 5-axis milling, for a nuclear application (Sulzer). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Transforming industry with additive manufacturing', 'Sulzer Ltd', 'n.d. (page accessed 2026-12-17)',
           'https://www.sulzer.com/en/shared/stories/transforming-industry-with-additive-manufacturing',
           'copyrighted, cited only', "statement that Sulzer has deployed AM to create a pump impeller for the nuclear industry; photo captioned 'Complex impeller geometry created using Sulzer's hybrid manufacturing process for nuclear application'; hybrid = LMD combined with machining"),
    Source('S2', 'The next generation of impeller manufacturing (Annual Report 2017)', 'Sulzer Ltd', '2017',
           'https://report.sulzer.com/ar17/en/the-next-generation-of-impeller-manufacturing',
           'copyrighted, cited only', 'hybrid closed-impeller route: wrought billet, impeller core machined to final geometry, rest built up radially by LMD and milled; figure of the three stages; LMD deposition rate 5-15x SLM; casting route 25-35 days'),
    Source('S3', 'Customer story: Sulzer Management Ltd (LASERTEC 65 DED hybrid)', 'DMG MORI', '2022-01-24',
           'https://en.dmgmori.com/news-and-media/customer-stories/sulzer-management-ltd',
           'copyrighted, cited only', "machine used for Sulzer's hybrid impellers: LASERTEC 65 DED hybrid, travels 735 x 650 x 560 mm; build rate about 1 kg/h depending on material; lead time cut from at least 25 weeks to under one week; channels wrapping up to 360 degrees"),
]
d = {
    'impeller_outer_diameter': Dim(350, 'est.: typical mid-size process/plant pump impeller; must fit within the 650 mm Y travel of the LASERTEC 65 DED hybrid (S3)', '+-150', unit='mm', note='impeller outer diameter'),
    'maximum_diameter_that_fits_the_machine': Dim(650, 'S3 (travels 735 x 650 x 560 mm, stated; upper bound)', 'upper bound', unit='mm', note='maximum diameter that fits the machine'),
    'blade_count': Dim(6, 'est.: common closed centrifugal impeller blade count (5-7)', '+-1', unit='count', note='blade count'),
}
v = lambda k: float(d[k].value)

MAT = 'metal (alloy not stated; 316L density used)'
refpart.DENSITY.setdefault(MAT, 7.95)
# Sulzer gives a photo but no dimension (S1); typical closed-impeller proportions sized to the researcher's 350 mm estimate
d.update({
    'eye_d': Dim(147.0, 'est.: eye ~0.42 x D2, typical of a closed single-suction impeller', '+-40', note='eye (inlet) diameter'),
    'b2': Dim(18.0, 'est.: outlet width ~0.05 x D2', '+-8', note='outlet width'),
    'b1': Dim(30.0, 'est.: inlet width ~1.7 x b2', '+-10', note='blade height at the inlet'),
    'shroud_t': Dim(8.0, 'est.: typical shroud thickness at this size', '+-3', note='back and front shroud thickness'),
    'blade_t': Dim(6.0, 'est.: typical blade thickness at this size', '+-2', note='blade thickness'),
    'beta1': Dim(15.0, 'est.: low blade angles give the long-wrap channels Sulzer cites for hybrid impellers (S3)', '+-5', unit='deg', note='blade inlet angle'),
    'beta2': Dim(20.0, 'est.: typical outlet blade angle', '+-5', unit='deg', note='blade outlet angle'),
    'hub_d': Dim(80.0, 'est.: hub boss around a 50 mm bore', '+-15', note='hub boss diameter'),
    'hub_len': Dim(25.0, 'est.: hub boss length behind the back shroud', '+-10', note='hub boss length'),
    'bore_d': Dim(50.0, 'est.: typical shaft of a ~350 mm impeller', '+-12', note='shaft bore'),
    'neck_h': Dim(20.0, 'est.: eye neck (wear-ring land) height', '+-8', note='eye neck height above the front shroud'),
    'neck_t': Dim(8.0, 'est.: eye neck wall', '+-3', note='eye neck wall thickness'),
    'keyway_w': Dim(14.0, 'est.: DIN 6885 key for a 44-50 mm shaft', '+-3', note='keyway width'),
    'keyway_d': Dim(3.8, 'est.: DIN 6885 hub keyway depth for a 14 x 9 key', '+-0.5', note='keyway depth into the hub'),
})

# ---- geometry ----
from nf_shapes import radial_impeller  # noqa: E402
body = radial_impeller(D2=v('impeller_outer_diameter'), D_eye=v('eye_d'), b2=v('b2'), n_blades=int(v('blade_count')), blade_t=v('blade_t'),
                       hub_d=v('hub_d'), bore_d=v('bore_d'), shroud_t=v('shroud_t'), hub_len=v('hub_len'),
                       beta1=v('beta1'), beta2=v('beta2'), closed=True, b1=v('b1'), eye_neck_h=v('neck_h'),
                       eye_neck_t=v('neck_t'), keyway_w=v('keyway_w'), keyway_d=v('keyway_d'))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='sulzer-hybrid-lmd-closed-pump-impeller-nuclear', sources=S, dims=d,
    name='Closed pump impeller made by hybrid laser metal deposition and 5-axis milling, for a nuclear application',
    catalog_id='sulzer-hybrid-lmd-closed-pump-impeller-nuclear',
    material=MAT,
    process='hybrid DED: laser metal deposition on a machined wrought core, alternating with 5-axis milling',
    grade='D',
    grade_reason='Sulzer states only that it made a pump impeller for a nuclear application by its hybrid route and shows a photo without scale (S1); the route is described in S2 and the machine envelope in S3. The model is a typical closed impeller sized to the researcher\'s 350 mm estimate.',
    plausible=['the whole geometry: a 350 mm closed impeller with six long-wrap backward-curved blades (2D-curved here), coned front shroud, eye neck and keyed hub'],
    pins_down=['a closed pump impeller for a nuclear application made by Sulzer\'s hybrid route (S1)', 'hybrid route: wrought core machined to final shape, outer blades and front shroud built up radially by LMD and milled (S2)',
               'made on a LASERTEC 65 DED hybrid (travels 735 x 650 x 560 mm), so under ~650 mm across (S3)'],
    still_guessed=['size (350 mm +-150), blade count and shape', 'alloy', 'pump, plant and installation'],
    min_wall=6.0,
    min_hole=18.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='Closed pump impeller for a nuclear application, made by Sulzer\'s hybrid laser metal deposition and milling route [S1][S2]',
    method='No dimension is published (S1). The impeller is drawn with the field\'s `radial_impeller()` (nf_shapes.py) as a typical closed single-suction impeller: 350 mm across (the researcher\'s estimate; the LASERTEC 65 DED hybrid limits it to ~650 mm, S3), eye 0.42 x D2, outlet width 0.05 x D2, six log-spiral blades at low angles (15-20 deg) so each channel wraps about 210 deg, a coned front shroud, an eye neck and a keyed hub. In Sulzer\'s route the hub, back shroud and blade roots are the machined wrought core and the rest is deposited radially (S2); the model does not split them.',
    section_suggestion='a full-size 11 mm slice of the back shroud with blade roots, as a ~100 x 47 mm rim sector, on the T3 plate',
    print_note='At ~350 mm across the impeller is far beyond FT-1 (best about 0.12x, on T3). The rim sector at full size on T3 tests the blade roots and shroud; a powder-bed print is a different route from Sulzer\'s hybrid DED, so it compares geometry, not process.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
