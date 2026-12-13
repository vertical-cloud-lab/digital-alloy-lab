"""GE90-94B compressor inlet (T25) temperature/pressure sensor housing, CoCr LPBF. D/C-grade envelope. Reconstruction for issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible for this part type, not published"

S = [
    Source("S1", "The FAA cleared the first 3D printed part to fly in GE jet engines", "GE Reports", "2015-04-14",
           "https://www.ge.com/news/reports/the-faa-cleared-the-first-3d-printed-part-to-fly-2", "copyrighted, cited only",
           "fist-sized; cobalt-chrome; in the high-pressure compressor inlet; photo of the housing held in a hand (not committed)"),
    Source("S2", "GE Begins Retrofitting 400 GE90 Jet Engines With First Ever 3D Printed Component, A Sensor Housing",
           "3DPrint.com", "2015", "https://3dprint.com/58327/ge90-3d-print-sensor-housing/", "copyrighted, cited only",
           "function: shields the T25 sensor electronics from icing and airflow"),
]
d = {
    "flange_w": Dim(60.0, "S1 photo in a hand, fist-sized: scaled from a ~85 mm palm width", "+-15 mm"),
    "flange_d": Dim(40.0, "S1 photo, scaled from the hand", "+-10 mm"),
    "flange_t": Dim(4.0, EST, "+-2 mm"),
    "bolt_dia": Dim(5.0, EST, "+-1 mm"),
    "strut_chord": Dim(30.0, "S1 photo, scaled from the hand", "+-8 mm"),
    "strut_thk": Dim(16.0, "S1 photo, scaled from the hand", "+-5 mm"),
    "strut_h": Dim(55.0, "S1 photo, scaled from the hand (overall fist-sized, about 90 mm)", "+-15 mm"),
    "wall": Dim(1.5, EST, "unknown"),
    "inlet_w": Dim(8.0, EST, "unknown"),
    "inlet_h": Dim(14.0, EST, "unknown"),
}
fw, fd, ft = d["flange_w"].value, d["flange_d"].value, d["flange_t"].value
c, th, h, w = d["strut_chord"].value, d["strut_thk"].value, d["strut_h"].value, d["wall"].value
flange = cq.Workplane("XY").rect(fw, fd).extrude(ft).edges("|Z").fillet(6)
flange = flange.cut(cq.Workplane("XY").rect(fw - 14, fd - 14, forConstruction=True).vertices().circle(d["bolt_dia"].value / 2).extrude(ft))
strut = cq.Workplane("XY").workplane(offset=ft).ellipse(c / 2, th / 2).extrude(h)
shape = flange.union(strut)
# sensor cavity open to the flange side, closed at the tip
shape = shape.cut(cq.Workplane("XY").ellipse(c / 2 - w, th / 2 - w).extrude(ft + h - w))
# airflow windows (inlet slots) through both faces near the tip
for sgn in (1, -1):
    shape = shape.cut(cq.Workplane("XZ").workplane(offset=-sgn * th).center(0, ft + h - 12)
                      .rect(d["inlet_w"].value, d["inlet_h"].value).extrude(sgn * 2 * th, both=False))
part = Part(
    slug="ge90-94b-t25-sensor-housing", name="GE90-94B T25 sensor housing (envelope reconstruction)",
    catalog_id="ge90-94b-t25-sensor-housing", material="cobalt-chrome", process="LPBF", grade="D",
    grade_reason="only 'fist-sized', the material and the function are public; the shape is a plausible flanged hollow strut "
                 "scaled to a fist (hand ~85 mm palm width).",
    sources=S, dims=d,
    plausible=["flanged hollow streamlined strut with a sensor cavity and two inlet windows", "wall thickness, bolt pattern"],
    pins_down=["fist-sized overall (about 60 x 40 x 60 mm)", "cobalt-chrome LPBF, first AM part cleared to fly in a GE commercial engine"],
    still_guessed=["every dimension beyond overall size", "the real shape (streamlined body, anti-ice passages, connector features)"],
    min_wall=w, min_hole=d["inlet_w"].value, section_axis="y", view=(1, -1, 0.8),
    role="Houses the compressor-inlet temperature and pressure sensor (T25) of the GE90-94B and shields it from icing and "
         "airflow; the first additively made part FAA-cleared to fly in a GE commercial jet engine (S1).",
    method="Overall size from the 'fist-sized' wording and the photo in S1 (copyrighted, not committed), scaled from an "
           "85 mm palm width. Everything else is a plausible type-shape: a bolted flange with a hollow elliptical strut and "
           "two airflow windows. No drawings are public.",
    section_suggestion="the full part: 60 x 40 mm footprint, 59 mm tall, best whole-part scale 0.375x on D40, lying on its side, or print the flange plus the lower 10 mm of the strut at full size",
    print_note="Footprint fits the T3 plate but 59 mm is taller than the 11 mm builds, so the whole part needs about 0.2x standing, 0.375x lying on its side on D40 "
               "(1.5 mm walls fall to 0.4 mm). At full size, print the flange with the lowest 8 mm of the hollow strut "
               "(wall, cavity and bolt holes) on the T3 plate.",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.05, angtol=0.2)
