"""Pelagus 3D / Kawasaki return oil standpipe for the main engine of the RoRo TYSLA (Wallenius Wilhelmsen), stainless
steel powder bed fusion, 10 parts consolidated into one, about 8 kg instead of 75 kg. Grade C: the A-frame of two
tubular legs, top cross tube, side port, ribbed base and bolt lugs follow the two photos, scaled from the hands
holding it in S1 and checked against the stated 8 kg. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D Printed Spare Part Cuts Downtime", "MarineLink", "2023-11-08",
           "https://www.marinelink.com/news/d-printed-spare-part-cuts-downtime-509303", "copyrighted, cited only",
           "photo (credit Pelagus) of the printed standpipe held in two hands next to the old Kawasaki part: overall shape and scale; "
           "about 8 kg vs 75 kg, 10 parts into 1, smooth channels, delivered at Kobe for TYSLA"),
    Source("S2", "Pelagus: reclaiming the aftermarket for OEMs", "Wilhelmsen", "2026-05-19",
           "https://www.wilhelmsen.com/media-news-and-events/news/2026/pelagus-reclaiming-the-aftermarket-for-oems/",
           "copyrighted, cited only", "close-up photo 'return-oil-standpipe-2': base plate, bolt lugs, thin gusset ribs and rounded tubes"),
]
d = {
    "mass": Dim(8.0, "S1 (stated: about 8 kg)", "+-15 %", unit="kg", note="check value: compare part.yaml's mass"),
    "scale": Dim(0.85, "S1 photo (536 x 720 px): the hand under the base, about 85 mm across, spans about 100 px", "+-25 %", unit="mm/px"),
    "height": Dim(280.0, "S1 photo: base to the top tube about 325 px x 0.85", "+-25 %"),
    "base_w": Dim(230.0, "S1 photo: lug to lug about 255 px plus lug radius", "+-25 %"),
    "base_d": Dim(80.0, "S2 photo: base plate about a third of its width deep (est.)", "+-25 mm"),
    "base_t": Dim(10.0, "S2 photo: plate about a fifth of the tube diameter", "+-4 mm"),
    "leg_od": Dim(54.0, "S1 photo: legs about 60-65 px wide", "+-10 mm"),
    "leg_id": Dim(40.0, "est.: 7 mm wall, enough for the stated 8 kg", "+-8 mm"),
    "apex_dx": Dim(30.0, "S1 photo: the legs nearly meet under the top tube", "+-15 mm"),
    "top_od": Dim(58.0, "S1 photo: top cross tube slightly larger than the legs", "+-10 mm"),
    "top_len": Dim(90.0, "S1 photo: top tube about 105 px long", "+-20 mm"),
    "port_od": Dim(44.0, "S1 photo: side port boss about 52 px across", "+-8 mm"),
    "port_id": Dim(26.0, "S1 photo: port bore about 0.6 of the boss", "+-5 mm"),
    "lug_d": Dim(24.0, "S2 photo: lug bosses about 2.2 x their holes", "+-5 mm"),
    "lug_hole": Dim(11.0, "est.: M10 clearance", "+-2 mm"),
    "rib_t": Dim(4.0, "S2 photo: thin gusset fins, about a twelfth of the tube diameter", "+-1.5 mm"),
}
v = lambda k: float(d[k].value)
H, BW, BD, BT = v("height"), v("base_w"), v("base_d"), v("base_t")
ro, ri = v("leg_od") / 2, v("leg_id") / 2
z_top = H - v("top_od") / 2
foot = BW / 2 - 30.0
legs = [(cq.Vector(sx * foot, 0, BT * 0.5), cq.Vector(sx * v("apex_dx") / 2, 0, z_top)) for sx in (-1, 1)]


def cyl(r, a, b):
    dv = b - a
    return cq.Solid.makeCylinder(r, dv.Length, a, dv.normalized())


s = cq.Workplane("XY").box(BW, BD, BT, centered=(True, True, False)).edges("|Z").fillet(12.0)
lug_pts = [(-BW / 2 + 12, -BD / 2 + 12), (BW / 2 - 12, -BD / 2 + 12), (-BW / 2 + 12, BD / 2 - 12), (BW / 2 - 12, BD / 2 - 12), (0, -BD / 2 + 14)]
s = s.union(cq.Workplane("XY").pushPoints(lug_pts).circle(v("lug_d") / 2).extrude(BT + 8))
for a, b in legs:
    s = s.union(cq.Workplane("XY").add(cyl(ro, a, b)))
s = s.union(cq.Workplane("XZ").workplane(offset=-v("top_len") / 2).center(0, z_top).circle(v("top_od") / 2).extrude(v("top_len")))
# side port boss on the right leg, facing -Y (toward the viewer in S1)
a, b = legs[1]
pp = a + (b - a) * 0.62
s = s.union(cq.Workplane("XY").add(cyl(v("port_od") / 2, pp, pp + cq.Vector(0, -45.0, 0))))
# gusset fins (thin plates in the XZ plane at y = 0 and fins at the feet), a star of ribs from the center lug
t = v("rib_t")
def fin(p0, p1, p2):
    return cq.Workplane("XZ").polyline([p0, p1, p2]).close().extrude(t / 2, both=True)
for sx in (-1, 1):
    s = s.union(fin((sx * (foot - 45), BT - 1), (sx * (foot + 40), BT - 1), (sx * (foot - 5), 105.0)))
    s = s.union(fin((0, BT - 1), (sx * 18, BT - 1), (sx * (foot * 0.62 + 10), 0.38 * (z_top - BT) + BT)))
for sy in (-1, 1):
    for sx in (-1, 1):
        s = s.union(cq.Workplane("YZ").polyline([(sy * (ro - 3), BT - 1), (sy * (BD / 2 - 4), BT - 1), (sy * (ro - 3), 80.0)]).close()
                    .extrude(t / 2, both=True).translate((sx * foot, 0, 0)))
# bores: legs (open into the base underside and the top tube), top tube, port, lug holes
for a, b in legs:
    s = s.cut(cq.Workplane("XY").add(cyl(ri, a - (b - a).normalized() * 20, b)))
s = s.cut(cq.Workplane("XZ").workplane(offset=-(v("top_len") / 2 - 8)).center(0, z_top).circle(v("top_od") / 2 - 7).extrude(v("top_len") - 16))
s = s.cut(cq.Workplane("XZ").workplane(offset=-(v("top_len") / 2 + 1)).center(0, z_top).circle(12.0).extrude(10.0))
s = s.cut(cq.Workplane("XY").add(cyl(v("port_id") / 2, pp, pp + cq.Vector(0, -46.0, 0))))
s = s.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(lug_pts).circle(v("lug_hole") / 2).extrude(BT + 10))
SHAPE = s

part = Part(
    slug="pelagus-wallenius-wilhelmsen-tysla-return-oil-standpipe", sources=S, dims=d,
    name="Pelagus 3D / Kawasaki return oil standpipe for the RoRo TYSLA main engine (stainless powder bed fusion)",
    catalog_id="pelagus-wallenius-wilhelmsen-tysla-return-oil-standpipe",
    material="316L",
    process="laser powder bed fusion (reported as 'selective laser sintering'), ports machined",
    grade="C",
    grade_reason="overall shape and size from S1's photo, scaled from the hands holding it (about 0.85 mm/px), with details "
                 "from S2's close-up; the model's mass is checked against the stated 8 kg. Internal routing guessed.",
    plausible=["legs as straight tubes meeting under a closed top tube; the real channels are smooth curves (S1)",
               "fin layout simplified to a few triangular gussets", "five bolt lugs; port and bore sizes guessed"],
    pins_down=["A-frame of two tubular legs on a ribbed base with bolt lugs, a top cross tube and a side port (S1, S2 photos)",
               "about 8 kg against 75 kg for the 10-part original; delivered November 2023 for TYSLA (S1)"],
    still_guessed=["absolute scale (+-25 %, from a hand)", "internal channels, wall thickness and port threads", "the stainless grade (316L assumed)"],
    min_wall=4.0, min_hole=11.0,
    section_axis="y", section_at=0.0, view=(0.6, -1.0, 0.5),
    role="Small standpipe tank on the hydraulic cylinder unit (HCU) drain of an electronically controlled two-stroke main "
         "engine: it holds the return oil at a set level so injection timing stays right; a failure trips HCU drain-leak "
         "and fuel-plunger alarms.",
    method="In S1's photo (536 x 720 px) the part is held with one hand under its base; taking the hand as about 85 mm "
           "across (about 100 px) gives about 0.85 mm/px, so about 280 mm from the base to the top tube and about 230 mm "
           "across the lugs. The legs are about 60-65 px (54 mm) wide, the top tube slightly larger, the side port boss "
           "about 52 px (44 mm). S2's close-up shows the base plate, raised bolt lugs and thin fins. The legs are drawn as "
           "straight 54/40 mm tubes from the feet to a 58 mm top tube; fins are 4 mm plates. The model weighs about 6.2 kg "
           "in 316L (part.yaml), 22 % under the stated 8 kg: within the scale uncertainty, and the real walls may be thicker.",
    section_suggestion="the whole part (about 230 x 80 x 280 mm) does not fit; print a full-size 11 mm slab of the base with a lug and fin roots (about 108 x 47 mm) on T3, or the whole part at 0.04x",
    notes="The old Kawasaki part beside it in S1 is a machined block assembly (10 parts, about 75 kg).",
    print_note="An LPBF part in reality (stainless, about 8 kg), but too big for FT-1 at full size. Print a full-size 11 mm "
               "slab of the base with a bolt lug and the roots of two 4 mm fins on T3 to check thin fins and lugs, or a "
               "0.04x whole-part model (11 mm tall) on T3.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.2)
