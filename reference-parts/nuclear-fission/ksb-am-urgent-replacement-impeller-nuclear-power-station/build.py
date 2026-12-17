"""Urgently needed replacement pump impeller printed from a digital-warehouse model (KSB). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Looking into a 3D printer (Stream of Stories: additive manufacturing)', 'KSB', '2024-09-18',
           'https://www.ksb.com/en-global/stream-of-stories/technology/additive-manufacturing',
           'copyrighted, cited only', 'impeller for a nuclear power station within 48 hours, digital warehouse'),
    Source('S2', 'KSB (fonmag industry insight)', 'Formnext / Mesago', '2026-06-26',
           'https://formnext.mesago.com/frankfurt/en/industry-insights/fonmag/fonmag_articles_new/ksb.html',
           'copyrighted, cited only', 'Pegnitz AM, PED 2019, DNV AMC3, NAAREA SMR test pump parts'),
    Source('S3', 'Reverse engineering: better than the original', 'KSB magazine', '2025-07-24',
           'https://www.ksb.com/cs-cz/magazine/reverse-engineering-better-than-the-original',
           'copyrighted, cited only', '316L auxiliary pump impeller, printed overnight, 48 h, power plant overhaul (nuclear not stated)'),
]
d = {
}
v = lambda k: float(d[k].value)

MAT = 'not stated (stainless steel assumed; 316L density used)'
refpart.DENSITY.setdefault(MAT, 7.95)
# KSB publishes no geometry for this impeller (S1); every dimension below is a typical value for a small closed
# single-suction impeller of a power-plant auxiliary pump, sized so it would print overnight on an LPBF machine (S3)
d.update({
    'impeller_od': Dim(160.0, 'est.: S3 tells of a power-plant auxiliary-pump impeller printed overnight at Pegnitz (possibly a different case); a ~160 mm closed impeller prints in about that time', '+-60', note='impeller outer diameter (D2)'),
    'eye_d': Dim(68.0, 'est.: eye ~0.42 x D2, typical of a low-specific-speed closed impeller', '+-15', note='eye (inlet) diameter'),
    'b2': Dim(10.0, 'est.: outlet width ~0.06 x D2', '+-4', note='outlet width'),
    'b1': Dim(16.0, 'est.: inlet width ~1.6 x b2', '+-5', note='blade height at the inlet'),
    'shroud_t': Dim(4.0, 'est.: typical shroud thickness at this size', '+-1.5', note='back and front shroud thickness'),
    'n_blades': Dim(6, 'est.: typical closed centrifugal impeller', '+-2', unit='count', note='blade count'),
    'blade_t': Dim(3.5, 'est.: typical blade thickness at this size', '+-1', note='blade thickness'),
    'beta1': Dim(20.0, 'est.: typical inlet blade angle to the tangent', '+-5', unit='deg', note='blade inlet angle'),
    'beta2': Dim(25.0, 'est.: typical outlet blade angle to the tangent', '+-5', unit='deg', note='blade outlet angle'),
    'hub_d': Dim(40.0, 'est.: hub boss around a 25 mm bore', '+-8', note='hub boss diameter'),
    'hub_len': Dim(15.0, 'est.: hub boss length behind the back shroud', '+-6', note='hub boss length'),
    'bore_d': Dim(25.0, 'est.: typical small pump shaft', '+-8', note='shaft bore'),
    'neck_h': Dim(12.0, 'est.: eye neck (wear-ring land) height', '+-5', note='eye neck height above the front shroud'),
    'neck_t': Dim(5.0, 'est.: eye neck wall', '+-2', note='eye neck wall thickness'),
    'keyway_w': Dim(8.0, 'est.: DIN 6885 key for a 22-30 mm shaft', '+-2', note='keyway width'),
    'keyway_d': Dim(3.3, 'est.: DIN 6885 hub keyway depth for an 8 x 7 key', '+-0.5', note='keyway depth into the hub'),
})

# ---- geometry ----
from nf_shapes import radial_impeller  # noqa: E402
body = radial_impeller(D2=v('impeller_od'), D_eye=v('eye_d'), b2=v('b2'), n_blades=int(v('n_blades')), blade_t=v('blade_t'),
                       hub_d=v('hub_d'), bore_d=v('bore_d'), shroud_t=v('shroud_t'), hub_len=v('hub_len'),
                       beta1=v('beta1'), beta2=v('beta2'), closed=True, b1=v('b1'), eye_neck_h=v('neck_h'),
                       eye_neck_t=v('neck_t'), keyway_w=v('keyway_w'), keyway_d=v('keyway_d'))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='ksb-am-urgent-replacement-impeller-nuclear-power-station', sources=S, dims=d,
    name='Urgently needed replacement pump impeller printed from a digital-warehouse model',
    catalog_id='ksb-am-urgent-replacement-impeller-nuclear-power-station',
    material=MAT,
    process='metal AM, process not stated (LPBF assumed)',
    grade='D',
    grade_reason='KSB publishes no size, type, blade count or photo for this impeller (S1 says only that it was made within 48 hours for a nuclear power station from a stored model). The model is a typical closed single-suction impeller of a power-plant auxiliary pump, sized so that it would print overnight (S3, which may be a different case).',
    plausible=['the whole geometry: a 160 mm closed impeller with six backward-curved blades, coned front shroud, eye neck and keyed hub'],
    pins_down=['a pump impeller for a nuclear power station, printed from a digital-warehouse model and delivered within 48 hours (S1)'],
    still_guessed=['type (closed, semi-open or open), size, blade count and shape', 'alloy (a related KSB story names 316L, S3)', 'pump and plant'],
    min_wall=3.5,
    min_hole=10.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='Replacement impeller for a pump at a nuclear power station, made within 48 hours from KSB\'s digital warehouse [S1]',
    method='No geometry is published (S1). The part is drawn as a typical closed single-suction impeller with the field\'s `radial_impeller()` (nf_shapes.py), using ratios common for low-specific-speed process pumps (eye 0.42 x D2, outlet width 0.06 x D2). The 160 mm diameter is chosen so the part would print overnight on an LPBF machine, as in KSB\'s related power-plant story (S3); treat every number as a placeholder for the class of part.',
    section_suggestion='an 11 mm slice of the back shroud with blade roots, as a ~100 x 47 mm rim sector on T3, or the 40 mm hub with its keyed bore on D40 at 0.9x',
    print_note='A 160 mm, 51 mm tall impeller does not fit FT-1 whole (best about 0.22x, on the D40 plate). As a coupon for this class of part, print a full-size rim sector on T3 (back shroud down, blade roots up), or the whole impeller at the best scale as a shape demonstrator; its closed passages need powder removal through the 10 mm outlets.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
