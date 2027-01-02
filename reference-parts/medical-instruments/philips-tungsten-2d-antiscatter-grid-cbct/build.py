"""Philips-printed focused pure-tungsten 2D anti-scatter grid R12P2 for linac CBCT (Park et al. 2020): a representative
patch of the 30 x 400 mm grid. Reconstruction for digital-alloy-lab issue 580 (medical instruments).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Evaluation of scatter rejection and correction performance of 2D antiscatter grids in cone beam "
           "computed tomography (Park, Alexeev, Miller, Miften, Altunbas)", "University of Colorado School of Medicine",
           "2020", "https://arxiv.org/abs/2008.12861", "copyrighted, cited only",
           "sec. 2.1 and table 1: pure tungsten by powder bed laser melting at Philips (Best); grid ratios 8, 12, 16, "
           "pitch 2.91, 2, 2 mm; septa 0.1 mm; air interspace; R12P2 and R16P2 3 x 40 cm, R8P3 2 x 40 cm; focused on "
           "a TrueBeam CBCT source (sec. 2.2: SID 150 cm); aluminum support frame; fig. 1 photo"),
    Source("S2", "21 CFR 892.1910 Radiographic grid", "eCFR / US FDA", "2025",
           "https://www.ecfr.gov/current/title-21/section-892.1910", "US-gov public domain", "classification"),
]
d = {
    "septum": Dim(0.1, "S1 table 1 (stated)", "+-0.02 mm (est.)"),
    "pitch": Dim(2.0, "S1 table 1 (stated), R12P2", "exact"),
    "ratio": Dim(12, "S1 table 1 (stated), R12P2: grid ratio = height / interspace width", "exact", unit=""),
    "height": Dim(22.8, "derived: grid ratio 12 x interspace (2.0 - 0.1 = 1.9 mm); S1 does not state the height",
                  "+-10 %"),
    "focal": Dim(1500.0, "S1 sec. 2.2 (stated): SID 150 cm; septa focused to the source", "+-5 %"),
    "width": Dim(30.0, "S1 sec. 2.1 (stated): 3 cm cranio-caudal", "stated"),
    "length": Dim(400.0, "S1 sec. 2.1 (stated): 40 cm lateral (full grid; a patch is drawn)", "stated"),
    "ncy": Dim(15, "derived: 30 mm / 2 mm pitch", "exact", unit="cells"),
    "ncx_patch": Dim(40, "est.: a 80 mm patch of the 200 cells along the lateral direction", "est.", unit="cells"),
    "x_patch": Dim(120.0, "est.: patch starts 120 mm off the focal axis (the lateral end of the grid), where the "
                   "septa lean most (focal axis assumed at the grid's lateral center)", "est."),
}
v = lambda k: float(d[k].value)
def focused_grid(nx, ny, pitch, t, h, F, x0, y0, fx=None, fy=None):
    """Two families of planar septa (thickness t at the base plane z=0, height h) that all converge on a focal point
    F above the base at (fx, fy). The grid patch has nx x ny cells of the given pitch, its lower-left base corner at
    (x0, y0). A septum in plane x = xi at the base leans to xi + (fx - xi) * z / F at height z (same for y)."""
    fx = x0 + nx * pitch / 2 if fx is None else fx
    fy = y0 + ny * pitch / 2 if fy is None else fy
    plates = []
    Lx, Ly = nx * pitch + t, ny * pitch + t
    for i in range(nx + 1):
        xi = x0 + i * pitch
        xt = xi + (fx - xi) * h / F
        pts = [(xi - t / 2, 0), (xi + t / 2, 0), (xt + t / 2, h), (xt - t / 2, h)]
        plates.append(cq.Workplane("XZ").polyline(pts).close().extrude(-Ly).translate((0, y0 - t / 2, 0)).val())
    for j in range(ny + 1):
        yj = y0 + j * pitch
        yt = yj + (fy - yj) * h / F
        pts = [(yj - t / 2, 0), (yj + t / 2, 0), (yt + t / 2, h), (yt - t / 2, h)]
        plates.append(cq.Workplane("YZ").polyline(pts).close().extrude(Lx).translate((x0 - t / 2, 0, 0)).val())
    fused = plates[0].fuse(*plates[1:]).clean()
    return cq.Workplane("XY").newObject([fused])
ncy = int(v("ncy"))
body = focused_grid(int(v("ncx_patch")), ncy, v("pitch"), v("septum"), v("height"), v("focal"),
                    v("x_patch"), -v("width") / 2, fx=0.0, fy=0.0)
part = Part(
    slug="philips-tungsten-2d-antiscatter-grid-cbct",
    name="Philips-printed focused pure-tungsten 2D anti-scatter grid R12P2 for linac CBCT (patch of the 30 x 400 mm "
         "grid: 15 x 40 cells, 30 x 80 mm)",
    catalog_id="philips-tungsten-2d-antiscatter-grid-cbct", material="W", process="LPBF",
    grade="B",
    grade_reason="Table 1 and sec. 2.1 of S1 state the pitch (2 mm), septum (0.1 mm), grid ratio (12), the 3 x 40 cm "
                 "footprint and the 150 cm focus. The height (22.8 mm) is derived from the grid ratio, not stated. "
                 "Only a 30 x 80 mm patch of the 400 mm grid is drawn (representative: 15 x 40 of 15 x 200 cells); "
                 "the frame, the grid's focal axis position and any rim are not described and are not drawn.",
    sources=S, dims=d,
    plausible=["the focal axis at the lateral center of the grid (the offset-detector geometry may shift it)",
               "no frame or rim (none is described); the patch ends are cut planes",
               "focusing in both directions (S1 says 'focused' 2D grid)"],
    pins_down=["pure tungsten 2D grid, 2 mm pitch, 0.1 mm septa, grid ratio 12, air interspace, 30 x 400 mm, focused "
               "at 1.5 m, powder bed laser melting at Philips (S1)"],
    still_guessed=["the exact height (derived 22.8 mm)", "the frame and mounting", "the focal point's lateral position"],
    min_wall=v("septum"), min_hole=v("pitch") - v("septum"), section_axis="y", section_at=0.0, view=(1, -1.15, 0.95),
    role="Placed on the flat-panel detector of a linac's kV cone-beam CT imager, the grid's septa (each aimed at the "
         "x-ray source) stop scattered photons, so CT numbers stay accurate across head to pelvis phantom sizes.",
    method="""
1. S1 table 1 gives the R12P2 grid: pitch 2 mm, septa 0.1 mm, grid ratio 12, air interspace. The height is the grid
   ratio times the 1.9 mm interspace, 22.8 mm. S1 sec. 2.1 gives 3 x 40 cm, sec. 2.2 the 150 cm focus.
2. Each septum is a planar plate leaning toward the focal point (two crossing families), fused in CadQuery.
3. Only a 15 x 40 cell patch (30 x 80 mm) at the lateral end of the grid is drawn, where the lean is largest
   (4.6 degrees at 120 mm off axis, 7.6 degrees at the 200 mm end).
""",
    section_suggestion="the whole patch (30 x 80 mm, 22.8 mm tall: print the lower 10 mm on the T3 plate)",
    print_note="""
The 0.1 mm septa are below FT-1's resolution (0.20 mm, est.), so print a 0.2 mm septum, 2 mm pitch version of the
lower 10 mm of the patch on the T3 plate (the 82 x 30 mm footprint fits its 108 x 47 mm usable area). Tungsten is
the real material.
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.02, angtol=0.3)
