"""The Navy's first additively manufactured copper-nickel ship service ball valves by wire arc AM (Maritime Industrial Base
program, reported October 2025). Grade D: no photo, size or maker is published, so this is a typical 2 in flanged
two-piece ball valve body in copper-nickel. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import ASME_B16_5_CL150, _x_flange  # noqa: E402

S = [
    Source("S1", "Navy's MIB Program celebrates year of focused effort to strengthen maritime industrial capability and capacity", "Maritime Industrial Base Program via DVIDS", "2025-10-02",
           "https://www.dvidshub.net/news/549872/navys-mib-program-celebrates-year-focused-effort-strengthen-maritime-industrial-capability-and-capacity",
           "US-gov public domain", "'the Navy's first additively manufactured copper-nickel ship service ball valves using Wire Arc technology'; text only"),
    Source("S2", "ASME B16.5 Class 150 flange table (standard table, as coded in _lib/marine_shapes.py)", "ASME", "n/a",
           "https://www.asme.org/codes-standards/find-codes-standards/b16-5-pipe-flanges-flanged-fittings-nps-1-2-through-nps-24-metric-inch-standard",
           "copyrighted, cited only", "NPS 2 flange dimensions"),
]
fl = ASME_B16_5_CL150[2.0]
d = {
    "ftf": Dim(178.0, "est.: ASME B16.10 face-to-face of a 2 in flanged ball valve is about 178 mm (7 in)", "+-10 mm"),
    "flange_od": Dim(fl[0], "S2 ASME B16.5 Cl 150, NPS 2 (est. class size)", "typical"),
    "flange_t": Dim(fl[1], "S2 ASME B16.5 Cl 150, NPS 2", "typical"),
    "bc": Dim(fl[2], "S2 ASME B16.5 Cl 150, NPS 2", "typical"),
    "n_bolts": Dim(fl[3], "S2", "exact for the standard (the flange class is assumed)", unit="-"),
    "hole": Dim(fl[4], "S2", "typical"),
    "bore": Dim(38.0, "est.: standard-port bore of a 2 in ball valve", "+-4 mm"),
    "body_d": Dim(88.0, "est.: barrel around the ball", "+-8 mm"),
    "wall": Dim(7.0, "est.: cast-equivalent copper-nickel wall", "+-2 mm"),
    "ball_d": Dim(58.0, "est.: ball chamber", "+-5 mm"),
    "neck_d": Dim(38.0, "est.: stem neck OD", "+-5 mm"),
    "neck_h": Dim(70.0, "est.: stem neck above the barrel axis", "+-8 mm"),
    "stem_hole": Dim(14.0, "est.: stem bore", "+-2 mm"),
}
v = lambda k: float(d[k].value)
L, ft = v("ftf"), v("flange_t")
body = cq.Workplane("YZ").workplane(offset=-L / 2 + ft).circle(v("body_d") / 2).extrude(L - 2 * ft)
body = body.union(cq.Workplane("XY").circle(v("neck_d") / 2).extrude(v("neck_h")))
body = body.union(cq.Workplane("XY").workplane(offset=v("neck_h") - 5).rect(60, 22).extrude(5))  # stop plate for the lever
for sgn in (1, -1):
    body = body.union(_x_flange(sgn * L / 2, sgn, v("flange_od"), v("bore"), ft, v("bc"), int(v("n_bolts")), v("hole")))
body = body.cut(cq.Workplane("YZ").workplane(offset=-L / 2 - 1).circle(v("bore") / 2).extrude(L + 2))
body = body.cut(cq.Workplane("XY").sphere(v("ball_d") / 2))
body = body.cut(cq.Workplane("XY").circle(v("stem_hole") / 2).extrude(v("neck_h") + 1))
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="navy-cuni-ship-service-ball-valve-waam", sources=S, dims=d,
    name="Copper-nickel ship service ball valve body (wire arc AM, Maritime Industrial Base): typical NPS 2 flanged ball valve",
    catalog_id="navy-cuni-ship-service-ball-valve-waam",
    material="CuNi 90/10 (C70600)",
    process="Wire arc additive manufacturing (S1)",
    grade="D",
    grade_reason="S1 names the part type, the alloy family and the process only; the body is a typical 2 in flanged ball valve "
                 "(B16.10 length, B16.5 flanges), with its internals simplified to the ball chamber and stem bore.",
    plausible=["NPS 2 Class 150 flanges, 178 mm face to face", "barrel body, round stem neck and lever stop", "ball chamber and stem bore, no trim (ball, seats, stem and lever are separate parts)",
               "90/10 copper-nickel (S1: 'copper-nickel')"],
    pins_down=["a copper-nickel ball valve for ship service piping, made by wire arc AM, the Navy's first (S1)"],
    still_guessed=["valve size and end connections", "body style (one, two or three piece)", "alloy grade", "every dimension"],
    min_wall=7.0, min_hole=14.0,
    section_axis="y", section_at=0.4, view=(1, -1, 0.8),
    role="Ball valve body for ship service (seawater and utility) piping aboard Navy ships (S1).",
    method="Nothing about the shape is published. A typical flanged two-end ball valve body stands in: a cylindrical barrel with a "
           "spherical ball chamber, a stem neck with a lever stop plate and Class 150 NPS 2 flanges.",
    section_suggestion="the whole body (152 x 152 x 130 mm) does not fit T3; a full-size 100 x 45 mm half-section through the ball chamber wall, neck and one flange, 11 mm thick, fits T3",
    print_note="178 x 152 x 90 mm: too large for FT-1 at full size; it fits D40 only at about 0.1x. Print a full-size 11 mm "
               "slice through the barrel and neck (7 mm wall, 14 mm stem bore).",
    notes="Maker, ship and size not named. A placeholder until a photo or drawing appears.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.2, angtol=0.3)
