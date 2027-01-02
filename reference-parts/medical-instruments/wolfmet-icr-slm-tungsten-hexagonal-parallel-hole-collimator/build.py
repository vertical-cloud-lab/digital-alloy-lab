"""SLM tungsten hexagonal parallel-hole gamma-camera collimator (Wolfmet / M&I Materials, for the Royal Marsden and
Institute of Cancer Research), from Gear et al. 2019 (EJNMMI Physics 6:1). Reconstruction for digital-alloy-lab
issue 580 (medical instruments, dental and other devices). The paper states the outer size, thickness, hole count,
hole size and septal thickness, so the whole collimator is drawn hole for hole.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Characterisation of the attenuation properties of 3D-printed tungsten for use in gamma camera "
           "collimation (EJNMMI Physics 6:1)", "Gear JI, Taprogge J, White O, Flux GD", "2019-01-07",
           "https://doi.org/10.1186/s40658-018-0238-3", "CC BY 4.0 (cited only; no figure reproduced)",
           "Methods: 'The 10-mm-thick collimator measured 55 x 55 mm and comprised 1380 1.3 mm hexagonal parallel "
           "holes with nominal septal thickness of 0.2 mm'; printed by Wolfmet (M&I Materials) on an EOS M280, 370 W, "
           "80 um spot, 30 um layers, rotated scan with a contour pass (strategy D). Fig. 3b photo of the collimator "
           "(square block, hole field to within a thin solid rim). Monte Carlo match: 80 % density, septa +10 %"),
    Source("S2", "21 CFR 892.1100 Scintillation (gamma) camera", "eCFR / US FDA", "2025",
           "https://www.ecfr.gov/current/title-21/section-892.1100", "US-gov public domain",
           "classification of the camera the collimator belongs to (Class I)"),
]
d = {
    "outer": Dim(55.0, "S1 Methods (stated): 55 x 55 mm", "+-0.3 mm (est.: S1 found printed disks 20 % over "
                 "nominal thickness on average; outer size not measured)"),
    "thickness": Dim(10.0, "S1 Methods (stated): 10 mm thick (hole length)", "+-0.3 mm"),
    "hole_ff": Dim(1.3, "S1 Methods (stated): 1.3 mm hexagonal holes; taken as across flats, the usual way "
                   "collimator hole size is quoted (SIMIND, maker data sheets)", "+-0.05 mm",
                   note="if 1.3 mm were across corners the pitch would be 1.33 mm and 1380 holes would leave a "
                        "4.6 mm rim, which S1 fig. 3b does not show"),
    "septum": Dim(0.2, "S1 Methods (stated): nominal septal thickness 0.2 mm", "+0.02 mm (S1's Monte Carlo match "
                  "used 0.22 mm, i.e. +10 %)"),
    "n_holes": Dim(1380, "S1 Methods (stated): 1380 holes", "exact", unit="holes"),
    "pitch": Dim(1.5, "derived: hole across flats + septum (1.3 + 0.2 mm), center to center across the flats",
                 "+-0.02 mm"),
    "n_columns": Dim(40, "derived: a hexagonal array of 40 columns holding 35 and 34 holes in turn gives exactly the "
                     "stated 1380 holes and fills 52.2 x 52.3 mm of the 55 mm square; no other column count at the "
                     "1.5 mm pitch gives 1380 inside 55 mm", "exact if the field is a full hex array", unit="columns"),
    "holes_long_col": Dim(35, "derived (see n_columns)", "exact", unit="holes"),
}
v = lambda k: float(d[k].value)
p, ff, T, A = v("pitch"), v("hole_ff"), v("thickness"), v("outer")
dx = p * math.sqrt(3) / 2  # column spacing (flats of each hexagon face its neighbors along y)
ncol, nlong = int(v("n_columns")), int(v("holes_long_col"))
pts = []
for i in range(ncol):
    n = nlong if i % 2 == 0 else nlong - 1
    y0 = -(n - 1) * p / 2
    pts += [((i - (ncol - 1) / 2) * dx, y0 + j * p) for j in range(n)]
assert len(pts) == int(v("n_holes")), len(pts)
corner = ff / math.cos(math.radians(30))  # across-corners size of a 1.3 mm across-flats hexagon
# one sketch: the 55 mm square minus 1380 hexagons (vertices on +-x, flats on +-y), extruded 10 mm
body = cq.Workplane("XY").rect(A, A).pushPoints(pts).polygon(6, corner).extrude(T)
field_x = (ncol - 1) * dx + corner
field_y = (nlong - 1) * p + ff
rim = min(A - field_x, A - field_y) / 2

part = Part(
    slug="wolfmet-icr-slm-tungsten-hexagonal-parallel-hole-collimator",
    name="SLM tungsten parallel-hole gamma-camera collimator, 1380 hexagonal holes (Wolfmet for the Royal Marsden / "
         "ICR; 55 x 55 x 10 mm, small-animal Tc-99m imaging)",
    catalog_id="wolfmet-icr-slm-tungsten-hexagonal-parallel-hole-collimator", material="W", process="SLM (LPBF)",
    grade="B",
    grade_reason="the outer size (55 x 55 mm), thickness (10 mm), hole count (1380), hole size (1.3 mm hexagonal) "
                 "and nominal septum (0.2 mm) are all stated in S1's Methods. Derived, not stated: the 1.5 mm pitch, "
                 "the layout of 40 columns of 35 and 34 holes (the only hexagonal array at that pitch that gives "
                 f"1380 holes inside 55 mm), and so the {rim:.2f}-1.4 mm solid rim. Assumed: 1.3 mm is across "
                 "the flats. S1's photo (fig. 3b) agrees: a square block with the hole field running to a thin rim.",
    sources=S, dims=d,
    plausible=["the orientation of the hexagons (flats facing along one edge of the square)",
               "a plain rim with square corners: no chamfers, mounting holes or engraving drawn (none are "
               "visible in S1 fig. 3b at its resolution)"],
    pins_down=["a 55 x 55 x 10 mm tungsten block with 1380 parallel hexagonal holes 1.3 mm across and 0.2 mm septa, "
               "i.e. about 67 % open area and a hole length-to-size ratio of 7.7 (S1)",
               "the build: EOS M280, 370 W, 80 um spot, 30 um layers, rotated hatch plus a contour pass (S1)",
               "the as-built behavior: Monte Carlo matched 80 % density and 0.22 mm septa (S1)"],
    still_guessed=["whether 1.3 mm is across flats (assumed) or across corners",
                   "the exact hole-field layout and rim width (derived from the hole count, not stated)",
                   "the build orientation (S1 printed its test disks with the thin section in the septa's plane, "
                   "which suggests holes vertical) and any supports or base removed after printing"],
    min_wall=v("septum"), min_hole=v("hole_ff"), section_axis="y", view=(1, -1.15, 0.95),
    role="A parallel-hole collimator for a gamma camera: the tungsten septa absorb any 140 keV Tc-99m photon not "
         "traveling nearly along a hole, so the detector sees a projection of the activity. Printed by Wolfmet for the "
         "Royal Marsden and ICR to test whether SLM tungsten can replace cast lead for small, bespoke collimators "
         "(small-animal planar imaging and molecular-radiotherapy dosimetry).",
    method="""
1. S1 states the collimator: 55 x 55 mm, 10 mm thick, 1380 hexagonal parallel holes of 1.3 mm with 0.2 mm septa.
   The hole size is taken across the flats, so the pitch is 1.5 mm and the columns are 1.30 mm apart.
2. The stated 1380 holes fix the layout: 40 columns holding 35 and 34 holes in turn is the only hexagonal array at
   the 1.5 mm pitch that gives exactly 1380 holes inside the 55 mm square. It fills 52.2 x 52.3 mm, leaving a solid
   rim of about 1.4 mm, which matches the thin rim in S1's fig. 3b photo.
3. The model is one sketch (the 55 mm square minus 1380 hexagons) extruded 10 mm, hole for hole, at full size.
""",
    section_suggestion="a 55 x 40 mm strip of the collimator at its full 10 mm height (about 1000 holes) on the T3 "
                       "plate, or a 25 x 25 mm corner on the D40 plate",
    print_note="""
At 55 x 55 x 10 mm the whole collimator does not fit FT-1's beds (it is wider than the T3 plate's 47 mm depth and the
D40 plate's 35.8 mm circle), but its full 10 mm height fits under the T3 plate's 11 mm. Print a full-height strip
55 x 40 mm (or a 25 x 25 mm corner on the D40 plate) holes vertical, as S1's builder did, so every septum is a
vertical wall with no overhang. The 0.2 mm septa sit right at FT-1's 'below resolution' line (0.20 mm, est.) with
its 76 um spot, so this is a hard but honest test: S1's own print came out at about 0.22 mm and 80 % effective
density. The 1.3 mm hexagonal holes are open channels 10 mm long and clear of powder easily. Tungsten is the real
material; in 316L or 17-4PH the part is a geometry test only (no useful attenuation).
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.02, angtol=0.2)
