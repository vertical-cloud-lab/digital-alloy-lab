"""Rudder stock (Ø639 x 5,720 mm) of the British polar research ship RRS Sir David Attenborough, whose damaged lower cone
and upper journal MarineShaft machined and rebuilt by class-approved laser cladding, with micro welding of smaller spots,
after a yard stay at Orskov Yard in Denmark in summer 2022; NDT followed Lloyd's Register's rules (news item of August
2022). Grade D: the source (S1) states the stock's diameter and length but not its cones or journals, so a typical rudder
stock of that envelope is drawn (lower cone, nut end, body and upper cone). Issue 574. Run with the CadQuery env:
python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Damaging ship's propulsion and steering equipment", "Ship Technology (MarineShaft's press release)", "2022-08",
           "https://ship-technology.com/contractors/bearings/marineshaft/pressreleases/damaging-ships-propulsion-and-steering-equipment",
           "copyrighted, cited only",
           "'At a yard stay at Orskov Yard in Denmark this summer, damage to the rudder equipment was confirmed'; 'MarineShaft has "
           "approval to carry out class approved laser cladding and micro welding', used 'for parts that do not tolerate regular "
           "welding, which was the case for the rudder stock from 'Sir David Attenborough''; 'The rudder stock's lower cone had been "
           "damaged'; 'The dimension of the rudder stock was Ø639 x 5720 mm'; damaged areas machined on the lower cone and the "
           "upper journal; liquid penetrant inspection before laser cladding; spots repaired by micro welding; after machining, 'NDT "
           "tests were carried out, ensuring that everything went according to class regulations, which in this case was LR'; 'Both "
           "techniques do not require PWHT after welding'; the page invites readers to SMM 2022 (6-9 September 2022) and its images "
           "are filed in August 2022"),
    Source("S2", "Polar research vessel \"Sir David Attenborough\" ready for Antarctica adventures", "Naftika Chronika (MarineShaft's "
           "note, reprinted), September 2022, p. 156", "2022-09",
           "https://naftikachronika.gr/wp-content/mag/09.2022/files/basic-html/page156.html", "copyrighted, cited only",
           "the same text as S1 ('The dimension of the rudder stock was Ø639 x 5720 mm'), with a photo of the stock in MarineShaft's "
           "workshop, seen obliquely from its lower end: a threaded nut end next to the lower cone (blue with penetrant), a step "
           "to the body, and a long taper to a splined upper end; the view's perspective is too strong to scale lengths from"),
]
d = {
    "D": Dim(639.0, "S1 stated: Ø639 (the stock's largest diameter)", "stated"),
    "L": Dim(5720.0, "S1 stated: 5720 mm long", "stated"),
    "cone_len": Dim(1080.0, "est.: lower cone into the rudder blade, about 1.7 D (as on other stocks in this catalog)", "+-30 %"),
    "taper": Dim(1 / 12, "est.: 1:12 on diameter", "1:8 to 1:15", unit="ratio"),
    "nut_d": Dim(400.0, "est.: threaded end for the rudder nut, about 0.63 D", "+-20 %"),
    "nut_len": Dim(260.0, "est.", "+-30 %"),
    "up_cone_len": Dim(650.0, "est.: upper cone for the steering gear's rotor, above the upper journal", "+-30 %"),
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
    slug="marineshaft-lr-rrs-sir-david-attenborough-rudder-stock", sources=S, dims=d,
    name="Rudder stock (Ø639 x 5,720 mm) of the polar research ship RRS Sir David Attenborough, lower cone and upper journal "
         "rebuilt by class-approved laser cladding (Lloyd's Register, 2022)",
    catalog_id="marineshaft-lr-rrs-sir-david-attenborough-rudder-stock",
    material="HSLA steel",
    process="Powder laser cladding (DED) of the machined lower cone and upper journal, with micro welding of smaller spots; machined "
            "after cladding",
    grade="D",
    grade_reason="S1 states the stock's diameter (639 mm) and length (5,720 mm), its stated envelope, but not its cones, journals "
                 "or nut end, so a typical rudder stock of that envelope is drawn (a stated envelope and a plausible shape).",
    plausible=["a 1,080 mm lower cone at 1:12 above a 400 mm nut thread, and a 650 mm upper cone at 1:15 (not stated); S2's photo "
               "shows the same order of features (nut thread, lower cone, body, tapered upper end) but cannot be scaled, and its "
               "upper end is splined, which is not drawn",
               "the upper journal drawn at the body's 639 mm; its own diameter is not stated",
               "no keyways, liners or bearing sleeves drawn", "forged steel drawn as HSLA steel (7.85 g/cm3); not stated"],
    pins_down=["the rudder stock of RRS Sir David Attenborough, Ø639 x 5720 mm (S1)",
               "damage to the lower cone; the lower cone and the upper journal machined and rebuilt by class-approved laser "
               "cladding, with micro welding of smaller spots, and no PWHT (S1)",
               "liquid penetrant inspection before cladding and NDT after machining, to Lloyd's Register's rules (S1)"],
    still_guessed=["the cones' lengths and tapers", "the nut end", "the cladding alloy and layers", "the stock's steel"],
    min_wall=None, min_hole=None,
    section_axis="y", section_at=0.0, view=(0.5, -1.0, 0.5),
    role="Rudder stock: the shaft that carries the rudder blade on its lower cone and is turned by the steering gear at its upper end; "
         "the ship is the UK's polar research vessel, classed by Lloyd's Register (S1).",
    method="A solid stock revolved from one profile at the stated 639 mm and 5,720 mm: nut thread, lower cone, body and upper cone, "
           "at the proportions used for the catalog's other rudder stock. The clad layers were machined back to the original "
           "surfaces, so they lie inside the drawn surface and are not marked.",
    section_suggestion="a full-size 11 mm slab through the clad lower cone (cladding over the stock steel, about 100 x 40 x 11 mm) fits T3",
    print_note="Far above FT-1 at any scale. A full-size coupon of the clad cone (cladding over steel, up to 110 x 49 x 11 mm) fits "
               "T3; the part itself is a laser-cladding repair.",
    notes="S1 also says the connection between the rudder blade and the stock was damaged; its repair is not described. The ship's "
          "name and class society come from S1 alone; the cladding alloy is not stated.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.5, angtol=0.3)
