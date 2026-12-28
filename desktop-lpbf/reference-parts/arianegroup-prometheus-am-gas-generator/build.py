"""ArianeGroup / CNES / ESA Prometheus LOX/CH4 engine: full-AM gas generator (integral injector head with seven
coax swirl elements, combustion chamber and turbine-side flange). Reconstruction for issue 430; topology from
the integral LOX/LCH4 GG injector in EUCASS2017-306 Fig. 12, size from engine-level estimates. Every number is a
Dim with its source. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Prometheus: Precursor of New Low-Cost Rocket Engine Family (as cited in the Edison answer)",
           "ArianeGroup / CNES / ESA", "2019", "", "copyrighted, cited only",
           "full-AM gas generator; two DLR Lampoldshausen campaigns 2017-2018, more than 1,300 s (catalog row)"),
    Source("S2", "Design and testing of liquid rocket engine injectors for additive manufacturing (EUCASS2017-306)",
           "Airbus Safran Launchers (Soller et al.)", "2017", "https://www.eucass.eu/doi/EUCASS2017-306.pdf",
           "copyrighted, cited only",
           "Sec. 2.4 and Fig. 12: an integral LOX/LCH4 gas-generator injector with coax swirl elements (formerly "
           "seven machined injectors EB-welded to the manifolds), CFD of its fuel manifold (seven elements, a "
           "peripheral distribution ring, one radial inlet); Fig. 13 flow check; hot fire planned autumn 2017"),
    Source("S3", "Prometheus (rocket engine)", "Wikipedia", "2026", "https://en.wikipedia.org/wiki/Prometheus_(rocket_engine)",
           "copyrighted, cited only", "LOX/CH4 gas-generator cycle, about 980 kN sea-level thrust, 100 bar"),
]
d = {
    "elements": Dim(7, "S2 Fig. 12 (seven swirl elements: one central, six on a ring), taken as the Prometheus GG "
                       "injector (assumption: same group, same propellants, hot fire planned 2017)", "exact if the "
                       "assumption holds", unit="count"),
    "gg_flow": Dim(9.0, "est.: about 3 % of a 980 kN, 100 bar engine's ~310 kg/s (S3 thrust, est. 320 s Isp)", "+-40 %", unit="kg/s"),
    "chamber_id": Dim(110.0, "est.: S2 Fig. 12 element cups about 0.11 x the manifold diameter, with ~14 mm cups "
                             "for ~1.3 kg/s per element (est.)", "+-25 %"),
    "chamber_len": Dim(260.0, "est.: GG residence length", "+-30 %"),
    "chamber_wall": Dim(6.0, "est.: uncooled IN718 wall at ~900 K gas", "+-2 mm"),
    "element_ring_d": Dim(0.55 * 110.0, "S2 Fig. 12, outer elements on a ring about 0.55 x the manifold diameter", "+-10 %"),
    "element_cup_d": Dim(0.11 * 127.0, "S2 Fig. 12, swirl cups about 0.11 x the manifold diameter", "+-15 %"),
    "manifold_d": Dim(127.0, "est.: fuel manifold diameter (chamber + distribution ring, S2 Fig. 12)", "+-25 %"),
    "dist_slots": Dim(16, "S2 Fig. 12: about 16 feed slots in the peripheral distribution ring", "+-3", unit="count"),
    "head_h": Dim(70.0, "est.: injector head height (fuel manifold + LOX dome)", "+-20 mm"),
    "inlet_d": Dim(32.0, "est.: radial fuel inlet (S2 Fig. 12 shows one) and axial LOX inlet bores", "+-10 mm"),
    "outlet_flange_od": Dim(190.0, "est.: hot-gas flange to the turbine inlet duct", "+-30 mm"),
}
Dc, Lc, w = d["chamber_id"].value, d["chamber_len"].value, d["chamber_wall"].value
Dm, Hh = d["manifold_d"].value, d["head_h"].value
# chamber tube (z = 0 at the injector face, growing toward the turbine flange)
body = cq.Workplane("XY").circle(Dc / 2 + w).circle(Dc / 2).extrude(Lc)
body = body.union(cq.Workplane("XY").workplane(offset=Lc - 16).circle(d["outlet_flange_od"].value / 2).circle(Dc / 2).extrude(16))
body = body.cut(cq.Workplane("XY").workplane(offset=Lc - 17).polarArray(d["outlet_flange_od"].value / 2 - 14, 0, 360, 12)
                .circle(5.5).extrude(18))
# injector head on the other side (negative z): face plate, fuel manifold with distribution ring, LOX dome
head = cq.Workplane("XY").workplane(offset=-Hh).circle(Dm / 2 + 8).extrude(Hh)
body = body.union(head)
fuel = cq.Workplane("XY").workplane(offset=-30).circle(Dm / 2).circle(Dm / 2 - 10).extrude(20)  # distribution ring
plen = cq.Workplane("XY").workplane(offset=-30).circle(Dc / 2 - 2).extrude(20)  # element fuel plenum
slots = (cq.Workplane("XY").workplane(offset=-26).polarArray(Dm / 2 - 12, 0, 360, int(d["dist_slots"].value))
         .rect(16, 3).extrude(12))
lox = cq.Workplane("XY").workplane(offset=-Hh + 8).circle(Dc / 2 - 4).extrude(Hh - 8 - 34)
els = [(0.0, 0.0)] + [(d["element_ring_d"].value / 2 * math.cos(math.pi / 3 * k),
                       d["element_ring_d"].value / 2 * math.sin(math.pi / 3 * k)) for k in range(6)]
cups = cq.Workplane("XY").workplane(offset=-8).pushPoints(els).circle(d["element_cup_d"].value / 2).extrude(9)
posts = cq.Workplane("XY").workplane(offset=-32).pushPoints(els).circle(d["element_cup_d"].value / 2 - 2.5).extrude(24)
lox_bores = cq.Workplane("XY").workplane(offset=-36).pushPoints(els).circle(3.0).extrude(30)
tang = (cq.Workplane("XY").workplane(offset=-26).center(0, -(Dm / 2 - 5)).rect(4, 6).extrude(12))
body = body.cut(fuel).cut(plen.union(slots).union(tang).cut(posts)).cut(lox).cut(cups).cut(lox_bores)
# inlets: radial fuel inlet into the distribution ring, axial LOX inlet into the dome
fin = cq.Workplane("YZ").circle(d["inlet_d"].value / 2 + 6).extrude(60).translate((Dm / 2 - 4, 0, -20))
body = body.union(fin).cut(cq.Workplane("YZ").circle(d["inlet_d"].value / 2 - 4).extrude(70).translate((Dm / 2 - 8, 0, -20)))
body = body.union(cq.Workplane("XY").workplane(offset=-Hh - 50).circle(d["inlet_d"].value / 2 + 6).extrude(52))
body = body.cut(cq.Workplane("XY").workplane(offset=-Hh - 52).circle(d["inlet_d"].value / 2 - 2).extrude(62))
# igniter boss on the chamber side near the face
ign = cq.Workplane("XZ").circle(12).extrude(-(Dc / 2 + w + 25)).translate((0, 0, 30))
body = body.union(ign).cut(cq.Workplane("XZ").circle(5).extrude(-(Dc / 2 + w + 30)).translate((0, 0, 30)))
gg = body.rotate((0, 0, 0), (1, 0, 0), 180)  # injector head up

part = Part(
    slug="arianegroup-prometheus-am-gas-generator",
    name="Prometheus LOX/CH4 full-AM gas generator: integral 7-element swirl injector head and chamber",
    catalog_id="arianegroup-prometheus-am-gas-generator",
    material="IN718",
    process="LPBF",
    grade="D",
    grade_reason="the injector topology (seven coax swirl elements, peripheral fuel distribution ring, one radial "
                 "inlet) is read from S2 Fig. 12 on the assumption that it is the Prometheus GG injector; every "
                 "size is an engine-level estimate.",
    sources=S,
    dims=d,
    plausible=["chamber diameter, length and wall; the turbine-side flange; the axial LOX inlet and the igniter boss",
               "IN718 and LPBF: the AM process and alloy are not published for this part",
               "the injector and chamber printed as one piece ('full-AM' in S1 could also mean separate printed parts)"],
    pins_down=["seven coax swirl elements, a peripheral distribution ring with about 16 slots and a single radial "
               "fuel inlet (S2 Fig. 12)", "LOX/CH4, gas-generator cycle engine of about 980 kN at 100 bar (S3)"],
    still_guessed=["all dimensions (scale from a ~9 kg/s GG flow estimate)", "whether S2's GG injector is the "
                   "Prometheus one", "mixture ratio, pressure and temperature of the GG"],
    min_wall=2.5,
    min_hole=6.0,
    section_axis="y",
    view=(1.0, -1.0, 0.6),
    role="Gas generator of Prometheus, the ESA / CNES / ArianeGroup reusable LOX/methane engine demonstrator (~1 MN, "
         "100 bar, S3): it burns a small fuel-rich share of the propellants to drive the single-shaft turbopump's "
         "turbine in an open cycle. Two DLR Lampoldshausen campaigns in 2017-2018 logged more than 1,300 s (S1).",
    method="""
1. Topology from S2 Fig. 12, an integral LOX/LCH4 GG injector by the same group (seven coax swirl elements, a
   peripheral fuel distribution ring with about 16 slots, one radial inlet; hot fire planned for autumn 2017),
   taken as the Prometheus GG injector (assumption).
2. Size (est.): GG flow about 9 kg/s (3 % of the engine flow implied by S3), about 1.3 kg/s per element, 14 mm
   swirl cups, which at S2 Fig. 12's ratio (cups 0.11 x the manifold) gives a 127 mm manifold and a 110 mm
   chamber.
3. Chamber (est.): 260 mm long, 6 mm uncooled wall, a 12-bolt flange to the turbine duct, an igniter boss.
""",
    section_suggestion="a 36 mm-diameter core of the injector face with the central swirl element, 15 mm tall, on the D40 plate",
    print_note="""
The gas generator (about 0.2 m across, 0.4 m long) is beyond FT-1. Print the central swirl element and its share of
the face plate full size (36 mm core on the D40 plate) to check the swirl cup and tangential slots, or the
whole head at 0.25x as a shape model.
""",
)

if __name__ == "__main__":
    finish(part, gg, HERE, tol=0.06, angtol=0.25)
