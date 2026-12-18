"""Wolfmet SLM tungsten parallel-hole collimator for the University of Liverpool / Royal Marsden DEPICT CZT camera
(array of 0.6 mm holes). Reconstruction for digital-alloy-lab issue 580. Only the hole size is stated, so the
remaining dimensions are estimates (grade D). Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Development of tungsten collimators may advance medical imaging", "Imaging Technology News", "2019-09-04",
           "https://www.itnonline.com/article/development-tungsten-collimators-may-advance-medical-imaging",
           "copyrighted, cited only",
           "text: parallel-hole collimator for a CZT detector 'with an active area comprising an array of 0.6 mm holes'; "
           "Wolfmet SLM, alloy 90-97 % tungsten; for the DEPICT molecular-radiotherapy dosimetry imager. "
           "Photo (not copied) shows a small square block"),
    Source("S2", "Characterisation of a CZT detector for dosimetry of molecular radiotherapy (JINST 12 P03001)",
           "University of Liverpool", "2017-03-01", "https://doi.org/10.1088/1748-0221/12/03/P03001",
           "copyrighted, cited only", "context: the CZT detector the collimator serves (abstract only; not read in full)"),
    Source("S3", "21 CFR 892.1100 Scintillation (gamma) camera", "eCFR / US FDA", "2025",
           "https://www.ecfr.gov/current/title-21/section-892.1100", "US-gov public domain", "classification (Class I)"),
]
d = {
    "hole_d": Dim(0.6, "S1 text (stated): array of 0.6 mm holes", "+-0.05 mm"),
    "septum": Dim(0.3, "est.: a septum about half the hole size, as in the Wolfmet / ICR SLM collimator (0.2 mm on 1.3 mm "
                       "holes) and enough to stop I-131 and Tc-99m photons at oblique angles", "+-0.1 mm"),
    "thickness": Dim(20.0, "est.: hole length-to-diameter of about 30 for a high-resolution collimator", "+-40 %"),
    "active": Dim(20.0, "est.: active area of a small pixelated CZT detector (20 x 20 mm class)", "+-30 %"),
    "rim": Dim(3.0, "est.: solid rim around the hole field", "+-2 mm"),
}
v = lambda k: float(d[k].value)
hd, sep, T, A, rim = v("hole_d"), v("septum"), v("thickness"), v("active"), v("rim")
p = hd + sep
dx = p * math.sqrt(3) / 2
ncol = int(A / dx) + 1
pts = []
for i in range(ncol):
    x = (i - (ncol - 1) / 2) * dx
    off = p / 2 if i % 2 else 0
    nr = int((A - off) / p) + 1
    y0 = -(nr - 1) * p / 2
    pts += [(x, y0 + j * p) for j in range(nr)]
B = A + 2 * rim
body = cq.Workplane("XY").rect(B, B).pushPoints(pts).circle(hd / 2).extrude(T)
n = len(pts)
part = Part(
    slug="wolfmet-liverpool-czt-camera-tungsten-collimator",
    name=f"SLM tungsten parallel-hole collimator for a CZT camera ({n} round 0.6 mm holes; Wolfmet / Liverpool DEPICT)",
    catalog_id="wolfmet-liverpool-czt-camera-tungsten-collimator", material="W", process="SLM (LPBF)",
    grade="D",
    grade_reason="the one stated dimension is the 0.6 mm hole size (S1). The septum, hole length, active area, rim and "
                 "hole layout are estimated; the JINST paper was not reachable in full text.",
    sources=S, dims=d,
    plausible=["a hexagonal hole array (S1 says an array)", "the 0.3 mm septum", "20 mm length", "square 20 mm active area, 26 mm block",
               "no mounting holes or chamfers"],
    pins_down=["round 0.6 mm parallel holes in an SLM tungsten-alloy block for a CZT detector (S1)"],
    still_guessed=["septum, length and outer size", "hole pattern and count", "mounting features", "alloy grade (90-97 % W)"],
    min_wall=sep, min_hole=hd, section_axis="y", view=(1, -1.15, 0.95),
    role="The collimator in front of a pixelated CZT detector in a gamma imager for dosimetry after radioiodine therapy: "
         "the tungsten septa pass only photons traveling along a hole, so each detector pixel sees a small patch of the "
         "patient. Tungsten stops the high-energy I-131 photons that lead collimators cannot.",
    method="""
1. S1 states only the 0.6 mm holes in an array over the detector's active area.
2. A 20 x 20 mm active area, 0.3 mm septa (hexagonal pitch 0.9 mm), 20 mm length and a 3 mm rim are estimated.
3. The block is drawn hole for hole: round through-holes on a hexagonal lattice in a 26 x 26 x 20 mm block.
""",
    section_suggestion="the full 26 x 26 mm footprint at 11 mm height on the T3 plate",
    print_note="""
At 26 x 26 mm the block's 36.8 mm diagonal just exceeds the D40 plate's 35.8 mm circle, so print it on the T3
plate at 11 mm tall (holes vertical), or trim it to 24 x 24 mm for the D40 plate. The 0.6 mm holes are below FT-1's
0.8 mm 'near the limit' hole line (and above its 0.4 mm floor): expect partly closed holes. Tungsten is the real alloy; 316L is a stand-in.
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.01, angtol=0.2)
