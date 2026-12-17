"""WAAM HIP build cans A and B: concentric single-bead thin walls with 60 deg inclined sections; can B sealed with a welded 1/4 in annular top plate and a weld tube (Oak Ridge National Laboratory (DOE-NE AMMT program, large-scale DED work package)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', 'In Situ Monitoring Assisted Large-Scale Additive Manufacturing of Mild Steel and 316L Alloys for Nuclear Applications (ORNL/TM-2023/3090, milestone M3CR-22OR0402031)', 'Oak Ridge National Laboratory, DOE-NE Advanced Materials and Manufacturing Technologies (AMMT) program', '2023-09',
           'https://doi.org/10.2172/2007714',
           'US-gov public domain', 'Sec. 3.2.2: Fig. 3.4 CAD of can A (60 deg inclined walls), Fig. 3.5 views of can A, Fig. 3.6 CAD steps and section of can B (lip, sheet-metal top, enclosed volume), Fig. 3.7 photo of cans A and B; Table 3.1 heights, max OD, min ID and termination; Sec. 4.2 WAAM monitoring; Sec. 5 conclusions'),
]
d = {
    'can_b_height': Dim(342.9, 'S1 Table 3.1 (stated 13.5 in)', '+-3', unit='mm', note='can B height'),
    'can_b_od_max': Dim(254.0, 'S1 Table 3.1 (stated 10 in)', '+-3', unit='mm', note='can B OD max'),
    'can_b_id_min': Dim(101.6, 'S1 Table 3.1 (stated 4.0 in)', '+-2', unit='mm', note='can B ID min'),
    'top_annular_plate_thickness': Dim(6.35, 'S1 Table 3.1 (stated 1/4 in)', '+-0.3', unit='mm', note='top annular plate thickness'),
    'wall_inclination_from_vertical': Dim(60, "S1 Sec. 3.2.2 (stated for can A, 60 deg inward and outward inclined walls); can B's Fig. 3.6 transitions agree", '+-10', unit='deg', note='wall inclination from vertical'),
    'neck_od': Dim(212.0, 'S1 Fig. 3.6 section scaled from the 10 in OD (229 vs 274 px)', '+-8', unit='mm', note='neck OD'),
    'top_neck_height': Dim(47.0, 'S1 Fig. 3.6 section scaled (49 px)', '+-6', unit='mm', note='top neck height'),
    'bottom_neck_height': Dim(37.0, 'S1 Fig. 3.6 section scaled (39 px)', '+-6', unit='mm', note='bottom neck height'),
    'top_plate_od': Dim(223.0, 'S1 Fig. 3.6 section scaled (241 px)', '+-8', unit='mm', note='top plate OD'),
    'substrate_square_side': Dim(292.0, 'S1 Fig. 3.6 section scaled (315 px)', '+-15', unit='mm', note='substrate square side'),
}
v = lambda k: float(d[k].value)

# ---- geometry ----
SHAPE = None

# shape notes: Two concentric single-bead walls standing on a square substrate: a straight inner tube (4.0 in ID) and an outer wall with a narrow neck at the bottom, a 60 deg (from vertical) outward cone to the 10 in maximum OD, a tall straight section, an inward cone and a narrow top neck; a 1/4 in annular plate closes the top of the annulus and a small weld tube rises from the plate. The annulus between the walls is the enclosed powder volume.
# grade hint: C: Table 3.1 states height, max OD, min ID and the 1/4 in plate; necks and plate OD scaled from the Fig. 3.6 CAD section; wall thickness and weld tube estimated
part = Part(
    slug='ornl-waam-mild-steel-concentric-hip-can', sources=S, dims=d,
    name='WAAM HIP build cans A and B: concentric single-bead thin walls with 60 deg inclined sections; can B sealed with a welded 1/4 in annular top plate and a weld tube',
    catalog_id='ornl-waam-mild-steel-concentric-hip-can',
    material='ER70S-6 low-carbon (mild) steel wire, 70 ksi, 0.045 in diameter [S1 Sec. 3.2.2]',
    process='WAAM (wire-arc DED, GMAW)',
    grade='D',
    grade_reason='',
    plausible=[],
    pins_down=[],
    still_guessed=[],
    min_wall=None,
    min_hole=None,
    section_axis='y',
    view=(1, -1, 0.8),
    role='Printed thin-walled pressure vessel used as a HIP can: the enclosed volume between the two concentric walls is to be powder filled and HIPed; mild steel is targeted for nuclear manufacturing aids such as cans, 316L for final components [S1 Abstract, Sec. 3.2.2, Sec. 5]',
    method='',
    section_suggestion='',
    print_note='',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
