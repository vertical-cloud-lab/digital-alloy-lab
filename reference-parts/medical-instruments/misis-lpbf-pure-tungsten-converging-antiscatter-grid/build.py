"""MISIS LPBF pure-tungsten converging anti-scatter grid prototype, 6 x 6 cells, 5 mm step, 50 mm high, 0.1 mm walls
(Strekalina, arXiv:2509.03255, 2025). Drawn whole. Reconstruction for digital-alloy-lab issue 580 (medical
instruments). Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Anti-scatter grid prototype manufactured via laser powder bed fusion of pure tungsten (D. Strekalina), "
           "arXiv:2509.03255", "NUST MISIS", "2025-09-03", "https://arxiv.org/abs/2509.03255", "CC BY 4.0",
           "sec. 2: height 50 mm, step 5 mm, designed wall 100 um, 6 x 6 cells; Addsol D50, 350 W, 1200 mm/s, 20 um "
           "layers, single track per layer, cut from the steel plate by EDM, 50 mm base plate; sec. 3: effective wall "
           "below 200 um; walls aligned with rays from a point source (fig. 1); source at 2 m"),
    Source("S2", "21 CFR 892.1910 Radiographic grid", "eCFR / US FDA", "2025",
           "https://www.ecfr.gov/current/title-21/section-892.1910", "US-gov public domain", "classification"),
]
d = {
    "height": Dim(50.0, "S1 sec. 2 (stated)", "stated"),
    "pitch": Dim(5.0, "S1 sec. 2 (stated): step of the periodic structure 5 mm", "stated"),
    "septum": Dim(0.1, "S1 sec. 2 (stated): designed wall 100 um (effective below 200 um from shadow width)",
                  "+0.1 mm (S1 sec. 3)"),
    "ncells": Dim(6, "S1 sec. 2 (stated): 6 x 6 cells", "exact", unit="cells"),
    "focal": Dim(2000.0, "est.: S1 puts the source 2 m from the detector; the grid's design focus is assumed equal",
                 "+-10 %"),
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
n, p = int(v("ncells")), v("pitch")
body = focused_grid(n, n, p, v("septum"), v("height"), v("focal"), 0.0, 0.0)
part = Part(
    slug="misis-lpbf-pure-tungsten-converging-antiscatter-grid",
    name="MISIS LPBF pure-tungsten converging anti-scatter grid prototype (6 x 6 cells, 5 mm step, 50 mm high, "
         "0.1 mm walls)",
    catalog_id="misis-lpbf-pure-tungsten-converging-antiscatter-grid", material="W", process="LPBF",
    grade="B",
    grade_reason="S1 states the height (50 mm), step (5 mm), designed wall (0.1 mm), cell count (6 x 6) and that the "
                 "walls converge on a point source. The focal distance (2 m) is assumed from the stated 2 m "
                 "source-detector distance, and the grid has no drawn frame (none is described). The whole grid is drawn.",
    sources=S, dims=d,
    plausible=["focal distance equal to the 2 m source distance", "focusing in both directions (S1 fig. 1 sketch is "
               "read as a point-source converging grid)", "no frame, rim or base (the part was cut off its plate by EDM)"],
    pins_down=["6 x 6 cells, 5 mm step, 50 mm height, 0.1 mm designed wall, pure tungsten, LPBF on a 50 mm base plate (S1)"],
    still_guessed=["focal distance", "any frame or base", "the grid's true outer margin"],
    min_wall=v("septum"), min_hole=v("pitch") - v("septum"), section_axis="y", section_at=17.5, view=(1, -1.15, 0.95),
    role="Placed in front of a flat-panel x-ray detector, the grid's walls point at the source, so the primary beam "
         "passes and scatter from the patient is absorbed (grid ratio about 10). It was tested on a pelvic phantom.",
    method="""
1. S1 gives the grid: 6 x 6 cells at 5 mm step, 50 mm high, designed wall 0.1 mm, walls converging on a point source.
2. Each wall is a planar plate leaning toward a focal point 2 m above (assumed), two crossing families, fused
   in CadQuery. The grid is drawn whole: 7 + 7 plates, 30.1 x 30.1 mm at the base.
""",
    section_suggestion="the lower 10 mm of the whole grid (30 x 30 mm) on the T3 or D40 plate",
    print_note="""
The grid is 30 x 30 x 50 mm; FT-1's tallest build is 15 mm (D40) or 11 mm (T3), so print the lower 10 mm. The 0.1 mm
walls are below FT-1's resolution (0.20 mm, est.); S1's own effective wall was below 0.2 mm using a single laser track
per layer. Tungsten is the real material.
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.02, angtol=0.3)
