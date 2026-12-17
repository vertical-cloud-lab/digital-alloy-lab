"""Ramen Valves titanium Grade 5 control valve, printed body (EBM among the processes used), for seawater service. Grade D: no
dimension is published; drawn as a DN50 flanged globe control valve body with a bonnet and a yoke for the actuator. Issue 574.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import flanged_globe_valve_body  # noqa: E402

S = [
    Source("S1", "Review of additive manufacturing in marine and offshore applications (Metals 16:596)", "MDPI Metals", "2026-05",
           "https://doi.org/10.3390/met16060596", "CC BY 4.0", "Ramen Valves Grade 5 titanium control valves by EBM, for seawater resistance"),
    Source("S2", "Edison Scientific search summary (this repo)", "Edison Scientific", "2026-12-17",
           "edison/propulsors-pumps-valves/answer.md", "search summary (this repo)", "table row 13"),
]
d = {
    "nps": Dim(2.0, "est.: NPS 2 (DN50), a usual size for seawater control valves; no size published", "+-60 %", unit="NPS"),
    "ftf": Dim(203.0, "ASME B16.10 face-to-face, Class 150 flanged globe valve NPS 2", "+-10 %"),
    "wall": Dim(6.0, "est.: titanium body wall, thinner than steel for the same pressure class", "+-30 %"),
    "yoke_h": Dim(150.0, "est.: yoke height above the bonnet flange", "+-30 %"),
    "col_d": Dim(18.0, "est.: yoke column diameter", "+-30 %"),
    "top_d": Dim(110.0, "est.: actuator mounting plate diameter", "+-30 %"),
    "stem_d": Dim(14.0, "est.: valve stem (not part of the printed body, drawn for context)", "+-30 %"),
}
v = lambda k: float(d[k].value)
body = flanged_globe_valve_body(v("ftf"), nps=v("nps"), wall=v("wall"))
bb = body.val().BoundingBox()
ztop = bb.zmax
cols = None
for x in (-35.0, 35.0):
    c = cq.Workplane("XY").workplane(offset=ztop - 3).center(x, 0).circle(v("col_d") / 2).extrude(v("yoke_h") + 3)
    cols = c if cols is None else cols.union(c)
plate = cq.Workplane("XY").workplane(offset=ztop + v("yoke_h")).circle(v("top_d") / 2).extrude(12.0).cut(
    cq.Workplane("XY").workplane(offset=ztop + v("yoke_h") - 1).circle(v("stem_d") / 2 + 4).extrude(14.0))
SHAPE = body.union(cols).union(plate)

part = Part(
    slug="ramen-ti64-ebm-control-valve", sources=S, dims=d,
    name="Ramen Valves Ti-6Al-4V (Grade 5) control valve with a printed body, seawater service (EBM)",
    catalog_id="ramen-ti64-ebm-control-valve",
    material="Ti-6Al-4V",
    process="EBM (electron beam melting) among the processes used",
    grade="D",
    grade_reason="S1 gives only the alloy, the process and the service (seawater); no dimension or photo, so the valve is a generic DN50 flanged globe control valve.",
    plausible=["NPS 2 Class 150 flanged globe body", "two-column yoke and actuator plate", "wall thickness"],
    pins_down=["Grade 5 titanium control valves with printed bodies, EBM, for seawater resistance (S1)"],
    still_guessed=["size, type and flange class", "which parts are printed (body or also bonnet and trim)", "internal flow path"],
    min_wall=6.0, min_hole=40.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.6),
    role="Throttles seawater flow (cooling or ballast service) in a corrosion-resistant titanium body.",
    method="`flanged_globe_valve_body()` from `_lib/marine_shapes.py` at NPS 2 (203 mm face to face, B16.10) with a 6 mm wall, plus a two-column yoke "
           "and an actuator plate. No published dimension; everything is typical of the valve class.",
    section_suggestion="an 11 mm slice through the body wall and one flange (about 80 mm wide at 0.6x) on T3, or the whole body at 0.09x on D40",
    print_note="Print the half-section of the body at 0.09x on D40 for the form, or a flange-and-wall slice at 0.5x on T3 for Ti-6Al-4V wall testing.",
    notes="FT-1's laser powder bed is not EBM; the part is for the form and the thin Ti wall only.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
