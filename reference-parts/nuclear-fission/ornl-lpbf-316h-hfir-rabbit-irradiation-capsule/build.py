"""Irradiation capsule ('rabbit'): printed thin-wall housing plus two printed end caps (one solid, one perforated for helium backfill) (Oak Ridge National Laboratory (DOE-NE AMMT program, Component Manufacturing and Demonstrations from AM 316 SS work package)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Qualification of an Additively Manufactured Irradiation Capsule for the High Flux Isotope Reactor (ORNL/TM-2025/3953)', 'Oak Ridge National Laboratory, DOE-NE AMMT program', '2025-07',
           'https://www.osti.gov/biblio/2588255 (full text https://www.osti.gov/servlets/purl/2588255)',
           'US-gov public domain', 'Fig. 1 schematic of a standard HFIR rabbit; Fig. 2 24 housings and 22 end caps after removal, counterbores; Fig. 3 assembled capsules and weld cross section; Fig. 4 capsule R2-13 after ~1 dpa; Appendix A irradiation fabrication file (bore, holder OD, gas gap, facility, fluence, component masses)'),
    Source('S2', '3D-printed steel capsules endure nuclear reactor testing', 'Oak Ridge National Laboratory (news release)', '2025-07-18',
           'https://www.ornl.gov/news/3d-printed-steel-capsules-endure-nuclear-reactor-testing',
           'US-gov public domain', 'photo caption: 40 capsules printed on one square build plate; two capsules tested in HFIR for a month-long irradiation'),
    Source('S3', 'Oak Ridge National Laboratory Creates First 3-D Printed Rabbit Capsule for Use in Test Reactor', 'US DOE Office of Nuclear Energy', '2025-01-15',
           'https://www.energy.gov/ne/articles/oak-ridge-national-laboratory-creates-first-3-d-printed-rabbit-capsule-use-test-reactor',
           'US-gov public domain', 'first insertion of a printed capsule in HFIR for nearly a month'),
    Source('S5', 'Four ways 3D-printing innovations are fueling the future of nuclear energy', 'Oak Ridge National Laboratory (news feature)', '2025-07-23',
           'https://www.ornl.gov/news/four-ways-3d-printing-innovations-are-fueling-future-nuclear-energy/',
           'US-gov public domain', '316H capsules sealed and pressure tested to 6,000 psi before HFIR insertion; 40 capsules on one board (photo)'),
    Source('S4', 'Additively Manufactured Pressure Limiting Irradiation Capsule for the High Flux Isotope Reactor (ORNL/TM-2025/4179)', 'Oak Ridge National Laboratory, DOE-NE AMMT program', '2025-09',
           'https://www.osti.gov/biblio/3002136 (full text https://www.osti.gov/servlets/purl/3002136)',
           'US-gov public domain', 'Fig. 3 PLS schematic and wall variants; Table 1 PLS wall dimensions; Fig. 4 dilation of 40 capsules; Fig. 5 48 full-length capsules; Fig. 8 burst pressures; Fig. 9 20 component sets on one plate; Fig. 10 EB-welded caps; Fig. 12 prototypic capsule components'),
    Source('S6', 'AMMT FY23 HFIR Irradiation Test Matrix - Supported by the Design of a Miniature Bend Bar Irradiation Vehicle (ORNL/TM-2023/3037)', 'Oak Ridge National Laboratory', '2023-08',
           'https://www.osti.gov/biblio/1996657',
           'US-gov public domain', 'standard HFIR rabbit capsules are 64 mm long aluminum cylinders; housing inner diameter 9.519 mm in the thermal models'),
    Source('S7', 'Advanced Materials and Manufacturing Technologies (AMMT) program roadmap, 2025 update', 'US DOE Office of Nuclear Energy, AMMT program (national laboratory report)', '2025',
           'https://doi.org/10.2172/3001694',
           'US-gov public domain', 'states that a printed 316H specimen capsule completed the HFIR insertion-qualification sequence as a safety-critical HFIR pressure boundary, the first AM component reported qualified for that role (found by the Edison advanced-reactors run, edison/advanced-reactors)'),
]
d = {
    'housing_od': Dim(11.0, "S1 Sec. 2 (stated 'around 11 mm') and S1 Fig. 1 ('~11 mm')", '+-0.2', unit='mm', note='housing OD'),
    'housing_bore_id': Dim(9.52, 'S1 App. A (stated 9.520 mm for R2-13 and R2-15); S6 uses 9.519 mm in the thermal models', '+-0.01', unit='mm', note='housing bore ID (sets the 0.185 mm gas gap to the holder)'),
    'housing_wall_thickness': Dim(0.55, 'S1 Sec. 2 (stated: the 0.55 mm trial wall was chosen)', '+-0.05', unit='mm',
                                  note='recorded, not used directly: with the stated 11 mm OD and 9.52 mm bore the modeled wall is 0.74 mm (see method)'),
    'end_counterbore_id': Dim(10.0, 'S1 Sec. 2 (stated 10.00 mm)', '+-0.01', unit='mm', note='end counterbore ID'),
    'end_cap_od': Dim(9.95, 'S1 Sec. 2 (stated: best-fit printed cap OD)', '+-0.01', unit='mm',
                      note='modeled at the 10.00 mm counterbore so the welded cap fuses with the housing (0.025 mm radial clearance closed)'),
    'specimen_holder_od': Dim(9.15, 'S1 App. A (stated)', '+-0.01', unit='mm', note='specimen holder OD (mating part, not modeled)'),
    'overall_capsule_length': Dim(64, 'S6 (standard HFIR rabbit length, stated) applied to the AM rabbit, which replicates the standard design [S1]; S1 Fig. 1 gives ~63.5 mm; S1 Fig. 4c side view scaled against the 11 mm OD gives 62 +-3 mm', '+-3', unit='mm', note='overall capsule length (housing with flush caps)'),
    'cap_length': Dim(3.49, 'S1 Fig. 3b SEM cross section, scaled from its 2 mm scale bar (bottom face to boss top)', '+-0.2', unit='mm', note='end cap length = counterbore depth'),
    'cap_base_t': Dim(1.95, 'S1 Fig. 3b SEM, scaled from the 2 mm scale bar (cap bottom face to groove floor)', '+-0.15', unit='mm', note='solid base of the cap under the groove'),
    'cap_lip_w': Dim(0.49, 'S1 Fig. 3b SEM, scaled from the 2 mm scale bar', '+-0.1', unit='mm', note='radial width of the cap rim that is fused to the housing end'),
    'cap_groove_w': Dim(1.32, 'S1 Fig. 3b SEM, scaled from the 2 mm scale bar; S1 Fig. 3a photo shows the same ring groove', '+-0.15', unit='mm', note='radial width of the annular weld-relief groove'),
    'cap_boss_d': Dim(6.3, 'S1 Fig. 3b SEM (5.9-6.3) and S1 Fig. 3a photo (~0.58 of the OD), scaled', '+-0.4', unit='mm', note='central boss diameter'),
    'backfill_hole_d': Dim(0.5, 'est.: S1 Fig. 3a shows a pin-size hole in the perforated cap, ~0.04 of the cap face across', '+-0.2', unit='mm', note='helium backfill perforation (later closed by a weld bead)'),
    'housing_mass': Dim(10.83, 'S1 App. A (stated 10.831 and 10.852 g)', '+-0.02', unit='g', note='housing mass'),
    'two_end_caps_mass': Dim(3.56, 'S1 App. A (stated 3.565 and 3.547 g; solid caps 1.794/1.785 g, perforated 1.771/1.762 g)', '+-0.02', unit='g', note='two end caps mass'),
}
v = lambda k: float(d[k].value)
refpart.DENSITY.setdefault('316H', 7.95)

# ---- geometry: the welded capsule, built along z (solid cap at z=0, perforated cap at the top), then laid along x ----
L = v('overall_capsule_length')
R_o, R_b, R_cb = v('housing_od') / 2, v('housing_bore_id') / 2, v('end_counterbore_id') / 2
hc, tb = v('cap_length'), v('cap_base_t')
r_lip_in = R_cb - v('cap_lip_w')
r_boss = v('cap_boss_d') / 2


def housing():
    h = cq.Workplane("XY").circle(R_o).circle(R_b).extrude(L)
    cb = cq.Workplane("XY").circle(R_cb).extrude(hc)
    return h.cut(cb).cut(cb.translate((0, 0, L - hc)))


def cap(perforated):
    """Cap with its flat face at z=0 (toward the specimens) and the groove and boss facing +z (outside)."""
    c = cq.Workplane("XY").circle(R_cb).extrude(tb)
    c = c.union(cq.Workplane("XY").workplane(offset=tb).circle(R_cb).circle(r_lip_in).extrude(hc - tb))
    c = c.union(cq.Workplane("XY").workplane(offset=tb).circle(r_boss).extrude(hc - tb))
    if perforated:
        c = c.cut(cq.Workplane("XY").workplane(offset=-1).circle(v('backfill_hole_d') / 2).extrude(hc + 2))
    return c


H = housing()
cap_bot = cap(False).mirror("XY").translate((0, 0, hc))  # solid cap, outer face at z=0
cap_top = cap(True).translate((0, 0, L - hc))  # perforated cap, outer face at z=L
SHAPE = H.union(cap_bot).union(cap_top)
# lay the capsule along x for the render (it was printed upright; orientation does not change the FT-1 check)
SHAPE = SHAPE.rotate((0, 0, 0), (0, 1, 0), 90)
vol_h = H.val().Volume()
vol_c = cap(False).val().Volume()
mass_h, mass_c = vol_h / 1000 * 7.95, vol_c / 1000 * 7.95

part = Part(
    slug='ornl-lpbf-316h-hfir-rabbit-irradiation-capsule', sources=S, dims=d,
    name="HFIR irradiation capsule ('rabbit'): LPBF 316H housing with two printed end caps (solid and perforated)",
    catalog_id='ornl-lpbf-316h-hfir-rabbit-irradiation-capsule',
    material='316H',
    process='LPBF',
    grade='B',
    grade_reason=('The housing OD (~11 mm), bore (9.520 mm), end counterbore (10.00 mm) and cap OD (9.95 mm) are stated in S1, '
                  'the 64 mm standard length in S6 (S1 Fig. 1: ~63.5 mm), and the component masses are tabulated (S1 App. A). '
                  "The end cap's profile (rim, weld-relief groove, central boss) is scaled from S1's SEM cross section with its "
                  '2 mm scale bar, so that detail is grade C.'),
    plausible=['the 0.5 mm helium backfill hole size (S1 shows a pin-size hole; size not stated)'],
    pins_down=['housing OD ~11 mm, bore 9.520 mm, counterbores 10.00 mm, cap OD 9.95 mm (S1, stated)',
               'overall length 64 mm for the standard rabbit the AM design replicates (S6), checked against S1 Fig. 1 and the side view S1 Fig. 4c',
               'end cap profile: a flat inner face, a thin rim fused to the housing end by the autogenous TIG weld, an annular groove and a central boss (S1 Fig. 3a-b)',
               'component masses: housing 10.83 g, caps 1.76-1.79 g each (S1 App. A), used as a check below'],
    still_guessed=['the housing wall: S1 states a 0.55 mm wall was chosen, but an 11 mm OD over the 9.520 mm bore of S1 App. A gives 0.74 mm; '
                   'the model keeps the stated OD and bore, and its housing mass is within 8 % of the weighed one (a 0.55 mm wall would be 16-22 % light)',
                   'the exact length (64 mm standard; +-3 mm)', 'the backfill hole diameter', 'the weld bead shape (caps modeled fused flush with the housing ends)'],
    min_wall=0.50,
    min_hole=0.5,
    section_axis='y',
    section_at=0.0,
    view=(1, -1.6, 0.9),
    role='Sealed pressure and containment barrier that holds materials test specimens and their holder in helium during irradiation in HFIR; replaces the conventionally machined and welded aluminum rabbit, of which HFIR uses up to about 600 per year [S1][S2]',
    method=(f'Axisymmetric model of the welded capsule (printed upright, S2 shows 40 capsules standing on one plate; laid along x here for the render). '
            f'The housing is a 64 mm tube, 11.0 mm OD over the 9.520 mm bore, counterbored to 10.00 mm at both ends to the cap length. '
            f'Both caps are seated in the counterbores with their flat face toward the specimens; the outer face has the thin rim that '
            f'the autogenous TIG weld fuses to the housing end, an annular weld-relief groove and a central boss, all scaled from the '
            f'SEM section in S1 Fig. 3b (2 mm scale bar). The caps are modeled at the counterbore diameter so the welded assembly is one '
            f'solid; the perforated (top) cap keeps its backfill hole open as printed. The specimen holder (9.15 mm OD) is not modeled.\n\n'
            f'Mass check at 7.95 g/cm3: the modeled housing is {mass_h:.2f} g against 10.83-10.85 g weighed (S1 App. A), and one cap '
            f'{mass_c:.2f} g against 1.76-1.79 g. The cap profile scaled from the SEM matches its weighed mass; the housing is '
            f'{100 * (mass_h / 10.83 - 1):+.0f} %, which an OD of about 10.9 mm (within "around 11 mm") would close.'),
    section_suggestion='one end, full size: the top 15 mm of the housing with the perforated cap seated, upright on the D25 plate (11 mm across)',
    print_note=('The capsule is 11 x 11 x 64 mm, so it fits the T3 plate full size only lying down, which puts the 9.5 mm bore '
                'roof in overhang. Print it the way ORNL did instead, upright: on FT-1 that means a full-size end section, the last '
                '15 mm of the housing with its counterbore, upright on D25, and the end caps on their flat faces (10 mm across, '
                '3.5 mm tall). The 0.5 mm wall at the counterbore is near FT-1\'s resolution and the 0.5 mm backfill hole will need '
                'drilling out.'),
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.02, angtol=0.2)
