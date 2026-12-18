"""3D printed titanium tail section of Riptide Autonomous Solutions' deep-rated 7.5-inch micro-UUV (DARPA Phase II SBIR,
1,500 m design depth, 2018). Grade C: the outside diameter is stated (7.5 in) and the length, spigot, side port, hub and
rib count are scaled from it in Riptide's photo of the first-article tail (Marine Technology News, June 2018, figure 4).
The wall and end thicknesses and how far the ribs run are estimates. Issue 574 (Edison wave 5 lead).
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Sea-Air-Space 2018: Riptide to test compact UUV for DARPA", "Shephard Media", "2018-04-09",
           "https://www.shephardmedia.com/news/uv-online/sea-air-space-2018-riptide-test-compact-uuv-darpa/",
           "copyrighted, cited only",
           "DARPA Phase II SBIR; 7.5 in diameter; aluminum mid-body, nose and tail of 3-D printed titanium; one UUV built, two more for sea testing"),
    Source("S2", "Taking UUVs faster, further and deeper (Riptide Autonomous Solutions)", "Marine Technology News", "2018-06-14",
           "https://www.marinetechnologynews.com/news/taking-faster-further-deeper-561623",
           "copyrighted, cited only (figure 4 photo: Riptide)",
           "1,500 m design objective, 7.5 in diameter; figure 4 compares the standard printed nylon (300 m) tail with the first-article printed titanium (1,500 m) tail section, whose volume was reduced for cost; seal and pressure tests of the hull sections passed; first vehicle in first-article testing"),
]
d = {
    "D": Dim(190.5, "S1, S2: 7.5 in vehicle diameter (stated)", "+-1 mm"),
    "L": Dim(168.0, "S2 fig. 4: length 0.88 x the diameter (scaled from the stated 7.5 in)", "+-12 mm"),
    "spigot_d": Dim(173.0, "S2 fig. 4: machined seal spigot at the open end, 0.91 x the diameter (scaled)", "+-8 mm"),
    "spigot_l": Dim(35.0, "S2 fig. 4: spigot band 0.18 x the diameter (scaled)", "+-8 mm"),
    "groove_w": Dim(4.0, "est.: O-ring groove width (two grooves show in S2 fig. 4)", "+-1.5 mm"),
    "groove_h": Dim(2.5, "est.: O-ring groove depth", "+-1 mm"),
    "wall": Dim(8.0, "est.: titanium wall for the 1,500 m design depth (S2), about 15 MPa outside pressure, by thin-shell hoop stress with a factor of 2", "+-3 mm"),
    "end_t": Dim(12.0, "est.: closed end plate", "+-4 mm"),
    "hub_d": Dim(55.0, "S2 fig. 4 (lower right): central hub 0.29 x the diameter (scaled)", "+-10 mm"),
    "hub_bore": Dim(22.0, "est.: shaft or wiring bore through the hub (a hole shows in S2 fig. 4)", "+-6 mm"),
    "n_ribs": Dim(8, "S2 fig. 4 (lower right): eight radial ribs (counted)", "exact", unit="count"),
    "rib_t": Dim(5.0, "est.: rib thickness", "+-2 mm"),
    "rib_l": Dim(100.0, "est.: ribs run from the closed end about 0.6 of the length", "+-40 mm"),
    "port_d": Dim(17.0, "S2 fig. 4 (left): radial side port, 0.09 x the diameter (scaled)", "+-5 mm"),
}
v = lambda k: float(d[k].value)
D, L, sd, sl, w, et = v("D"), v("L"), v("spigot_d"), v("spigot_l"), v("wall"), v("end_t")
# body: closed end at z=0, open end at z=L; spigot on the last sl of the length
outer = cq.Workplane("XY").circle(D / 2).extrude(L - sl)
outer = outer.union(cq.Workplane("XY").workplane(offset=L - sl).circle(sd / 2).extrude(sl))
bore_r = sd / 2 - w  # inner bore follows the spigot so the open end keeps the full wall
body = outer.cut(cq.Workplane("XY").workplane(offset=et).circle(bore_r).extrude(L))
# two O-ring grooves on the spigot
for z in (L - sl + 0.30 * sl, L - sl + 0.65 * sl):
    ring = (cq.Workplane("XY").workplane(offset=z - v("groove_w") / 2).circle(sd / 2 + 1).circle(sd / 2 - v("groove_h"))
            .extrude(v("groove_w")))
    body = body.cut(ring)
# hub and radial ribs inside, from the end plate
hub = cq.Workplane("XY").workplane(offset=et).circle(v("hub_d") / 2).extrude(v("rib_l"))
body = body.union(hub)
n = int(d["n_ribs"].value)
for i in range(n):
    a = 360.0 * i / n + 180.0 / n  # offset half a pitch so the y=0 section cuts between ribs
    rl = bore_r - v("hub_d") / 2 + 2
    rib = (cq.Workplane("XY").workplane(offset=et).center((v("hub_d") / 2 + rl / 2 - 1), 0)
           .rect(rl, v("rib_t")).extrude(v("rib_l")).rotate((0, 0, 0), (0, 0, 1), a))
    body = body.union(rib)
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("hub_bore") / 2).extrude(et + v("rib_l") + 2))
# radial side port near the closed end
body = body.cut(cq.Workplane("YZ").workplane(offset=-(bore_r - 1)).center(0, et + 0.35 * (L - sl)).circle(v("port_d") / 2).extrude(-(D / 2 - bore_r + 3)))  # through the wall only
# four mounting holes in the end plate (est.)
for i in range(4):
    a = math.radians(45 + 90 * i)
    body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(0.36 * D * math.cos(a), 0.36 * D * math.sin(a))
                    .circle(3.3).extrude(et + 2))
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="riptide-darpa-deep-uuv-printed-titanium-tail-section", sources=S, dims=d,
    name="Printed titanium tail section of Riptide's deep-rated 7.5 in micro-UUV (DARPA Phase II SBIR, 1,500 m design depth)",
    catalog_id="riptide-darpa-deep-uuv-printed-titanium-tail-section",
    material="Ti-6Al-4V",
    process="Metal 3D printing, titanium; process not stated (S1, S2)",
    grade="C",
    grade_reason="The 7.5 in diameter is stated (S1, S2); length, spigot, side port, hub and rib count are scaled from it in Riptide's "
                 "photo of the first-article tail (S2 fig. 4). Wall, end plate and rib depth are estimates.",
    plausible=["8 mm wall and 12 mm end plate (est.)", "ribs 5 mm thick running 100 mm from the end plate (est.)",
               "four end-plate bolt holes (est.)", "Ti-6Al-4V as a stand-in (S1 and S2 say only titanium)"],
    pins_down=["7.5 in diameter, 1,500 m design depth (S1, S2)", "a short cup-shaped section with a sealed spigot, eight radial ribs to a central hub and a side port (S2 fig. 4)",
               "volume reduced for cost against the 300 m nylon tail (S2)", "seal and pressure tests of the hull sections passed (S2)"],
    still_guessed=["wall and end-plate thickness", "rib depth", "the titanium alloy and the printing process", "hole sizes"],
    min_wall=5.0, min_hole=6.6,
    section_axis="y", section_at=0.0, view=(1, -1, 0.6),
    role="Pressure-hull tail section of a 7.5 in unmanned underwater vehicle for 1,500 m, holding the thruster end of the vehicle (S1, S2).",
    method="A cup: a 190.5 mm cylinder closed at one end, with a machined 173 mm seal spigot carrying two O-ring grooves at the open end, "
           "eight radial ribs from a central hub, a radial side port and an end-plate bolt circle. Proportions are scaled from the stated "
           "7.5 in diameter in Riptide's photo (S2 fig. 4).",
    section_suggestion="an 11 mm slab through the end plate, a rib and the wall fits T3 at full size (the wall-to-end-plate corner is the pressure-critical region)",
    print_note="190 x 190 x 168 mm: no. Whole at about 0.09x on D40 (its 168 mm length against 15 mm), or full-size slabs: an 11 mm slab of end plate, rib and wall on T3.",
    notes="A DARPA-funded development vehicle, not a weapon. The nose was also printed titanium (S1); only the tail is pictured with a scale. "
          "Riptide was later acquired by BAE Systems.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
