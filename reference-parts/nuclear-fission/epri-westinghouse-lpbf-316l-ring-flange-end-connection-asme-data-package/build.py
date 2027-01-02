"""Ring flange end connection (2 in bore, 8.5 in OD) with pipe stub, LPBF 316L ASME Section III data-package component (EPRI (US DOE award DE-NE0008521)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    'flange_od': Dim(215.9, 'S1 p.15-16 (8.5 in, stated); S2 p.22 (216 mm)', '+-1', unit='mm', note='flange OD'),
    'flange_thickness': Dim(38.1, 'S1 p.15 and S2 p.22 (1.5 in / 38 mm, stated); S1 p.16 gives 1-3/4 in (44.5 mm) for the completed part', '+6.4/-0', unit='mm', note='flange thickness'),
    'bore': Dim(50.8, 'S1 p.15-16 (2 in); S2 p.22 (51 mm)', '+-1', unit='mm', note='bore'),
    'overall_height': Dim(76.2, 'S1 p.16 (3 in tall, stated)', '+-2', unit='mm', note='overall height (flange plus pipe stub)'),
    'bolt_circle_diameter': Dim(165.1, 'est.: ASME B16.5 NPS 2 Class 900/1500 (6.5 in) matches the stated OD and thickness', '+-3', unit='mm', note='bolt circle diameter'),
    'bolt_hole_count': Dim(8, 'est.: ASME B16.5 NPS 2 Class 900/1500', 'may be 0 if left undrilled for specimens', unit='count', note='bolt hole count'),
    'bolt_hole_diameter': Dim(25.4, 'est.: ASME B16.5 NPS 2 Class 900/1500 (1.0 in holes for 7/8 in bolts)', '+-2', unit='mm', note='bolt hole diameter'),
    'pipe_stub_od': Dim(104.8, "est.: B16.5 NPS 2 Class 1500 weld-neck hub base 4-1/8 in; specimens were cut radially from the 'pipe section' (S1 p.16)", '+-10', unit='mm', note='pipe stub OD'),
    'ring_joint_groove_pitch_diameter': Dim(95.25, 'est.: ASME B16.20 R24 groove for NPS 2 Class 900/1500 (3.75 in)', '+-2; groove may not be machined', unit='mm', note='ring-joint groove pitch diameter (R24)'),
}
v = lambda k: float(d[k].value)

d.update({
    'groove_width': Dim(11.91, 'est.: ASME B16.20 R24 ring-joint groove width (0.469 in, recalled, not read from the standard)', '+-1', note='ring-joint groove width at the face'),
    'groove_depth': Dim(7.92, 'est.: ASME B16.20 R24 ring-joint groove depth (0.312 in, recalled)', '+-1', note='ring-joint groove depth'),
    'groove_side_angle': Dim(23.0, 'est.: standard 23 deg side walls of an octagonal ring-joint groove', '+-1', unit='deg', note='groove side-wall angle'),
})

# ---- geometry ----
Df, tf, b, H = v('flange_od'), v('flange_thickness'), v('bore'), v('overall_height')
body = cq.Workplane("XY").circle(Df / 2.0).extrude(tf)
body = body.union(cq.Workplane("XY").workplane(offset=tf - 0.01).circle(v('pipe_stub_od') / 2.0).extrude(H - tf + 0.01))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(b / 2.0).extrude(H + 2))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).polarArray(v('bolt_circle_diameter') / 2.0, 360.0 / 16, 360, int(v('bolt_hole_count')))
                .circle(v('bolt_hole_diameter') / 2.0).extrude(tf + 2))
# R24 octagonal ring-joint groove in the face opposite the stub (trapezoid revolved about the axis)
Rp, gw, gd = v('ring_joint_groove_pitch_diameter') / 2.0, v('groove_width'), v('groove_depth')
bw = gw - 2 * gd * math.tan(math.radians(v('groove_side_angle')))
groove = (cq.Workplane("XZ").polyline([(Rp - gw / 2.0, -0.01), (Rp + gw / 2.0, -0.01), (Rp + bw / 2.0, gd), (Rp - bw / 2.0, gd)]).close()
          .revolve(360, (0, 0, 0), (0, 1, 0)))
body = body.cut(groove)
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='epri-westinghouse-lpbf-316l-ring-flange-end-connection-asme-data-package', sources=S, dims=d,
    name='Ring flange end connection (2 in bore, 8.5 in OD) with pipe stub, LPBF 316L ASME Section III data-package component',
    catalog_id='epri-westinghouse-lpbf-316l-ring-flange-end-connection-asme-data-package',
    material='316L',
    process='LPBF',
    grade='C',
    grade_reason='Flange OD (8.5 in), thickness (1.5 in; 1-3/4 in on another slide), bore (2 in) and overall height (3 in) are stated with photos (S1 p.15-16, S2 p.22). The bolt pattern, stub diameter and ring-joint groove come from matching those numbers to an ASME B16.5 NPS 2 Class 900/1500 ring-joint flange, not from the part.',
    plausible=['8 bolt holes, 25.4 mm on a 165.1 mm circle (B16.5 NPS 2 Class 900/1500; the specimen build may be undrilled)',
               'R24 octagonal ring-joint groove (B16.20, recalled; may not be machined)', 'straight 104.8 mm pipe stub (a weld-neck hub would taper)'],
    pins_down=['216 mm (8.5 in) OD, 38 mm (1.5 in) flange, 51 mm (2 in) bore, 76 mm (3 in) overall height (S1 p.15-16, S2 p.22)',
               'flange plus pipe section: tensile and Charpy bars were cut radially from both (S1 p.16)', 'LPBF 316L, HIP+SA and SA-only builds (S2 p.30)'],
    still_guessed=['bolt pattern, ring groove and raised face', 'pipe stub diameter and whether it tapers', 'flange thickness (38.1 vs 44.5 mm between slides)'],
    min_wall=16.0,
    min_hole=25.4,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='Flanged end connection built by Westinghouse to generate the ASME Section III data package for LPBF 316L (EPRI, DOE award DE-NE0008521) [S1][S2]',
    method='The slides state the flange OD, thickness and bore (S1 p.15, S2 p.22) and, for the completed part, a 3 in overall height with the pipe stub (S1 p.16). An 8.5 in OD, 1.5 in thick flange with a 2 in bore is an ASME B16.5 NPS 2 Class 900/1500 flange, so its bolt circle, holes and weld-neck hub base diameter are used (researcher\'s match), and the R24 ring-joint groove is drawn with recalled ASME B16.20 groove dimensions. The model is a disk, a straight stub to the 76.2 mm height, the bore, eight holes and the groove on the face opposite the stub.',
    section_suggestion='a radial slice from the bore to the rim through a bolt hole and the ring groove, cut to the flange plus 9 mm of the stub: about 83 x 47 x 11 mm, on the T3 plate',
    print_note='The flange is 216 mm across, so FT-1 takes it only at about 0.17x (D40). The data package cut its tensile and Charpy bars radially from the flange and the pipe section (S1 p.16); a full-size radial slice on T3 (83 x 47 x 11 mm, laid flat) reproduces that radial direction and includes a bolt hole and the groove.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
