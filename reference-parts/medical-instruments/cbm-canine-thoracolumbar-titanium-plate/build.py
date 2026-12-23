"""Patient-specific 3D-printed titanium thoracolumbar spinal stabilization plate for dogs (Guirguis et al. 2024, 11 dogs,
Swansea CBM / Melbourne). Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other devices).
The paper states the screws and plate function but no plate dimensions, so this is a grade D representative plate for a
mean 10 kg dog spanning three vertebrae: a dorsal spinous-process rail, two lateral pedicle-screw rails and cross-bridges.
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
    Source("S1", "Retrospective analysis of custom 3D-printed drill guides and titanium plate use in spinal stabilization "
           "of eleven dogs (Front Vet Sci 11:1491620)", "Guirguis P, Asanovic I, Beggs DS, Long SN", "2024",
           "https://doi.org/10.3389/fvets.2024.1491620", "CC BY (open access, PMC11695407); cited only, no figure reproduced",
           "Methods: plates designed in CAD from the patient's CT, printed in titanium; the dorsal part has holes for 2.0 "
           "or 2.7 mm monocortical screws (with washers, 1.5 or 2.0 mm bit) in the spinous processes; the lateral part "
           "carries pedicle screws with stackable drill guides; posts on the plate let curved hemostats hold the guide; "
           "spans 2-4 vertebrae between T5 and L1"),
]
d = {
    "span": Dim(50.0, "est.: three thoracic vertebrae of a ~10 kg dog (S1 states 2-4 vertebrae, T5-L1)", "+-40 %"),
    "rail_w": Dim(6.0, "est.: width for a 2.7 mm screw with a washer", "+-30 %"),
    "plate_t": Dim(2.0, "est.: thickness (not stated; thin enough to contour to the bone)", "+-50 %"),
    "side_off": Dim(13.0, "est.: lateral rail offset from the midline, at the pedicles of a ~10 kg dog", "+-30 %"),
    "side_drop": Dim(9.0, "est.: lateral rails sit below the dorsal rail (pedicle below spinous process)", "+-40 %"),
    "screw_small": Dim(2.0, "S1 Methods (stated): 2.0 mm monocortical screws, 1.5 mm bit", "exact"),
    "screw_large": Dim(2.7, "S1 Methods (stated): 2.7 mm monocortical screws, 2.0 mm bit", "exact"),
    "hole_dia": Dim(3.0, "est.: 2.7 mm screw clearance (the larger of the two stated screws)", "+-0.3 mm"),
    "post_d": Dim(4.0, "est.: hemostat post (S1 states posts, no size)", "+-1.5 mm"),
    "post_h": Dim(6.0, "est.: hemostat post height", "+-2 mm"),
}
v = lambda k: float(d[k].value)
Ls, rw, T = v("span"), v("rail_w"), v("plate_t")
off, drop = v("side_off"), v("side_drop")
hole, pd_, ph = v("hole_dia"), v("post_d"), v("post_h")
# x along the spine, y across (midline y = 0), z up (dorsal)
dorsal = cq.Workplane("XY").box(Ls, rw, T, centered=(True, True, False)).edges("|Z").fillet(2.0)
rails = [dorsal]
for sy in (-1, 1):
    r = cq.Workplane("XY").box(Ls, rw, T, centered=(True, True, False)).edges("|Z").fillet(2.0).translate((0, sy * off, -drop))
    rails.append(r)
# cross-bridges: sloping bars at three stations from the dorsal rail down to each lateral rail
ang = math.degrees(math.atan2(drop, off))
blen = math.hypot(off, drop)
xs = [-Ls / 2 + 4, 0.0, Ls / 2 - 4]
for x in xs:
    for sy in (-1, 1):
        b = cq.Workplane("XY").box(rw, blen + rw * 0.4, T, centered=True)
        b = b.rotate((0, 0, 0), (1, 0, 0), -sy * ang).translate((x, sy * off / 2, -drop / 2 + T / 2))
        rails.append(b)
body = rails[0]
for r in rails[1:]:
    body = body.union(r)
# holes: one per vertebra in the dorsal rail (spinous processes) and in each lateral rail (pedicles), offset from the
# bridge stations; posts between holes
hx = [-Ls / 3, 0.0, Ls / 3]
hx = [x + 8.0 if abs(x) < 1e-6 else x for x in hx]
body = body.cut(cq.Workplane("XY").pushPoints([(x, 0) for x in (-Ls / 3 + 2, Ls / 3 - 2, 0 + 8)]).circle(hole / 2)
                .extrude(T + 2).translate((0, 0, -1)))
lat = [(x, sy * off) for x in (-Ls / 3 + 2, 8.0, Ls / 3 - 2) for sy in (-1, 1)]
body = body.cut(cq.Workplane("XY").pushPoints(lat).circle(hole / 2).extrude(T + 2).translate((0, 0, -drop - 1)))
posts = cq.Workplane("XY").pushPoints([(-8.0, sy * off) for sy in (-1, 1)]).circle(pd_ / 2).extrude(ph).translate((0, 0, -drop + T))
body = body.union(posts)
shape = cq.Workplane("XY").add(body.val())

part = Part(
    slug="cbm-canine-thoracolumbar-titanium-plate",
    name="Patient-specific 3D-printed titanium thoracolumbar plate for dogs (Guirguis et al. 2024; representative mean-size plate)",
    catalog_id="cbm-canine-thoracolumbar-titanium-plate", material="Ti-6Al-4V", process="LPBF (process not named)",
    grade="D",
    grade_reason="S1 states the screws (2.0 or 2.7 mm monocortical, 1.5 or 2.0 mm bits), the dorsal spinous-process holes, "
                 "lateral pedicle-screw holes, hemostat posts and a 2-4 vertebra span, but gives no plate dimensions "
                 "and the plates are different for each of the 11 dogs. The rail layout, span, thickness and hole "
                 "positions are estimated on a mean ~10 kg dog, so grade D.",
    sources=S, dims=d,
    plausible=["three-vertebra span of 50 mm, 6 mm rails, 2 mm thickness",
               "flat rails joined by straight sloping bridges; the real plate follows the CT surface of each spine",
               "hole and post positions (one hole per vertebra per rail, two posts)",
               "Ti-6Al-4V (S1 says titanium only)"],
    pins_down=["a dorsal rail with 2.0/2.7 mm screw holes, lateral pedicle-screw holes, hemostat posts (S1)"],
    still_guessed=["all dimensions", "the contour", "the alloy", "which holes take which screw"],
    min_wall=T, min_hole=hole, section_axis="x", view=(1, -1.3, 0.9),
    role="Stabilizes a dog's spine across congenital vertebral malformations at the thoracolumbar junction: the plate is "
         "designed on the patient's CT, printed in titanium to register on the bone, and screwed to the spinous "
         "processes and into the pedicles through a stackable printed drill guide (S1). Eleven dogs improved or held "
         "their neurological status.",
    method="""
1. S1 states the screws and the function of each part of the plate but not its size, and each plate is made for one
   dog; the plate is drawn for a mean ~10 kg dog over three vertebrae (50 mm).
2. Dorsal rail (2 mm, 6 mm wide) on the midline with 3 mm holes for the 2.0/2.7 mm spinous-process screws.
3. Two lateral rails 13 mm either side and 9 mm lower with pedicle-screw holes, joined to the dorsal rail by three pairs
   of sloping bridges; one hemostat post on each lateral rail.
""",
    section_suggestion="the whole plate at 0.9x on the T3 plate (it is 12 mm tall, T3 allows 11), or at full size with the two posts and the bridges' ends trimmed to 11 mm",
    print_note="""
At 50 x 32 x 12 mm it is 1 mm too tall for T3 (11 mm), so print it at 0.9x or trim the bridge ends. Print it with the dorsal rail down on supports under the
lateral rails, or on its side. 2 mm rails and 3 mm holes are above FT-1's limits, so this tests nothing fine; the real
plate's contoured underside is what is hard.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
