"""ITER first-wall beam mock-ups printed by SLM (Stockholm University) and EBM (Mid Sweden University) in 316L(N)-IG, for
F4E. Grade C: S1's fig. 10 gives the mock-up's overall dimensions on its CAD view (163, 161 and 279 mm) and photographs
it as built with supports (a), after support removal (b) and in EBM (c); fig. 11 sections an overhang. The feature
layout below is scaled from photo (b) and the CAD view against those dimensions; depths and the internal routing are
estimates. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive manufacturing of ITER first wall panel parts by two approaches: selective laser melting and "
           "electron beam melting (Fusion Eng. Des. 116, 24-33)", "Stockholm University, Mid Sweden University and "
           "partners", "2017", "https://doi.org/10.1016/j.fusengdes.2017.01.032",
           "copyrighted, cited only (text not read: the repository record sits behind a bot check; figures read from "
           "the publisher's image files, not redistributed)",
           "fig. 10: overall dimensions on the CAD view and photos of the SLM and EBM builds; fig. 11: overhang section"),
    Source("S2", "F4E's collaboration for 3D printing develops technology and stimulates industry", "Fusion for Energy",
           "2018-01-03", "https://fusionforenergy.europa.eu/news/f4es-collaboration-for-3d-printing-develops-technology-and-stimulates-industry",
           "copyrighted, cited only", "mock-ups about 20 x 20 x 30 cm; EBM corner mock-up photo; densities"),
]
d = {
    "width": Dim(163.0, "S1 fig. 10d: 163 mm along the top bar", "+-0"),
    "depth": Dim(161.0, "S1 fig. 10d: 161 mm", "+-0"),
    "height": Dim(279.0, "S1 fig. 10d: 279 mm, the build height in fig. 10a", "+-0"),
    "body_w": Dim(89.0, "S1 fig. 10b, scaled against the 163 mm bar: width of the body under it", "+-8"),
    "bar_h": Dim(43.0, "S1 fig. 10b, scaled against the 279 mm height", "+-5"),
    "bar_d": Dim(55.0, "S1 fig. 10a, scaled: depth of the top bar", "+-10"),
    "valley_r": Dim(20.0, "S1 fig. 10a: concave valley along the top of the bar, radius scaled", "+-6"),
    "front_set": Dim(12.0, "S1 fig. 10b: the bar and the ridge stand proud of the front face (est. from the shading)",
                     "+-6"),
    "win_w": Dim(46.0, "S1 fig. 10b, scaled: width of the two windows and the bottom pocket", "+-5"),
    "win1_z": Dim(210.0, "S1 fig. 10b, scaled: bottom of the upper window (23 mm tall, just under the bar)", "+-8"),
    "win2_z": Dim(118.0, "S1 fig. 10b, scaled: bottom of the middle window (21 mm tall)", "+-8"),
    "win_depth": Dim(60.0, "est.: window and pocket depth (dark in the photo)", "+-25"),
    "groove_z": Dim(180.0, "S1 fig. 10b, scaled: center of the concave groove (48 mm tall)", "+-8"),
    "groove_r": Dim(30.0, "S1 fig. 10b, scaled from its 48 mm height and about 9 mm depth", "+-8"),
    "ridge_z": Dim(103.0, "S1 fig. 10b, scaled: center of the convex ridge (24 mm tall)", "+-6"),
    "pocket_h": Dim(81.0, "S1 fig. 10b, scaled: bottom pocket height, from 3 mm above the base", "+-8"),
    "nozzle": Dim(18.0, "S1 fig. 10b, scaled: the rectangular nozzle in the bottom pocket (18 x 37 mm)", "+-4"),
    "top_pocket": Dim(60.0, "S1 fig. 10a, scaled: rectangular pocket in the top face (60 x 45 mm)", "+-10"),
    "top_pocket_depth": Dim(80.0, "est.: deep in fig. 10a; its floor tapers at 31.5 deg, as in fig. 11", "+-30"),
    "slot_l": Dim(50.0, "S1 fig. 10a, scaled: slot beside the pocket (50 x 12 mm)", "+-10"),
    "side_bore": Dim(30.0, "S1 fig. 10b and 10d: round opening low on the side face under the bar, scaled", "+-8"),
    "tc_holes": Dim(6.0, "S1 fig. 10d: row of four small holes on the side face (size est.)", "+-2"),
    "wall": Dim(8.0, "est.: thinnest wall between features", "+-3"),
}
W, Dp, Hh = d["width"].value, d["depth"].value, d["height"].value
bw, bh, bd, vr, fs = (d[k].value for k in ("body_w", "bar_h", "bar_d", "valley_r", "front_set"))
ww, w1, w2, wdep = (d[k].value for k in ("win_w", "win1_z", "win2_z", "win_depth"))
gz, gr, rz, ph, nz = (d[k].value for k in ("groove_z", "groove_r", "ridge_z", "pocket_h", "nozzle"))
tp, tpd, sl, sb, th = (d[k].value for k in ("top_pocket", "top_pocket_depth", "slot_l", "side_bore", "tc_holes"))
x0 = W - bw  # the bar overhangs the body by x0 on the -x side (supported to the plate in fig. 10a)
xc = x0 + 48.0  # front features sit right of the body's center line (fig. 10b)
zb = Hh - bh


def box(x1, x2, y1, y2, z1, z2):
    return cq.Workplane("XY").box(x2 - x1, y2 - y1, z2 - z1, centered=False).translate((x1, y1, z1))


# body (front face at y = fs, full height) and the top bar along x (front at y = 0, bar_d deep), whose front lower
# edge is rounded
body = box(x0, W, fs, Dp, 0, Hh)
bar = box(0, W, 0, bd, zb, Hh).edges("|X and <Y and <Z").fillet(bh * 0.45)
body = body.union(bar)
# convex ridge across the front face, proud by fs, with a ring groove near each end
ridge = cq.Workplane("YZ").workplane(offset=x0).center(fs, rz).circle(12.0).extrude(bw)
ridge = ridge.cut(box(x0, W, fs, fs + 13, rz - 13, rz + 13))
for xg in (x0 + 9, x0 + 65):
    ridge = ridge.cut(box(xg, xg + 3, fs - 13, fs - 9, rz - 13, rz + 13))
body = body.union(ridge)
tools = []
# concave valley along the top of the bar
tools.append(cq.Workplane("YZ").workplane(offset=-1).center(bd / 2, Hh + vr - 14).circle(vr).extrude(W + 2).val())
# concave groove across the front face (about 9 mm deep)
tools.append(cq.Workplane("YZ").workplane(offset=x0 - 1).center(fs + 9 - gr, gz).circle(gr).extrude(bw + 2).val())
# two windows and the bottom pocket in the front face, rounded in plan
for z1, hgt in ((w1, 23.0), (w2, 21.0), (3.0, ph)):
    tools.append(cq.Workplane("XZ").workplane(offset=-(fs - 0.5)).center(xc, z1 + hgt / 2).rect(ww, hgt)
                 .extrude(-(wdep + 0.5)).edges("|Y").fillet(4.0).val())
# top-face pocket over the body (floor sloping at 31.5 deg, as in the fig. 11 overhang) and the slot
ytp = Dp - 20 - 45
tpk = box(xc - tp / 2, xc + tp / 2, ytp, ytp + 45, Hh - tpd, Hh + 1)
tpk = tpk.union(cq.Workplane("YZ").workplane(offset=xc - tp / 2)
                .polyline([(ytp, Hh - tpd), (ytp + 45, Hh - tpd), (ytp + 45, Hh - tpd - 27.6)]).close().extrude(tp))
tools.append(tpk.val())
tools.append(cq.Workplane("XY").workplane(offset=Hh - 40).center(xc - 5, ytp - 14).slot2D(sl, 12).extrude(41).val())
# round opening low on the side face under the bar's overhang, and the row of four small holes
tools.append(cq.Workplane("YZ").workplane(offset=x0 - 1).center(Dp - 35, 65).circle(sb / 2).extrude(41).val())
for k in range(4):
    tools.append(cq.Workplane("YZ").workplane(offset=x0 - 1).center(75, 100 + 10 * k).circle(th / 2).extrude(21).val())
cut = tools[0].fuse(*tools[1:]).clean()
body = body.cut(cq.Workplane("XY").add(cut))
# rectangular nozzle standing in the bottom pocket, from its back wall to the front face, with its own bore
nzl = box(xc - 12, xc - 12 + nz, fs, fs + wdep, 38, 75).cut(box(xc - 9, xc - 9 + nz - 6, fs - 1, fs + wdep + 30, 41, 72))
body = body.union(nzl)
body = body.cut(box(xc - 9, xc - 9 + nz - 6, fs + wdep - 1, fs + wdep + 40, 41, 72))  # the nozzle bore runs on inside
sol = body.val()
assert sol.isValid() and len(body.solids().vals()) == 1, "single valid solid"

part = Part(
    slug="iter-first-wall-beam-slm-ebm-316ln-mockups",
    name="ITER first-wall beam mock-up, SLM and EBM in 316L(N)-IG (grade C)",
    catalog_id="iter-first-wall-beam-slm-ebm-316ln-mockups", material="316L", process="LPBF and EB-PBF", grade="C",
    grade_reason="S1's fig. 10 states the overall dimensions on the CAD view (163 x 161 x 279 mm) and photographs the "
                 "part from several sides; the features are scaled from photo (b) and the CAD view against those "
                 "dimensions. Depths and internal routing are estimates.",
    sources=S, dims=d,
    plausible=["window, pocket and bore depths", "the internal routing (none is drawn; the top pocket's tapered floor "
               "stands for fig. 11's 31.5 degree overhang)", "the bar's depth and valley radius"],
    pins_down=["overall 163 x 161 x 279 mm, built 279 mm tall (S1 fig. 10)",
               "a top bar overhanging the body on one side, supported to the plate in the SLM build (S1 fig. 10a)",
               "front face: two windows, a concave groove, a ridge with two ring grooves and a deep bottom pocket "
               "holding a rectangular nozzle (S1 fig. 10b, 10d)",
               "top face: a rectangular pocket and a slot beside a concave valley (S1 fig. 10a)",
               "316L(N) ITER-grade powder printed by SLM (99.9 % dense) and EBM (99.8 % dense) (S2)"],
    still_guessed=["depths of every pocket and bore", "the internal coolant routing", "feature sizes to +-5-10 mm"],
    min_wall=d["wall"].value, min_hole=th, section_axis="x", section_at=x0 + 48.0,
    method="A 279 mm tall body, 89 x 149 mm, under a 43 mm top bar that spans the full 163 mm and overhangs the body "
           "by 74 mm, as photo (b) shows and the support block in photo (a) confirms. The bar and a ridge stand 12 mm "
           "proud of the front face, so the depth is 161 mm. Scaled from photo (b) against the 279 and 163 mm "
           "dimensions, the front face carries, top to bottom: a 46 x 23 mm window, a concave groove 48 mm tall, a 46 "
           "x 21 mm window, a 24 mm ridge with two ring grooves, and an 81 mm pocket holding an 18 x 37 mm "
           "rectangular nozzle. The top face has a 60 x 45 mm pocket, its floor sloping at fig. 11's 31.5 degrees, a "
           "50 x 12 mm slot and the valley along the bar. Under the overhang, the side face has a 30 mm opening and "
           "a row of four small holes.",
    print_note="Too big for FT-1 (0.17x on T3). The 11 mm slice through the bottom pocket and its nozzle, full size, "
               "tests a thin-walled rectangular nozzle standing in a deep pocket, in 316L like the original.",
    section_suggestion="an 11 mm slice through the bottom pocket and its rectangular nozzle, full size",
    role="Backbone of an ITER first-wall panel: carries the fingers and their cooling water.",
    view=(-1.1, -1.4, 0.9),
)
finish(part, body, HERE)
