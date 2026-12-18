"""Generator exhaust cover for MEDEVAC equipment, cold-spray printed on SPEE3D's Expeditionary Manufacturing Unit by
Tennessee Army National Guard soldiers with the University of Tennessee (DARC) and DEVCOM ARL (February 2026).
Reconstruction for issue 575: the cover is named in one sentence only. A University of Tennessee photo from the same
demonstration shows a soldier holding a D-shaped plate with rows of slanted slots, which reads as a louvered exhaust
cover but is not captioned as one; the shape follows that photo, scaled from the hand holding it (grade D).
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
    Source("S1", "University of Tennessee, Knoxville (DARC), Tennessee Army National Guard & DEVCOM Army Research "
           "Laboratory (case study)", "SPEE3D", "2026", "https://www.spee3d.com/case_study/tennessee-army-national-guard/",
           "copyrighted, cited only",
           "'Multiple survivability-critical components produced on demand, including a MEDEVAC generator cover and "
           "friendly-fire prevention mounting brackets'; the EMU (XSPEE3D printer and SPEE3Dcell post-processing)"),
    Source("S2", "From six weeks to ten hours: SPEE3D is closing the U.S. Army's forward logistics gap",
           "3D Printing Industry", "2026-03-05",
           "https://3dprintingindustry.com/news/from-six-weeks-to-ten-hours-spee3d-is-closing-the-u-s-armys-forward-logistics-gap-249613/",
           "copyrighted, cited only",
           "'The team also produced a generator exhaust cover supporting MEDEVAC equipment and mounting brackets for "
           "a friendly-fire prevention display, components that would traditionally require ordering entire "
           "assemblies at a high cost'"),
    Source("S3", "Critical components on demand (UT Tickle College of Engineering news)", "University of Tennessee",
           "2026-04", "https://tickle.utk.edu/news/critical-components-on-demand/",
           "copyrighted, cited only (photo kept out of the repo)",
           "photo '3D-printed-parts.jpg', alt text 'Soldiers demonstrate 3D printed parts to MAE Department Head': a "
           "soldier holds a machined D-shaped plate with rows of slanted slots (and a second, grille-like piece), "
           "read here as the exhaust cover (not confirmed by the caption); the hand holding it gives the scale"),
]
d = {
    "chord": Dim(210.0, "S3 photo: the straight edge spans about 9 thumb widths of the hand holding it (an adult "
                        "thumb is about 22-24 mm wide)", "+-25 %", note="sets the scale"),
    "rise": Dim(80.0, "S3, the curved edge's depth is foreshortened (the plate is tilted); about six rows of slots "
                      "at about 11 mm pitch fit in it (est.)", "+-35 %"),
    "thick": Dim(5.0, "S3, the plate's edge reads about 0.025 of its length", "+-40 %"),
    "slot_l": Dim(16.0, "S3, slot length about 0.075 of the straight edge", "+-25 %"),
    "slot_w": Dim(4.0, "S3, slot width about a quarter of its length", "+-30 %"),
    "slot_angle": Dim(45.0, "S3, the slots slant at about 45 deg to the straight edge", "+-10 deg", unit="deg"),
    "slot_pitch": Dim(15.0, "S3, about 13 slots along the straight edge", "+-20 %"),
    "row_pitch": Dim(11.0, "est.: row pitch (foreshortened in S3)", "+-30 %"),
    "margin": Dim(9.0, "est.: solid border inside the outline", "+-40 %"),
    "mount_d": Dim(6.5, "est.: two mounting holes at the ends of the straight edge (not visible in S3)", "+-1.5 mm"),
}
v = lambda k: float(d[k].value)
c, h, t = v("chord"), v("rise"), v("thick")
Rc = (c * c / 4 + h * h) / (2 * h)
yc = -(Rc - h)  # circle center below the chord

# the straight edge along x at y = 0, the curved edge toward +y, plate thickness along z
body = cq.Workplane("XY").moveTo(-c / 2, 0).lineTo(c / 2, 0).threePointArc((0, h), (-c / 2, 0)).close().extrude(t)
m, sl = v("margin"), v("slot_l")
reach = sl / 2 * math.cos(math.radians(45)) + v("slot_w") / 2
pts = []
y = m + reach
while y < h - m - reach:
    x = -c / 2
    while x <= c / 2:
        if math.hypot(x, y - yc) <= Rc - m - reach and abs(x) <= c / 2 - m - reach:
            pts.append((x, y))
        x += v("slot_pitch")
    y += v("row_pitch")
for (x, y) in pts:
    body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(x, y)
                    .slot2D(sl, v("slot_w"), v("slot_angle")).extrude(t + 2))
for sx in (-1, 1):
    body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(sx * (c / 2 - 12), 7.0)
                    .circle(v("mount_d") / 2).extrude(t + 2))

part = Part(
    slug="medevac-generator-exhaust-cover-spee3d-emu-tnarng-2026",
    name="MEDEVAC generator exhaust cover, cold-spray printed on SPEE3D's EMU (Tennessee ARNG, 2026)",
    catalog_id="medevac-generator-exhaust-cover-spee3d-emu-tnarng-2026", material="316L",
    process="Cold spray AM (SPEE3D XSPEE3D in the EMU), heat treated and machined (est.)",
    grade="D",
    grade_reason="the cover is named in one sentence (S1, S2) with no photo or dimension. The shape follows a "
                 "University of Tennessee photo from the same demonstration (S3) of a D-shaped plate with rows of "
                 "slanted slots, which reads as a louvered exhaust cover but is not captioned as one; it is scaled "
                 "from the hand holding it (+-25 %). The alloy is not stated: 316L (the EMU's stainless, suited to "
                 "exhaust heat) is assumed.",
    sources=S, dims=d,
    plausible=["the identification of S3's slotted plate as the exhaust cover", "a flat plate (S3's may be slightly "
               "curved)", "the curved edge's depth and the row count", "the two mounting holes"],
    pins_down=["a generator exhaust cover for MEDEVAC equipment, cold-spray printed on the EMU during the February "
               "2026 Tennessee demonstration, made instead of ordering a whole assembly (S1, S2)"],
    still_guessed=["shape and size (if S3's part is not the cover, everything)", "the alloy", "how it mounts"],
    min_wall=t, min_hole=v("slot_w"), section_axis="x", view=(0.6, -1.2, 1.4),
    role="Cover over the exhaust outlet of a generator that powers MEDEVAC equipment, keeping debris and rain out while "
         "letting the exhaust through. Tennessee Army National Guard soldiers cold-spray printed it on SPEE3D's "
         "Expeditionary Manufacturing Unit in February 2026, instead of ordering the whole assembly it normally comes "
         "with (S1, S2).",
    method="""
1. S1 and S2 name the part and nothing more. S3's photo from the same demonstration shows a soldier holding a
   machined D-shaped plate with rows of slanted slots; it is taken to be the cover (not confirmed).
2. The straight edge spans about nine thumb widths of the hand under it, about 210 mm; the curved edge's depth is
   foreshortened, so an 80 mm rise (about six rows of slots) is assumed.
3. Slots 16 x 4 mm at 45 deg, 15 mm apart along rows 11 mm apart, inside a 9 mm border; two mounting holes added.
""",
    section_suggestion="a 108 x 47 mm piece of the slotted field with the straight edge, 5 mm thick, full size on T3",
    print_note="""
At about 210 x 80 x 5 mm the cover is only 5 mm thick, so it fits the T3 plate's height, but not its 47 mm width:
print a 108 x 47 mm piece of the slotted field at full size (the slot pattern and edge are what matter), or the
whole cover at about 0.5x. The real part is cold-sprayed and machined; an LPBF copy tests the geometry.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.15)
