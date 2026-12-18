"""Wire-arc printed bronze propeller by Mencast Marine (Singapore), with A*STAR and NAMIC and SUTD's hybrid WAAM
platform, certified by Lloyd's Register and ABS (reported 2026). Grade D: neither diameter nor blade count is published;
the four-blade, ducted Kaplan-type form is read from the photo that accompanies the report, and the size is set so the
propeller weighs the 200 kg of the report's carbon comparison. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import propeller  # noqa: E402

S = [
    Source("S1", "Mencast Marine's WAAM propeller earns dual class certification", "3D Printing Industry", "2026-10-01",
           "https://3dprintingindustry.com/news/mencast-marines-waam-propeller-earns-dual-class-certification-255241/",
           "copyrighted, cited only",
           "LR and ABS certification; WAAM halves production time; carbon footprint of 'a 200 kg propeller' cut by 36 %; photo "
           "(Mencast Marine / EDB Singapore) of a four-blade ducted propeller in its nozzle, captioned as the 2023 printed "
           "propeller; photo of the robotic WAAM cell"),
    Source("S2", "ABS Sets Sight on Ambitious Project to Class 3D-Printed Propeller", "ABS", "2023-10-24",
           "https://ww2.eagle.org/en/newsdetail.500d3be2.html", "copyrighted, cited only",
           "the 2023 project: Mencast, SUTD's hybrid WAAM platform (H-WAAM), NAMIC; support-free prints to ABS propeller rules"),
    Source("S3", "The Wageningen Propeller Series (G. Kuiper)", "MARIN", "1992",
           "https://search.worldcat.org/search?q=ti%3AThe+Wageningen+propeller+series+au%3AKuiper", "copyrighted, cited only",
           "section conventions behind the blade (shape of its class)"),
]
d = {
    "mass": Dim(200.0, "S1 (the 200 kg propeller of the carbon comparison; taken as this propeller)", "+-20 %", unit="kg"),
    "D": Dim(1250.0, "est.: the diameter at which this four-blade ducted form weighs about 200 kg in NAB", "+-15 %"),
    "Z": Dim(4, "S1 photo 1 (four blades)", "exact", unit="blades"),
    "hub_d": Dim(250.0, "S1 photo 1: hub about 0.2 of the tip circle (hub cap about 55 px of about 325 px)", "+-15 %"),
    "hub_len": Dim(300.0, "est.: about 1.2 hub diameters", "+-60 mm"),
    "bore_d": Dim(100.0, "est.: shaft taper bore drawn straight", "+-20 mm"),
    "bar": Dim(0.70, "S1 photo 1: wide Kaplan-type blades that nearly close the disc in the nozzle", "+-0.1", unit=""),
    "pitch_ratio": Dim(1.0, "est.: typical P/D of a ducted tug propeller", "+-0.2", unit=""),
    "skew": Dim(10.0, "S1 photo 1: nearly symmetric blades, slight skew", "+-8", unit="deg"),
    "t_root": Dim(55.0, "est.: about 0.044 D at the root (with t_tip, sets the 200 kg)", "+-12 mm"),
    "t_tip": Dim(9.0, "est.: truncated Ka-type tip working inside the nozzle", "+-3 mm"),
}
v = lambda k: float(d[k].value)
SHAPE = propeller(v("D"), int(v("Z")), v("hub_d"), v("hub_len"), v("pitch_ratio"), v("bar"), v("skew"), 0.0,
                  t_root=v("t_root"), t_tip=v("t_tip"), bore_d=v("bore_d"), hub_taper=0.8, chord="ka")

part = Part(
    slug="mencast-waam-bronze-propeller-lr-abs", sources=S, dims=d,
    name="Wire-arc printed bronze propeller certified by Lloyd's Register and ABS (Mencast Marine, A*STAR, NAMIC, SUTD)",
    catalog_id="mencast-waam-bronze-propeller-lr-abs",
    material="NAB (C95800)",
    process="WAAM (wire-arc DED, large-format robotic cell and SUTD's hybrid H-WAAM), machined",
    grade="D",
    grade_reason="no diameter or blade count is published; the four-blade ducted Ka-type form follows S1's photo, and the size is "
                 "set by the 200 kg of S1's carbon comparison.",
    plausible=["NAB as the 'bronze alloy' (S1 names no grade)", "diameter 1.25 m from the 200 kg mass",
               "Ka-type chords, flat-face circular-arc sections, constant pitch P/D 1.0"],
    pins_down=["fully WAAM-printed bronze propeller, certified by Lloyd's Register and ABS (S1); 2023 ABS project with SUTD's H-WAAM (S2)",
               "about 200 kg, the propeller of the carbon comparison (S1)", "four wide blades working in a nozzle (S1 photo 1)"],
    still_guessed=["diameter, hub and blade geometry", "whether S1's photo shows the certified propeller itself"],
    min_wall=9.0, min_hole=100.0,
    section_axis="z", section_at=300.0, view=(1.0, -0.6, 0.5),
    role="Ducted propeller for a tug or workboat, the propeller recognized as the first fully additively manufactured one to carry "
         "both Lloyd's Register and ABS certification (S1).",
    method="The propeller generator in `_lib/marine_shapes.py` with the Ka-type chord option (wide blades with truncated tips for a "
           "nozzle), four blades on a tapered hub. S1 gives no diameter; the photo accompanying S1 shows a four-blade propeller in "
           "a nozzle with a hub about 0.2 of the tip circle. The diameter was then chosen so the model weighs about 200 kg in NAB "
           "(7.64 g/cm3), the mass S1 uses for its carbon comparison.",
    section_suggestion="a 108 x 47 x 11 mm slab across the outer blade (about 0.85 R, 10-20 mm thick) fits T3 at full size",
    print_note="At about 1.25 m the propeller fits FT-1 only at about 0.03x. The useful full-size piece is a T3 slab across the outer "
               "blade's trailing edge, where the bronze is 9-20 mm thick.",
    notes="S1's propeller photo shows a worker in front of the propeller and its nozzle; scaled from him, the nozzle is nearly 3 m "
          "across, which would weigh far more than 200 kg. Either that photo shows a larger propeller than the certified one, or "
          "the 200 kg propeller is only S1's example for the carbon figures. The model follows the stated mass.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.2)
