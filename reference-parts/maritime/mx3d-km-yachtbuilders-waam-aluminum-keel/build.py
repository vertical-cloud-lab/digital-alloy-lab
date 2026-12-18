"""WAAM aluminum bulb keel (KM Yachtbuilders with MX3D), 4 m long, 180 kg, 8 mm walls with internal stiffeners, finished by hand
and filled with lead (the lead is not part of the 180 kg printed shell, est.). Grade C: S1 gives length and mass; a press photo (S4,
850 x 500 px, credit MX3D) shows the whole bulb side-on on a dolly, and its profile is scaled from the stated 4 m length
(512 px, 7.8 mm/px). The earlier version drew a 4 m span NACA fin; the photo and S5 show a torpedo-shaped bulb instead.
The width is not visible. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Review of additive manufacturing in marine and offshore applications (Metals 16:596)", "MDPI Metals", "2026-05",
           "https://doi.org/10.3390/met16060596", "CC BY 4.0", "MX3D WAAM aluminum keel, 4 m, 180 kg, integral ribs and beams in place of welded joints"),
    Source("S2", "Edison Scientific search summary (this repo)", "Edison Scientific", "2026-12-17",
           "edison/commercial-offshore-class/answer.md", "search summary (this repo)", "table row on the keel"),
    Source("S4", "MX3D Uses WAAM to Make a 3D Printed Aluminum Boat Keel", "3Dnatives", "2021-09-15",
           "https://www.3dnatives.com/en/a-3d-printed-aluminum-boat-keel-150920214/", "copyrighted, cited only (photo: MX3D)",
           "lead photo (850 x 500 px, 'quille_cover.jpeg'): the finished bulb lying side-on on a six-caster dolly in the yard of the yacht builder, "
           "a yacht hull on its stand behind; a rounded nose, a flat-topped body with two lifting lugs, a long tapering tail; as-printed ripple surface"),
    Source("S5", "Aluminium Bulb keel (MX3D case page)", "MX3D", "n.d. (read 2026-12)", "https://mx3d.com/keel/", "copyrighted, cited only",
           "'This 4m long, 8mm thick bulb keel incorporates internal stiffeners'; surface finished manually; internal volume filled with lead; "
           "designed by KM Yachtbuilders, printed by robotic WAAM; (MX3D's aluminum page names 5356 wire)"),
]
# Photo reading (S4, cropped at x 90-650, y 350-490 and enlarged 3x; "px" below are enlarged-crop pixels). The bulb spans nose
# x = 60 to tail x = 1595, i.e. 1535 px = 4,000 mm (S1, S5): 2.606 mm/px. The view is nearly side-on (the yard and dolly
# show little perspective), so +-10 % on lengths. Check, not the scale: the dolly's casters measure about 65 px = 170 mm.
SC = 4000.0 / 1535.0
ST = [  # (crop x, top-edge y, bottom-edge y)
    (60, 205, 205), (110, 170, 235), (200, 140, 262), (300, 120, 283), (440, 105, 298),
    (700, 105, 308), (960, 105, 300), (1200, 150, 270), (1400, 200, 247), (1595, 224, 232)]
d = {
    "L": Dim(4000.0, "S1, S5 (stated: 4 m long); the photo's bulb is 1,535 px nose to tail (enlarged crop) = 2.606 mm/px", "stated"),
    "mass": Dim(180.0, "S1 text: 180 kg (printed shell with stiffeners; the lead fill of S5 is not included, est.)", "stated", unit="kg"),
    "h_max": Dim(540.0, "S4 photo: deepest point 203 px of silhouette height at about 1.7 m from the nose, 2.606 mm/px", "+-80 mm"),
    "top_flat": Dim(1355.0, "S4 photo: the top edge is level for about 520 px (x 440 to 960) at 2.606 mm/px, the seat for the fin", "+-200 mm"),
    "nose_x": Dim(990.0, "S4 photo: the nose rises to the full-height top line 380 px from the tip at 2.606 mm/px", "+-150 mm"),
    "width_ratio": Dim(0.9, "est.: width 0.9 of the height (the photo is side-on, so the width is not visible)", "+-0.25", unit=""),
    "skin": Dim(8.0, "S5: 8 mm thick", "stated"),
    "n_rib": Dim(8.0, "est.: internal stiffeners (S5 says only that there are some): transverse ribs", "+-4", unit="count"),
    "rib_t": Dim(8.0, "est.: one wall thickness", "+-3 mm"),
    "lug_x": Dim(1212.0, "S4 photo: first lifting lug 465 px from the nose at 2.606 mm/px", "+-120 mm"),
    "lug_dx": Dim(572.0, "S4 photo: the two lugs are 220 px apart", "+-80 mm"),
    "lug_w": Dim(117.0, "S4 photo: each lug about 45 px wide and 45 px tall", "+-30 mm"),
    "lug_t": Dim(12.0, "est.: lug plate thickness", "+-5 mm"),
    "lug_hole": Dim(35.0, "est.: shackle pin hole", "+-10 mm"),
}
v = lambda k: float(d[k].value)
xs0 = [(c - 60) * SC for c, _, _ in ST]
zt0 = [-(t - 105) * SC for _, t, _ in ST]
zb0 = [-(b - 105) * SC for _, _, b in ST]
# densify: 41 stations, linear between the readings, then smoothed (a smooth loft through the 10 readings overshoots)
NS = 41
xs = [4000.0 * i / (NS - 1) for i in range(NS)]
def lin(x, ys):
    for k in range(len(xs0) - 1):
        if xs0[k] <= x <= xs0[k + 1]:
            f = (x - xs0[k]) / (xs0[k + 1] - xs0[k])
            return ys[k] + f * (ys[k + 1] - ys[k])
    return ys[-1]
def smooth(a, passes=6):
    for _ in range(passes):
        a = [a[0]] + [0.25 * a[i - 1] + 0.5 * a[i] + 0.25 * a[i + 1] for i in range(1, len(a) - 1)] + [a[-1]]
    return a
ztop = smooth([lin(x, zt0) for x in xs])
zbot = smooth([lin(x, zb0) for x in xs])
WR = v("width_ratio")
sk = v("skin")

def section(i, inset):
    """ellipse at station i: center z, half-width a (y), half-height b (z), inset inward by `inset`."""
    h = max(ztop[i] - zbot[i], 24.0)
    zc = 0.5 * (ztop[i] + zbot[i])
    return xs[i], zc, max(WR * h / 2 - inset, 1.0), max(h / 2 - inset, 1.0)

def lofted(i0, i1, inset):
    wires = []
    for i in range(i0, i1 + 1):
        x, zc, a, b = section(i, inset)
        w = cq.Workplane("YZ").workplane(offset=x).center(0, zc).ellipse(a, b)
        wires.append(w.wires().val())
    return cq.Workplane("XY").add(cq.Solid.makeLoft(wires, True))

outer = lofted(0, NS - 1, 0.0)
inner = lofted(2, 35, sk)         # void from the nose (x 200) to the thin tail (x 3500)
shell = outer.cut(inner)
# transverse ribs: slices of the void, cut free of the wall
rib = None
n = int(v("n_rib"))
for k in range(n):
    x = xs[2] + 150.0 + (xs[35] - xs[2] - 300.0) * k / (n - 1)
    sl = cq.Workplane("YZ").workplane(offset=x).rect(2000, 2000).extrude(v("rib_t"))
    rib = sl if rib is None else rib.union(sl)
rib = rib.intersect(inner)
# fin seat pad on the flat top, two lifting lugs
pad = cq.Workplane("XY").box(v("top_flat"), 300.0, 16.0, centered=(True, True, False)).translate((v("nose_x") + v("top_flat") / 2, 0, -8.0))
shape = shell.union(rib).union(pad)
for lx in (v("lug_x"), v("lug_x") + v("lug_dx")):
    lug = (cq.Workplane("XZ").workplane(offset=-v("lug_t") / 2).center(lx, v("lug_w") / 2 + 4).rect(v("lug_w"), v("lug_w") + 8).extrude(v("lug_t"))
           .faces(">Y").workplane().center(0, 0).hole(v("lug_hole")))
    shape = shape.union(lug)
SHAPE = shape

part = Part(
    slug="mx3d-km-yachtbuilders-waam-aluminum-keel", sources=S, dims=d,
    name="WAAM aluminum bulb keel with internal stiffeners (KM Yachtbuilders, MX3D), 4 m, 180 kg",
    catalog_id="mx3d-km-yachtbuilders-waam-aluminum-keel",
    material="Al 5356",
    process="WAAM (robotic wire-arc DED); surface finished by hand (S5)",
    grade="C",
    grade_reason="the bulb's side profile (nose, deepest section, flat seat, tail) and lug positions are scaled from MX3D's press photo "
                 "(S4) at 2.606 mm/px in the enlarged crop, from the stated 4 m length (S1, S5) against the bulb's 1,535 px nose-to-tail "
                 "(+-10 %); the width (not visible), the wall layout inside and the rib count are estimates, and the wall is the stated 8 mm (S5).",
    plausible=["an elliptical section 0.9 as wide as it is deep (the photo is side-on)", "8 transverse ribs inside, solid thin tail",
               "a 16 mm pad on the flat top as the fin seat", "Al 5356 (S5's aluminum page names 5356 wire for this keel)"],
    pins_down=["4 m long, 8 mm walls, internal stiffeners, hand-finished, filled with lead, WAAM, KM Yachtbuilders and MX3D (S1, S5)",
               "a rounded nose, a flat-topped body with two lifting lugs and a long tapering tail, about 540 mm deep (S4 photo)"],
    still_guessed=["width", "stiffener layout", "how the fin joins the bulb", "tail shape in plan view"],
    min_wall=8.0, min_hole=35.0,
    section_axis="y", section_at=0.0, view=(0.3, -1.0, 0.5),
    role="The bulb of a yacht's keel: the torpedo that holds the ballast low (lead is poured into it, S5) so the boat stays upright; "
         "printing it with internal stiffeners avoids many welded joints (S1).",
    method="S4's photo (850 x 500 px), enlarged 3x in the crop x 90-650, y 350-490: nose tip at x 60, tail tip at x 1595 (1,535 px = 4,000 mm, "
           "2.606 mm/px). Ten stations along the top and bottom edges give the profile (deepest about 203 px = 530 mm); each station is "
           "drawn as an ellipse 0.9 as wide as it is deep (est.) and the stations are lofted smoothly. An 8 mm wall (S5) leaves a void from "
           "the nose to about 3.5 m (from 0.2 m), with eight 8 mm ribs; a 16 mm seat pad and two lifting lugs as in the photo. The 4 m is the bulb's "
           "length, not a fin's span as the earlier version had it.",
    section_suggestion="a full-size slab of the 8 mm wall with one rib (about 108 x 47 x 11 mm) fits T3; the whole bulb at 0.027x fits T3",
    print_note="At 4 m the bulb is far beyond FT-1; print the whole bulb at 0.027x on T3 (about 108 mm long; the 8 mm wall would then be 0.2 mm, "
               "too thin) or, better, a full-size coupon of the wall and rib junction to test aluminum deposition.",
    notes="Earlier versions took 4 m as the span of a NACA fin; S5 and S4 show a bulb. 3Dnatives' text says '4 meters long and 8 meters thick' "
          "(a slip for 8 mm). The mass check below uses only the printed shell; the lead is not counted.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.8, angtol=0.3)
