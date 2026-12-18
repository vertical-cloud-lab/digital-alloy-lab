"""Three-blade 316L replacement propeller, wire-arc printed onto a machined boss by JOME Engineering (Dubai) on a
Caracol Vipra AM cell from a 3D scan of the damaged original (2026). Grade C: diameter, blade count and finished mass
are stated; hub proportions, blade width and skew are read from Caracol's photos (scaled from the stated diameter);
sections, pitch and thickness follow a B-series blade, with thickness set to match the stated 26 kg.
Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import propeller  # noqa: E402

S = [
    Source("S1", "JOME Engineering 3D prints marine propeller from a scan, cutting lead time by about 60%", "3D Printing Industry",
           "2026-10-20",
           "https://3dprintingindustry.com/news/jome-engineering-3d-prints-marine-propeller-from-a-scan-cutting-lead-time-by-about-60-255801/",
           "copyrighted, cited only",
           "specification table (Vipra AM XP, WAAM, SS316L, 26 kg, 685 mm, 20 h print, 100 h machining); Caracol photos of "
           "the finished propeller on the machining fixture (hub and blade outline) and of deposition (blade width, skew)"),
    Source("S2", "The Wageningen Propeller Series (G. Kuiper)", "MARIN", "1992",
           "https://search.worldcat.org/search?q=ti%3AThe+Wageningen+propeller+series+au%3AKuiper", "copyrighted, cited only",
           "chord distribution and section conventions (shape of its class)"),
]
d = {
    "D": Dim(685.0, "S1 (stated)", "+-2 mm"),
    "Z": Dim(3, "S1 (stated; photos)", "exact", unit="blades"),
    "mass": Dim(26.0, "S1 (stated final weight)", "+-1 kg", unit="kg"),
    "hub_d": Dim(120.0, "S1 photo 1: hub top about 100 px against a blade about 372 px from the shaft axis to the tip; drawn as 0.175 D, "
                        "the hub's larger end", "+-20 mm"),
    "hub_len": Dim(140.0, "S1 photo 1: hub about 1.25 hub-top diameters long above the fixture", "+-25 mm"),
    "bore_d": Dim(55.0, "est.: shaft of a 0.7 m workboat propeller (a taper bore in reality, drawn straight)", "+-10 mm"),
    "bar": Dim(0.6, "S1 photos: broad elliptic blades that overlap in projection near the hub", "+-0.1", unit=""),
    "pitch_ratio": Dim(0.9, "est.: typical P/D of a small workboat propeller (not published)", "+-0.2", unit=""),
    "skew": Dim(20.0, "S1 photos: the blade tips trail toward one side (moderate skew)", "+-8", unit="deg"),
    "t_root": Dim(25.0, "est.: set with t_tip so the model weighs the stated 26 kg in 316L", "+-5 mm"),
    "t_tip": Dim(3.5, "est.: machined tip edge", "+-1.5 mm"),
}
v = lambda k: float(d[k].value)
SHAPE = propeller(v("D"), int(v("Z")), v("hub_d"), v("hub_len"), v("pitch_ratio"), v("bar"), v("skew"), 0.0,
                  t_root=v("t_root"), t_tip=v("t_tip"), bore_d=v("bore_d"), hub_taper=0.8)

part = Part(
    slug="jome-caracol-316l-waam-propeller-dubai", sources=S, dims=d,
    name="Three-blade 316L replacement propeller, wire-arc printed from a 3D scan (JOME Engineering, Dubai, on a Caracol Vipra AM)",
    catalog_id="jome-caracol-316l-waam-propeller-dubai",
    material="316L",
    process="WAAM (wire-arc DED) blades on a machined boss, about 100 h CNC machining, hand grinding, pitch check, balancing",
    grade="C",
    grade_reason="diameter, blade count and finished mass stated (S1); hub and blade outline proportioned from S1's photos, scaled "
                 "from the stated diameter; sections, pitch and thickness are a B-series blade matched to the stated mass.",
    plausible=["B-series chord distribution with flat-face, circular-arc sections", "constant pitch P/D 0.9",
               "straight bore drawn for the real taper bore and keyway"],
    pins_down=["685 mm, three blades, 26 kg, 316L, WAAM on a machined boss, 20 h printing and 100 h machining (S1)",
               "broad elliptic, moderately skewed blades on a short tapered hub (S1 photos)"],
    still_guessed=["pitch, rake and section thickness (thickness set by the mass)", "hub length and bore"],
    min_wall=3.5, min_hole=55.0,
    section_axis="y", section_at=0.0, view=(1.0, -0.6, 0.5),
    role="Replacement propeller for a client's small vessel, rebuilt from a scan of the damaged original because no drawings "
         "existed; described as the UAE's first printed marine propeller (S1).",
    method="The propeller generator in `_lib/marine_shapes.py` lofts planar blade sections at 11 radii on a constant-pitch helix "
           "and unions three blades on a tapered hub. Diameter, blade count and mass are stated in S1's specification table. "
           "In S1's photo of the finished propeller on its fixture, the hub's top end is about 100 px across and the blade "
           "nearest the image plane reaches about 372 px from the shaft axis, so the hub is about 0.13-0.18 D; 0.175 D is used "
           "for its larger end. The blades are broad and elliptic with tips trailing to one side, so a B-series chord shape "
           "with BAR 0.6 and 20 deg of skew was used. Root and tip thickness were then set so the model weighs about 26 kg in "
           "316L (7.95 g/cm3).",
    section_suggestion="a 100 x 45 x 11 mm slab across the outer blade (about 0.8 R, 5-10 mm thick) fits T3 at full size",
    print_note="At 685 mm the propeller fits FT-1 only at about 0.06x (D40). The useful full-size piece is a T3 slab across the outer "
               "blade, where the 316L section is 5-10 mm thick: it compares LPBF 316L with the WAAM-and-machined original at the "
               "thin trailing edge.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.2, angtol=0.2)
