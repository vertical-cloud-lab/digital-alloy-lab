"""Molten-salt test pump components for NAAREA's SMR (KSB SE & Co. KGaA, Pegnitz); the LPBF Alloy 625 closed impeller is the part reconstructed here. Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Short lead times and top capacity utilization (KSB additive manufacturing, Pegnitz)', 'Formnext magazine (Mesago Messe Frankfurt)', '2026-06',
           'https://formnext.mesago.com/frankfurt/en/industry-insights/fonmag/fonmag_articles_new/ksb.html',
           'copyrighted, cited only', 'NAAREA SMR test pump: four components, several L/s, about 500 C, delivered within a few weeks; Blykalla SEALER pump partnership; Pegnitz AM site'),
    Source('S2', "KSB SupremeServ Parts On Demand in practice: components produced with additive manufacturing (section 'Components for molten salt reactors')", 'KSB SE & Co. KGaA', '2025-07-24',
           'https://www.ksb.com/en-de/know-how/magazine/innovation-and-progress/parts-on-demand-in-practice',
           'copyrighted, cited only', 'Alloy 625 Grade 2, LPBF, pressure-retaining parts, rotating equipment and cooling inserts for molten salt reactors above 500 C; three photos (flanged cooling insert, impeller, casing)'),
]
d = {
    'impeller_od': Dim(150, 'est.: no scale in the S2 photos; a small pump of several L/s [S1]; the build-plate bolt holes in the impeller photo suggest roughly 150-180 mm', '+-60', note='impeller outer diameter'),
    'eye_d': Dim(44, 'S2 impeller photo: eye opening about 0.29 of the shroud diameter (165 px of 570 px, near face-on view)', '+-15', note='eye (inlet) diameter'),
    'neck_od': Dim(58, 'S2 impeller photo: raised eye ring about 0.39 of the shroud diameter', '+-15', note='eye ring (neck) outer diameter'),
    'hub_d': Dim(26, 'S2 impeller photo: central boss inside the eye about 0.17 of the shroud diameter', '+-8', note='hub boss diameter'),
    'bore_d': Dim(13, 'S2 impeller photo: bore about 0.086 of the shroud diameter (the research row read 0.13)', '+-5', note='hub bore'),
}
d.update({
    'b2': Dim(6.0, 'est.: outlet width for several L/s at about 23 m/s tip speed (150 mm at 2900 rpm): Q / (pi D2 cm2) with cm2 about 0.1 u2 gives about 5 mm', '+-3', note='blade height at the outlet'),
    'b1': Dim(10.0, 'est.: inlet width; front shroud coned down to the outlet', '+-4', note='blade height at the inlet'),
    'n_blades': Dim(6, 'est.: typical for a small closed impeller; the thin slats seen through the eye in the S2 photo are many and close, more likely internal print supports than blades', '+-2', unit='count', note='blade count'),
    'blade_t': Dim(3.0, 'est.', '+-1', note='blade thickness'),
    'shroud_t': Dim(3.0, 'est.', '+-1', note='shroud thickness'),
    'hub_len': Dim(10.0, 'est.: hub boss behind the back shroud', '+-5', note='hub boss length behind the back shroud'),
    'neck_h': Dim(8.0, 'est.: S2 photo shows the eye ring standing clear of the front shroud', '+-4', note='eye ring height above the front shroud'),
    'beta1': Dim(20.0, 'est.: typical inlet blade angle', '+-5', unit='deg', note='blade inlet angle to the tangent'),
    'beta2': Dim(25.0, 'est.: typical outlet blade angle', '+-5', unit='deg', note='blade outlet angle to the tangent'),
})
v = lambda k: float(d[k].value)
refpart.DENSITY.setdefault('Alloy 625', 8.44)

# ---- geometry: closed impeller, axis z, back shroud on z = 0..shroud_t (nf_shapes.radial_impeller) ----
from nf_shapes import radial_impeller  # noqa: E402
st = v('shroud_t')
body = radial_impeller(D2=v('impeller_od'), D_eye=v('eye_d'), b2=v('b2'), n_blades=int(v('n_blades')), blade_t=v('blade_t'),
                       hub_d=v('hub_d'), bore_d=v('bore_d'), shroud_t=st, hub_len=v('hub_len'),
                       beta1=v('beta1'), beta2=v('beta2'), closed=True, b1=v('b1'),
                       eye_neck_h=v('neck_h'), eye_neck_t=(v('neck_od') - v('eye_d')) / 2)
# hub nose inside the eye up to the front-shroud level (the boss seen through the eye in the S2 photo), bored through
nose_top = st + v('b1') + st
nose = (cq.Workplane("XY").workplane(offset=st - 0.01).circle(v('hub_d') / 2).circle(v('bore_d') / 2)
        .extrude(nose_top - st + 0.01))
body = body.union(nose)
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='ksb-lpbf-alloy-625-molten-salt-test-pump-components-naarea', sources=S, dims=d,
    name='Closed impeller, LPBF Alloy 625, of KSB\'s molten-salt reactor pump parts (taken to be NAAREA\'s SMR test pump; one of four components)',
    catalog_id='ksb-lpbf-alloy-625-molten-salt-test-pump-components-naarea',
    material='Alloy 625',
    process='LPBF',
    grade='D',
    grade_reason='Only the impeller of the four components is reconstructed. KSB publishes three photos and no dimensions; the impeller photo (S2) has no scale object, so the diameter is a guess for a small pump of several L/s (S1). The eye, neck, hub and bore are ratios read from the near face-on photo; blades, widths and the back side are not visible and are drawn as a typical closed impeller with the field\'s radial_impeller builder.',
    plausible=['150 mm diameter (no scale in any photo)', 'six backward-curved blades, 3 mm thick, 10 mm inlet and 6 mm outlet width',
               'hub boss 10 mm long behind the back shroud'],
    pins_down=['closed impeller with a flat front shroud, a raised eye ring and a bored central boss inside the eye (S2 photo)',
               'eye about 0.29, eye ring about 0.39, boss about 0.17 and bore about 0.09 of the shroud diameter (S2 photo)',
               'Alloy 625 Grade 2 by LPBF for a molten-salt pump at about 500 C (S1, S2); engraving "IN625" on the shroud (S2)'],
    still_guessed=['absolute size (+-40 %)', 'blade count, angles and widths (the slats visible through the eye may be internal supports)',
                   'the casing and the flanged cooling insert of the same set (S2 photos) are not modeled',
                   'that the S2 parts are the NAAREA pump parts is an inference (S1 names NAAREA, S2 shows the parts)'],
    min_wall=3.0,
    min_hole=6.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='Rotating impeller of a test pump (several L/s, about 500 C) for NAAREA\'s small modular reactor (S1); KSB\'s case study shows it printed in Alloy 625 for molten-salt reactors, with the pump casing and a flanged cooling insert (S2); that S1 and S2 describe the same parts is an inference (est.)',
    method='The impeller is built with the field\'s shared radial_impeller() (nf_shapes.py): back shroud and hub, six log-spiral blades, a front shroud coned from 10 mm at the eye to 6 mm at the rim, and a raised eye ring; a bored boss is added inside the eye, as the photo shows. The eye, ring, boss and bore diameters are ratios read from KSB\'s near face-on photo (S2), applied to an assumed 150 mm diameter.',
    section_suggestion='a full-size 36 mm core (boss, eye ring and blade roots) on D40, or the whole impeller at about 0.25x',
    print_note='At about 150 mm the impeller does not fit FT-1 whole; at about 0.25x it fits D40 but the 6 mm outlet passages become 1.5 mm and are hard to clear of powder. A full-size core around the eye (boss, eye ring and blade roots, 36 mm across, cut to 15 mm tall) fits D40. KSB printed the impeller standing on edge with supports inside the passages (S2 photo); an open-impeller coupon (back shroud and blades only) avoids trapped powder.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
