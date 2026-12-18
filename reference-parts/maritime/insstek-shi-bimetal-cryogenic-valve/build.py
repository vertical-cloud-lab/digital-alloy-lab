"""Bi-metal cryogenic valve body (316L with a 3 mm Inconel 625 inner lining), InssTek powder DED, for Samsung Heavy Industries
and partners, with DNV. Grade D: only the 3 mm lining is stated; drawn as a flanged globe body at DN100 size. Issue 574.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402,F401
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import flanged_globe_valve_body  # noqa: E402

S = [
    Source("S1", "Additive manufacturing enters the maritime mainstream", "DNV", "2022-03-24",
           "https://www.dnv.com/expert-story/maritime-impact/Additive-Manufacturing-enters-the-maritime-mainstream/", "copyrighted, cited only",
           "InssTek BPT, 5-axis, two nozzles alternating; SUS316L body, 3 mm Inconel 625 lining; photo (credit InssTek): the valve body"),
]
d = {
    "lining": Dim(3.0, "S1 text: 3 mm Inconel 625 inner lining", "stated"),
    "nps": Dim(4.0, "est.: DN100 (NPS 4), a usual size for LNG fuel and cargo valves; no size published", "+-50 %", unit="NPS"),
    "ftf": Dim(292.0, "ASME B16.10 face-to-face of a Class 150 flanged globe valve, NPS 4", "+-10 %"),
    "wall": Dim(13.0, "est.: body wall of 10 mm 316L plus the 3 mm lining (S1)", "+-30 %"),
}
v = lambda k: float(d[k].value)
SHAPE = flanged_globe_valve_body(v("ftf"), nps=v("nps"), wall=v("wall"))

part = Part(
    slug="insstek-shi-bimetal-cryogenic-valve", sources=S, dims=d,
    name="Bi-metal cryogenic valve body (316L, Inconel 625 lined), InssTek DED for Samsung Heavy Industries",
    catalog_id="insstek-shi-bimetal-cryogenic-valve",
    material="316L/IN625",
    process="powder DED (InssTek Blown Powder Technology), 5-axis",
    grade="D",
    grade_reason="S1 gives the alloys, the process and the 3 mm lining thickness but no body dimension; the body is a generic DN100 flanged globe valve.",
    plausible=["flanged globe-valve body at DN100", "ASME B16.5 Class 150 flanges", "single solid shown: the 3 mm lining is inside the 13 mm wall and not drawn as a separate body"],
    pins_down=["316L body with a 3 mm Inconel 625 lining on the wetted surface, printed in one setup by powder DED with two nozzles alternating (S1)"],
    still_guessed=["valve type and size", "port layout", "the real wall and flange class"],
    min_wall=13.0, min_hole=80.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.6),
    role="Valve for LNG or cryogenic service; the lining protects the wetted surface from corrosion, with a cheaper stainless body outside (S1).",
    method="`flanged_globe_valve_body()` from `_lib/marine_shapes.py` at NPS 4, 292 mm face to face (ASME B16.10), 13 mm wall. The 3 mm lining "
           "is a layer inside that wall (the density used is 316L/IN625, a blend).",
    section_suggestion="an 11 mm slice across the body wall and one flange (about 100 mm wide) on T3, to test the 316L/IN625 interface",
    print_note="Print the half-section at about 0.06x on D40 to show the form, or an 11 mm wall coupon (10 mm 316L + 3 mm IN625) to test the lining bond.",
    notes="The row's valve type is not stated in S1; a globe body is a stand-in.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.2)
