"""GE Healthcare LPBF tungsten CT detector collimator prototype (the 'ice tray-sized' honeycomb in GE Reports'
2017 story on its additive incubator). Reconstruction for digital-alloy-lab issue 580.
Only the press description and an 'ice tray' size are public, so this is a grade D representative patch of a
hexagonal-hole honeycomb plate with the full envelope in part.yaml.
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
    Source("S1", "Powder people: 3D printing incubator liberating engineers", "GE Reports", "2017-05-10",
           "https://www.ge.com/news/reports/powder-people-3d-printing-incubator-liberating-engineers/",
           "copyrighted, cited only",
           "text: an 'ice tray-sized' tungsten collimator printed in weeks, an 'alien honeycomb' with hundreds of narrow "
           "holes; photo (not copied) shows a rectangular tray of honeycomb cells"),
    Source("S2", "21 CFR 892.1750 Computed tomography x-ray system", "eCFR / US FDA", "2025",
           "https://www.ecfr.gov/current/title-21/section-892.1750", "US-gov public domain",
           "classification of the CT system the collimator belongs to (Class II)"),
]
d = {
    "env_length": Dim(250.0, "est.: 'ice tray-sized' (S1); a home ice tray is about 250 x 100 mm", "+-40 %"),
    "env_width": Dim(100.0, "est.: 'ice tray-sized' (S1)", "+-40 %"),
    "thickness": Dim(30.0, "est.: a CT detector collimator is 20-40 mm tall so rays stay within a few degrees of the "
                           "focal ray; an ice tray is about 25-30 mm deep", "+-50 %"),
    "cell_ff": Dim(1.6, "est.: 'narrow holes' (S1); CT detector pixel pitches are 1-1.5 mm, so a cell about "
                        "1.6 mm across flats", "+-50 %"),
    "septum": Dim(0.25, "est.: thinnest LPBF tungsten septum that prints reliably (compare 0.2 mm in the Wolfmet / "
                        "ICR collimator)", "+-0.1 mm"),
    "rim": Dim(3.0, "est.: solid frame around the hole field for handling and mounting", "+-2 mm"),
    "patch_x": Dim(40.0, "est.: modeled patch length, chosen so the hole count is in the hundreds that S1 states",
                   "model choice"),
    "patch_y": Dim(30.0, "est.: modeled patch width", "model choice"),
}
v = lambda k: float(d[k].value)
ff, sep, T = v("cell_ff"), v("septum"), v("thickness")
p = ff + sep
dx = p * math.sqrt(3) / 2
corner = ff / math.cos(math.radians(30))
X, Y, rim = v("patch_x"), v("patch_y"), v("rim")
pts = []
nc = int((X - 2 * rim) / dx)
for i in range(nc):
    x = (i - (nc - 1) / 2) * dx
    off = 0.0 if i % 2 == 0 else p / 2
    nr = int((Y - 2 * rim - off) / p)
    y0 = -(nr - 1) * p / 2 + (0 if i % 2 == 0 else p / 2 * 0)
    pts += [(x, y0 + j * p + (p / 4 if i % 2 else -p / 4)) for j in range(nr)]
body = cq.Workplane("XY").rect(X, Y).pushPoints(pts).polygon(6, corner).extrude(T)
n_holes = len(pts)

part = Part(
    slug="ge-healthcare-lpbf-tungsten-ct-detector-collimator-prototype",
    name=f"LPBF tungsten CT detector collimator prototype, ice-tray-sized honeycomb (GE Healthcare; modeled as a "
         f"{X:.0f} x {Y:.0f} mm patch of {n_holes} hexagonal cells)",
    catalog_id="ge-healthcare-lpbf-tungsten-ct-detector-collimator-prototype", material="W", process="LPBF",
    grade="D",
    grade_reason="S1 gives only a size analogy ('ice tray-sized'), the word honeycomb and 'hundreds of narrow holes'. "
                 "Every dimension here is estimated: the envelope, the cell size, the septum and the depth. The "
                 "model is a stated representative patch (the full 250 x 100 mm envelope would carry about "
                 "5000 cells at this pitch).",
    sources=S, dims=d,
    plausible=["hexagonal cells (S1 says only honeycomb)", "parallel (not focused) cells, solid rim, no mounting features",
               "the 1.6 mm cell and 0.25 mm septum", f"the patch size: {n_holes} cells in {X:.0f} x {Y:.0f} mm"],
    pins_down=["an ice-tray-scale tungsten honeycomb printed by LPBF in weeks (S1)"],
    still_guessed=["everything dimensional; whether the holes were focused on the x-ray source; the alloy grade; "
                   "the exact hole count (S1: hundreds)"],
    min_wall=sep, min_hole=ff, section_axis="y", view=(1, -1.15, 0.95),
    role="An anti-scatter collimator in front of a CT detector: the tungsten septa absorb x-rays that arrive off-axis "
         "(scatter from the patient) so each detector pixel sees mainly the primary beam. GE printed it to show that "
         "LPBF could make fine tungsten honeycomb quickly and cheaply (S1 says part cost fell 40 %).",
    method="""
1. S1 supplies an ice-tray size, 'honeycomb' and 'hundreds of narrow holes'. The envelope is set at 250 x 100 mm.
2. Hexagonal cells of 1.6 mm across flats with 0.25 mm septa (est.) set the pitch at 1.85 mm.
3. A 40 x 30 mm patch with a 3 mm solid rim, 30 mm deep, is drawn hole for hole; the full plate repeats it.
""",
    section_suggestion="the whole patch at full size (40 x 30 x 30 mm) on the T3 plate if cut to 11 mm; or the patch at "
                       "11 mm height",
    print_note="""
The patch is 40 x 30 mm with 30 mm tall cells, taller than FT-1's 11 mm build, so print an 11 mm tall slab of the same
cells (holes vertical) on the T3 plate, or the patch on the D40 plate at 15 mm. The 0.25 mm septa are above FT-1's
0.20 mm 'below resolution' line but under its 0.40 mm 'near' line. Tungsten is the real alloy; 316L is a geometry stand-in.
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.02, angtol=0.2)
