"""Thin-walled cladding burst-test tube (LPBF 316L, TCR program) (Oak Ridge National Laboratory). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'Handbook of Advanced Manufactured Material Properties from TCR Structure Builds at ORNL - FY 2019 (ORNL/TM-2019/1328, milestone M3CT-19OR06090121)', 'Oak Ridge National Laboratory, Transformational Challenge Reactor (TCR) program', '2019-09-20',
           'https://doi.org/10.2172/1817605',
           'US-gov public domain', 'Table 1 builds (thin-walled tube builds 20190502, 20190507, 20190508 on a Concept Laser M2, no post-processing); Table 2 powder composition; Fig. 3b photo of build 20190502 with the tube array standing on the plate; Sec. 3.5.4 burst test method (~150 mm tubes, zirconia rods, LOCA furnace module, 5 C/s to 1,200 C); Table 6 OD and wall of all 20 tubes; Fig. 22 CT of the pause defect; Fig. 23 LOCA profile of sample 8L12; Fig. 24 burst temperature vs hoop stress; Fig. 25 post-burst photos'),
]
d = {
    'tube_length': Dim(150.0, "S1 Sec. 3.5.4 (stated 'All tubes were ~150 mm long')", '+-5', unit='mm', note='tube length'),
    'tube_od': Dim(9.525, 'S1 Table 6 (stated; samples 2L15, 2L25, 8L15, 8L25)', '+-0.05', unit='mm', note='tube OD (modeled, thinnest variant)'),
    'wall_thickness': Dim(0.254, 'S1 Table 6 (stated)', '+-0.03', unit='mm', note='wall thickness (modeled, thinnest variant)'),
    'tube_od_large': Dim(12.7, 'S1 Table 6 (stated)', '+-0.05', unit='mm', note='tube OD (large variant)'),
    'wall_thick': Dim(0.508, 'S1 Table 6 (stated)', '+-0.03', unit='mm', note='wall thickness (thick variant)'),
    'wall_middle': Dim(0.381, 'S1 Table 6 (stated)', '+-0.03', unit='mm', note='wall thickness (middle variant)'),
    'number_of_tubes_tested': Dim(20, 'S1 Table 6 (stated)', '0', unit='count', note='number of tubes tested'),
}
v = lambda k: float(d[k].value)

# ---- geometry ----
L = v('tube_length')
OD = v('tube_od')
T = v('wall_thickness')
assert v('wall_thick') > v('wall_middle') > T and v('tube_od_large') > OD  # the modeled tube is the thinnest of the five
# One plain straight tube along Z, as built (standing on the plate, S1 Fig. 3b), open at both ends after cutting
# from the base plate (S1 Sec. 3.5.4). The other four OD/wall combinations of S1 Table 6 differ only in OD and wall.
SHAPE = cq.Workplane("XY").circle(OD / 2).circle(OD / 2 - T).extrude(L)

part = Part(
    slug='ornl-tcr-lpbf-316l-thin-wall-fuel-clad-burst-tubes', sources=S, dims=d,
    name='Thin-walled cladding burst-test tube (LPBF 316L, TCR program; 9.525 mm OD x 0.254 mm wall x 150 mm, thinnest of five variants)',
    catalog_id='ornl-tcr-lpbf-316l-thin-wall-fuel-clad-burst-tubes',
    material='316L',
    process='LPBF (Concept Laser M2)',
    grade='B',
    grade_reason=('The tube is fully set by three stated numbers. S1 Table 6 gives the OD and wall thickness of every tube, and S1 '
                  'Sec. 3.5.4 says all tubes were ~150 mm long. A plain tube has no other features. Only the length carries a '
                  'tilde (~150 mm, +-5 mm assumed).'),
    plausible=[],
    pins_down=['OD 9.525 mm and wall 0.254 mm of the modeled variant, and the other four OD/wall combinations (S1 Table 6)',
               'length ~150 mm (S1 Sec. 3.5.4)', 'plain tube built standing on the plate and cut off it (S1 Fig. 3b, Sec. 3.5.4)'],
    still_guessed=['exact length of each tube (stated as ~150 mm)', 'as-built surface roughness and the local wall thinning at the pause defect of build 20190502 (not modeled)'],
    min_wall=0.254,
    min_hole=9.017,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='LOCA-type burst-test specimen for printed 316L thin-walled cladding in the Transformational Challenge Reactor (TCR) program [S1]',
    method=('S1 Table 6 lists all 20 burst tubes, from builds 20190502 and 20190508 on both lasers of the Concept Laser M2, in five '
            'OD/wall combinations: 12.7 x 0.508, 12.7 x 0.381, 9.525 x 0.508, 9.525 x 0.381 and 9.525 x 0.254 mm. All are ~150 mm '
            'long (S1 Sec. 3.5.4). The model is the thinnest variant, 9.525 mm OD x 0.254 mm wall (samples 2L15, 2L25, 8L15, 8L25), '
            'as a plain tube along Z, the build direction in the S1 Fig. 3b photo. The others differ only in OD and wall. The '
            'zirconia rod and fittings used in the test are not part of the printed article and are not modeled.'),
    section_suggestion='full-size 15 mm tall rings of the five OD/wall variants (9.525 and 12.7 mm OD, 0.254-0.508 mm walls) standing on the D40 plate',
    print_note=('The 150 mm tube does not fit FT-1 at full length: lying diagonally on T3 it fits only at 0.75x, and that would thin the '
                '0.254 mm wall to 0.19 mm, below FT-1\'s resolution. Print full-size short sections instead: 15 mm tall rings '
                'standing vertical, as the originals were built. One 9.525 mm ring fits the D25 plate. The five OD/wall variants '
                'fit together on the D40 plate (two 12.7 mm and three 9.525 mm rings around the center). The 0.254 mm wall is about '
                'three 76 um laser spots wide, near FT-1\'s resolution, so it tests the thinnest wall FT-1 can close. The 0.381 and '
                '0.508 mm walls are the comparison.'),
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
