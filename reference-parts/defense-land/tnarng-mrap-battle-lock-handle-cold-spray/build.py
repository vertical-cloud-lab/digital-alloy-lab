"""MRAP armored-door Battle Lock Handle, cold-spray printed and machined in the field (Tennessee Army National Guard,
University of Tennessee DARC and DEVCOM ARL with SPEE3D's Expeditionary Manufacturing Unit, February 2026).
Reconstruction for issue 575, drawn from the published photo of the original handle beside the machined
replacement and an as-sprayed blank. No dimension is published, so the scale is assumed (grade D).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Case study: Tennessee Army National Guard", "SPEE3D", "2026",
           "https://www.spee3d.com/case_study/tennessee-army-national-guard/", "copyrighted, cited only",
           "the alloy ('a stainless-steel Battle Lock Handle'), 'designed, printed and installed in under 10 hours', "
           "a 6 to 10-week supply lead time avoided"),
    Source("S2", "From six weeks to ten hours: SPEE3D is closing the U.S. Army's forward logistics gap",
           "3D Printing Industry", "2026-03-05",
           "https://3dprintingindustry.com/news/from-six-weeks-to-ten-hours-spee3d-is-closing-the-u-s-armys-forward-logistics-gap-249613/",
           "copyrighted, cited only (photo kept out of the repo)",
           "the story (failed handle took the MRAP's door lock out of service; designed, printed, heat-treated and "
           "machined on site in under ten hours; delivered by drone) and the photo 'Original MRAP Battle Lock Handle "
           "component next to Cold Spray additively manufactured finished replacement and initial print variations', "
           "from which the shape and proportions are read"),
    Source("S4", "Critical components on demand (UT Tickle College of Engineering news)", "University of Tennessee",
           "2026", "https://tickle.utk.edu/news/critical-components-on-demand/", "copyrighted, cited only",
           "the university's account of the same demonstration"),
]
# The S2 photo (1024 x 509 px) looks down at about 45 deg on three parts lying side by side: the original handle
# (left), the machined replacement (center) and an as-sprayed blank (right). Widths are read across the center
# part (about 150 px) where it is nearly square to the camera; lengths along it are foreshortened and are corrected
# by about 1/cos(30 deg) (est.). There is no object of known size in the frame, so the bar width is assumed.
d = {
    "bar_w": Dim(38.0, "est.: assumed 1.5 in bar width (no scale in S2); every other length follows from it", "+-35 %",
                 note="sets the scale: 150 px across the center part in S2, so about 0.25 mm/px"),
    "length": Dim(185.0, "S2, the replacement spans about 4.2 bar widths end to end once foreshortening is corrected "
                         "(its end is cut by the frame, +10 % allowed)", "+-25 % on the ratio, plus the scale"),
    "grip_len": Dim(110.0, "S2, the heat-shrink-covered grip is about 0.6 of the length", "+-20 %"),
    "thick": Dim(8.0, "S2, the bar's side face reads about 0.2 of its width (foreshortened)", "+-40 %"),
    "joggle": Dim(6.0, "S2, a short sloped step where the grip meets the bare end, read as an offset of about "
                       "0.75 bar thickness between the grip and the drive end", "+-50 %"),
    "joggle_run": Dim(14.0, "S2, the step's run is about 0.35 bar widths", "+-50 %"),
    "drive_hole": Dim(24.0, "S2, the rounded-square drive hole is about 0.63 of the bar width (95 of 150 px)", "+-20 %"),
    "drive_r": Dim(5.0, "S2, the drive hole's corners are generously rounded (radius about 0.2 of its side)", "+-50 %"),
    "hole_to_end": Dim(22.0, "S2, the hole's center sits about 0.58 bar widths from the drive end", "+-25 %"),
    "corner_r": Dim(6.0, "S2, the drive end's corners are rounded (radius est.)", "+-50 %"),
}
v = lambda k: float(d[k].value)
w, L, t = v("bar_w"), v("length"), v("thick")
Lg, jog, run = v("grip_len"), v("joggle"), v("joggle_run")
Ld = L - Lg - run  # drive-end length

# x along the handle (drive end at x = 0), y across, z up. The drive end sits jog lower than the grip.
prof = (cq.Workplane("XZ")
        .moveTo(0, 0).lineTo(Ld, 0).lineTo(Ld + run, jog).lineTo(L, jog).lineTo(L, jog + t)
        .lineTo(Ld + run, jog + t).lineTo(Ld, t).lineTo(0, t).close())
body = prof.extrude(-w / 2, both=True)  # symmetric about y = 0
body = body.edges("|Z").edges("<X").fillet(v("corner_r"))
body = body.edges("|Z").edges(">X").fillet(v("corner_r") * 0.8)
hole = (cq.Workplane("XY").workplane(offset=-1).center(v("hole_to_end"), 0)
        .rect(v("drive_hole"), v("drive_hole")).extrude(t + 2).edges("|Z").fillet(v("drive_r")))
body = body.cut(hole)
try:
    body = body.faces(">Z").edges().fillet(0.8)
except Exception:
    pass

part = Part(
    slug="tnarng-mrap-battle-lock-handle-cold-spray",
    name="MRAP armored-door Battle Lock Handle, cold-spray printed and machined in the field (SPEE3D EMU)",
    catalog_id="tnarng-mrap-battle-lock-handle-cold-spray", material="316L",
    process="Cold spray AM (SPEE3D), heat treated and machined",
    grade="D",
    grade_reason="shape read from the published photo of the original handle beside the machined replacement (S2): a "
                 "straight flat bar with a joggle, a rounded-square drive hole at one end and a heat-shrink-covered "
                 "grip. No dimension is published and nothing of known size is in the frame, so the 38 mm bar width "
                 "is assumed and every other length is a ratio read from the photo. SPEE3D states stainless steel (S1); "
                 "the grade is not given, so 316L (SPEE3D's stainless feedstock) is used for the mass estimate.",
    sources=S, dims=d,
    plausible=["the joggle as a straight sloped step (S2 shows a short transition under the heat shrink)",
               "uniform bar thickness; edge breaks"],
    pins_down=["the topology of the replacement: a flat bar, drive end with a rounded-square hole, a short joggle, "
               "and a long plain grip (S2)",
               "the replacement simplifies the original's cast ring end and wavy finger grip into a straight bar that "
               "can be cut from a cold-sprayed slab and machined in the field (S2: the as-sprayed blank is a "
               "straight slab of about the same footprint)"],
    still_guessed=["absolute size (scale assumed)", "the stainless grade (316L assumed)", "the drive hole's exact size, which must match the "
                   "lock's square shaft", "thickness and joggle height"],
    min_wall=t, min_hole=v("drive_hole"), section_axis="y", view=(1, -1.4, 0.9),
    role="Inside lever that turns the combat lock of an MRAP's armored door. When it broke on a Tennessee training "
         "range in February 2026, the door could no longer be locked and the vehicle was pulled from service; the "
         "replacement was designed, cold-sprayed, heat treated and machined on site in under ten hours and flown to "
         "the vehicle by drone, against a usual six-to-ten-week resupply (S2).",
    method="""
1. S2's photo shows the original handle (a cast ring end with a rounded-square drive hole, a cranked neck and a wavy
   finger grip), the machined cold-spray replacement and an as-sprayed blank side by side.
2. The replacement is drawn: a flat bar 38 mm wide (assumed, no scale in the photo), about 4.2 widths long, with the
   grip (about 0.6 of the length, covered by heat shrink in S2) offset by about one bar thickness from the drive end
   through a short sloped joggle.
3. The rounded-square drive hole is about 0.63 of the bar width and centered about 0.58 widths from the end.
4. Thickness (about 0.2 of the width) is read from the foreshortened side face and is the weakest number.
""",
    section_suggestion="the drive end with its hole and the joggle: about 60 x 38 x 14 mm, flat on the T3 plate",
    print_note="""
At about 185 x 38 x 14 mm the whole handle does not fit FT-1's beds at full size (the T3 plate's usable length is
108 mm); a 0.58x copy fits the T3 plate lying flat. The useful full-size piece is the drive end: the rounded-square
hole, the end radii and the joggle, about 60 x 38 x 14 mm, which fits the T3 plate flat with its 14 mm height turned
on its side (or the D40 plate at reduced scale). The real part was cold-sprayed as a slab and machined, so an LPBF
copy tests the geometry in 316L, not the cold-spray process.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.15)
