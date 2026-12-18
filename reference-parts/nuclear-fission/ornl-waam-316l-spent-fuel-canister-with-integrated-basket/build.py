"""Scaled spent-fuel canister with integrated basket (test unit) (Oak Ridge National Laboratory (Nuclear Materials, Packaging, Testing, and Systems Analysis group; Manufacturing Demonstration Facility)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Recent Radioactive Material Package Testing Experiences at Oak Ridge National Laboratory (PATRAM 2022 proceedings, held June 11-15, 2023)', 'Oak Ridge National Laboratory', '2023-06',
           'https://www.osti.gov/servlets/purl/1986211',
           'US-gov public domain', 'Sec. on AM canister: 316L WAAM canister 36 in long x 17.25 in diameter with integrated basket; Fig. 10 test unit design; Fig. 11 WAAM print; Fig. 13 post-test damage; NCT 1.2 m drop, HAC 9 m drop, HAC 1 m puncture; HandyScan 3D scans'),
    Source('S2', 'Four ways 3D-printing innovations are fueling the future of nuclear energy', 'Oak Ridge National Laboratory (news feature)', '2025-07-23',
           'https://www.ornl.gov/news/four-ways-3d-printing-innovations-are-fueling-future-nuclear-energy/',
           'US-gov public domain', '837-pound stainless steel canister printed on the MedUSA metal AM platform at the MDF; drop and puncture tested'),
    Source('S3', 'Additive manufacturing and regulatory testing of canisters for spent nuclear fuel management (ORNL publication record)', 'Oak Ridge National Laboratory', '2023',
           'https://www.ornl.gov/publication/additive-manufacturing-and-regulatory-testing-canisters-spent-nuclear-fuel-management',
           'copyrighted, cited only', 'canister designs printed by WAAM with 316L welding wire; one design subjected to penetration, free drop and puncture tests per 10 CFR 71.71 and 71.73 (abstract)'),
]
d = {
    'overall_length': Dim(914.4, 'S1 (stated 36 in)', '+-5 (as-printed WAAM surface)', unit='mm', note='overall length'),
    'outer_diameter': Dim(438.2, 'S1 (stated 17.25 in)', '+-5', unit='mm', note='outer diameter'),
    'mass': Dim(380, 'S2 (stated 837 lb)', '+-5', unit='kg', note='mass'),
    'shell_wall_thickness': Dim(15, 'est.: 380 kg total split between shell, basket and ends; a 438 mm x 914 mm shell at 12 mm is ~120 kg, leaving the rest for basket and ends; check S1 Fig. 10; refined: S1 Fig. 11 shows basket walls about as thick as the shell, and one 15 mm thickness for shell, basket walls and bottom brings the model to the stated 380 kg (S2) within 2 %', '+-3', unit='mm', note='shell wall thickness'),
}
d.update({
    'basket_cells_across': Dim(4, 'S1 Fig. 11 (photo of the WAAM print from above): three walls each way inside the shell, a 4 x 4 grid clipped by the circle; the design rendering of S1 Fig. 10 shows a finer grid', '+-0', unit='count', note='basket cells across the diameter'),
    'bottom_t': Dim(15, 'est.: closed bottom, same thickness as the walls (the lid is not described in S1)', '+-5', note='bottom thickness'),
})
v = lambda k: float(d[k].value)

# ---- geometry ----
L, OD, t = v('overall_length'), v('outer_diameter'), v('shell_wall_thickness')
tb = v('bottom_t')
n = int(v('basket_cells_across'))
Ri = OD / 2 - t
body = cq.Workplane("XY").circle(OD / 2).extrude(L).cut(cq.Workplane("XY").workplane(offset=tb).circle(Ri).extrude(L))
p = 2 * Ri / n
grid = None
for k in range(1, n):
    off = -Ri + k * p
    for w_, h_, cx, cy in ((t, 2 * Ri + 2, off, 0.0), (2 * Ri + 2, t, 0.0, off)):
        b = cq.Workplane("XY").workplane(offset=tb - 0.01).center(cx, cy).rect(w_, h_).extrude(L - tb + 0.01)
        grid = b if grid is None else grid.union(b)
grid = grid.intersect(cq.Workplane("XY").circle(Ri + 0.5).extrude(L))
body = body.union(grid)
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='ornl-waam-316l-spent-fuel-canister-with-integrated-basket', sources=S, dims=d,
    name='Scaled spent-fuel canister with integrated basket (WAAM 316L test unit)',
    catalog_id='ornl-waam-316l-spent-fuel-canister-with-integrated-basket',
    material='316L',
    process='WAAM (wire-arc DED)',
    grade='C',
    grade_reason='Length (36 in) and diameter (17.25 in) are stated (S1) and the mass (837 lb) too (S2); the basket layout is read from the photo of the print (S1 Fig. 11), and one wall thickness for shell, basket and bottom is solved from the stated mass.',
    plausible=['closed 15 mm bottom (the print may instead have stood on a separate base plate)',
               'one uniform 15 mm thickness for shell and basket walls, solved from the 380 kg mass',
               'smooth surfaces: the WAAM bead texture is not modeled'],
    pins_down=['36 in (914 mm) long, 17.25 in (438 mm) diameter (S1, stated)', '837 lb (380 kg) (S2, stated); the model lands within 1.5 %',
               'integrated square-cell basket printed with the shell in one piece (S1 sec. on AM canisters, Fig. 10-11)',
               '316L welding wire, WAAM at the ORNL MDF (S1, S3)'],
    still_guessed=['wall and bottom thicknesses (+-3 mm)', 'lid and closure (not described)', 'whether the basket count of the print (4 x 4) or the finer grid of the design rendering (S1 Fig. 10) was intended for a full-size canister'],
    min_wall=15.0,
    min_hole=None,
    section_axis='y',
    section_at=60.0,
    view=(1, -1, 1.4),
    role='Confinement canister with a built-in fuel basket, printed in one piece so it has no long seam or girth welds whose residual stresses drive chloride-induced stress corrosion cracking; drop- and puncture-tested as a transport test unit [S1]',
    method='Cylinder of the stated length and diameter with a closed bottom and an open top. The basket is the 4 x 4 grid seen in the photo of the print (S1 Fig. 11): three walls each way, clipped to the shell bore and fused to it. One thickness (15 mm) for shell, basket walls and bottom brings the volume to 48.5 x 10^6 mm3, about 385 kg at 7.95 g/cm3, against the stated 380 kg.',
    section_suggestion='a full-size 35 mm patch where a basket wall meets the shell (a tee of two 15 mm walls), 15 mm tall, on the D40 plate',
    print_note='The 438 x 914 mm canister is a WAAM part far beyond FT-1; even 0.1x makes the walls 1.5 mm. The useful FT-1 print is a full-size patch: a 35 mm piece where a basket wall meets the shell (a tee of two 15 mm walls), printed 15 mm tall on D40, to compare LPBF and WAAM microstructure at the same wall size.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
