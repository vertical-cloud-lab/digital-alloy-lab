"""Piston head of a large-bore two-stroke engine whose ring grooves Wärtsilä's QuantiServ reconditioning centers rebuild by
robotized laser cladding (QS 50K, launched January 2018) in place of hard chromium plating. The coating was field-tested on
a container ship (and in two power plants) for 15,000 running hours with very low wear; Wärtsilä offers it with a two-year
warranty, also for other makers' engines. Grade D: the sources (S1, S2) give only that such pistons are 'often one-metre in
diameter and weigh up to 1,400 kg', so a typical crown of that envelope is drawn. Issue 574. Run with the CadQuery env:
python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Doubling the lifetime of a piston head", "Wärtsilä (company article)", "2018-03-29",
           "https://www.wartsila.com/insights/article/doubling-the-lifetime-of-a-piston-head", "copyrighted, cited only",
           "QS 50K, by 'robotised laser cladding technology', 'fuses a new and longer lasting coating to the surface of the piston "
           "ring grooves', applied 'as a powder and fused with lasers', for piston heads disassembled from an engine 'even "
           "non-Wärtsilä ones'; pistons 'often one-metre in diameter and weigh up to 1,400 kg'; tested on a container ship and in "
           "power plants in Jamaica and the Canary Islands, where after '15,000 running hours, the results are very promising' "
           "('excellent running behaviour and very low piston wear rates'); 'QS 50K stands for minimum 50,000 hours', against "
           "about 24,000 hours for chromium-6 plating; two-year warranty; 'The coating procedure takes one day'; developed at the "
           "Reconditioning knowledge centre in Kruiningen, the Netherlands, and offered in Dubai, Shanghai, Singapore, Canada and "
           "Genoa in 2018-2019"),
    Source("S2", "QuantiServ introduces robotised laser technology that drastically increases the lifespan of 2-stroke engine "
           "pistons", "Wärtsilä (press release)", "2018-01-15",
           "https://www.wartsila.com/media/news/15-01-2018-quantiserv-introduces-robotised-laser-technology-that-drastically-increases-the-lifespan-of-2-stroke-engine-pistons-2100946",
           "copyrighted, cited only",
           "'recondition large bore 2-stroke engine pistons using robot-controlled lasers'; it 'replaces the old chromium layer's "
           "galvanic application' and causes 'less thermal shock to the base material'; 'We have field-tested the new technology on "
           "container vessels, and after 15,000 running hours, the results are very promising'; available in a number of "
           "Wärtsilä's remanufacturing workshops in 2018 (also reported by The Maritime Executive, 2018-01-15)"),
]
d = {
    "D": Dim(1000.0, "S1 stated: pistons 'often one-metre in diameter'", "+-15 % (often)"),
    "mass": Dim(1400.0, "S1 stated: 'weigh up to 1,400 kg' (an upper bound; used to check the model)", "upper bound", unit="kg"),
    "H": Dim(450.0, "est.: crown height", "+-25 %"),
    "cav_d": Dim(800.0, "est.: cooling space under the crown, open below", "+-15 %"),
    "cav_h": Dim(350.0, "est.: cooling space height, leaving a 60 to 100 mm crown", "+-20 %"),
    "dish": Dim(40.0, "est.: depth of the crown's shallow combustion dish", "+-50 %"),
    "dish_d": Dim(800.0, "est.: dish diameter", "+-15 %"),
    "n_grooves": Dim(4, "est.: ring grooves (often four or five on large two-stroke pistons)", "4 to 5", unit="count"),
    "top_land": Dim(60.0, "est.: crown top to the first groove", "+-40 %"),
    "groove_h": Dim(20.0, "est.: ring groove height", "+-30 %"),
    "groove_pitch": Dim(45.0, "est.: groove to groove", "+-30 %"),
    "groove_depth": Dim(25.0, "est.: radial depth of each groove", "+-30 %"),
}
v = lambda k: float(d[k].value)
R, H = v("D") / 2, v("H")
rg = R - v("groove_depth")
side = []  # up the outer wall from the bottom, with the ring grooves
for i in reversed(range(int(v("n_grooves")))):
    top = H - v("top_land") - i * v("groove_pitch")
    bot = top - v("groove_h")
    side += [(R, bot), (rg, bot), (rg, top), (R, top)]
# one profile in the XZ plane (x = radius, z up), revolved about Z: no booleans
pts = ([(0.0, v("cav_h")), (v("cav_d") / 2, v("cav_h")), (v("cav_d") / 2, 0.0), (R, 0.0)] + side +
       [(R, H), (v("dish_d") / 2, H), (0.0, H - v("dish"))])
SHAPE = cq.Workplane("XZ").polyline(pts).close().revolve(360.0, (0, 0, 0), (0, 1, 0))

part = Part(
    slug="wartsila-quantiserv-qs50k-two-stroke-piston-head-ring-grooves", sources=S, dims=d,
    name="Piston head of a large-bore two-stroke engine, ring grooves rebuilt by robotized laser cladding (Wärtsilä QuantiServ "
         "QS 50K, 2018)",
    catalog_id="wartsila-quantiserv-qs50k-two-stroke-piston-head-ring-grooves",
    material="HSLA steel",
    process="Robotized powder laser cladding (DED) of the piston ring grooves, in place of hard chromium plating; machined after "
            "cladding (est.)",
    grade="D",
    grade_reason="S1 gives only the class's envelope (pistons often 1 m across, up to 1,400 kg) and names the clad surfaces (the ring "
                 "grooves), so a typical crown of that envelope is drawn (a stated envelope and a plausible shape).",
    plausible=["a 1,000 mm crown 450 mm tall with an 800 mm cooling space under it and a 40 mm dish on top (not stated)",
               "four ring grooves 20 mm high and 25 mm deep at 45 mm pitch below a 60 mm top land",
               "no piston rod flange, bolt holes or cooling-oil passages drawn",
               "crown steel drawn as HSLA steel (7.85 g/cm3); large two-stroke crowns are usually CrMo steel (not stated)"],
    pins_down=["robotized laser cladding of the piston ring grooves of large-bore two-stroke engines, replacing chromium plating (S1, S2)",
               "pistons 'often one-metre in diameter and weigh up to 1,400 kg' (S1)",
               "field-tested on a container ship for 15,000 running hours with very low wear; minimum 50,000 hours claimed against "
               "about 24,000 for chromium-6 plating; two-year warranty; one day to coat (S1, S2)"],
    still_guessed=["the crown's shape and every size but the diameter", "the cladding alloy and thickness", "which engines were field-tested"],
    min_wall=60.0, min_hole=None,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.6),
    role="Piston head (crown) of a large-bore two-stroke main engine, the type that drives container ships: its ring grooves carry the "
         "piston rings that seal the combustion chamber, and wear there sets when the piston must be reconditioned (S1, S2).",
    method="One profile revolved about the axis: a 1,000 mm crown with a shallow top dish, four ring grooves and an open cooling space "
           "underneath. The model weighs about 1,290 kg, under the stated 1,400 kg upper bound. The clad layer is machined to the "
           "groove size, so it is the drawn groove surface and is not marked.",
    section_suggestion="a full-size 11 mm radial slab through one clad ring groove and its lands (about 100 x 50 x 11 mm) fits T3",
    print_note="Far above FT-1 at any scale. A full-size radial slab through one ring groove (up to 110 x 49 x 11 mm) fits T3 and "
               "would carry the clad groove walls; the part itself is a laser-cladding reconditioning.",
    notes="The sources name no vessel, engine or class society. The same coating was tested in two power plants (S1); only the "
          "container ship counts here.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.5, angtol=0.3)
