"""Expanded elbow pipe (pipe expander plus 90-degree elbow with end flanges), 0.4-scale LPBF mock-up (Pacific Northwest National Laboratory (DOE-NE Advanced Materials and Manufacturing Technologies program)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Performance Evaluation of LPBF Manufactured 316H Components (PNNL-38301, milestone M3CT-25PN1307041)', 'Pacific Northwest National Laboratory, for DOE-NE AMMT program', '2025-09',
           'https://www.pnnl.gov/main/publications/external/technical_reports/PNNL-38301.pdf (also https://www.osti.gov/servlets/purl/3015855 ; page https://www.pnnl.gov/publications/performance-evaluation-lpbf-manufactured-316h-components)',
           'US-gov public domain', 'Table 1 candidate microreactors; Fig. 4 schematic and Fig. 5 dimension labels; Table 2 full and 0.4-scale dimensions; Table 15 support designs and build times; Fig. 32 build orientation; Fig. 35-36 Renishaw AM400 build and as-built photos with rulers; Table 19 powder chemistry; Sec. 2 LP-DED results'),
    Source('S2', 'Process-Property-Performance Mapping of Additively Manufactured 316H Stainless Steel Components (ORNL/TM-2024/3528, M2CR-22OR0403062)', 'Oak Ridge National Laboratory, for DOE-NE AMMT program', '2024-09',
           'https://www.osti.gov/servlets/purl/2586560',
           'US-gov public domain', 'context: AMMT aim of an elevated-temperature LPBF 316H code case for ASME Section III Division 5; machines (Concept Laser M2, Renishaw AM400, EOS M290) used across labs'),
    Source('S3', 'Benchmark Study Matrix for Microreactor Geometries Relevant to Multiple Developers (PNNL-36686)', 'Pacific Northwest National Laboratory, DOE-NE AMMT program', '2024-09',
           'https://www.osti.gov/servlets/purl/2481593',
           'US-gov public domain', 'Fig. 7 draft schematic of the expanded elbow pipe with dimensions in inches; same full-scale sizes as S1; Table 2 microreactor concepts; Fig. 9 example flanged elbow without expansion'),
]
d = {
    '0_4_scale_large_end_flange_od': Dim(162.6, 'S1 Table 2 (stated)', '+-0.5 (nominal)', unit='mm', note='0.4-scale large-end flange OD (OD1)'),
    '0_4_scale_large_end_bore_id': Dim(121.9, 'S1 Table 2 (stated)', '+-0.5 (nominal)', unit='mm', note='0.4-scale large-end bore ID (ID1)'),
    '0_4_scale_small_end_flange_od': Dim(101.6, 'S1 Table 2 (stated)', '+-0.5 (nominal)', unit='mm', note='0.4-scale small-end flange OD (OD2)'),
    '0_4_scale_small_end_bore_id': Dim(61.0, 'S1 Table 2 (stated)', '+-0.5 (nominal)', unit='mm', note='0.4-scale small-end bore ID (ID2)'),
    '0_4_scale_leg_length_l1': Dim(238.8, 'S1 Table 2 (stated 9.4 in; mm column swapped in the table)', '+-1; datum per Fig. 5 not readable in text', unit='mm', note='0.4-scale leg length L1'),
    '0_4_scale_leg_length_l2': Dim(269.2, 'S1 Table 2 (stated 10.6 in; mm column swapped in the table)', '+-1; datum per Fig. 5 not readable in text', unit='mm', note='0.4-scale leg length L2'),
    '0_4_scale_flange_thickness': Dim(5.1, 'S1 Table 2 (stated 0.2 in)', '+-0.1', unit='mm', note='0.4-scale flange thickness (THK1 = THK2)'),
    '0_4_scale_wall_at_large_end': Dim(3.81, 'est.: 0.4 x 0.375 in full-scale wall stated in S1 Sec. 1', '+-0.3', unit='mm', note='0.4-scale wall at large end'),
    '0_4_scale_wall_at_small_end': Dim(6.35, 'est.: 0.4 x 0.625 in full-scale wall stated in S1 Sec. 1', '+-0.3', unit='mm', note='0.4-scale wall at small end'),
    'full_scale_large_end_flange_od': Dim(406.4, 'S1 Table 2 (stated)', 'nominal', unit='mm', note='full-scale large-end flange OD'),
    'full_scale_large_end_id': Dim(304.8, 'S1 Table 2 (stated)', 'nominal', unit='mm', note='full-scale large-end ID'),
    'full_scale_small_end_flange_od': Dim(254.0, 'S1 Table 2 (stated)', 'nominal', unit='mm', note='full-scale small-end flange OD'),
    'full_scale_small_end_id': Dim(152.4, 'S1 Table 2 (stated)', 'nominal', unit='mm', note='full-scale small-end ID'),
    'full_scale_l1': Dim(596.9, 'S1 Table 2 (23.5 in stated)', 'nominal', unit='mm', note='full-scale L1'),
    'full_scale_l2': Dim(673.1, 'S1 Table 2 (26.5 in stated)', 'nominal', unit='mm', note='full-scale L2'),
    'full_scale_flange_thickness': Dim(12.7, 'S1 Table 2 (stated)', 'nominal', unit='mm', note='full-scale flange thickness'),
    'part_volume': Dim(547790, 'S1 Sec. 3.1 (stated)', 'as modeled', unit='mm3', note='part volume (0.4 scale)'),
    'build_envelope_used': Dim(285, 'S1 Sec. 3.3: part nearly fills 248 x 248 x 285 mm', 'part slightly smaller', unit='mm', note='build envelope used'),
}
d.update({
    'bend_start_from_face': Dim(113, 'S1 Fig. 5, scaled: the cone ends and the bend begins about 0.47 of L1 from the large flange face (scale from ID1 = 121.9 mm on the same drawing)', '+-8', note='axial distance from the large flange face to the start of the bend (0.4 scale)'),
})
v = lambda k: float(d[k].value)

# ---- geometry (0.4-scale part as printed, mm) ----
OD1, ID1 = v('0_4_scale_large_end_flange_od'), v('0_4_scale_large_end_bore_id')
OD2, ID2 = v('0_4_scale_small_end_flange_od'), v('0_4_scale_small_end_bore_id')
L1, L2 = v('0_4_scale_leg_length_l1'), v('0_4_scale_leg_length_l2')
T = v('0_4_scale_flange_thickness')
w1, w2 = v('0_4_scale_wall_at_large_end'), v('0_4_scale_wall_at_small_end')
# S1 Fig. 5: L1 runs from the large flange face to the outer edge of the small flange; L2 from the top of the large
# flange to the small flange face. Small-end axis at x = xs, large-end axis at height za.
xs = L1 - OD2 / 2
za = L2 - OD1 / 2
xb = v('bend_start_from_face')
Rb = xs - xb  # bend centerline radius that closes the two legs
assert abs((za - Rb) - (za - (xs - xb))) < 1e-9 and Rb > OD2 / 2
ro2, ri2 = ID2 / 2 + w2, ID2 / 2
# large flange (x = 0 .. T), bore ID1
fl1 = cq.Workplane("YZ").circle(OD1 / 2).circle(ID1 / 2).extrude(T).translate((0, 0, za))
# expander cone from the flange to the bend: bore ID1 -> ID2, wall w1 -> w2
cone = (cq.Workplane("XY").polyline([(T - 0.01, ID1 / 2), (T - 0.01, ID1 / 2 + w1), (xb, ro2), (xb, ri2)]).close()
        .revolve(360, (0, 0, 0), (1, 0, 0)).translate((0, 0, za)))
# 90-degree bend of radius Rb, from heading +x at (xb, za) to heading -z at (xs, za - Rb)
cz = za - Rb
path = cq.Workplane("XZ").moveTo(xb, za).threePointArc((xb + Rb * math.cos(math.radians(45)), cz + Rb * math.sin(math.radians(45))),
                                                       (xs, cz))
bend = cq.Workplane("YZ", origin=(xb, 0, za)).circle(ro2).circle(ri2).sweep(path, transition="round")
# straight vertical leg down to the small flange (z = 0 .. T)
leg = cq.Workplane("XY").workplane(offset=T - 0.01).center(xs, 0).circle(ro2).circle(ri2).extrude(cz - T + 0.02)
fl2 = cq.Workplane("XY").center(xs, 0).circle(OD2 / 2).circle(ID2 / 2).extrude(T)
body = fl1.union(cone).union(bend).union(leg).union(fl2)
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='pnnl-lpbf-316h-expanded-elbow-microreactor-mockup', sources=S, dims=d,
    name='Expanded elbow pipe (expander and 90-degree elbow in one piece, flanged), 0.4-scale LPBF 316H mock-up',
    catalog_id='pnnl-lpbf-316h-expanded-elbow-microreactor-mockup',
    material='316H',
    process='LPBF',
    grade='B',
    grade_reason='PNNL-38301 tabulates every flange OD, bore, overall length and flange thickness at full and 0.4 scale (Table 2, with the labeled sketch of Fig. 5) and states both wall thicknesses in the text; only the point where the cone ends and the bend begins is scaled from Fig. 5. The model volume lands within about 2 % of the stated 547,790 mm3.',
    plausible=['the cone is drawn as a straight frustum with a linearly thickening wall; the true transition profile may be curved',
               'plain flanges with no bolt holes (none are drawn in S1 Fig. 4-5 or visible in Fig. 36)'],
    pins_down=['0.4-scale flange ODs 162.6 and 101.6 mm, bores 121.9 and 61.0 mm, flanges 5.1 mm thick (S1 Table 2)',
               'overall lengths L1 9.4 in (238.8 mm) and L2 10.6 in (269.2 mm), taking the inch column: the mm column of Table 2 swaps L1 and L2, and the inch values match the proportions of Fig. 5',
               'walls 0.375 in at the large end and 0.625 in at the small end at full scale, x0.4 (S1 sec. 1)',
               'stated part volume 547,790 mm3 (S1 sec. 3.1)'],
    still_guessed=['where the expander ends and the bend begins (+-8 mm), hence the bend radius', 'surface finish and support scars (Fig. 36)'],
    min_wall=3.81,
    min_hole=61.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1.4, 0.55),
    role='Single flanged piece that carries flow from a larger pipe to a smaller one through a 90-degree bend, replacing a separate reducer and elbow in microreactor piping [S1]',
    method='Built from S1 Table 2 at 0.4 scale. From Fig. 5, L1 is taken to the outer edge of the small flange and L2 from the top of the large flange, which places the small-end axis at L1 - OD2/2 and the large-end axis at L2 - OD1/2. The expander is a revolved frustum from the large flange to the start of the bend (bore 121.9 to 61.0 mm, wall 3.81 to 6.35 mm); the 90-degree bend is a swept annulus whose radius closes the two legs; a straight leg runs down to the small flange.',
    section_suggestion='the whole elbow at about 0.09x on D40 (cone wall 0.35 mm), or a full-size 15 mm tall arc segment of the cone or small-leg wall on D40',
    print_note='The 0.4-scale elbow (239 x 163 x 269 mm) is itself a scale model and is far larger than FT-1: whole, it fits only at about 0.09x on D40, where the 3.81 mm cone wall becomes 0.35 mm, near FT-1\'s resolution. A full-size 15 mm tall arc segment of the cone or small-leg wall on D40 checks the real 3.8-6.4 mm wall instead. A whole-part print needs the tall block supports under the bend that PNNL used (S1 Fig. 36).',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
