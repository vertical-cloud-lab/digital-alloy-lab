"""Eurofighter Typhoon rear (engine) frame, wire-arc additive manufactured Ti-6Al-4V (BAE Systems with Cranfield
University, WAAMMat; shown 2019). Reconstruction for issue 430, grade C: the layout (two ladder-section arches over
the engines meeting a central keel, a straight top chord, two posts, attachment tabs) is read from the BAE Systems
slide photo of the deposited frame (S2) and fitted to the stated 2.5 x 1.5 m planar area. Coarse by design (> 1 m).
Every number is a Dim with its source.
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
    Source("S1", "Laser-based additive manufacturing technologies for aerospace applications",
           "Advanced Engineering Materials", "2019", "https://doi.org/10.1002/adem.201900617", "copyrighted, cited only",
           "the catalog row (WAAM titanium Typhoon rear frame, 2019)"),
    Source("S2", "Cranfield unveils highest profile WAAM parts to date for BAE Systems and Thales Alenia Space",
           "3D Printing Industry", "2019-03-04",
           "https://3dprintingindustry.com/news/cranfield-unveils-highest-profile-waam-parts-to-date-for-bae-systems-and-thales-alenia-space-150215/",
           "copyrighted, cited only",
           "Ti-6Al-4V; 2.5 m x 1.5 m planar area; 200 layers of 7,000 tool-path points each; supports the two EJ200 "
           "engines; photo of a BAE Systems slide showing the deposited frame on its substrate plate (1600 x 1200 px), "
           "from which the layout is read"),
    Source("S3", "How do you produce aircraft parts more efficiently? (story)", "BAE Systems", "c. 2023",
           "https://www.baesystems.com/en-uk/story/ai-tactics0", "copyrighted, cited only",
           "WAAM development programme with Cranfield 'culminating in a Typhoon Rear Frame on display in Samlesbury' "
           "(search summary)"),
]
EST = "est.: plausible, no published value"
SX = 2500.0 / 1085.0  # mm per px across: the frame spans 1085 px in the S2 slide photo (1200 px view)
SZ = 1500.0 / 515.0  # mm per px up: 515 px fitted to the stated 1.5 m (uniform scale would give 1.19 m)
d = {
    "plan_w": Dim(2500.0, "S2 (stated): 2.5 m x 1.5 m planar area; the frame spans 1085 px in S2's photo", "+-5 %"),
    "plan_h": Dim(1500.0, "S2 (stated); 515 px in S2's photo, so the photo's vertical is stretched 1.26x to fit",
                  "+-20 %", note="at the width's scale the photo reads 1.19 m tall (it is a slide photographed "
                                 "from below, est.)"),
    "layers": Dim(200, "S2 (stated): 200 layers", "", unit="-"),
    "wall_h": Dim(200.0, "est.: 200 layers at about 1 mm (Ti-6Al-4V plasma/TIG WAAM layers are about 1-2 mm)",
                  "+-50 %", note="height of the deposited walls off the web"),
    "arch_end_x": Dim(round((120 - 652) * SX) + 75, "S2 photo, outer end of each arch (px 120), moved 75 mm in so "
                      "the outer wall and tabs stay inside the stated 2.5 m", "+-60 mm"),
    "arch_end_z": Dim(round((690 - 400) * SZ), "S2 photo, outer end of each arch (px 400)", "+-80 mm"),
    "arch_peak_x": Dim(round((370 - 652) * SX), "S2 photo, top of each arch (px 370)", "+-60 mm"),
    "arch_peak_z": Dim(round((690 - 212) * SZ), "S2 photo, top of each arch (px 212)", "+-80 mm"),
    "junction_z": Dim(round((690 - 375) * SZ), "S2 photo, where the arches meet the keel (px 375)", "+-80 mm"),
    "chord_z": Dim(round((690 - 228) * SZ), "S2 photo, straight top chord (px 228 at the center)", "+-80 mm"),
    "chord_half": Dim(round((652 - 250) * SX), "S2 photo, top chord ends (px 250 and 1100)", "+-80 mm"),
    "ladder_w": Dim(70.0, "S2 photo, the two walls of each arch about 28 px apart (est. across the curve)", "+-25 mm"),
    "wall_t": Dim(20.0, "S2 photo, walls about 9 px wide (as deposited)", "+-50 %"),
    "keel_w": Dim(70.0, "S2 photo, keel walls about 30 px apart", "+-25 mm"),
    "web_t": Dim(12.0, EST + " (web left from the substrate plate after machining)", "+-50 %"),
    "n_ribs": Dim(8, "S2 photo, cross ribs in each arch (about 8)", "+-2", unit="count"),
    "n_tabs": Dim(6, "S2 photo, attachment tabs on the outside of each arch (about 6)", "+-1", unit="count"),
    "tab": Dim(60.0, "S2 photo, tabs about 25 x 25 px", "+-20 mm"),
}
v = lambda k: float(d[k].value)  # noqa: E731
H, t, wt = v("wall_h"), v("wall_t"), v("web_t")
lw, kw = v("ladder_w"), v("keel_w")


def circle3(p1, p2, p3):
    (x1, y1), (x2, y2), (x3, y3) = p1, p2, p3
    dd = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    ux = ((x1 ** 2 + y1 ** 2) * (y2 - y3) + (x2 ** 2 + y2 ** 2) * (y3 - y1) + (x3 ** 2 + y3 ** 2) * (y1 - y2)) / dd
    uy = ((x1 ** 2 + y1 ** 2) * (x3 - x2) + (x2 ** 2 + y2 ** 2) * (x1 - x3) + (x3 ** 2 + y3 ** 2) * (x2 - x1)) / dd
    return (ux, uy), math.hypot(x1 - ux, y1 - uy)


def sector(c, r0, r1, a0, a1, y0, y1, n=36):
    """Annular sector in the frame plane (X, Z), from y0 to y1 along Y."""
    pts = [(c[0] + r1 * math.cos(a0 + (a1 - a0) * i / n), c[1] + r1 * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    pts += [(c[0] + r0 * math.cos(a1 + (a0 - a1) * i / n), c[1] + r0 * math.sin(a1 + (a0 - a1) * i / n)) for i in range(n + 1)]
    return cq.Workplane("XZ").workplane(offset=-y0).polyline(pts).close().extrude(-(y1 - y0))


def quad(pts, y0, y1):
    return cq.Workplane("XZ").workplane(offset=-y0).polyline(pts).close().extrude(-(y1 - y0))


def rect(x0, x1, z0, z1, y0, y1):
    return quad([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1)


parts = []
for sgn in (-1, 1):
    p1 = (sgn * abs(v("arch_end_x")), v("arch_end_z"))
    p2 = (sgn * abs(v("arch_peak_x")), v("arch_peak_z"))
    p3 = (sgn * kw / 2, v("junction_z"))
    c, R = circle3(p1, p2, p3)
    a1 = math.atan2(p1[1] - c[1], p1[0] - c[0])
    a3 = math.atan2(p3[1] - c[1], p3[0] - c[0])
    a_lo, a_hi = (a3, a1) if sgn < 0 else (a1, a3)  # counterclockwise over the top, right point to left point
    if a_hi < a_lo:
        a_hi += 2 * math.pi
    # ladder: inner and outer walls, web under them, cross ribs, tabs on the outside
    parts.append(sector(c, R - lw / 2 - t / 2, R - lw / 2 + t / 2, a_lo, a_hi, 0, H))
    parts.append(sector(c, R + lw / 2 - t / 2, R + lw / 2 + t / 2, a_lo, a_hi, 0, H))
    parts.append(sector(c, R - lw / 2 - 25, R + lw / 2 + 25, a_lo, a_hi, -wt, 0.5))
    nr, nt = int(v("n_ribs")), int(v("n_tabs"))
    for i in range(nr):
        a = a_lo + (a_hi - a_lo) * (i + 0.5) / nr
        da = t / 2 / R
        parts.append(sector(c, R - lw / 2, R + lw / 2, a - da, a + da, 0, H * 0.8, n=2))
    for i in range(nt):
        a = a_lo + (a_hi - a_lo) * (i + 0.5) / nt
        da = v("tab") / 2 / R
        parts.append(sector(c, R + lw / 2, R + lw / 2 + v("tab"), a - da, a + da, 0, H * 0.5, n=2))
# keel and posts (two walls on a web), top chord (ladder on a web), keel tabs
zj, zc, Wd = v("junction_z"), v("chord_z"), v("plan_h")
for sx in (-1, 1):
    parts.append(rect(sx * kw / 2 - t / 2, sx * kw / 2 + t / 2, 0, Wd, 0, H))
    for zt in (714.0, 480.0, 291.0):  # S2 photo, keel tabs at px 445, 525, 590
        parts.append(rect(sx * (kw / 2 + t / 2) - (sx < 0) * v("tab"), sx * (kw / 2 + t / 2) + (sx > 0) * v("tab"),
                          zt - 30, zt + 30, 0, H * 0.5))
parts.append(rect(-kw / 2 - 25, kw / 2 + 25, 0, Wd, -wt, 0.5))
ch = v("chord_half")
for sz in (-1, 1):
    parts.append(rect(-ch, ch, zc + sz * lw / 2 - t / 2, zc + sz * lw / 2 + t / 2, 0, H * 0.8))
parts.append(rect(-ch, ch, zc - lw / 2 - 25, zc + lw / 2 + 25, -wt, 0.5))
for i in range(-4, 5):
    if i:
        parts.append(rect(i * ch / 4.5 - t / 2, i * ch / 4.5 + t / 2, zc - lw / 2, zc + lw / 2, 0, H * 0.6))

body = parts[0]
for p in parts[1:]:
    body = body.union(p)

part = Part(
    slug="bae-typhoon-waam-rear-frame",
    name="Eurofighter Typhoon rear (engine) frame, WAAM Ti-6Al-4V (BAE Systems / Cranfield WAAMMat, 2019)",
    catalog_id="bae-typhoon-waam-rear-frame",
    material="Ti-6Al-4V",
    process="WAAM",
    grade="C",
    grade_reason="the layout (two ladder-section arches meeting a central keel, a straight top chord, two posts, "
                 "attachment tabs) is read from the BAE Systems slide photo of the deposited frame (S2) and fitted to "
                 "the stated 2.5 x 1.5 m planar area; the photo's height is stretched 1.26x to fit 1.5 m, so the "
                 "vertical positions are +-20 %. Wall height (200 layers at about 1 mm), wall and web thicknesses are "
                 "estimates.",
    sources=S,
    dims=d,
    plausible=["wall height 200 mm (200 layers at about 1 mm, est.)",
               "a 12 mm web under every wall, standing for what is left of the substrate plate after machining",
               "circular arches through three points read from the photo; constant-width ladders and tabs"],
    pins_down=["Ti-6Al-4V WAAM, 2.5 m x 1.5 m planar area, 200 layers (S2)",
               "the layout: two arches over the two EJ200 engines meeting a keel that runs down between them, a "
               "straight top chord across the arch tops, two posts above it, ladder sections with cross ribs and "
               "tabs (S2 photo)"],
    still_guessed=["the true vertical scale (the photo reads 1.19 m at the width's scale)", "wall height and "
                   "thicknesses", "the machined final shape (the photo shows the frame as deposited on its "
                   "substrate)", "whether the displayed part is a full frame or the upper half of one"],
    min_wall=v("web_t"), min_hole=None,
    section_axis="x", section_at=-650.0, view=(0.35, -1.0, 0.6),
    role="A large titanium frame in the Typhoon's rear fuselage that carries the two Eurojet EJ200 engines. BAE "
         "Systems and Cranfield University's WAAMMat programme built it by wire-arc additive manufacturing (200 "
         "layers over a 2.5 x 1.5 m planar area) as an alternative to large forgings with multi-year lead times; it was "
         "shown at the 2019 Additive Manufacturing in Space and Aerospace Conference and is displayed at Samlesbury "
         "(S2, S3). No installation on an aircraft is reported.",
    method="""
1. S2 states the planar area (2.5 m x 1.5 m), the alloy (Ti-6Al-4V), the layer count (200) and that the frame
   supports the two engines.
2. S2's photo of a BAE Systems slide shows the frame as deposited on a T-shaped substrate plate: two arches, each
   a ladder of two walls with cross ribs, rise from the outer ends, peak over the engines and meet a two-walled
   keel that runs down between them; a straight ladder chord crosses the arch tops and two posts rise above it;
   tabs stand on the arches and the keel.
3. The photo spans 1085 x 515 px. Its width is fitted to the stated 2.5 m (2.30 mm/px) and its height to 1.5 m
   (2.91 mm/px); at one scale it would read 1.19 m tall, so the slide photo is taken to be foreshortened.
4. Arches are circles through the outer end, the peak and the keel junction read off the photo; walls are 20 mm
   as deposited, 70 mm apart, 200 mm tall (200 layers at about 1 mm, est.), on a 12 mm web.
""",
    section_suggestion="a full-size 11 mm-tall slice across one arch ladder (two 20 mm walls, 70 mm apart, with a rib "
                       "and the web, about 110 x 40 mm) on the T3 plate",
    print_note="""
The frame is 2.5 m across, about 25 times larger than FT-1's plates; a scaled print would make every wall sub-
resolution. Print instead a full-size slice across one arch ladder (two walls, a cross rib and the web) on the T3
plate. WAAM walls are machined after deposition, so an LPBF coupon only stands in for the final machined geometry.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.5, angtol=0.3)
