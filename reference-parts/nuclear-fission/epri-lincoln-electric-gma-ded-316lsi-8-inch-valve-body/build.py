"""8 in valve body printed by gas metal arc DED in ER316LSi (replacement for a 316L valve body) (EPRI with Lincoln Electric). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env).

The as-printed body is scaled from the S1 p.2 photo (534 x 717 px), where a steel rule with inch labels stands against
the body. The label spacing, measured by autocorrelation along the rule, is 17.5 px/in on its upper half and
15.0 px/in on its lower half (the camera looks down), so each feature is scaled at the rule's local value: about
1.45 mm/px at the neck, 1.50 at the branch and 1.69 at the bottom stub. The body stands on its build plate with the
run vertical, the flanged branch to the right and a small boss to the left; S2 p.20 shows two bodies after machining.
"""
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
    Source('S1', 'ASME Additive Manufacturing Codification (Workshop on Advanced Manufacturing Technologies for Nuclear Applications, Rockville, MD)', 'GBR Consulting and Lincoln Electric for the ASME Special Committee on AM; hosted by US NRC (ADAMS ML23324A268)', '2023-10-26',
           'https://www.nrc.gov/docs/ML2332/ML23324A268.pdf',
           'copyrighted, cited only', "p.2 photo captioned 'Valve Built Using Gas Metal Arc DED, 8in Valve ~1000 lbs (EPRI/Lincoln Electric)', with a steel rule in inches standing against the as-printed body (534 x 717 px image, used here for scaling) and photo of a PBF tee (Rolls-Royce); p.13 code status: Section III balloted DED and LPBF code cases for 316L; Section I issued a PBF code case for relief valve parts"),
    Source('S2', 'DED - Wire (aka Welding) Use Case Update (NRC Workshop)', 'Lincoln Electric; hosted by US NRC (ADAMS ML23324A242)', '2023-10',
           'https://www.nrc.gov/docs/ML2332/ML23324A242.pdf',
           'copyrighted, cited only', "p.20 'Replacement for 316L Valve Body - Project between Lincoln Electric & EPRI'; p.21 'ER316LSi Qualification': GMAAM PQR data summary (ASME BPVC-IX and Code Case 3020), beads per layer, layer width, thin/thick walls, tensile, side bends, CVN at -320 F; p.20 photo of two machined bodies (run ends bored and coned, the branch flange at the base) and a CAD view of the test-specimen layout; p.22 'ASME IX Qualification, 316LSi Printed Valve Body': tensile min/max/average and Table 5-8 (room-temperature tensile data, thin and thick sections); p.15 ASME research project specimen counts"),
    Source('S3', 'Quick Insight Brief: Directed Energy Deposition-Additive Manufacturing (3002019764)', 'EPRI', '2020-09',
           'https://restservice.epri.com/publicdownload/000000003002019764/0/Product',
           'copyrighted, cited only', 'DED-AM suited to 50-500 lb nuclear parts (valves, fittings, pump housings); DED not yet ASME-qualified; EPRI developing a 316L DED data package and code case'),
    Source('S4', 'NRC Perspective on AMT in US Nuclear Industry (LWRS meeting slides, 17_AMT-NRC)', 'US NRC, hosted by INL Light Water Reactor Sustainability program', '2025-04',
           'https://lwrs.inl.gov/content/uploads/11/2025/04/17_AMT-NRC.pdf',
           'US-gov public domain', 'p.9: Arc DED data package and code case template; Section III working group preparing arc-DED and LPBF code cases'),
]
d = {
    'nominal_valve_size': Dim(203, "S1 p.2 ('8in valve', stated nominal); bore taken as 8 in (est.)", '+-25 (nominal size, not measured bore)', unit='mm', note='nominal valve size (bore)'),
    'mass_as_printed': Dim(454, 'S1 p.2 (~1000 lb, stated approximate)', '+-50', unit='kg', note='mass as printed (checked against the model below)'),
    'thick_wall_layer_width': Dim(78.7, 'S2 p.21 (3.1 in, 9 beads per layer, stated for the slow-cooling, high-heat-input qualification wall)', '+-2; wall of the valve itself not stated', unit='mm', note='thick-wall layer width (PQR)'),
    'thin_wall_layer_width': Dim(15.2, 'S2 p.21 (0.6 in, 1 bead per layer, stated for the slow-cooling, high-heat-input qualification wall)', '+-1', unit='mm', note='thin-wall layer width (PQR)'),
    'rule_scale_top': Dim(17.5, 'measured in S1 p.2: inch-label period on the rule\'s upper half (y 205-400 px)', '+-1', unit='px/in', note='rule scale, upper half (1.45 mm/px)'),
    'rule_scale_bottom': Dim(15.0, 'measured in S1 p.2: inch-label period on the rule\'s lower half (y 390-590 px)', '+-1', unit='px/in', note='rule scale, lower half (1.69 mm/px)'),
    'stub_d': Dim(247.0, 'scaled: 146 px at 1.69 mm/px (S1 p.2)', '+-25', note='bottom run end (on the build plate) OD'),
    'stub_h': Dim(93.0, 'scaled: 55 px at 1.69 mm/px', '+-15', note='bottom run end height'),
    'body_d': Dim(340.0, 'scaled: 240 px across the top of the main body at 1.38-1.45 mm/px (331-348 mm)', '+-30', note='main body OD'),
    'body_h': Dim(395.0, 'scaled: 260 px at 1.52 mm/px (mean over its height)', '+-40', note='main body height'),
    'shoulder_h': Dim(42.0, 'scaled: 30 px at 1.40 mm/px', '+-10', note='conical shoulder from the body to the neck'),
    'neck_d': Dim(254.0, 'scaled: 175 px at 1.45 mm/px', '+-25', note='top run end (neck) OD'),
    'neck_h': Dim(105.0, 'scaled: 75 px at 1.40 mm/px', '+-15', note='top run end height'),
    'branch_z': Dim(327.0, 'scaled: branch axis 201 px above the bottom of the stub at 1.63 mm/px', '+-30', note='branch axis height above the build plate'),
    'branch_d': Dim(326.0, 'scaled: 217 px at 1.50 mm/px', '+-30', note='branch OD'),
    'branch_len': Dim(389.0, 'scaled: 259 px from the run axis to the hub at 1.50 mm/px', '+-35', note='run axis to the flange hub'),
    'hub_d': Dim(383.0, 'scaled: ring 255 px across between the branch and the flange', '+-35', note='hub ring OD'),
    'hub_t': Dim(22.0, 'scaled: 15 px', '+-8', note='hub ring length'),
    'flange_od': Dim(548.0, 'scaled: 365 px at 1.50 mm/px; an NPS 8 Class 1500/2500 flange (ASME B16.5) is 546-552 mm, a cross-check only (class not stated)', '+-40', note='branch flange OD'),
    'flange_t': Dim(75.0, 'scaled: the disc spans 78 px along the branch, less ~43 mm for its face seen about 9 deg from edge-on', '+-20', note='branch flange thickness'),
    'boss_d': Dim(110.0, 'scaled: 73 px at 1.50 mm/px; coaxial with the branch on the far side of the run', '+-15', note='side boss OD'),
    'boss_len': Dim(70.0, 'scaled: 47 px beyond the body surface', '+-15', note='side boss length'),
    'run_bore': Dim(203.0, 'est.: 8 in nominal (S1 p.2) through the run; S2 p.20 shows the run ends bored after machining', '+-25', note='run bore'),
    'branch_bore': Dim(203.0, 'est.: 8 in nominal through the branch and flange', '+-25', note='branch bore'),
}
v = lambda k: float(d[k].value)

MAT = 'ER316LSi (deposited 316LSi stainless steel; 316L density used)'
refpart.DENSITY.setdefault(MAT, 7.95)

# ---- geometry (as printed: run axis vertical on the build plate, branch along +x) ----
z1 = v('stub_h')
z2 = z1 + v('body_h')
z3 = z2 + v('shoulder_h')
z4 = z3 + v('neck_h')
zb = v('branch_z')
run = cq.Workplane("XY").circle(v('stub_d') / 2.0).extrude(z1)
run = run.union(cq.Workplane("XY").workplane(offset=z1).circle(v('body_d') / 2.0).extrude(v('body_h')))
run = run.union(cq.Workplane("XY").workplane(offset=z2).circle(v('body_d') / 2.0)
                .workplane(offset=v('shoulder_h')).circle(v('neck_d') / 2.0).loft(ruled=True))
run = run.union(cq.Workplane("XY").workplane(offset=z3).circle(v('neck_d') / 2.0).extrude(v('neck_h')))
xh = v('branch_len')
xf = xh + v('hub_t')
xo = xf + v('flange_t')
branch = cq.Workplane("YZ").center(0, zb).circle(v('branch_d') / 2.0).extrude(xh)
branch = branch.union(cq.Workplane("YZ").workplane(offset=xh).center(0, zb).circle(v('hub_d') / 2.0).extrude(v('hub_t')))
branch = branch.union(cq.Workplane("YZ").workplane(offset=xf).center(0, zb).circle(v('flange_od') / 2.0).extrude(v('flange_t')))
xb0 = -v('body_d') / 2.0
boss = cq.Workplane("YZ").workplane(offset=xb0 - v('boss_len')).center(0, zb).circle(v('boss_d') / 2.0).extrude(v('boss_len') + 20.0)
body = run.union(branch).union(boss)
body = body.cut(cq.Workplane("XY").workplane(offset=-1.0).circle(v('run_bore') / 2.0).extrude(z4 + 2.0))
body = body.cut(cq.Workplane("YZ").center(0, zb).circle(v('branch_bore') / 2.0).extrude(xo + 1.0))
SHAPE = cq.Workplane("XY").add(body.val())
print('mass check: %.0f kg (stated ~454 kg, ~1000 lb)' % (SHAPE.val().Volume() / 1e6 * 7.95))

part = Part(
    slug='epri-lincoln-electric-gma-ded-316lsi-8-inch-valve-body', sources=S, dims=d,
    name='8 in valve body printed by gas metal arc DED in ER316LSi (replacement for a 316L valve body)',
    catalog_id='epri-lincoln-electric-gma-ded-316lsi-8-inch-valve-body',
    material=MAT,
    process='WAAM (gas metal arc DED, spray transfer)',
    grade='C',
    grade_reason='The as-printed body is scaled from the S1 p.2 photo, which has a steel rule in inches standing against it; the rule\'s label spacing changes from 17.5 to 15.0 px/in down its length (the camera looks down), so features are scaled at the local value and hold to about +-10%. Cross-checks: the model weighs 447 kg against the stated ~1000 lb (454 kg) with 8 in bores, and the flange scales to 548 mm, the OD of an NPS 8 Class 1500/2500 flange. The bores, the flange thickness and the plan shape (round) are estimated.',
    plausible=['8 in (203 mm) bores through the run and the branch (the photo shows only the outside; S2 p.20 shows the run ends bored after machining)',
               'round sections throughout, and a solid side boss',
               'smooth surfaces (the real preform has the stepped, rippled bead surface)'],
    pins_down=['8 in valve, about 1000 lb as printed (S1 p.2)',
               'as-printed layout from the S1 p.2 photo: a vertical run (247 mm stub on the build plate, 340 mm body, coned shoulder, 254 mm neck; 635 mm tall), a 326 mm branch to a hub and a 548 mm flange, and a 110 mm boss opposite the branch',
               'the same body after machining (run ends bored and coned, flange faced), with the test-specimen layout (S2 p.20)',
               'GMA-DED (spray transfer) in ER316LSi, solution annealed 3 h at 2050 F, qualified to ASME IX with thin (0.6 in) and thick (3.1 in, 9-bead) PQR walls (S2 p.21, p.22)',
               'replacement for a 316L valve body, EPRI and Lincoln Electric (S2 p.20)'],
    still_guessed=['bores and internal shape', 'flange thickness and the depth (plan) shape', 'valve type and pressure class (the flange size fits Class 1500/2500, not stated)', 'where the original valve served'],
    min_wall=22.0,
    min_hole=203.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.5),
    role='Near-net wire-arc DED preform for an 8 in 316L valve body replacement, built to qualify GMA-DED under ASME IX and the Section III arc-DED code case [S1][S2][S4]',
    method='The NRC workshop slide (S1 p.2) shows the as-printed body standing on its build plate, captioned "8in Valve ~1000 lbs (EPRI/Lincoln Electric)", with a steel rule in inches against it. The inch-label period along the rule, measured by autocorrelation, is 17.5 px/in on its upper half and 15.0 px/in on its lower half, so each feature is scaled at the rule\'s local value (1.45 mm/px at the neck to 1.69 at the stub). The run is a 247 mm stub (93 mm), a 340 mm main body (395 mm), a 42 mm coned shoulder and a 254 mm neck (105 mm), 635 mm in all; the branch leaves it 327 mm above the plate as a 326 mm cylinder to a 383 mm hub ring and a 548 mm flange 75 mm thick; a 110 mm boss stands opposite. 8 in bores (est.) run through the run and the branch. build.py prints the mass, 447 kg against the stated ~454 kg. Lincoln\'s slides (S2 p.20) show two such bodies machined, with the run ends bored and coned and the flange at the base.',
    section_suggestion='a full-size 46 x 71 x 11 mm block across the main body\'s wall (68.5 mm in the model, est.), on the T3 plate',
    print_note='At 0.73 x 0.55 x 0.64 m it goes on FT-1 only as a ~0.03x shape model. A wire-arc preform is not an LPBF part: the useful FT-1 print is a full-size block across the body\'s wall (68.5 mm in the model, near the 3.1 in, 78.7 mm, thick wall Lincoln deposited for its ASME IX qualification), to compare LPBF 316L with the GMA-DED wall\'s properties.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
