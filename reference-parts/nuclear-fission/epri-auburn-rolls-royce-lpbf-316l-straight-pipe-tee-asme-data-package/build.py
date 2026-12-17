"""Straight pipe tee (2 in nominal), LPBF 316L ASME Section III data-package component (EPRI (US DOE award DE-NE0008521)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S5', 'ASME AM codification slides (NRC Advanced Manufacturing Technologies workshop)', 'ASME / US NRC public workshop', '2023-10-26',
           'https://www.nrc.gov/docs/ML2332/ML23324A268.pdf',
           'US-gov public domain', "p.2 photo captioned 'Tee Built using PBF, 4in Diameter x 8in Tall, about 50 lbs (Rolls-Royce)'"),
]
d = {
    'run_length': Dim(209.6, 'S2 p.22 (8-1/4 in tall, 210 mm, stated)', '+-2', unit='mm', note='run length (height as built)'),
    'overall_width_across_branch': Dim(104.8, 'S2 p.22 (4-1/8 in wide, 105 mm, stated)', '+-2', unit='mm', note='overall width across branch'),
    'pipe_od': Dim(60.3, "est.: '2 in diameter' pipe tee (S1 p.8) taken as NPS 2 (2.375 in OD)", '+-10 (may be 2 in OD instead)', unit='mm', note='pipe OD (run and branch)'),
    'wall_thickness': Dim(12.7, 'est.: data-package components stated ~0.5 in thick (S1 p.14, S2 p.21)', '+-4', unit='mm', note='wall thickness'),
    'branch_length_from_run_axis': Dim(74.6, "est.: 105 mm width minus half the run OD (30 mm) if the width is measured from the run's far wall to the branch end", '+-15', unit='mm', note='branch length from run axis'),
    'rolls_royce_pbf_tee_envelope': Dim(101.6, 'S5 p.2 caption (stated 4 in diameter x 8 in tall = 101.6 x 203.2 mm)', "+-5 (meaning of 'diameter' unclear)", unit='mm', note='Rolls-Royce PBF tee envelope (diameter x height)'),
    'rolls_royce_pbf_tee_mass': Dim(22.7, 'S5 p.2 caption (stated about 50 lb; conflicts with envelope, may include build plate)', '+-3', unit='kg', note='Rolls-Royce PBF tee mass'),
}
v = lambda k: float(d[k].value)

d['rolls_royce_pbf_tee_envelope'].note = 'Rolls-Royce PBF tee (S5): not used for the geometry; recorded because its 4 x 8 in envelope is close to the Auburn tee\'s 4-1/8 x 8-1/4 in, so the two builds may share one design'
d['rolls_royce_pbf_tee_mass'].note = 'Rolls-Royce PBF tee (S5), probably with its build plate; not used'

# ---- geometry ----
# run vertical (as built) along z, branch along +x at mid-length; the stated width runs from the run's far wall to the
# branch end
L, Do, t = v('run_length'), v('pipe_od'), v('wall_thickness')
Lb = v('branch_length_from_run_axis')
zc = L / 2.0
body = cq.Workplane("XY").circle(Do / 2.0).extrude(L)
body = body.union(cq.Workplane("YZ").workplane(offset=0).center(0, zc).circle(Do / 2.0).extrude(Lb))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(Do / 2.0 - t).extrude(L + 2))
body = body.cut(cq.Workplane("YZ").workplane(offset=0).center(0, zc).circle(Do / 2.0 - t).extrude(Lb + 1))
SHAPE = cq.Workplane("XY").add(body.val())
assert abs((Do / 2.0 + Lb) - v('overall_width_across_branch')) < 0.5

part = Part(
    slug='epri-auburn-rolls-royce-lpbf-316l-straight-pipe-tee-asme-data-package', sources=S, dims=d,
    name='Straight pipe tee (2 in nominal), LPBF 316L ASME Section III data-package component',
    catalog_id='epri-auburn-rolls-royce-lpbf-316l-straight-pipe-tee-asme-data-package',
    material='316L',
    process='LPBF',
    grade='D',
    grade_reason='Only the envelope is stated (8-1/4 in tall x 4-1/8 in wide, S1 p.15, S2 p.22); the pipe size (NPS 2, from "2 in diameter" tee sections, S1 p.8) and the ~1/2 in wall (stated for the data-package components in general, S1 p.14) are read from slide text, and the branch length follows from the width.',
    plausible=['NPS 2 (60.3 mm OD) run and branch with a 12.7 mm wall (34.9 mm bore)', 'plain cut ends, no crotch fillet'],
    pins_down=['run 209.6 mm (8-1/4 in) long as built, 104.8 mm (4-1/8 in) across run and branch (S2 p.22)',
               'one-piece equal tee printed by LPBF in 316L, HIP+SA (S2 p.30)'],
    still_guessed=['pipe OD and wall (could be 2 in OD rather than NPS 2)', 'how the stated width is measured', 'whether the Rolls-Royce and Auburn tees share a design'],
    min_wall=12.7,
    min_hole=34.9,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.6),
    role='Equal pipe tee built by Auburn University (and tee sections by Rolls-Royce) to generate the ASME Section III data package for LPBF 316L (EPRI, DOE award DE-NE0008521) [S1][S2]',
    method='The 2020 slides state the straight pipe tee as 105 mm wide x 210 mm tall (S2 p.22; the 2019 slide swaps the labels, S1 p.15). The tee is drawn as an equal tee of NPS 2 pipe (60.3 mm OD, from the "2 in diameter" Rolls-Royce tee sections, S1 p.8) with the ~1/2 in wall the slides give for all data-package components (S1 p.14): a 209.6 mm vertical run (its build orientation) and a branch at mid-length whose end lies 74.6 mm from the run axis, so the run\'s far wall to the branch end is the stated 104.8 mm.',
    section_suggestion='an 11 mm slab through the run and branch axes, trimmed to 108 x 47 mm around the crotch, on the T3 plate',
    print_note='The tee is 210 mm tall, so FT-1 takes it whole only at about 0.18x (T3, laid down). The crotch, where the branch bore breaks into the run, is the feature that matters for a pressure fitting; print it as a full-size 11 mm slab on T3 (axes in the plate plane, so the bores print as open half-channels), or the whole tee at ~0.18x.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
