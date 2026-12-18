"""Class 300 gate valve body (2 in bore), LPBF 316L ASME Section III data-package component (EPRI (US DOE award DE-NE0008521; team with ORNL, Westinghouse, Rolls-Royce, Auburn University, Oerlikon)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Qualification of Laser Powder Bed Fusion-AM for Nuclear Pressure Retaining Applications (Advanced Manufacturing for Nuclear: Applications, Techniques, Needs, and Challenges; AMM Annual Program Review)', 'EPRI (US DOE award DE-NE0008521), slides hosted by US DOE Office of Nuclear Energy', '2019',
           'https://www.energy.gov/sites/prod/files/2019/02/f59/ne-amm-gandy-icme-in-situ-monitoring.pdf',
           'copyrighted, cited only', 'PDF p.8 Rolls-Royce 2 in 316L tee sections (~67 h build); p.14 data-package scope (EOS, Renishaw, SLM machines; 5 parameter sets; 5 powder heats; components >8 in dia, ~0.5 in thick; argon and nitrogen); p.15 photos and stated dims of the three components; p.16 Westinghouse ring flange build and specimen layout; p.17 ORNL gate valve body build (6.6 days, 23.6 lb)'),
    Source('S2', 'ASME Data Package and Code Case Development, 316L Laser Powder Bed Fusion (DOE AMM Technical Review Meeting FY-20, December 2-3, 2020)', 'EPRI (US DOE award DE-NE0008521), slides hosted by US DOE Office of Nuclear Energy', '2020-12-02',
           'https://www.energy.gov/sites/default/files/2021/03/f83/ne-amm-marc-albert-030221.pdf',
           'copyrighted, cited only', 'PDF p.21 machines (EOS M280, EOS M290, Renishaw 250), 4 vendors, HIP+SA and SA-only conditions; p.22 photos with dims in inches and mm; p.23 data package contents; p.24 draft code case contents, record 20-254; p.30 heat treatments per build; p.38 fatigue data from the Rolls-Royce build; p.45-46 summary, code case submitted August 2020, EPRI report 3002018273'),
    Source('S3', 'NRC Perspective on AMT in US Nuclear Industry (LWRS meeting slides, 17_AMT-NRC)', 'US NRC, hosted by INL Light Water Reactor Sustainability program', '2025-04',
           'https://lwrs.inl.gov/content/uploads/11/2025/04/17_AMT-NRC.pdf',
           'US-gov public domain', "p.6: only 'a couple of components' introduced into US plants via 10 CFR 50.59; p.9: ASME special committee 316L LPBF data package and code case template, ASME PTB-13, Section III working group preparing LPBF and arc-DED code cases"),
    Source('S4', 'Qualification of Laser Powder Bed Fusion-AM for Nuclear Pressure Retaining Applications (DOE-EPRI technical report)', 'EPRI', '2020',
           'https://www.epri.com/research/products/000000003002018273',
           'copyrighted, cited only', 'full data package report cited by S2 p.46 (not read here; may hold component drawings)'),
]
d = {
    'stated_diameter': Dim(203.2, 'S1 p.15 (stated 8 in); S2 p.22 (203 mm)', '+-2 (stated nominal)', unit='mm', note="stated diameter ('8 in dia', likely end-to-end run length, see shape_notes)"),
    'bore': Dim(50.8, 'S1 p.15 (2 in); S2 p.22 (51 mm)', '+-1', unit='mm', note='bore'),
    'body_run_od': Dim(101.6, 'S1 p.15 (4 in OD); S2 p.22 (102 mm)', '+-1', unit='mm', note='body run OD'),
    'stated_thickness': Dim(12.7, 'S1 p.15 (1/2 in T); S2 p.22 (13 mm)', '+-1; which wall it refers to is not stated', unit='mm', note='stated thickness'),
    'mass': Dim(10.7, 'S1 p.17 (23.6 lb, stated)', '+-0.1', unit='kg', note='mass'),
    'bonnet_neck_od': Dim(76, 'est.: 4 in run with 1/2 in-wall neck of ~3 in OD typical of NPS 2 forged gate valves', '+-15', unit='mm', note='bonnet neck OD'),
    'bonnet_neck_height_above_run_axis': Dim(75, 'est.: typical NPS 2 Class 300 forged gate valve body proportions; chosen so total mass is ~10.7 kg', '+-25', unit='mm', note='bonnet neck height above run axis'),
}
v = lambda k: float(d[k].value)

d['run_length'] = d.pop('stated_diameter')
d['run_length'].note = "stated '8 in dia', read as the end-to-end length of the run: a 4 in OD x 2 in bore run 8 in long weighs ~9.9 kg in 316L, which with the neck matches the stated 10.7 kg"
d.pop('bonnet_neck_height_above_run_axis')  # researcher's 75 mm left the model at 9.8 kg once the neck bore is cut through the run
d['neck_top_z'] = Dim(118.0, 'est.: set so the model weighs the stated 10.7 kg (S1 p.17) with the 76 mm neck and 1/2 in wall; the researcher\'s first estimate (75 mm, typical NPS 2 forged gate valve proportions) gave 9.8 kg', '+-25', note='bonnet neck top above the run axis')
d.update({
    'gate_pocket_depth': Dim(5.0, 'est.: the bonnet bore continues through the run bore into a shallow pocket below it, where the gate seats (typical of forged gate valves)', '+-5', note='gate pocket depth below the bore'),
})

# ---- geometry ----
L, Dr, b = v('run_length'), v('body_run_od'), v('bore')
Dn, t, ztop = v('bonnet_neck_od'), v('stated_thickness'), v('neck_top_z')
body = cq.Workplane("YZ").workplane(offset=-L / 2.0).circle(Dr / 2.0).extrude(L)
body = body.union(cq.Workplane("XY").circle(Dn / 2.0).extrude(ztop))
body = body.cut(cq.Workplane("YZ").workplane(offset=-L / 2.0 - 1).circle(b / 2.0).extrude(L + 2))
zp = -b / 2.0 - v('gate_pocket_depth')
body = body.cut(cq.Workplane("XY").workplane(offset=zp).circle(Dn / 2.0 - t).extrude(ztop - zp + 1))
SHAPE = cq.Workplane("XY").add(body.val())
print('mass check: %.2f kg (stated 10.7 kg)' % (SHAPE.val().Volume() / 1e6 * 7.95))

part = Part(
    slug='epri-ornl-lpbf-316l-class-300-gate-valve-body-asme-data-package', sources=S, dims=d,
    name='Class 300 gate valve body (2 in bore), LPBF 316L ASME Section III data-package component',
    catalog_id='epri-ornl-lpbf-316l-class-300-gate-valve-body-asme-data-package',
    material='316L',
    process='LPBF',
    grade='C',
    grade_reason='The slides state four dimensions (8 in, 2 in bore, 4 in OD, 1/2 in thick) and the 23.6 lb mass, with photos of the part (S1 p.15, p.17; S2 p.22), but no drawing. Reading "8 in dia" as the run length and the size of the bonnet neck rest on a mass check.',
    plausible=['bonnet neck 76 mm across with the stated 1/2 in wall, rising to 118 mm above the run axis (height set by the mass)', 'the bonnet bore carried through the run into a 5 mm gate pocket',
               'plain run ends (end preparation not stated)'],
    pins_down=['2 in (50.8 mm) bore, 4 in (101.6 mm) run OD, 1/2 in (12.7 mm) wall, 8 in (203.2 mm) stated size (S1 p.15, S2 p.22)',
               '10.7 kg (23.6 lb) as built, 6.6-day ORNL build (S1 p.17)', 'LPBF 316L to ASTM F3184 (S1, S2)'],
    still_guessed=['what "8 in dia" measures (read here as the run length)', 'neck diameter and height (sized so the mass is ~10.7 kg)',
                   'internal gate cavity and end preparations'],
    min_wall=12.7,
    min_hole=50.6,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='Pressure-retaining valve body built to generate the ASME Section III data package and code case for LPBF 316L (EPRI, DOE award DE-NE0008521) [S1][S2]',
    method='The EPRI slides give the three data-package components with dimensions "8 in dia x 2 in bore x 4 in OD x 1/2 in T" for the valve body (S1 p.15; S2 p.22 in mm) and its as-built mass, 23.6 lb (S1 p.17). A run 8 in long, 4 in OD with a 2 in bore weighs 9.9 kg in 316L, so "8 in" is read as the run length and the remaining ~0.8 kg as the bonnet neck. The model is the run plus a 76 mm neck with the stated 1/2 in wall, its height (118 mm above the axis) set so the model weighs the stated 10.7 kg, with the neck bore carried down through the run bore into a shallow gate pocket.',
    section_suggestion='an 11 mm slab through the neck-to-run junction (bore, neck wall and crotch), trimmed to about 108 x 47 mm, on the T3 plate',
    print_note='The body is about 203 x 102 x 169 mm, too big for FT-1 (best about 0.15x, on the D40 plate). The crotch where the 1/2 in neck wall meets the run is the stress-critical feature of a gate valve body; print it as a full-size slab on T3 with the run axis horizontal, or the whole body at ~0.15x as a shape model. The cut print piece is the body at 0.27x as the slab behind its axis plane (55 x 46 x 11 mm on T3), which shows the run bore, the bonnet bore and the gate pocket in one piece.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
