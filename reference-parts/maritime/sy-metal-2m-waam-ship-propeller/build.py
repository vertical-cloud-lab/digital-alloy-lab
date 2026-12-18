"""Two-meter wire-arc printed ship propeller by SY Metal (South Korea), with a DNV verification statement (prototype,
fatigue test pending). Grade D: the diameter is stated and DNV's photo shows four wide, skewed blades on a machined
cylindrical hub with its bore, but the blade tips are out of frame, so the hub cannot be scaled to the diameter;
hub size, pitch and sections are those of a 2 m four-blade propeller. Issue 574.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import propeller  # noqa: E402

S = [
    Source("S1", "Additive Manufacturing enters the maritime mainstream", "DNV", "2022-03-24",
           "https://www.dnv.com/expert-story/maritime-impact/Additive-Manufacturing-enters-the-maritime-mainstream/",
           "copyrighted, cited only",
           "DNV verification statement for 'a ship propeller with a two-metre diameter' made by WAAM at SY Metal; fatigue test not yet "
           "done; photo 'ship propeller produced by additive manufacturing': four as-printed blades on a machined hub with its bore"),
    Source("S2", "The Wageningen Propeller Series (G. Kuiper)", "MARIN", "1992",
           "https://search.worldcat.org/search?q=ti%3AThe+Wageningen+propeller+series+au%3AKuiper", "copyrighted, cited only",
           "chord distribution and section conventions (shape of its class)"),
]
d = {
    "D": Dim(2000.0, "S1 (stated: two-metre diameter)", "+-50 mm"),
    "Z": Dim(4, "S1 photo (four blades)", "exact", unit="blades"),
    "hub_d": Dim(380.0, "est.: 0.19 D, a typical fixed-pitch hub (the photo's tips are out of frame, so it cannot be scaled)", "+-60 mm"),
    "bore_d": Dim(185.0, "S1 photo: bore about 0.49 of the hub diameter (125 px against 255 px)", "+-30 mm"),
    "hub_len": Dim(495.0, "S1 photo: hub about 1.3 of its diameter long", "+-80 mm"),
    "bar": Dim(0.62, "S1 photo: chord near 0.4 R about 1.57 hub diameters, which with a 0.19 D hub gives BAR about 0.6", "+-0.1", unit=""),
    "pitch_ratio": Dim(0.9, "est.: typical P/D of a 2 m merchant or fishing-vessel propeller (not published)", "+-0.2", unit=""),
    "skew": Dim(22.0, "S1 photo: strongly curved leading edges (moderate skew)", "+-10", unit="deg"),
    "t_root": Dim(90.0, "est.: 0.045 D at the root", "+-20 mm"),
    "t_tip": Dim(10.0, "est.: 0.005 D at the tip", "+-4 mm"),
}
v = lambda k: float(d[k].value)
SHAPE = propeller(v("D"), int(v("Z")), v("hub_d"), v("hub_len"), v("pitch_ratio"), v("bar"), v("skew"), 0.0,
                  t_root=v("t_root"), t_tip=v("t_tip"), bore_d=v("bore_d"), hub_taper=0.85)

part = Part(
    slug="sy-metal-2m-waam-ship-propeller", sources=S, dims=d,
    name="Two-meter wire-arc printed ship propeller with a DNV verification statement (SY Metal, South Korea)",
    catalog_id="sy-metal-2m-waam-ship-propeller",
    material="316L",
    process="WAAM (wire-arc DED), hub machined (blades as printed in S1's photo)",
    grade="D",
    grade_reason="the 2 m diameter is stated (S1) and the photo gives the blade count, hub-to-bore ratio and blade outline, but the tips are "
                 "out of frame, so hub size, pitch and sections are typical values for the class.",
    plausible=["316L as the alloy (S1 names none; the as-printed surface is steel-gray rather than bronze)",
               "B-series chords with flat-face, circular-arc sections, constant pitch P/D 0.9", "hub at 0.19 D"],
    pins_down=["2 m, WAAM, DNV verification statement, prototype awaiting fatigue tests (S1)",
               "four wide skewed blades on a straight cylindrical hub with a bore about half its diameter (S1 photo)"],
    still_guessed=["hub size, pitch, rake and section thickness", "alloy"],
    min_wall=10.0, min_hole=185.0,
    section_axis="z", section_at=500.0, view=(1.0, -0.6, 0.5),
    role="Prototype replacement propeller, aimed at replacing a propeller lost at sea at short notice (S1).",
    method="The propeller generator in `_lib/marine_shapes.py`: blade sections at 11 radii (B-series chords, skew growing with the square "
           "of the radius, constant pitch) on a hub tapering to 0.85 of its diameter (a straighter hub gave an invalid solid), with a bore. S1 states the diameter; its photo shows four blades, a "
           "machined hub about 255 px across with a 125 px bore, about 1.3 diameters long, and blades whose chord near 0.4 R is about 1.57 "
           "hub diameters. The blade tips are out of frame, so the hub is set at 0.19 D, which makes the blade area ratio about 0.6.",
    section_suggestion="a 108 x 47 x 11 mm slab across the outer blade (about 0.85 R, 12-25 mm thick) fits T3 at full size",
    print_note="At 2 m the propeller fits FT-1 only at about 0.02x. The useful full-size piece is a T3 slab across the outer blade, which "
               "compares a machined LPBF edge with the as-printed WAAM surface in S1's photo.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.4, angtol=0.2)
