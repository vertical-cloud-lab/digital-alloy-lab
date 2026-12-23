"""Dunlee (Philips) 3D-printed pure-tungsten 2D anti-scatter grid for CT detectors: a representative module-size
patch of the focused septa. Reconstruction for digital-alloy-lab issue 580 (medical instruments). No dimensioned
drawing is public, so this is a grade D model from the stated wall (0.1 mm), aspect ratio and maximum product size,
with the pitch, height and focal distance estimated from CT detector practice.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "When the journey into the unknown begins once again (Dunlee and EOS unlock the potential of 3D "
           "tungsten structures)", "EOS GmbH", "2024",
           "https://www.eos.info/content/blog/2024/dunlee-and-eos-unlock-the-potential-of-3D-tungsten-structures",
           "copyrighted, cited only", "walls as thin as 100 um; tolerances +-15 um; over 100,000 grids per year; EOS M 270/M 290"),
    Source("S2", "Anti-scatter grids for CT (3D metal printing offer)", "Dunlee / Philips", "n.d.",
           "https://www.dunlee.com/a-w/3d-metal-printing/our-offer/anti-scatter-grids-for-ct.html",
           "copyrighted, cited only", "maximum product size 230 x 230 x 200 mm; aspect ratio 1:300; positional accuracy 25 um; 100 % tungsten"),
    Source("S3", "Evaluation of scatter rejection and correction performance of 2D antiscatter grids in cone beam "
           "computed tomography (Park et al.)", "Park, Alexeev, Miller, Miften, Altunbas", "2020",
           "https://arxiv.org/abs/2008.12861", "copyrighted, cited only",
           "the closest dimensioned proxy: Philips-printed focused tungsten 2D grids, 0.1 mm septa, 2 mm pitch, air interspace"),
]
d = {
    "septum": Dim(0.1, "S1, S2 (stated): walls as thin as 100 um", "+-0.015 mm (S1: tolerance +-15 um)"),
    "pitch": Dim(1.0, "est.: CT detector pixels are about 1 mm, and a 2D grid has one cell per pixel; S3's Philips "
                 "research grids use 2 mm", "+-0.3 mm"),
    "height": Dim(20.0, "est.: typical CT anti-scatter grid 15-25 mm; S2's 1:300 aspect ratio allows up to 30 mm at "
                  "0.1 mm", "+-30 %"),
    "focal": Dim(1040.0, "est.: typical CT source-to-detector distance about 1 m", "+-10 %"),
    "ncx": Dim(32, "est.: a 32 mm module along the channel (fan) direction at 1 mm pitch", "est.", unit="cells"),
    "ncy": Dim(24, "est.: a 24 mm module along z at 1 mm pitch", "est.", unit="cells"),
    "offset": Dim(100.0, "est.: module 100 mm off the central ray, so its septa lean visibly", "est."),
    "max_product": Dim(230.0, "S2 (stated): maximum product size 230 x 230 x 200 mm (the real products are built up "
                       "to this size; a patch is drawn)", "stated envelope"),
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
body = focused_grid(int(v("ncx")), int(v("ncy")), v("pitch"), v("septum"), v("height"), v("focal"),
                    v("offset"), 0.0, fx=0.0, fy=int(v("ncy")) * v("pitch") / 2)
part = Part(
    slug="dunlee-philips-3d-printed-tungsten-2d-antiscatter-grid-ct",
    name="Dunlee (Philips) 3D-printed pure-tungsten 2D anti-scatter grid for CT detectors (module-size patch, "
         "32 x 24 cells; real products up to 230 x 230 x 200 mm)",
    catalog_id="dunlee-philips-3d-printed-tungsten-2d-antiscatter-grid-ct", material="W", process="LPBF",
    grade="D",
    grade_reason="Only the wall (0.1 mm), the maximum product size (230 x 230 x 200 mm), the aspect ratio (up to "
                 "1:300), and the process are stated (S1, S2). The pitch (1 mm), height (20 mm), focal distance "
                 "(1040 mm), the module size and the focusing in both directions are estimates from CT practice and "
                 "from Philips' own research grids (S3). Only a 32 x 24 mm patch of the septa is drawn; the full "
                 "product is up to 230 x 230 mm, so the patch is representative, not the whole part.",
    sources=S, dims=d,
    plausible=["pitch, height and focal distance (see dims)", "focusing in both directions (S3's Philips grids are "
               "focused 2D; CT grids are often focused in the fan direction only)",
               "no frame, mounting rim or datum features (the module frame is not published)",
               "a 32 x 24 cell patch stands for the module; a full grid has thousands of cells"],
    pins_down=["pure tungsten, LPBF, walls 0.1 mm, tolerance +-15 um, up to 230 x 230 x 200 mm (S1, S2)"],
    still_guessed=["pitch, height, focal distance, module size, frame, whether septa are focused in one or two directions"],
    min_wall=v("septum"), min_hole=v("pitch") - v("septum"), section_axis="y", section_at=12.5, view=(1, -1.15, 0.95),
    role="Absorbs x-rays scattered in the patient so they do not reach the pixels of a CT detector module: thin "
         "tungsten septa, each aligned with the focal spot, sit above every scintillator pixel. Dunlee prints them "
         "in volume (over 100,000 a year, S1).",
    method="""
1. The stated 0.1 mm wall (S1, S2) fixes the septum thickness. The pitch (1 mm, one cell per detector pixel), the
   height (20 mm) and the focal distance (1040 mm) are estimates (no drawing is public).
2. Each septum is a planar plate (thickness constant) leaning toward the focal point, two families crossing at right
   angles, built as plates in CadQuery and fused. The patch is 32 x 24 cells, placed 100 mm off the central ray.
3. The full 230 x 230 mm product would have over 50,000 cells; it is not drawn.
""",
    section_suggestion="the whole patch at full size (33 x 25 mm, 20 mm tall: too tall for D40's 15 mm, so print the "
                       "lower 10 mm)",
    print_note="""
The patch is 32 x 24 mm and 20 mm tall: it fits the T3 plate footprint but is taller than the 11 mm T3 build, so
print the lower 10 mm only. The 0.1 mm walls are below FT-1's resolution (0.20 mm, est., with a 76 um spot), so
a print is a coarse-wall test; use 0.2 mm walls on a 1 mm pitch for a first trial. Tungsten is the real material.
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.02, angtol=0.3)
