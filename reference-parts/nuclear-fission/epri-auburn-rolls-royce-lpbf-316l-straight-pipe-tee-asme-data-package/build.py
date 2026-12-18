"""Straight pipe tee (NPS 4), LPBF 316L ASME Section III data-package component (EPRI (US DOE award DE-NE0008521)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
           'copyrighted, cited only', 'PDF p.8 Rolls-Royce 2 in 316L tee sections (~67 h build); p.14 data-package scope (EOS, Renishaw, SLM machines; 5 parameter sets; 5 powder heats; components >8 in dia, ~0.5 in thick; argon and nitrogen); p.15 CAD views and stated dims of the three components; p.16 Westinghouse ring flange build and specimen layout; p.17 ORNL gate valve body build (6.6 days, 23.6 lb)'),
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
    'run_length': Dim(209.6, 'S2 p.22 (8-1/4 in tall, 210 mm, stated); S1 p.15 (8-1/4 in W, stated)', '+-2', unit='mm', note='run length, end to end'),
    'center_to_branch_end': Dim(104.8, "S2 p.22 (4-1/8 in wide, 105 mm) and S1 p.15 (4-1/8 in T), stated; read as center-to-end of the branch from S1 p.15's CAD view (est. reading), which is ASME B16.9's C = M for an NPS 4 straight tee (est.: B16.9 table not opened)", '+-2', unit='mm', note='run axis to branch end'),
    'pipe_od': Dim(114.3, "est.: NPS 4 (4.500 in OD). The stated 8-1/4 x 4-1/8 in are the run length and center-to-end of a B16.9 NPS 4 straight tee; S5 p.2 calls the printed tee '4in Diameter'; the S1 p.15 CAD view and the S2 p.22 drawing show a run about half as wide as it is long (an NPS 2 run would be under a third)", '+-6', unit='mm', note='run and branch OD (equal tee)'),
    'wall_thickness': Dim(11.0, 'S1 p.15 CAD view: the run end face measures ID/OD 0.805 vertically and 0.808 horizontally, so the wall is 0.096-0.097 of the OD; the S2 p.22 photo of the branch end gives about 0.093. NPS 4 Schedule 120 is 11.13 mm (est.)', '+-1.5', unit='mm', note='wall thickness (run and branch)'),
    'crotch_radius': Dim(15.0, 'est.: S1 p.15 CAD view blends the branch flanks into the run over about a third of the OD (about 30 mm, read from a perspective view); modeled at 15 mm, the largest fillet the CAD kernel takes on an equal-tee saddle', '+-15', unit='mm', note='outer crotch blend radius'),
    'rolls_royce_pbf_tee_envelope': Dim(101.6, 'S5 p.2 caption (stated 4 in diameter x 8 in tall = 101.6 x 203.2 mm)', "+-5 (nominal; NPS 4 is 114.3 mm OD)", unit='mm', note='Rolls-Royce PBF tee envelope (diameter x height)'),
    'rolls_royce_pbf_tee_mass': Dim(22.7, 'S5 p.2 caption (stated about 50 lb; about three times this model, so it probably includes the build plate)', '+-3', unit='kg', note='Rolls-Royce PBF tee mass'),
}
v = lambda k: float(d[k].value)

d['rolls_royce_pbf_tee_envelope'].note = "PBF tee on the 2023 ASME slide (S5), '4in Diameter x 8in Tall': the same NPS 4 x 8-1/4 in tee by its nominal size; not used for the geometry"
d['rolls_royce_pbf_tee_mass'].note = 'PBF tee on the 2023 ASME slide (S5), probably with its build plate; not used'

# ---- geometry ----
# run vertical (as built in S2 p.22) along z, branch along +x at mid-length, outer crotch blended as in S1 p.15
L, Do, t = v('run_length'), v('pipe_od'), v('wall_thickness')
M = v('center_to_branch_end')
zc = L / 2.0
run = cq.Workplane("XY").circle(Do / 2.0).extrude(L)
branch = cq.Workplane("YZ").workplane(offset=0).center(0, zc).circle(Do / 2.0).extrude(M)
body = run.union(branch)
# fillet the two intersection curves where the branch meets the run (the run's and branch's seam lines excluded)
saddle = body.edges(cq.selectors.BoxSelector((1.0, -Do, zc - Do), (Do / 2.0 + 1.0, Do, zc + Do))).edges('%ELLIPSE')
body = saddle.fillet(v('crotch_radius'))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(Do / 2.0 - t).extrude(L + 2))
body = body.cut(cq.Workplane("YZ").workplane(offset=0).center(0, zc).circle(Do / 2.0 - t).extrude(M + 1))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='epri-auburn-rolls-royce-lpbf-316l-straight-pipe-tee-asme-data-package', sources=S, dims=d,
    name='Straight pipe tee (NPS 4), LPBF 316L ASME Section III data-package component',
    catalog_id='epri-auburn-rolls-royce-lpbf-316l-straight-pipe-tee-asme-data-package',
    material='316L',
    process='LPBF',
    grade='C',
    grade_reason='The run length (8-1/4 in) and center-to-branch-end (4-1/8 in) are stated (S1 p.15, S2 p.22) and match an ASME B16.9 NPS 4 straight tee; the pipe size is inferred from that match and from S5\'s "4in Diameter". The wall and the crotch blend are scaled from S1 p.15\'s CAD view against the OD, so the grade is C.',
    plausible=['NPS 4 (114.3 mm OD) run and branch, an equal tee', 'plain cut ends; no inner crotch radius or extra crotch wall, which B16.9 tees usually have'],
    pins_down=['run 209.6 mm (8-1/4 in) end to end and 104.8 mm (4-1/8 in) from the run axis to the branch end (S1 p.15, S2 p.22)', 'an equal tee with a blended crotch (S1 p.15 CAD view, S2 p.22 drawing and photo)', 'wall about 0.096 of the OD (S1 p.15 end face), 11 mm on NPS 4', 'one-piece tee printed by LPBF in 316L, HIP+SA (S2 p.30)'],
    still_guessed=['the pipe size (NPS 4 inferred, not stated)', 'the crotch radius and any crotch reinforcement', 'whether the build on the 2023 ASME slide (S5) is the same tee'],
    min_wall=11.0,
    min_hole=92.3,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.6),
    role='Equal pipe tee built by Auburn University (and tee sections by Rolls-Royce) to generate the ASME Section III data package for LPBF 316L (EPRI, DOE award DE-NE0008521) [S1][S2]',
    method=('The slides state the straight pipe tee as 8-1/4 in W x 4-1/8 in T (S1 p.15, a CAD view) and 4-1/8 in wide x '
            '8-1/4 in tall, 105 x 210 mm (S2 p.22, a photo of the build and a drawing of its specimen layout). The CAD view '
            'shows what the numbers measure: 8-1/4 in is the run, end to end, and 4-1/8 in runs from the run axis to the '
            'branch end. Those are the run length and center-to-end of an ASME B16.9 NPS 4 straight tee (est.), and the 2023 '
            'ASME slide calls the printed tee "4in Diameter" (S5 p.2), so the run and branch are NPS 4, 114.3 mm OD; both '
            'figures show a run about half as wide as it is long, which an NPS 2 run (an earlier reading, from Rolls-Royce\'s '
            '"2 in" tee sections on S1 p.8) cannot give. The wall is scaled from the CAD view\'s run end face (ID/OD 0.805-0.808), '
            '11.0 mm. The outer crotch is blended; the CAD view suggests about 30 mm, but an equal-tee saddle takes at most a 15 mm '
            'fillet in the CAD kernel, so 15 mm is modeled. The inner crotch is left sharp.'),
    section_suggestion='an 11 mm slab through the run and branch axes, trimmed to 108 x 47 mm around the crotch, on the T3 plate',
    print_note=('The tee is 210 mm long and 162 mm from the run\'s back to the branch end, so FT-1 takes it whole only at about '
                '0.2x. The crotch, where the branch bore breaks into the run, is the feature that matters for a pressure '
                'fitting: print it as a full-size 11 mm slab on T3, with both axes in the plate plane so the bores print as '
                'open half-channels, and the 11 mm wall stands at full thickness.'),
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
