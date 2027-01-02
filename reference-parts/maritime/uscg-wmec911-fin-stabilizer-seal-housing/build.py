"""Fin stabilizer seal housing for USCGC Forward (WMEC 911), stainless steel LPBF by the Navy's AM Center of
Excellence, installed January 2025. Grade C: the 15 in outside diameter is stated; the collar, bore and heights are
scaled from the Coast Guard's photo of the part on its build plate, and the screw circle from the installed photo.
Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source("S1", "CGC Forward to the Future: The First 'Critical' Metal Additively Manufactured (AM) Part", "US Coast Guard DCMS (Gear & Grit blog)",
           "2025-04-24", "https://www.dcms.uscg.mil/Gear-Grit-Blog-View/Article/4165725/cgc-forward-to-the-future-the-first-critical-metal-additively-manufactured-am-p/",
           "US-gov public domain",
           "'15-inch stainless steel seal housing', LPBF at the Navy's AM CoE, installed 20 Jan 2025; photo 250424-G-IF123-1000 "
           "(the part on its build plate, 3024 x 4032 px) for the collar, bore and heights; photo 250424-G-IF123-1001 (installed "
           "in the hull, 2826 x 3355 px) for the face, the bore ratio and the 12 countersunk screws"),
]
# Scale: photo 1000 sees the part from about 24 deg above the plate (the collar's top ellipse is 245 px tall and
# 600 px wide in a 0.75x crop, sin 24 deg = 0.41). Widths are true; heights are divided by cos 24 deg = 0.91.
# The flange is 713 px across = 15 in (381 mm), so 0.534 mm/px.
MMPX = 15 * IN / 713
d = {
    "flange_od": Dim(15 * IN, "S1 (stated: '15-inch seal housing'), taken as the flange OD", "+-3 mm"),
    "collar_od": Dim(round(600 * MMPX, 1), "S1 photo 1000: collar 600 px across at 0.534 mm/px", "+-8 mm"),
    "bore": Dim(round(482 * MMPX, 1), "S1 photo 1000: bore 482 px across; photo 1001 gives face OD / bore = 1.52, which agrees (381 / 257 = 1.48)", "+-8 mm"),
    "collar_h": Dim(round(80 / 0.91 * MMPX, 1), "S1 photo 1000: collar's front face about 80 px tall, /0.91 for the view angle", "+-8 mm"),
    "flange_t": Dim(round(45 / 0.91 * MMPX, 1), "S1 photo 1000: flange edge about 45 px tall, /0.91", "+-6 mm"),
    "n_screws": Dim(12, "S1 photo 1001: about 12 countersunk socket screws around the face", "+-1", unit="screws"),
    "screw_bc": Dim(352.0, "S1 photo 1001: screw centers about 25 px inside the 650 px face edge (0.92 of the OD)", "+-8 mm"),
    "screw_hole": Dim(11.0, "est.: M10 clearance; the heads are about 30 px (18 mm) in photo 1001", "+-2 mm"),
    "csk_d": Dim(20.0, "est.: 90 deg countersink for an M10 flat socket head", "+-3 mm"),
}
v = lambda k: float(d[k].value)
t, hc = v("flange_t"), v("collar_h")
body = (cq.Workplane("XY").circle(v("flange_od") / 2).extrude(t)
        .union(cq.Workplane("XY").workplane(offset=t).circle(v("collar_od") / 2).extrude(hc)))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("bore") / 2).extrude(t + hc + 2))
# countersunk screw holes from the flange face (z = 0, the face that sits flush with the hull plating)
n = int(v("n_screws"))
pts = [(v("screw_bc") / 2 * math.cos(2 * math.pi * i / n), v("screw_bc") / 2 * math.sin(2 * math.pi * i / n)) for i in range(n)]
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(pts).circle(v("screw_hole") / 2).extrude(t + 2))
csk_depth = (v("csk_d") - v("screw_hole")) / 2
for x, y in pts:
    cone = cq.Solid.makeCone(v("csk_d") / 2 + 0.5, v("screw_hole") / 2, csk_depth + 0.5, cq.Vector(x, y, -0.5), cq.Vector(0, 0, 1))
    body = body.cut(cq.Workplane("XY").add(cone))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="uscg-wmec911-fin-stabilizer-seal-housing", sources=S, dims=d,
    name="Fin stabilizer seal housing, USCGC Forward (WMEC 911): stainless steel LPBF (Navy AM Center of Excellence)",
    catalog_id="uscg-wmec911-fin-stabilizer-seal-housing",
    material="316L",
    process="LPBF (Navy AM Center of Excellence), machined",
    grade="C",
    grade_reason="the 15 in OD is stated (S1); the collar, bore and heights are scaled from the build-plate photo and the "
                 "screw circle from the installed photo (S1).",
    plausible=["M10 countersunk screws (head size scaled, thread assumed)", "316L (S1 says stainless steel only)",
               "plain bore: seal grooves or lands inside it are not visible and not drawn"],
    pins_down=["stepped ring: wide flange and a narrower collar with a large through bore, printed collar-up (S1 photo 1000)",
               "flange face flush with the hull plating around the fin shaft, about 12 countersunk screws (S1 photo 1001)",
               "15 in, stainless steel, LPBF, installed 20 Jan 2025, the first NAVSEA-'critical' AM part on a military surface ship (S1)"],
    still_guessed=["seal grooves, lands and any internal step in the bore", "screw size and whether the holes are drilled after printing"],
    min_wall=31.0, min_hole=11.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.8),
    images=[("ref-on-build-plate.jpg", "S1", "US-gov public domain (US Coast Guard photo 250424-G-IF123-1000, cropped)",
             "the as-printed housing on its build plate, collar up")],
    role="Seal housing where the fin stabilizer's shaft passes through the hull of a 270 ft Coast Guard medium endurance "
         "cutter; it keeps seawater out around the fin, and a failure means a three-week dry docking (S1).",
    method="The 15 in figure (S1) is taken as the flange OD. In photo 1000 (0.75x crop) the flange is 713 px across, so "
           "0.534 mm/px; the collar is 600 px (320 mm), the bore 482 px (257 mm). The camera is about 24 deg above the plate "
           "(the collar's top ellipse is 245 x 600 px), so heights are divided by 0.91: collar about 80 px (47 mm), flange "
           "edge about 45 px (26 mm). Photo 1001 shows the flange face flush with the hull, face OD / bore = 600 / 395 px = "
           "1.52 (the model has 1.48), with about 12 countersunk socket screws whose centers sit about 25 px inside the "
           "650 px face edge, so a 352 mm screw circle.",
    section_suggestion="a 100 x 45 mm arc of the ring at full height (73 mm) is too tall for T3's 11 mm; an 11 mm slice of the flange with two countersunk holes (100 x 45 x 11 mm) fits T3",
    print_note="The housing is 381 mm across and 73 mm tall, far beyond FT-1. Print the whole ring at about 0.1x on D40 "
               "(37 mm), or a full-size 100 x 45 x 11 mm slice of the flange with two countersunk screw holes on T3, which "
               "tests the 316L sealing face and countersinks that meet seawater.",
    notes="The Coast Guard's photos are US-government works; one is committed, cropped. The part was to be checked at the "
          "ship's next dry docking (S1).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.2)
