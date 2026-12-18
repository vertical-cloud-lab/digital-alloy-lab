"""MT-LB armored personnel carrier rear door interior handle (a bell-crank lever on a keyed shaft), printed in metal by
laser powder bed fusion by the Finnish Defence Forces, examined and installed. Reconstruction for issue 575 from
Picture 3(a) of Rautio and Valtonen (2022), a render of the scanned handle. No dimension is published, so the size is
a typical door lever's (grade D); the shape and proportions are read from the picture.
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
    Source("S1", "Supporting military maintenance and repair with additive manufacturing (J. Military Studies 11(1): "
           "23-36, Rautio and Valtonen)", "National Defence University (Finland) and Aalto University, in the "
           "Journal of Military Studies", "2022", "https://doi.org/10.2478/jms-2022-0003",
           "CC BY-NC-ND 4.0 (not committed)",
           "Picture 3(a) 'Rear door interior handle' (a render of the scanned part: shape and proportions); the five "
           "parts printed on an SLM280 Twin and an EOS M290 in maraging steel 18Ni(300) or stainless steel ('361L', "
           "read as 316L), examined and installed; 'the average size of APC spare parts was 87.77 cm3'"),
    Source("S2", "Simulation analysis of additive manufacturing support for military maintenance during operations "
           "(J. Defense Modeling and Simulation, Rautio, Vehvilainen and Lehtonen)", "National Defence University "
           "(Finland), in SAGE's JDMS", "2026-08-27", "https://doi.org/10.1177/15485129261473305",
           "CC BY (publisher refused the runner, HTTP 403; read through the Edison excerpts in S3)",
           "the MT-LB fleet and its printable spares (300 metal parts), 20 metal parts printed"),
    Source("S3", "Edison literature search: gap check for missing parts (edison/gap-check-missing-parts/)",
           "Edison Scientific", "2026-12-17", "../edison/gap-check-missing-parts/answer.md", "search summary",
           "pointer to S1 and S2"),
]
d = {
    "arm_len": Dim(130.0, "est.: hub to grip-pin centers of a hand lever for an armored door latch; S1 gives no size",
                   "+-35 %", note="sets the scale; the other sizes are fractions of it read from S1 Picture 3(a)"),
    "hub_od": Dim(29.5, "S1 Picture 3(a): hub about 0.23 of the long arm", "+-20 %"),
    "hub_h": Dim(18.0, "S1 Picture 3(a): hub taller than the arm, about 1.8 arm thicknesses (est.)", "+-30 %"),
    "bore": Dim(16.0, "S1 Picture 3(a): keyed bore about 0.55 of the hub", "+-20 %"),
    "key_w": Dim(4.0, "S1 Picture 3(a): a key notch at the bore's edge", "+-1.5 mm"),
    "arm_w": Dim(20.0, "S1 Picture 3(a): long arm about 0.15 of its length wide, tapering a little", "+-25 %"),
    "arm_t": Dim(10.0, "est.: arm thickness (the picture's view hides it); a flat forged-lever section", "+-30 %"),
    "pin_d": Dim(14.0, "S1 Picture 3(a): a round pin standing on the long arm's end, about 0.11 of the arm", "+-25 %"),
    "pin_h": Dim(10.0, "S1 Picture 3(a): the pin stands about as tall as the arm is thick", "+-35 %"),
    "short_len": Dim(55.0, "S1 Picture 3(a): the short arm, hub to its end boss, about 0.4 of the long arm (seen "
                           "foreshortened)", "+-30 %"),
    "short_ang": Dim(100.0, "S1 Picture 3(a): angle between the arms, about 105 deg in the oblique view", "+-15 deg",
                     unit="deg"),
    "cross_hole": Dim(4.0, "S1 Picture 3(a): a small cross hole in the hub next to the long arm (taper pin, est.)",
                      "+-1.5 mm"),
}
v = lambda k: float(d[k].value)
L, t, w = v("arm_len"), v("arm_t"), v("arm_w")


def bar(length, w0, w1, ang, z0, th):
    a = math.radians(ang)
    ux, uy, nx, ny = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    pts = [(nx * w0 / 2, ny * w0 / 2), (length * ux + nx * w1 / 2, length * uy + ny * w1 / 2),
           (length * ux - nx * w1 / 2, length * uy - ny * w1 / 2), (-nx * w0 / 2, -ny * w0 / 2)]
    b = cq.Workplane("XY").polyline(pts).close().extrude(th).translate((0, 0, z0))
    return b.union(cq.Workplane("XY").center(length * ux, length * uy).circle(w1 / 2).extrude(th).translate((0, 0, z0)))


body = cq.Workplane("XY").circle(v("hub_od") / 2).extrude(v("hub_h"))
body = body.union(bar(L, w, 0.9 * w, 0.0, 0.0, t))                     # long arm along +x
sa = -v("short_ang")
body = body.union(bar(v("short_len"), 0.95 * w, 0.75 * w, sa, 0.0, t))  # short arm
# grip pin on the long arm's end, and a boss on the short arm's end
body = body.union(cq.Workplane("XY").center(L, 0).circle(v("pin_d") / 2).extrude(v("pin_h")).translate((0, 0, t)))
ex, ey = v("short_len") * math.cos(math.radians(sa)), v("short_len") * math.sin(math.radians(sa))
body = body.union(cq.Workplane("XY").center(ex, ey).circle(v("pin_d") / 2).extrude(6.0).translate((0, 0, t)))
# a small stop tab past the short arm's end (S1 Picture 3(a))
ux, uy = math.cos(math.radians(sa)), math.sin(math.radians(sa))
tab = (cq.Workplane("XY").center(ex + ux * 8, ey + uy * 8).rect(9.0, 6.0).extrude(t)
       .rotate((ex + ux * 8, ey + uy * 8, 0), (ex + ux * 8, ey + uy * 8, 1), sa))
body = body.union(tab)
# keyed bore and pin holes
body = body.cut(cq.Workplane("XY").circle(v("bore") / 2).extrude(v("hub_h") + 2).translate((0, 0, -1)))
body = body.cut(cq.Workplane("XY").center(-v("bore") / 2 * 0.7, v("bore") / 2 * 0.7).rect(v("key_w"), v("key_w"))
                .extrude(v("hub_h") + 2).rotate((0, 0, 0), (0, 0, 1), 0).translate((0, 0, -1)))
body = body.cut(cq.Workplane("XZ").center(0, v("hub_h") * 0.7).circle(v("cross_hole") / 2).extrude(v("hub_od"), both=True))
body = body.cut(cq.Workplane("YZ").center(0, t + v("pin_h") * 0.6).circle(1.5).extrude(v("pin_d"), both=True)
                .translate((L, 0, 0)))  # split-pin hole through the grip pin
try:
    body = body.faces(">Z").edges().fillet(0.6)
except Exception:
    pass

part = Part(
    slug="fdf-mt-lb-rear-door-interior-handle-lpbf",
    name="MT-LB armored personnel carrier rear door interior handle (bell-crank lever), LPBF printed by the Finnish "
         "Defence Forces",
    catalog_id="fdf-mt-lb-rear-door-interior-handle-lpbf", material="Maraging 300",
    process="LPBF (SLM280 Twin or EOS M290)",
    grade="D",
    grade_reason="the shape is read from S1's Picture 3(a), a render of the scanned handle: a hub on a keyed shaft, "
                 "a long arm ending in a grip pin and a short arm ending in a boss and a small tab, at about 100 deg. "
                 "No dimension is published and the picture has no scale, so the size is a typical door lever's "
                 "(130 mm hub to pin, +-35 %). S1 names two alloys for the five parts without saying which part used "
                 "which; maraging steel is assumed for the mass.",
    sources=S, dims=d,
    plausible=["the absolute size", "the arm thickness and section (the scan shows a shallow trough along the long "
               "arm's top, not modeled)", "the cross and split-pin holes", "the stop tab's shape"],
    pins_down=["a bell-crank: keyed hub, long arm with an upright pin at its end, short arm with an end boss and tab "
               "(S1 Picture 3(a))", "printed in metal by LPBF, examined and installed in an MT-LB (S1)"],
    still_guessed=["every dimension", "which alloy", "how it links to the door latch"],
    min_wall=(v("hub_od") - v("bore")) / 2 - v("key_w") / 2, min_hole=3.0, section_axis="y", section_at=0.0,
    view=(0.9, -1.3, 1.1),
    role="Interior handle of the MT-LB's rear (troop) doors: the crew's lever on the latch shaft. One of five MT-LB "
         "spares the Finnish Defence Forces printed in metal, examined and installed in a 2018 feasibility study, "
         "picked with the vehicle's mechanics from the spare parts catalog (S1).",
    method="""
1. S1 Picture 3(a) is a render of the scanned handle seen from above at an angle: a round hub with a keyed bore and
   a small cross hole, a long flat arm ending in an upright round pin, and a shorter arm at about 100-105 deg ending in
   a boss with a small tab beyond it.
2. No dimension is given anywhere, so the long arm is set at 130 mm (hub to pin), a typical hand lever for a door
   latch; the rest are fractions of it read from the picture. The five printed parts are said to average 87.77 cm3
   (S1, if that figure is their mean); this handle models at about 40 cm3.
""",
    section_suggestion="the whole handle at about 0.55x on the T3 plate, or a full-size 72 x 47 x 11 mm piece with "
                       "the hub (cut at 11 mm), its keyed bore and both arm roots",
    print_note="""
At about 156 x 82 x 20 mm (an estimated size) the handle fits FT-1 whole only at reduced scale: about 0.55x on the
T3 plate, lying flat. At full size, a 72 x 47 mm piece with the hub cut at 11 mm, its keyed bore and both arm roots
fits the T3 plate. The real part
was printed by LPBF in maraging steel or 316L, so a 316L print on FT-1 matches the process.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.02, angtol=0.15)
