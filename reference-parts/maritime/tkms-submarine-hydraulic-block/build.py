"""Printed hydraulic block for a thyssenkrupp Marine Systems submarine (class not stated), 2.1 kg instead of 14 kg
(83 % lighter), shown in 2020. Grade C: the cluster of threaded port bosses, their sizes and layout, the struts and
the top cartridge boss are read from tkMS's photo of the part held in a hand (thumb width as the scale); the
internal channels and the spine that joins the ports behind the face are plausible. The stated 2.1 kg checks the
scale. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive Fertigung von U-Boot-Komponenten", "ES&T (esut.de)", "2020-02-27",
           "https://esut.de/2020/02/meldungen/industrie/19094/additive-fertigung-von-u-boot-komponenten/",
           "copyrighted, cited only",
           "hydraulic block for a submarine, 14 kg to 2.1 kg (83 %); photo RS236839 (tkMS, 1068 x 713 px): the printed block "
           "held in a hand, used for the port layout and sizes"),
]
# Scale (S1 photo, downscaled to 900 px): the thumb holding the block is about 60 px across, taken as 20 mm, so about
# 0.33 mm/px (+-25 %). The block spans about 460 x 365 px (150 x 120 mm). Boss outer diameters read 50-110 px; the
# threaded bores are about 0.75 of each boss. The model's mass in 316L (see part.yaml) is the check on the scale.
MMPX = 0.33
# front-facing port bosses: (x, z, OD, y of the front face); axes along +Y (into the picture), all ending at the spine
BOSSES = [(-60, 9, 31, -30), (-32, -18, 26, -38), (-30, 7, 16.5, -22), (-20, 25, 26, -32), (-7, -2, 30, -36),
          (2, 17, 20, -26), (21, 7, 18, -24), (14, -18, 31, -40), (30, 26, 26, -32), (53, 9, 36, -34), (-10, 50, 16.5, -18)]
STRUTS = [(0, 3), (3, 8), (8, 9), (0, 1), (7, 9), (1, 7)]
d = {
    "envelope_w": Dim(150.0, "S1 photo: about 460 px across at 0.33 mm/px (thumb as the scale)", "+-25 %"),
    "envelope_h": Dim(120.0, "S1 photo: about 365 px tall", "+-25 %"),
    "n_front_ports": Dim(len(BOSSES), "S1 photo: eleven threaded bosses face the camera", "+-1", unit="ports"),
    "boss_od_range": Dim(36.0, "S1 photo: bosses 50-110 px across, so 16.5-36 mm (largest given)", "+-25 %"),
    "bore_ratio": Dim(0.72, "S1 photo: threaded bores about 0.75 of the boss OD; drawn at the thread minor diameter", "+-0.05", unit=""),
    "thread_depth": Dim(18.0, "est.: ISO 1179 / ISO 228 G-port thread depth for 1/4-3/4 in ports", "+-4 mm"),
    "spine_y": Dim(12.0, "est.: plane behind the face where the boss backs join", "+-8 mm"),
    "spine_od": Dim(20.0, "plausible: gallery tube joining the ports (the vertical one is drawn at 19.4 mm so the two crossing tubes are not tangent)", "+-5 mm"),
    "spine_bore": Dim(10.0, "plausible: main gallery (the vertical one is drawn at 9.4 mm, for the same reason)", "+-3 mm"),
    "link_od": Dim(12.0, "plausible: branch tubes from each boss to the gallery", "+-3 mm"),
    "link_bore": Dim(6.0, "plausible: channels behind the ports (the branches to the gallery are drawn at 5.4 mm, so two equal bores never meet at right angles)", "+-2 mm"),
    "strut_d": Dim(6.0, "S1 photo: thin struts between neighboring bosses, about 18 px", "+-2 mm"),
    "cart_od": Dim(29.4, "S1 photo: larger boss on top, about 90 px across (29.4 rather than 30 avoids a tangency OCC cannot resolve)", "+-8 mm"),
    "cart_h": Dim(40.0, "S1 photo", "+-10 mm"),
    "side_od": Dim(24.0, "S1 photo: a boss facing right behind the largest port", "+-6 mm"),
    "bottom_od": Dim(14.0, "S1 photo: two small ports facing down under the block", "+-4 mm"),
    "mass_printed": Dim(2.1, "S1 (stated: 2.1 kg printed, 14 kg conventional)", "stated", unit="kg"),
}
v = lambda k: float(d[k].value)
ys = v("spine_y")
br = v("bore_ratio")


def cyl(p0, p1, r):
    a, b = cq.Vector(*p0), cq.Vector(*p1)
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, (b - a).Length, a, (b - a).normalized()))


solids, holes = [], []
for x, z, od, yf in BOSSES:
    solids.append(cyl((x, yf, z), (x, ys + 4, z), od / 2))
    holes.append(cyl((x, yf - 1, z), (x, yf + v("thread_depth"), z), od * br / 2))
    holes.append(cyl((x, yf + v("thread_depth") - 1, z), (x, ys, z), v("link_bore") / 2))
    # branch from the boss's back to the gallery (horizontal spine at z = 0, vertical spine at x = 0)
    tgt = (x, ys, 0.0) if abs(x) >= abs(z) else (0.0, ys, z)
    if abs(tgt[0] - x) + abs(tgt[2] - z) > 1:
        solids.append(cyl((x, ys, z), tgt, v("link_od") / 2))
        # branch channels are drawn at 0.9 of the boss passage: two equal bores that meet at right angles touch
        # tangentially at two points, which OCC could not mesh (266 open edges in the STL)
        holes.append(cyl((x, ys, z), tgt, 0.9 * v("link_bore") / 2))
solids.append(cyl((-64, ys, 0), (60, ys, 0), v("spine_od") / 2))
# the vertical gallery is drawn 0.6 mm smaller than the horizontal one it crosses, for the same reason
solids.append(cyl((0, ys, -34), (0, ys, 52), v("spine_od") / 2 - 0.3))
holes.append(cyl((-62, ys, 0), (58, ys, 0), v("spine_bore") / 2))
holes.append(cyl((0, ys, -44), (0, ys, 80), v("spine_bore") / 2 - 0.3))
# top cartridge boss (axis up), side boss (axis +X), two bottom ports (axis down)
solids.append(cyl((5, ys - 7, 40), (5, ys - 7, 40 + v("cart_h")), v("cart_od") / 2))
solids.append(cyl((0, ys, 45), (5, ys - 7, 45), v("link_od") / 2))
holes.append(cyl((5, ys - 7, 40 + v("cart_h") - 30), (5, ys - 7, 40 + v("cart_h") + 1), v("cart_od") * 0.66 / 2))
holes.append(cyl((0, ys, 45), (5, ys - 7, 55), v("link_bore") / 2))
solids.append(cyl((40, ys - 6, 26), (78, ys - 6, 26), v("side_od") / 2))
holes.append(cyl((60, ys - 6, 26), (79, ys - 6, 26), v("side_od") * br / 2))
holes.append(cyl((40, ys - 6, 26), (61, ys - 6, 26), v("link_bore") / 2))
for x, yb, z1 in ((-6, ys - 4, -50), (20, ys - 8, -54)):
    solids.append(cyl((x, yb, -6), (x, yb, z1), v("bottom_od") / 2))
    holes.append(cyl((x, yb, z1 - 1), (x, yb, z1 + 12), v("bottom_od") * 0.62 / 2))
    holes.append(cyl((x, yb, z1 + 11), (x, yb, 0), v("link_bore") / 2 * 0.8))
    solids.append(cyl((x, yb, -6), (x if abs(x) > 10 else 0, ys, 0), v("link_od") / 2))
for i, j in STRUTS:
    (x1, z1, _, y1), (x2, z2, _, y2) = BOSSES[i], BOSSES[j]
    yy = max(y1, y2) + 8
    solids.append(cyl((x1, yy, z1), (x2, yy, z2), v("strut_d") / 2))
body = solids[0]
for s_ in solids[1:]:
    body = body.union(s_)
for h in holes:
    body = body.cut(h)
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="tkms-submarine-hydraulic-block", sources=S, dims=d,
    name="Printed hydraulic block for a thyssenkrupp Marine Systems submarine (2.1 kg instead of 14 kg)",
    catalog_id="tkms-submarine-hydraulic-block",
    material="316L",
    process="Metal AM, likely LPBF (process not stated)",
    grade="C",
    grade_reason="port layout, boss sizes, struts and the top boss are scaled from tkMS's photo of the block in a hand (S1), "
                 "with a thumb as the scale (+-25 %); the stated 2.1 kg checks it; the channels behind the face are plausible.",
    plausible=["a gallery spine behind the face with branch tubes to every port (the photo shows only the front)",
               "G-thread ports drawn at their minor diameter, 18 mm deep", "316L (the TechCenter's approval covers austenitic stainless)"],
    pins_down=["a cluster of eleven threaded bosses facing one way, joined by thin struts, with a larger boss on top, one "
               "facing sideways and small ports underneath (S1 photo)", "2.1 kg printed versus 14 kg machined, for a "
               "submarine's hydraulic system (S1)"],
    still_guessed=["absolute size (+-25 %)", "every internal channel and which ports connect", "thread sizes", "the alloy and process"],
    min_wall=3.0, min_hole=4.8,
    section_axis="z", section_at=0.0, view=(0.3, -1.0, 0.45),
    role="Hydraulic distribution block in a thyssenkrupp Marine Systems submarine: the ports of a machined manifold block "
         "kept and the solid between them removed, 83 % lighter (S1).",
    method="Read from tkMS's photo in S1 (downscaled to 900 px): the thumb holding the block is about 60 px across (20 mm), "
           "so 0.33 mm/px. Eleven threaded bosses face the camera, 50-110 px across (16.5-36 mm), with bores about 0.75 of "
           "their diameter; each boss's position and front-face depth was read off the photo (the BOSSES table in build.py). "
           "Thin struts tie neighboring bosses; a larger boss sits on top, one faces right, two small ports face down. "
           "Behind the face, the model joins every port to a horizontal and a vertical gallery tube, the simplest routing "
           "that matches a manifold whose solid block was cut away. The model's mass in 316L is close to the stated 2.1 kg.",
    section_suggestion="a full-size 11 mm slab through the gallery plane (about 108 x 47 mm of the port cluster) fits T3; the whole block is about 0.23x on D40",
    print_note="About 150 x 90 x 135 mm: too big for FT-1 at full size, but a natural LPBF part. Print the whole block at "
               "about 0.25x on D40, or a full-size 11 mm slab through the gallery and branch channels (6-10 mm bores, 3 mm "
               "walls), which tests powder removal from internal channels.",
    notes="tkMS named neither the boat class nor the process; its 2020 statement says printed plastic parts were already in "
          "service and metal ones planned for new builds and spares (S1).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
