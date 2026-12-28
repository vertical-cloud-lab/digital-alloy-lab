"""A320ceo wingtip fence tip, printed spare (Satair, printed at Airbus Reference Manufacturing, Filton; titanium LPBF;
EASA Form 1, 2020). Reconstruction for issue 430, redrawn from Satair's press photo of the printed part (via Airbus):
a forked titanium wedge, the pointed tip piece of the fence, not the whole fence. No dimension is published, so the
size is an estimate (grade D).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Satair provided metal printed flying spare part", "Airbus / Satair", "2020-10-27",
           "https://aircraft.airbus.com/en/newsroom/press-releases/2020-10-satair-provided-metal-printed-flying-spare-part",
           "copyrighted, cited only",
           "stated facts: a cast A320ceo wingtip fence part no longer procurable, re-certified in titanium AM within "
           "five weeks; four versions (starboard, port, upper, lower); four parts (one shipset) printed together in a "
           "26-hour build at Airbus Filton; EASA Form 1"),
    Source("S2", "The first certified metal printed flying spare part for A320ceo by Satair (press photo, image via Airbus)",
           "Satair / Airbus (reproduced by 3D Printing Industry)", "2020-10",
           "https://3dprintingindustry.com/app/uploads/2020/10/Satair-First-3D-Printed-Metal-Spare-Part-1536x1024.jpg",
           "copyrighted, cited only (copy in the private vendor cache, not committed)",
           "the part's shape: a flat wedge with a pointed end, forked at the wide end by a slot with as-built walls, "
           "a recessed lap strip along one edge and a stepped (thinned) end on the upper prong; no scale object"),
]
# Planform read off S2 (1536 x 1024 px; points in px, crop origin (370, 200)), treated as a plan view (the part lies
# nearly face-on). Tip at the left, forked base at the right. The overall length, tip to the far corner of the lower
# prong, is 879 px.
PLAN_PX = [(30, 655), (700, 418), (730, 420), (770, 330), (820, 215), (790, 100), (745, 95), (520, 340),
           (375, 390), (365, 375), (375, 365), (500, 215), (620, 75), (600, 25), (540, 20), (430, 130),
           (85, 580), (30, 600)]
d = {
    "length": Dim(220.0, "est.: four parts (a full shipset) fit one 26-hour titanium LPBF build (S1); 26 h at "
                         "30-60 um layers and 10-40 s a layer allows about 100-300 mm of build height", "+-40 %",
                  note="sets the scale: 879 px in S2, so 0.25 mm/px"),
    "thickness": Dim(0.06 * 220.0, "S2, the upper prong's edge face about 45 px wide, about 0.05-0.06 of the length", "+-40 %"),
    "lap_depth": Dim(2.0, "est.: recess for a fence skin of about 2 mm along the lap strip (S2 shows the step, not its depth)", "+-1 mm"),
    "lap_width": Dim(55 * 0.25, "S2, lap strip about 55 px wide along the long edge", "+-40 %"),
    "slot_w": Dim(0.12 * 220.0, "S2, slot about 105-130 px wide between the prongs", "+-40 %"),
    "slot_len": Dim(0.45 * 220.0, "S2, slot apex about 0.45 of the length from the base", "+-40 %"),
}
v = lambda k: float(d[k].value)
s = v("length") / 879.0
pts = [(x * s, -y * s) for x, y in PLAN_PX]
t = v("thickness")
body = cq.Workplane("XY").polyline(pts).close().extrude(t)
# lap strip: a band along the long lower edge (tip to base), recessed by the skin thickness on the visible face
(x0, y0), (x1, y1) = pts[0], pts[1]
import math  # noqa: E402
ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
band_len = math.hypot(x1 - x0, y1 - y0)
lap = (cq.Workplane("XY").box(band_len + 20, v("lap_width"), v("lap_depth") + 1, centered=(False, False, False))
       .rotate((0, 0, 0), (0, 0, 1), ang).translate((x0 - 10 * math.cos(math.radians(ang)),
                                                        y0 - 10 * math.sin(math.radians(ang)), t - v("lap_depth"))))
body = body.cut(lap)
# upper prong's end: thinned by the same lap depth over its last 45 px (stepped end seen in S2)
(px0, py0), (px1, py1) = (500 * s, -215 * s), (430 * s, -130 * s)
end_cut = (cq.Workplane("XY").polyline([(px0, py0), (px1, py1), (540 * s, -20 * s), (600 * s, -25 * s), (620 * s, -75 * s)])
           .close().extrude(v("lap_depth") + 1).translate((0, 0, t - v("lap_depth"))))
body = body.cut(end_cut)

part = Part(
    slug="satair-a320ceo-wingtip-fence",
    name="A320ceo wingtip fence tip, titanium AM spare (Satair; forked wedge, size estimated)",
    catalog_id="satair-a320ceo-wingtip-fence", material="Ti-6Al-4V", process="LPBF",
    grade="D",
    grade_reason="the shape comes from Satair's press photo of the printed part (S2): a forked wedge, the fence's tip "
                 "piece, not the whole fence as the first version assumed. No dimension or scale object is published, "
                 "so the 220 mm length is an estimate bounded by S1's four parts per 26-hour build (+-40 %); the "
                 "planform proportions are read from S2 (+-10 %), the thickness and lap depth are estimates.",
    sources=S, dims=d,
    plausible=["the slot running through the full thickness (S2 shows as-built walls inside it; its floor is not "
               "visible)", "a flat (untwisted, uncambered) wedge of constant thickness", "the 2 mm lap recess depth"],
    pins_down=["the topology: a flat titanium wedge with a pointed end, forked at the wide end by a slot, with a "
               "recessed lap strip along the long edge and a stepped end on one prong (S2)",
               "the part is the tip piece of each of the four fences (upper and lower, left and right), small enough that "
               "a shipset of four prints in one 26-hour build (S1)"],
    still_guessed=["the absolute size (no scale in S2)", "thickness, the slot's depth and floor, fastener holes and "
                   "how the fence structure seats in the fork", "Ti-6Al-4V (S1 says titanium)"],
    min_wall=t - v("lap_depth"), min_hole=None, section_axis="x", view=(0.4, -1, 1.2),
    role="The pointed tip piece of the A320ceo's wingtip fence, one each at the upper and lower ends of the left and "
         "right fences. The original was a casting that the supplier could no longer deliver; Satair and Airbus "
         "re-certified it as a titanium AM part in five weeks and supply it with an EASA Form 1, printing a shipset "
         "of four in one 26-hour build at Airbus Filton (S1). The fence's structure seats in the fork and its skins "
         "lap onto the recessed strip.",
    method="""
1. S2, Satair's press photo, shows the printed part nearly face-on: a flat wedge with a pointed end, forked at the
   wide end by a slot whose walls are left as built, with a recessed lap strip along the long edge and a thinned end
   on the upper prong. It is the tip piece of the fence, not the whole fence.
2. The planform outline is read off the photo (18 points) and used as a plan view; the overall length is 879 px.
3. No scale object is in the photo and no size is published. The length is set to 220 mm: S1's four parts per 26-hour
   build allows roughly 100-300 mm of build height at common titanium layer times (+-40 %).
4. The thickness (0.06 of the length), the 2 mm lap recess and the through slot are estimates.
""",
    section_suggestion="the pointed tip, the first 100 mm of the wedge with the lap strip, laid flat on T3 at full size (13 mm thick: 11 mm builds need a 0.85x scale or a face-down slice)",
    print_note="""
At an estimated 200 x 160 x 13 mm the tip piece is larger than FT-1's beds; laid flat it needs about 0.25x on T3. A
full-size section of the pointed end (about 100 x 45 mm of wedge with the recessed lap strip, cut to 11 mm thick)
fits T3 and tests the sharp tip and the lap step. Titanium is the real material; AlSi10Mg is a shape check only.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
