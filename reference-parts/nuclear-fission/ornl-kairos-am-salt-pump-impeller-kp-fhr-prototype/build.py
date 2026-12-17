"""Closed salt pump impeller (Kairos Power (pump designed by Barber-Nichols Inc.)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', "ORNL 3D prints key component for Kairos Power's new molten salt reactor", "Oak Ridge National Laboratory (news); reposted by US DOE Office of Nuclear Energy as 'National Lab 3D Prints Key Component for Kairos Power's New Molten Salt Reactor'", '2020-08-11',
           'https://ornl.gov/organization-news/ornl-3d-prints-key-component-kairos-powers-new-molten-salt-reactor (DOE repost https://www.energy.gov/node/4530043)',
           'US-gov public domain', 'photo of the printed impeller (credit Kairos Power); first-build success, print in less than a day, testing within days, months and thousands of dollars saved; digital manufacturing data package'),
    Source('S2', 'ORNL builds novel reactor, nuclear industry benefits from technology (feature story, EurekAlert release 514113)', 'US DOE / Oak Ridge National Laboratory', '2020-05-28',
           'https://www.eurekalert.org/news-releases/514113 (also https://www.ornl.gov/news/ornl-builds-novel-reactor-nuclear-industry-benefits-technology)',
           'US-gov public domain', 'closed pump impeller in a heat-exchanger loop moving molten salt; must withstand up to 600 C; next-day turnaround vs a month or longer for cast-and-machine; flow paths and materials matched requirements on first build'),
    Source('S3', 'A Novel Impeller for the Transformational Challenge Nuclear Reactor Program', 'Barber-Nichols Inc. (company web page)', '2021-07-27',
           'https://barber-nichols.com/a-novel-impeller-for-the-transformational-challenge-nuclear-reactor-program/',
           'copyrighted, cited only', 'impeller designed by Barber-Nichols, printed in metal by ORNL; primary salt pump developed with Kairos Power since 2019 as a large-scale test demonstrator for the KP-FHR; impeller had to fit a constrained envelope'),
]
d = {
    'impeller_outer_diameter': Dim(200, 'est.: scaled-down prototype pump; a print done in less than a day points to a small part, roughly 100-250 mm', '+-100', unit='mm', note='impeller outer diameter'),
}
# no public dimension beyond the research row's envelope estimate: proportions of a typical closed single-suction
# impeller of moderate specific speed, scaled to that diameter (all est.)
d.update({
    'eye_d': Dim(100, 'est.: eye about 0.5x the outlet diameter for a moderate-specific-speed closed impeller', '+-25', note='front-shroud eye diameter'),
    'outlet_width': Dim(16, 'est.: about 0.08x the outlet diameter', '+-6', note='blade height at the outlet (b2)'),
    'inlet_width': Dim(24, 'est.: about 0.12x the outlet diameter (front shroud coned toward the rim)', '+-8', note='blade height at the inlet (b1)'),
    'blade_count': Dim(6, 'est.: typical; the count is not public (S1 photo only)', '+-2', unit='count', note='blade count'),
    'blade_t': Dim(4.0, 'est.: typical cast/printed blade for a 200 mm impeller', '+-1.5', note='blade thickness'),
    'shroud_t': Dim(4.0, 'est.', '+-1.5', note='shroud thickness'),
    'hub_od': Dim(56, 'est.: hub around a 30 mm bore', '+-10', note='hub boss diameter'),
    'hub_len': Dim(20, 'est.', '+-10', note='hub boss length behind the back shroud'),
    'bore_d': Dim(30, 'est.: shaft bore', '+-8', note='shaft bore'),
    'neck_h': Dim(14, 'est.: wear-ring neck above the eye', '+-6', note='eye neck height'),
    'neck_t': Dim(6, 'est.', '+-2', note='eye neck wall'),
    'beta1': Dim(20.0, 'est.: typical inlet blade angle', '+-5', unit='deg', note='blade inlet angle to the tangent'),
    'beta2': Dim(25.0, 'est.: typical outlet blade angle', '+-5', unit='deg', note='blade outlet angle to the tangent'),
    'keyway_w': Dim(8, 'est.: DIN 6885 key for a 30 mm shaft', '+-2', note='keyway width'),
    'keyway_d': Dim(3.3, 'est.: DIN 6885 hub keyway depth for an 8 mm key', '+-0.5', note='keyway depth'),
})
v = lambda k: float(d[k].value)
refpart.DENSITY.setdefault('not stated (316 stainless steel assumed, the KP-FHR structural alloy; 316L density used)', 7.95)

# ---- geometry ----
from nf_shapes import radial_impeller  # noqa: E402
body = radial_impeller(D2=v('impeller_outer_diameter'), D_eye=v('eye_d'), b2=v('outlet_width'), n_blades=int(v('blade_count')),
                       blade_t=v('blade_t'), hub_d=v('hub_od'), bore_d=v('bore_d'), shroud_t=v('shroud_t'), hub_len=v('hub_len'),
                       beta1=v('beta1'), beta2=v('beta2'), closed=True, b1=v('inlet_width'), eye_neck_h=v('neck_h'),
                       eye_neck_t=v('neck_t'), keyway_w=v('keyway_w'), keyway_d=v('keyway_d'))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='ornl-kairos-am-salt-pump-impeller-kp-fhr-prototype', sources=S, dims=d,
    name='Closed salt pump impeller for Kairos Power\'s scaled prototype loop (printed at ORNL)',
    catalog_id='ornl-kairos-am-salt-pump-impeller-kp-fhr-prototype',
    material='not stated (316 stainless steel assumed, the KP-FHR structural alloy; 316L density used)',
    process='metal AM (process not named; LPBF est.)',
    grade='D',
    grade_reason='No size, alloy or vane count is public; the one photo (S1, credit Kairos Power) has no scale object and could not be retrieved from the runner (the ORNL page returned a bot check). The model is a typical closed single-suction impeller at the research row\'s estimated 200 mm diameter.',
    plausible=['the whole blade and shroud geometry: six backward-curved blades 4 mm thick, 20-25 deg angles',
               'eye 100 mm, outlet width 16 mm coned up to 24 mm at the inlet',
               'hub, keyed 30 mm bore and wear-ring neck'],
    pins_down=['closed (shrouded) impeller of a pump that moves molten salt through a heat-exchanger loop (S2)',
               'service up to 600 C (S2)', 'designed by Barber-Nichols to fit a constrained envelope, printed at ORNL (S1, S3)'],
    still_guessed=['outer diameter (200 +-100 mm)', 'every other dimension and the blade count', 'the alloy (316-family est.)'],
    min_wall=4.0,
    min_hole=16.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='Closed impeller of the pump that circulates molten salt through the heat-source and heat-exchanger loop of Kairos Power\'s scaled prototype [S2]',
    method='Built with the field\'s shared `radial_impeller()` (nf_shapes.py): back shroud and hub, six log-spiral blades, a front shroud coned from the inlet width to the outlet width, a wear-ring neck and a keyed bore. All proportions are typical values for a moderate-specific-speed closed impeller scaled to the estimated diameter; nothing is taken from the photo.',
    section_suggestion='the whole impeller at about 0.18x on D40, or a full-size 35 mm core of the hub around the keyed bore, 15 mm tall, on D40',
    print_note='At 200 mm it prints only at about 0.18x on FT-1, where the 4 mm blades and shrouds become 0.7 mm, still above FT-1\'s wall limit. The closed passages need powder removal through the outlet slots; an open variant (back shroud and blades only) is easier to clear.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
