"""Western University large-area focused 2D anti-scatter grid, cobalt-chrome, 245 x 194 x 10 mm (Cobos, Norley,
Nikolov, Holdsworth, Med Phys 2023): a representative corner patch with the solid frame rim. Reconstruction for
digital-alloy-lab issue 580 (medical instruments).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D-printed large-area focused grid for scatter reduction in cone-beam CT (Cobos, Norley, Nikolov, "
           "Holdsworth), Med Phys 50:240-258", "Western University / Robarts Research Institute", "2023",
           "https://doi.org/10.1002/mp.16005", "copyrighted, cited only",
           "table 1: frame 245 x 194 x 10 mm, cell aperture 1 mm, septa 0.1 mm, focal distance 732 mm, build-plate "
           "clearance 1 mm; sec. 2.2: grid ratio 10:1, 0.909 lp/mm, 219 x 172 square cells, Renishaw AM400, 277 layers "
           "of 40 um, mounting flanges and a label added to the frame; measured septa 101 +- 16 um"),
    Source("S2", "21 CFR 892.1910 Radiographic grid", "eCFR / US FDA", "2025",
           "https://www.ecfr.gov/current/title-21/section-892.1910", "US-gov public domain", "classification"),
]
d = {
    "frame_x": Dim(245.0, "S1 table 1 (stated)", "stated"),
    "frame_y": Dim(194.0, "S1 table 1 (stated)", "stated"),
    "height": Dim(10.0, "S1 table 1 (stated); grid ratio 10:1 with 1 mm apertures", "stated"),
    "aperture": Dim(1.0, "S1 table 1 (stated): cell aperture 1 mm", "stated"),
    "septum": Dim(0.1, "S1 table 1 (stated); measured 101 +- 16 um", "+-0.016 mm"),
    "pitch": Dim(1.1, "S1 (stated) 0.909 lp/mm = 1.1 mm; equals aperture + septum", "exact"),
    "ncx": Dim(219, "S1 sec. 2.2 (stated)", "exact", unit="cells"),
    "ncy": Dim(172, "S1 sec. 2.2 (stated)", "exact", unit="cells"),
    "focal": Dim(732.0, "S1 table 1 (stated): focused to a 732 mm source", "stated"),
    "rim_x": Dim(2.0, "derived: (245 - 219 x 1.1 - 0.1) / 2, solid frame beside the cell field", "+-0.2 mm"),
    "rim_y": Dim(2.35, "derived: (194 - 172 x 1.1 - 0.1) / 2", "+-0.2 mm"),
    "patch_x": Dim(40, "est.: a 40-cell (44 mm) patch at one corner to keep the model small", "est.", unit="cells"),
    "patch_y": Dim(30, "est.: a 30-cell (33 mm) patch at the same corner", "est.", unit="cells"),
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
p, t, h = v("pitch"), v("septum"), v("height")
nx, ny = int(v("patch_x")), int(v("patch_y"))
half_x, half_y = int(v("ncx")) * p / 2, int(v("ncy")) * p / 2
x0, y0 = half_x - nx * p, half_y - ny * p  # corner patch at +x, +y, focal axis at the grid center
grid = focused_grid(nx, ny, p, t, h, v("focal"), x0, y0, fx=0.0, fy=0.0)
xo, yo = v("frame_x") / 2, v("frame_y") / 2
rim_a = cq.Workplane("XY").box(xo - (half_x + t / 2 - 0.01), yo - (y0 - t / 2), h, centered=False).translate((half_x + t / 2 - 0.01, y0 - t / 2, 0))
rim_b = cq.Workplane("XY").box(xo - (x0 - t / 2), yo - (half_y + t / 2 - 0.01), h, centered=False).translate((x0 - t / 2, half_y + t / 2 - 0.01, 0))
body = grid.union(rim_a).union(rim_b)
part = Part(
    slug="western-u-cocr-focused-2d-antiscatter-grid",
    name="Western University focused 2D anti-scatter grid, cobalt-chrome (245 x 194 x 10 mm, 219 x 172 cells; corner "
         "patch of 40 x 30 cells with the frame rim)",
    catalog_id="western-u-cocr-focused-2d-antiscatter-grid", material="CoCr", process="LPBF",
    grade="B",
    grade_reason="S1 table 1 and sec. 2.2 state the frame (245 x 194 x 10 mm), the cell aperture (1 mm), septa "
                 "(0.1 mm), cell count (219 x 172), pitch and the 732 mm focus. Derived: the frame rim widths "
                 "(2.0 and 2.35 mm) from frame minus cell field. Only a 40 x 30 cell corner patch (about 44 x 33 mm) "
                 "is drawn, so the full 37,668-cell grid is not modeled; the patch is representative. The mounting "
                 "flanges and label S1 mentions are not dimensioned and are not drawn.",
    sources=S, dims=d,
    plausible=["a plain solid rim of constant height 10 mm (S1 says a frame, no profile)",
               "the focal axis at the grid center (S1 does not give the focus' lateral position)",
               "plates cut flat at the patch's inner edges (a section, not a real feature)"],
    pins_down=["frame, cell size, septa, cell count and focus (S1); LPBF in CoCr on a Renishaw AM400, single-pass septa"],
    still_guessed=["flange and label geometry", "the focal point's lateral position", "any base chamfer from the EDM cut"],
    min_wall=v("septum"), min_hole=v("aperture"), section_axis="y", section_at=61.72, view=(1, -1.15, 0.95),
    role="Sits on a flat-panel detector in cone-beam CT: each 1 mm cell is aimed at the x-ray source, so the 0.1 mm "
         "septa pass primary rays and absorb scatter, raising CNR by 14.5 % on average (S1). It stands without "
         "interseptal spacers.",
    method="""
1. S1 table 1 and sec. 2.2: frame 245 x 194 x 10 mm, 219 x 172 cells at 1.1 mm pitch (1 mm aperture, 0.1 mm
   septa), focused to 732 mm.
2. Each septum is a planar plate leaning toward the focal point, two crossing families, fused in CadQuery.
3. A 40 x 30 cell corner patch is drawn with the frame's solid rim along its two outer sides (rim widths 2.0 and
   2.35 mm are derived from the frame minus the cell field). The full grid has 37,668 cells.
""",
    section_suggestion="the corner patch at full size (47 x 36 mm, 10 mm tall: fits the T3 plate)",
    print_note="""
The patch footprint (about 47 x 36 mm) fits the T3 plate and its 10 mm height fits under 11 mm. S1's 0.1 mm septa
are below FT-1's resolution (0.20 mm, est.); the real part was made with a single laser pass per septum, which FT-1
cannot match, so print a 0.2 mm septum, 1.2 mm pitch version. The real alloy (CoCr) prints on FT-1's class of machine.
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.02, angtol=0.3)
