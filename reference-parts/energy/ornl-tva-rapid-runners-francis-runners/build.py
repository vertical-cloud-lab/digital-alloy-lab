"""ORNL/TVA RAPID Francis runners: robotic wire-arc AM in TVA 410 stainless steel; the largest about 15 ft (4.6 m)
across and 8 ft (2.4 m) tall, over 46 tons, for TVA's Wilson Dam. Reconstruction for issue 578 (grade D): ORNL gives
sizes, mass and material only. The blade count (13) and blade thickness (at most 60 mm) come from a case-study runner
in a 2025 ORNL cost paper (S4), which is not stated to be the Wilson runner. The largest runner is drawn at full size:
hub flange, crown, band and 13 blades whose wrap is a stack of rotated slabs (a stepped approximation of the twisted
blade). Run through the build wrapper only.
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
           "three Francis runners by robotic wire-arc AM then machining, in 410 stainless: a test prototype (no size "
           "given); a second about 5 ft in diameter for possible installation at TVA's Ocoee Dam; a third for TVA's "
           "Wilson Dam, about 15 ft in diameter, 8 ft tall, more than 46 tons, to be printed at HII Newport News "
           "Shipbuilding (release dated 2024-09-05, re-read 2026-12-18)"),
    Source("S2", "Edison literature search: geothermal, hydro and plant spares", "this repository, "
           "edison/geothermal-hydro-plant-spares/answer.md", "2026-12-17", "", "search summary (ours)", "summary"),
    Source("S3", "Innovative Large Parts Manufacturing to Revolutionize America's Clean Energy Future", "US DOE "
           "Advanced Materials & Manufacturing Technologies Office (article)", "2024-02-16",
           "https://www.energy.gov/cmei/ammto/articles/innovative-large-parts-manufacturing-revolutionize-americas-"
           "clean-energy-future", "US government work",
           "names Wilson Dam as the installation site of the robotic hybrid AM project; no runner dimensions"),
    Source("S4", "A quality-agnostic combinatoric cost estimation model for large-format directed energy deposition "
           "metal additive manufacturing (Progress in Additive Manufacturing)", "ORNL (accepted manuscript on OSTI, "
           "id 3682564); doi 10.1007/s40964-025-01335-7", "2025-12-05", "https://www.osti.gov/biblio/3682564",
           "copyrighted, cited only",
           "Fig. 3: a 31-ton hydropower runner from ORNL (DOE AMMTO, CRADA NFE-24-10361) split by wall thickness: "
           "3,679 kg at 0-30 mm, 6,767 kg at 30-60 mm, 21,078 kg at 60-500 mm; its section A-A (through the band) "
           "shows 13 blades (counted by us). Not stated to be the Wilson runner, and lighter than the release's 46 tons"),
]
d = {
    "od": Dim(4570.0, "S1 (stated): about 15 ft diameter", "+-3 %"),
    "height": Dim(2440.0, "S1 (stated): about 8 ft tall", "+-3 %"),
    "mass": Dim(46000.0, "S1 (stated): over 46 tons", "lower bound", unit="kg"),
    "blades": Dim(13, "S4 Fig. 3 section A-A (counted): the ORNL case-study runner, not stated to be the Wilson "
                  "runner", "may differ for Wilson", unit="count"),
    "blade_t": Dim(45.0, "est. within S4 Fig. 3: blades fall in the 0-30 mm (edges) and 30-60 mm (body) bins; 45 mm "
                   "is our midpoint", "+-15"),
    "case_mass": Dim(31524.0, "S4 Fig. 3 (stated): the case-study runner's mass, two thirds of it in walls 60-500 mm "
                     "thick (crown, band, hub); not drawn", "reference", unit="kg"),
    "wrap": Dim(65.0, "est.: blade wrap from the outlet to the inlet edge", "+-20", unit="deg"),
    "crown_t": Dim(130.0, "est.: inside S4's 60-500 mm bin", "+-30 %"),
    "band_t": Dim(120.0, "est.: inside S4's 60-500 mm bin", "+-30 %"),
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
    grade_reason="ORNL states the diameter (about 15 ft), height (about 8 ft), mass (over 46 tons) and the steel. The "
                 "blade count and thickness are from an ORNL case-study runner (S4) that is not stated to be this "
                 "runner; the crown, band and blade shapes are sized from typical Francis proportions.",
    sources=S,
    dims=d,
    plausible=["13 blades 45 mm thick (count and thickness range from S4's case-study runner), 65 deg wrap, stepped "
               "in 20 radial slabs", "130 mm crown and 120 mm band", "the hub flange and bore", "crown and band "
               "contours: in S4's CAD the crown disk is narrower than the band (about 0.73x), which this model does "
               "not follow", "420 stainless density stands for 410 (a 13Cr martensitic grade, 7.74 g/cm3)"],
    pins_down=["three runners by robotic wire-arc AM then machining, in 410 stainless: a test prototype, an about 5 ft "
               "runner for Ocoee Dam and an about 15 ft, 8 ft tall, over 46 ton runner for Wilson Dam (S1, S3)",
               "an ORNL case-study runner of 31.5 t has 13 blades no thicker than 60 mm and two thirds of its mass "
               "in the crown, band and hub (S4)"],
    still_guessed=["whether the Wilson runner has 13 blades", "blade shape", "crown and band contours", "hub",
                   "how much is machined away"],
    min_wall=bt, min_hole=None, section_axis="y", section_at=0.0, view=(1.0, -1.2, 0.5),
    role="Runner of a Francis turbine, the rotating wheel that turns water flow into shaft power in a hydropower "
         "plant. ORNL and TVA are building Francis runners by robotic wire-arc AM (the largest about 15 ft across and "
         "over 46 tons) to cut the lead time of large castings (S1).",
    method="""
1. S1 gives the Wilson runner's diameter (4.57 m), height (2.44 m), mass (over 46 t) and steel; nothing about the
   shape.
2. S4, a 2025 ORNL cost paper, shows a 31.5 t runner from the same group (Fig. 3): 13 blades (counted in section
   A-A), blades no thicker than 60 mm, two thirds of the mass in walls 60-500 mm thick. It is not stated to be the
   Wilson runner, so only the blade count and thickness are borrowed.
3. The runner is revolved crown and band around a hub flange, with 13 blades 45 mm thick built from 20 radial
   slabs, each rotated to follow a 65 deg wrap from outlet to inlet. The contours are plausible.
""",
    section_suggestion="an 11 mm slab of a blade section across its 45 mm thickness (about 100 x 45 mm), full size on the T3 plate",
    print_note="""
At 4.6 m the runner is far beyond FT-1. A full-size 11 mm block of the blade-to-crown joint fits the T3 plate.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=1.0, angtol=0.3)
