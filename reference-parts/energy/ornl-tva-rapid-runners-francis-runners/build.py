"""ORNL/TVA RAPID Francis runners: robotic wire-arc AM in TVA 410 stainless steel; the largest about 15 ft (4.6 m)
across and 8 ft (2.4 m) tall, over 46 tons. Reconstruction for issue 578 (grade D): ORNL gives sizes, mass and
material only. The largest runner is drawn at full size: hub flange, crown, band and 15 blades whose wrap is a stack
of rotated slabs (a stepped approximation of the twisted blade). Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Novel ORNL-led manufacturing effort focuses on large parts for clean energy in hydropower", "ORNL "
           "news release", "n.d.", "https://www.ornl.gov/news/novel-ornl-led-manufacturing-effort-focuses-large-parts-"
           "hydropower", "copyrighted, cited only",
           "Francis runners made by robotic wire arc AM then machining, in TVA 410 stainless; prototype about 5 ft, "
           "largest about 15 ft diameter and 8 ft tall, over 46 tons (catalog row; page not re-read)"),
    Source("S2", "Edison literature search: geothermal, hydro and plant spares", "this repository, "
           "edison/geothermal-hydro-plant-spares/answer.md", "2026-12-17", "", "search summary (ours)", "summary"),
]
d = {
    "od": Dim(4570.0, "S1 (stated): about 15 ft diameter", "+-3 %"),
    "height": Dim(2440.0, "S1 (stated): about 8 ft tall", "+-3 %"),
    "mass": Dim(46000.0, "S1 (stated): over 46 tons", "lower bound", unit="kg"),
    "blades": Dim(15, "est.: typical Francis runner of this size", "+-3", unit="count"),
    "blade_t": Dim(100.0, "est.", "+-30 %"),
    "wrap": Dim(65.0, "est.: blade wrap from the outlet to the inlet edge", "+-20", unit="deg"),
    "crown_t": Dim(130.0, "est.", "+-30 %"),
    "band_t": Dim(120.0, "est.", "+-30 %"),
    "hub_r": Dim(620.0, "est.: hub (shaft flange) outer radius", "+-25 %"),
    "hub_bore": Dim(330.0, "est.", "+-30 %"),
}
Ro, H = d["od"].value / 2, d["height"].value
NB, bt, wrap = int(d["blades"].value), d["blade_t"].value, d["wrap"].value
ct, bnd = d["crown_t"].value, d["band_t"].value
Rhub, Rbore = d["hub_r"].value, d["hub_bore"].value
r_in = 700.0


def zc(r):      # crown (upper) contour
    return 300.0 + 1400.0 * ((r - r_in) / (Ro - r_in)) ** 1.6


def zb(r):      # band (lower) contour
    return 0.0 if r < 1350.0 else 1000.0 * ((r - 1350.0) / (Ro - 1350.0)) ** 1.5


rs = [r_in + (Ro - r_in) * i / 20 for i in range(21)]
# crown: lower surface zc(r), upper surface zc + crown_t; revolved
crown_pts = [(r, zc(r)) for r in rs] + [(r, zc(r) + ct) for r in reversed(rs)]
crown = cq.Workplane("XZ").polyline(crown_pts).close().revolve(360.0, (0, 0, 0), (0, 1, 0))
hub = cq.Workplane("XY").workplane(offset=200.0).circle(Rhub).circle(Rbore).extrude(H - bnd - 200.0)
rs2 = [1350.0 + (Ro - 1350.0) * i / 14 for i in range(15)]
band_pts = [(r, zb(r)) for r in rs2] + [(r, zb(r) - bnd) for r in reversed(rs2)]
band = cq.Workplane("XZ").polyline(band_pts).close().revolve(360.0, (0, 0, 0), (0, 1, 0))
body = crown.union(hub).union(band)
# blades: radial slabs, each rotated by the wrap at its radius
nb = 20
bl = None
for i in range(nb):
    ra = r_in + (Ro - r_in) * i / nb
    rb = r_in + (Ro - r_in) * (i + 1) / nb
    rm = 0.5 * (ra + rb)
    z0, z1 = zb(rm) - 20.0, zc(rm) + 20.0
    slab = cq.Workplane("XY").box(rb - ra + 14.0, bt, z1 - z0, centered=(False, True, False)).translate((ra - 7.0, 0, z0))
    phi = wrap * (1.0 - (rm - r_in) / (Ro - r_in))
    slab = slab.rotate((0, 0, 0), (0, 0, 1), -phi)
    bl = slab if bl is None else bl.union(slab)
bv = bl.val()
body = body.union(cq.Workplane().add([bv.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 360.0 * k / NB) for k in range(NB)]))
body = body.translate((0, 0, -H / 2 + 0.0))

part = Part(
    slug="ornl-tva-rapid-runners-francis-runners",
    name="ORNL/TVA RAPID Francis runner, the largest one (about 15 ft, wire-arc AM in TVA 410 stainless)",
    catalog_id="ornl-tva-rapid-runners-francis-runners",
    material="420 stainless",
    process="robotic wire-arc AM, then machining",
    grade="D",
    grade_reason="ORNL states the diameter (about 15 ft), height (about 8 ft), mass (over 46 tons) and the steel; the "
                 "crown, band and blade shapes are sized from typical Francis proportions.",
    sources=S,
    dims=d,
    plausible=["15 blades, 100 mm thick, 65 deg wrap, stepped in 20 radial slabs", "130 mm crown and 120 mm band", "the hub "
               "flange and bore", "420 stainless density stands for TVA 410 (a 13Cr martensitic grade, 7.74 g/cm3)"],
    pins_down=["Francis runners by robotic wire-arc AM then machining, TVA 410 stainless; largest about 15 ft diameter and "
               "8 ft tall, over 46 tons; prototype about 5 ft (S1)"],
    still_guessed=["blade count and shape", "crown and band contours", "hub", "how much is machined away"],
    min_wall=bt, min_hole=None, section_axis="y", section_at=0.0, view=(1.0, -1.2, 0.5),
    role="Runner of a Francis turbine, the rotating wheel that turns water flow into shaft power in a hydropower "
         "plant. ORNL and TVA are building Francis runners by robotic wire-arc AM (the largest about 15 ft across and "
         "over 46 tons) to cut the lead time of large castings (S1).",
    method="""
1. S1 gives the diameter (4.57 m), height (2.44 m), mass (over 46 t) and steel; nothing about the shape.
2. The runner is revolved crown and band around a hub flange, with 15 blades built from 20 radial slabs, each
   rotated to follow a 65 deg wrap from outlet to inlet. The contours are plausible.
""",
    section_suggestion="an 11 mm slab of a blade section across its 100 mm thickness (about 100 x 75 mm), full size on the T3 plate",
    print_note="""
At 4.6 m the runner is far beyond FT-1. A full-size 11 mm block of the blade-to-crown joint fits the T3 plate.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=1.0, angtol=0.3)
