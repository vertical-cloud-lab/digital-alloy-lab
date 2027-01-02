"""BDR&F printed metal eye-end link rod marked '19207 12505999-004-AM' and 'MFR-19204 BDRF' (TACOM drawing 12505999,
dash 004, additively manufactured version), made at the RIA-JMTC Advanced Manufacturing Center of Excellence.
Reconstruction for issue 575 from the DVIDS top-view photo of the finished rod (S1). The scale comes from its
threaded stud: the thread's major diameter over its pitch (25.5 px over 4.93 px, measured over 26 crests) is 5.2,
which matches a 1/4-20 UNC thread (5.0), the usual inch thread on TACOM linkages.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
import numpy as np  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "RIA-JMTC Advanced Manufacturing Center of Excellence celebrates five years of success as it "
                 "transforms Army sustainment with BDR&F (image series; DVIDS image 8406626)",
           "RIA-JMTC (via DVIDS)", "2024-02-27", "https://www.dvidshub.net/image/8406626", "US-gov public domain",
           "photo of the printed link rod lying on a steel plate, seen from above (1000 x 248 px thumbnail): eye end, "
           "dog-leg, flat shank with raised lettering '19207 12505999-004-AM' and 'MFR-19204 BDRF', pointed end, "
           "plain neck and threaded stud; every dimension is read from it"),
    Source("S2", "RIA-JMTC Advanced Manufacturing Center of Excellence celebrates five years of success with BDR&F "
                 "program", "US Army (army.mil), RIA-JMTC", "2024-05-15",
           "https://www.army.mil/article/276347/ria_jmtc_advanced_manufacturing_center_of_excellence_celebrates_five_years_of_success_with_bdrf_program",
           "US-gov public domain", "program text: BDR&F temporary-use parts printed and made in hours or days, "
                                   "typically shipped within a week (no geometry)"),
    Source("S3", "Additive manufacturing advances support Army ground vehicle readiness, extend fight",
           "US Army DEVCOM Ground Vehicle Systems Center (army.mil)", "2025-03-06", "https://www.army.mil/article/283566",
           "US-gov public domain", "program text: parts for nearly four dozen product lines approved for temporary use "
                                   "(no geometry)"),
]
# Pixel coordinates are in S1's 1000 px thumbnail; the eye hole's center is at (66, 122). Lengths along the rod are
# read straight off the photo. The camera is tilted about 15 deg from straight down (the hole's outline is 57 x 57 px,
# so the tilt is under 18 deg, and its far inner wall shows as a 10 px band), so widths need no correction.
s = 0.2576  # mm per px, from the thread (the "scale" Dim below)
d = {
    "scale": Dim(0.2576, "S1: the stud's thread pitch is 4.93 px (autocorrelation over 26 crests, three rows agree "
                         "within 0.05 px) and its major diameter 25.5 px; their ratio 5.2 fits a 1/4-20 UNC thread "
                         "(5.0; 5/16-18 would be 5.6, M6 x 1 6.0), so 1.270 mm = 4.93 px", "+-6 %", unit="mm/px",
                 note="if the thread were 5/16-18, every length would be 11 % larger"),
    "thread_d": Dim(6.35, "1/4-20 UNC major diameter (S1 reads 25.5 px = 6.6 mm at this scale)", "+-0.3 mm"),
    "eye_od": Dim(31.0, "S1: the eye's outline lies 60 px above and 62 px left of the hole's center", "+-8 %"),
    "hole": Dim(14.5, "S1: the hole's top outline is 57 px across both ways", "+-8 %"),
    "t": Dim(10.0, "S1: the hole's far inner wall shows 10 px tall with the camera tilted about 15 deg (10 px / "
                   "sin 15 deg = 39 px)", "+-30 %", note="the bar's thickness; the photo is a top view"),
    "w": Dim(14.2, "S1: the bar's top face is 55 px wide from the end of the eye's taper to the pointed end",
             "+-8 %"),
    "taper_x": Dim(41.0, "S1: the eye's taper narrows to the bar's width at x = 225 px", "+-8 %"),
    "taper_y": Dim(2.2, "S1: the bar's center line there sits 8.5 px above the hole's center", "+-1 mm"),
    "bend_x": Dim(86.0, "S1: the dog-leg ends and the straight shank begins at x = 400 px", "+-8 %"),
    "offset_y": Dim(10.5, "S1: the shank's center line is 51 px (13.1 mm) above the hole's center; about 2.6 mm of "
                          "that is the raised shank seen at a 15 deg tilt (offset_z x sin 15 deg)", "+-25 %",
                    note="in-plane offset of the dog-leg"),
    "offset_z": Dim(8.0, "S1: the eye's shadow touches it, but the shank's shadow is detached from it by up to 22 px "
                         "just past the bend and less toward the stud, so the shank stands off the plate when the eye "
                         "lies flat (est. from the shadows)", "+-60 %", note="out-of-plane offset of the dog-leg"),
    "shank_end": Dim(179.8, "S1: the shank's parallel sides end at x = 764 px", "+-6 %"),
    "point_end": Dim(185.0, "S1: the pointed end meets the stud's neck at x = 784 px", "+-6 %"),
    "neck_end": Dim(199.4, "S1: the plain neck ends and the thread starts at x = 840 px", "+-6 %"),
    "stud_end": Dim(232.9, "S1: the thread ends at x = 970 px (the rod is 249 mm long overall)", "+-6 %"),
    "text_h": Dim(4.2, "S1: the raised characters are 15-16 px tall", "+-10 %"),
    "text_relief": Dim(0.5, "est.: raised lettering printed with the part (its height is not visible in a top view)",
                       "+-0.3 mm"),
    "line1_x": Dim(138.6, "S1: '19207  12505999-004-AM' runs from x = 452 to 756 px", "+-6 %",
                   note="center of the line along the rod"),
    "line2_x": Dim(138.1, "S1: 'MFR-19204  BDRF' runs from x = 512 to 692 px", "+-6 %"),
    "line_gap": Dim(5.0, "S1: the two lines' centers are 19.5 px apart", "+-15 %"),
    "stroke": Dim(0.7, "S1: the characters' strokes are about 3 px wide", "+-0.2 mm",
                  note="the finest feature on the part"),
}
v = lambda k: float(d[k].value)
t, w, R = v("t"), v("w"), v("eye_od") / 2
x1, y1 = v("taper_x"), v("taper_y")
x2, y2, z2 = v("bend_x"), v("offset_y"), v("offset_z")
rt = v("thread_d") / 2

# the eye's flat end, z from -t/2 to t/2: the convex hull of the eye's circle and the bar's end section at x1
ang = np.linspace(0, 2 * np.pi, 181)[:-1]
pts = np.vstack([np.c_[R * np.cos(ang), R * np.sin(ang)], [[x1, y1 - w / 2], [x1, y1 + w / 2]]])
from scipy.spatial import ConvexHull  # noqa: E402
hull = pts[ConvexHull(pts).vertices]
eye = cq.Workplane("XY").workplane(offset=-t / 2).polyline([tuple(p) for p in hull]).close().extrude(t)


def rect_wire(x, yc, zc):
    return cq.Wire.makePolygon([cq.Vector(x, yc + a, zc + b) for a, b in
                                ((-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2))], close=True)


# dog-leg: a ruled loft from the end of the eye's taper to the start of the shank, offset in plane and out of plane
dogleg = cq.Workplane("XY").add(cq.Solid.makeLoft([rect_wire(x1, y1, 0.0), rect_wire(x2, y2, z2)], True))
xs = v("shank_end")
shank = cq.Workplane("XY").box(xs - x2, w, t).translate(((x2 + xs) / 2, y2, z2))
point = (cq.Workplane("YZ", origin=(xs, y2, z2)).rect(w, t)
         .workplane(offset=v("point_end") - xs).circle(rt).loft(ruled=True))
stud = (cq.Workplane("YZ", origin=(v("point_end") - 0.5, y2, z2)).circle(rt)
        .extrude(v("stud_end") - v("point_end") + 0.5))
try:
    stud = stud.faces(">X").edges().chamfer(0.6)
except Exception:
    pass
body = eye.union(dogleg).union(shank).union(point).union(stud)
body = body.cut(cq.Workplane("XY").workplane(offset=-t / 2 - 1).circle(v("hole") / 2).extrude(t + 2))

# raised part-number lettering on the shank's top face (Lato/DejaVu bold here; the real font is a plain sans)
fs = v("text_h") / 0.757  # cap height is about 0.757 of the font size for the bundled sans
ztop = z2 + t / 2
for txt, xc, dy in (("19207  12505999-004-AM", v("line1_x"), v("line_gap") / 2),
                    ("MFR-19204  BDRF", v("line2_x"), -v("line_gap") / 2)):
    letters = (cq.Workplane("XY").workplane(offset=ztop).center(xc, y2 + dy)
               .text(txt, fs, v("text_relief"), kind="bold", halign="center", valign="center"))
    body = body.union(letters)

part = Part(
    slug="ria-jmtc-bdrf-tacom-12505999-004-am-eye-link-rod",
    name="BDR&F printed metal eye-end link rod marked '19207 12505999-004-AM' and 'MFR-19204 BDRF' (TACOM drawing "
         "12505999-004, AM version), made at the RIA-JMTC Advanced Manufacturing Center of Excellence",
    catalog_id="ria-jmtc-bdrf-tacom-12505999-004-am-eye-link-rod", material="17-4PH",
    process="Metal AM (process not stated; powder-bed texture and raised lettering), stud thread machined",
    grade="C",
    grade_reason="outline read from DVIDS's top-view photo of the finished rod (S1) and scaled from its threaded "
                 "stud, identified as 1/4-20 UNC from the ratio of its major diameter to its pitch (pitch measured "
                 "over 26 crests, +-6 %). Lengths and widths along the photo are measured; the bar's thickness and "
                 "the dog-leg's out-of-plane step are estimates from the hole's visible inner wall and the shadows. "
                 "The alloy is not published: 17-4PH is assumed for the mass.",
    sources=S, dims=d,
    plausible=["the bar's thickness (10 mm) and the dog-leg's out-of-plane step (8 mm): a top view shows neither "
               "directly", "sharp bends at both ends of the dog-leg (S1 shows them rounded)", "the thread drawn as "
               "its major-diameter cylinder", "the lettering's font, weight and 0.5 mm relief"],
    pins_down=["a flat link: a round eye with a 14.5 mm hole tapering into a 14 mm wide bar, a dog-leg, a straight "
               "shank with two lines of raised lettering, a pointed end, a plain neck and a threaded stud, 249 mm "
               "long overall (S1, scaled from the thread)", "the markings: TACOM drawing 12505999 dash 004 in its "
               "'-AM' version (CAGE 19207), made by CAGE 19204 for BDR&F (S1)", "printed with the lettering in "
               "place; the stud's thread looks machined (S1)"],
    still_guessed=["the thread (1/4-20 UNC fits best; 5/16-18 would scale everything up 11 %)", "the bar's "
                   "thickness and the dog-leg's step out of the eye's plane", "the alloy and process", "the vehicle "
                   "and linkage it belongs to (the drawing number is not matched in public sources)"],
    min_wall=v("stroke"), min_hole=v("hole"), section_axis="y", section_at=v("offset_y"),
    view=(0.9, -1.4, 1.1),
    role="A push-pull link from an Army ground vehicle's control linkage (vehicle not stated): a pin through the eye, "
         "the threaded stud into a clevis or rod end. Rock Island Arsenal's AM Center of Excellence printed it as a "
         "Battle Damage Repair and Fabrication part, TACOM drawing 12505999-004 with an '-AM' suffix, approved for "
         "temporary use when the original is long-lead or obsolete (S1-S3).",
    method="""
1. S1 is a top view of the rod on a steel plate, with no ruler. Its stud gives the scale: the thread's crests repeat
   every 4.93 px (autocorrelation of the brightness along the stud, three rows agreeing within 0.05 px) and the
   stud is 25.5 px across. Diameter over pitch is 5.2: 1/4-20 UNC gives 5.0, 5/16-18 5.6 and M6 x 1 6.0. Taking
   1/4-20, 1.270 mm = 4.93 px, so 0.2576 mm/px, and the rod is 249 mm long.
2. The outline is traced column by column (the plate is bright, the bar dark): the eye (31 mm across, 14.5 mm hole)
   tapers to the 14.2 mm bar by 41 mm from the hole; the dog-leg runs from 41 to 86 mm; the shank's parallel sides
   end at 180 mm, the pointed end at 185 mm, the plain neck at 199 mm and the thread at 233 mm.
3. The hole's outline is round (57 x 57 px) while its far inner wall shows as a 10 px band, so the camera is
   tilted about 15 deg; that makes the bar about 10 mm thick. The eye's shadow touches it but the shank's shadow is
   detached from it just past the bend, so the dog-leg also steps the shank out of the eye's plane, by about 8 mm
   (a rough figure from the shadows). The rest of the dog-leg's image offset, 10.5 mm, is drawn in plane.
4. The lettering is modeled as two lines of 4.2 mm raised characters, 0.5 mm high, at the positions S1 shows.
""",
    section_suggestion="the flat shank with its raised lettering, the pointed end and the start of the neck, 108 x "
                       "14 x 10.5 mm (x 86 to 194 mm), full size, flat on T3",
    print_note="""
At about 249 x 33 x 18 mm the rod fits FT-1 whole at about 0.43x on the T3 plate, which shrinks the lettering to
0.2 mm relief. The better test is full size: the shank from the end of the dog-leg to the start of the stud's neck
(x 86 to 194 mm), 108 x 14 x 10.5 mm flat on the T3 plate, with the raised part-number lettering on top (4.2 mm
characters with strokes about 0.7 mm wide and 0.5 mm high, near FT-1's resolution) and the pointed taper into the
neck. The eye end (57 x 31 x 10 mm) also fits full size on its own. The alloy and process of the real rod are not
published; 17-4PH by LPBF is a reasonable stand-in.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.02, angtol=0.15)
