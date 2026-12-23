"""Rudder stock of the heavy-lift ship M/V Rolldock Sea, whose cone (the taper that fits the rudder blade) failed its
blue-fit check and was rebuilt by MarineShaft with three layers of Inconel 625 by laser cladding, then machined to its
original dimensions and blue-fitted to the blade's cone, under a repair procedure approved by DNV, with NDT by FORCE
Technology, in 11 days (news item of June 2026). Grade D: the source (S1) gives no size, so a typical rudder stock with a
lower cone, a nut end and an upper cone is drawn. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Keeping docking schedules on track", "Cyprus Shipping News (MarineShaft's case note)", "2026-06-16",
           "https://cyprusshippingnews.com/2026/06/16/keeping-docking-schedules-on-track/", "copyrighted, cited only",
           "M/V Rolldock Sea, dry-docked in Portugal: the rudder stock cone's blue fit was below class tolerance; 'The repair included "
           "laser cladding of the rudder stock cone with three layers of Inconel 625'; 'The repair procedure was approved by DNV.'; "
           "machined to original dimensions and blue-fitted to the rudder blade cone; rudder stock sleeve replaced; NDT by FORCE "
           "Technology; complete in 11 days; a rudder repair for the sister ship M/V Rolldock Sky followed (no details)"),
]
d = {
    "n_layers": Dim(3, "S1 stated: three layers of Inconel 625", "stated", unit="count"),
    "layer_t": Dim(0.8, "est.: 0.8 mm per layer, MarineShaft's figure in other case notes", "+-0.3 mm"),
    "D": Dim(420.0, "est.: rudder stock of a heavy-lift ship about 150 m long", "+-35 %"),
    "L": Dim(4800.0, "est.", "+-40 %"),
    "cone_len": Dim(700.0, "est.: lower cone into the rudder blade, about 1.7 D", "+-30 %"),
    "taper": Dim(1 / 12, "est.: 1:12 on diameter", "1:8 to 1:15", unit="ratio"),
    "nut_d": Dim(260.0, "est.: threaded end for the rudder nut", "+-20 %"),
    "nut_len": Dim(180.0, "est.", "+-30 %"),
    "up_cone_len": Dim(450.0, "est.: upper cone for the steering gear's rotor", "+-30 %"),
    "up_taper": Dim(1 / 15, "est.: 1:15 on diameter", "1:10 to 1:20", unit="ratio"),
}
v = lambda k: float(d[k].value)
R = v("D") / 2
# one profile in the XY plane (y = radius), revolved about X: x = 0 is the lower (rudder) end
x1 = v("nut_len")
x2 = x1 + v("cone_len")
x3 = v("L") - v("up_cone_len")
r_cone_small = R - v("taper") * v("cone_len") / 2
r_up_small = R - v("up_taper") * v("up_cone_len") / 2
prof = [(0.0, 0.0), (0.0, v("nut_d") / 2), (x1, v("nut_d") / 2), (x1, r_cone_small), (x2, R), (x3, R), (v("L"), r_up_small),
        (v("L"), 0.0)]
SHAPE = cq.Workplane("XY").polyline(prof).close().revolve(360.0, (0, 0, 0), (1, 0, 0))

part = Part(
    slug="marineshaft-dnv-rolldock-sea-rudder-stock-cone-in625", sources=S, dims=d,
    name="Rudder stock of the heavy-lift ship M/V Rolldock Sea, cone rebuilt with three layers of Inconel 625 by laser cladding "
         "(DNV-approved procedure, 2026)",
    catalog_id="marineshaft-dnv-rolldock-sea-rudder-stock-cone-in625",
    material="HSLA steel",
    process="Powder laser cladding (DED) of Inconel 625, three layers, on the rudder stock's cone; machined and blue-fitted",
    grade="D",
    grade_reason="S1 names the part, the cladding and the approval but gives no size, so a typical rudder stock is drawn (a plausible "
                 "shape).",
    plausible=["420 mm across and 4.8 m long (not stated)", "a 700 mm lower cone at 1:12 above a nut thread, and a 1:15 upper cone "
               "for the steering gear", "no keyways or bearing liners drawn", "forged steel drawn as HSLA steel (7.85 g/cm3)"],
    pins_down=["the rudder stock cone of M/V Rolldock Sea, out of class tolerance at the blue fit (S1)",
               "three layers of Inconel 625 by laser cladding, machined to the original size and blue-fitted to the rudder blade (S1)",
               "repair procedure approved by DNV; NDT by FORCE Technology; 11 days (S1)"],
    still_guessed=["every size of the stock and its cones", "the stock's steel"],
    min_wall=None, min_hole=None,
    section_axis="y", section_at=0.0, view=(0.5, -1.0, 0.5),
    role="Rudder stock: the shaft that carries the rudder blade on its lower cone and is turned by the steering gear at its upper end (S1).",
    method="A solid stock revolved from one profile: nut thread, lower cone, body and upper cone, all at typical proportions. The three "
           "clad layers (about 2.4 mm of Inconel 625) were machined back to the original cone, so they lie inside the drawn surface "
           "and are not marked.",
    section_suggestion="a full-size 11 mm slab through the clad lower cone (Inconel 625 over the stock steel, about 100 x 40 x 11 mm) fits T3",
    print_note="Far above FT-1 at any scale. A full-size coupon of the clad cone (three Inconel 625 layers over steel, up to "
               "110 x 49 x 11 mm) fits T3; the part itself is a laser-cladding repair.",
    notes="The same job replaced the rudder stock sleeve (not additive). The sister ship Rolldock Sky's rudder repair is not described "
          "and is not cataloged.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.5, angtol=0.3)
