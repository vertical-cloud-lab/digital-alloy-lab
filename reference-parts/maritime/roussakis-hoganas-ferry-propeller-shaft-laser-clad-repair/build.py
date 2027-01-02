"""Propeller (tail) shaft of a large Greek passenger ferry, rebuilt by robotic powder laser cladding (Roussakis S.A.
with Hoganas powder, RINA-approved permanent repair, December 2009). Grade B: the shaft is 11.2 m long and 650 mm in
diameter, the damaged length about 2 m, beads about 6 x 2 mm, up to 10 layers, 316L build-up under a 410L top layer,
2 mm machining surplus (S1, from the row's quotes). A representative 3.0 m length around the clad zone is drawn, not
the full 11.2 m. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
import math  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Laser cladding repair of a ferry propeller shaft (ICSOT 2010, Developments in Ship Design and Construction)", "RINA / Roussakis S.A. and Hoganas",
           "2010-11", "https://doi.org/10.3940/rina.icsoti.2010.15", "copyrighted, cited only",
           "shaft 11.2 m x 650 mm; damaged length about 2 m; wear 17 mm on diameter and cracks to 22.5 mm deep; 316L build-up, 410L top layer; beads about 6 mm x 2 mm, up to 10 layers; 2 mm surplus left; about 300 kg deposited; shaft about 26.2 t; ten days"),
    Source("S2", "Edison literature summary, more parts (Asia, offshore, repair)", "Edison Scientific (this repo; edison/more-parts-asia-offshore-repair/answer.md)",
           "2026-12-17", "edison/more-parts-asia-offshore-repair/answer.md", "search summary (this repo)", "table row and paragraph on the ferry shaft"),
]
d = {
    "shaft_od": Dim(650.0, "S1 text: shaft diameter 650 mm", "+-0 (stated)"),
    "shaft_len_full": Dim(11200.0, "S1 text: shaft 11.2 m long (the model shows only a 3 m length)", "+-0 (stated)"),
    "model_len": Dim(3000.0, "our choice: the clad zone with 0.5 m of shaft each side", "n/a"),
    "clad_len": Dim(2000.0, "S1 text: damaged length about 2 m, cladded", "+-200 mm"),
    "clad_t": Dim(10.0, "est.: radial build, 10 layers x 2 mm beads (S1) matches about 300 kg deposited over 2 m (our check: 318 kg)", "+-2 mm"),
    "surplus": Dim(2.0, "S1 text: 2 mm surplus left for final machining", "+-0.5 mm"),
    "bore": Dim(200.0, "est.: central bore that makes 11.2 m x 650 mm come to the stated 26.2 t (solid steel would be 29 t)", "+-60 mm"),
}
v = lambda k: float(d[k].value)
R = v("shaft_od") / 2
Lm, Lc = v("model_len"), v("clad_len")
t, sur = v("clad_t"), v("surplus")
x0 = (Lm - Lc) / 2
base = cq.Workplane("YZ").circle(R).extrude(Lm)
# worn zone turned down to R - (clad_t - surplus), then cladded to R + surplus
turn = cq.Workplane("YZ").workplane(offset=x0).circle(R + 1).circle(R - (t - sur)).extrude(Lc)
clad = cq.Workplane("YZ").workplane(offset=x0).circle(R + sur).circle(R - (t - sur)).extrude(Lc)
body = base.cut(turn).union(clad)
# small 5 mm chamfers on the shaft ends, then the bore
body = body.faces("<X or >X").chamfer(5.0)
body = body.cut(cq.Workplane("YZ").workplane(offset=-1).circle(v("bore") / 2).extrude(Lm + 2))
SHAPE = cq.Workplane("XY").add(body.val())
V_dep = math.pi * ((R + sur) ** 2 - (R - (t - sur)) ** 2) * Lc / 1e6  # dm3

part = Part(
    slug="roussakis-hoganas-ferry-propeller-shaft-laser-clad-repair", sources=S, dims=d,
    name="Propeller shaft of a large ferry, worn bearing and seal journal rebuilt by laser cladding (316L build-up, 410L top layer), 3 m length around the clad zone",
    catalog_id="roussakis-hoganas-ferry-propeller-shaft-laser-clad-repair",
    material="Low-carbon steel",
    process="Powder-fed laser cladding (robot, shaft rotated), 316L then 410L on a Ck45 shaft, machined (2 mm surplus left)",
    grade="B",
    grade_reason="S1 states the shaft's length and diameter, the damaged length, the layer build and the surplus, so the envelope and the clad "
                 "zone are stated; the model shows 3 m of the 11.2 m, and the bore is inferred from the stated mass.",
    plausible=["central bore of 200 mm, from the stated 26.2 t (the text does not describe the shaft's inside)",
               "uniform clad thickness along the 2 m zone (the real wear was uneven)", "no keyway, flange or taper (not described)",
               "Ck45 shaft drawn as Low-carbon steel (7.85 g/cm3)"],
    pins_down=["shaft 650 mm in diameter, 11.2 m long, about 26.2 t (S1)", "about 2 m damaged; wear 17 mm on diameter, cracks to 22.5 mm; 316L build-up under a 410L top layer, beads about 6 x 2 mm, up to 10 layers, 2 mm surplus (S1)",
               "about 300 kg deposited in ten days; RINA approved the repair as permanent (S1)"],
    still_guessed=["the shaft's other features (taper, flange, steps, keyway)", "the bore", "where along the 11.2 m the clad zone sits"],
    min_wall=225.0, min_hole=200.0,
    section_axis="z", section_at=0.0, view=(0.6, -1.0, 0.5),
    role="Tail shaft carrying propeller thrust and torque from the gearbox through the stern tube; the clad zone restores the worn bearing and seal journal (S1).",
    method=f"A repair part: the deposited layer is part of the solid. Representative 3.0 m of the 11.2 m shaft (650 mm diameter) is drawn, with a 2.0 m zone "
           f"(S1) turned down to 634 mm and rebuilt to 654 mm (650 plus the 2 mm machining surplus, S1) : a 10 mm radial layer of 316L and 410L, "
           f"about {V_dep:.0f} dm3 or {V_dep*7.9:.0f} kg, which matches the stated 300 kg. A 200 mm bore makes the full shaft's mass come out "
           f"near the stated 26.2 t. The zone's start and the 5 mm chamfers are our choice.",
    section_suggestion="the shaft is 3 m long and 654 mm across; a full-size 11 mm radial slice through the clad layer (a 20 mm radial strip of 316L over the substrate, 110 x 20 mm) fits T3 and tests the cladding-to-substrate zone",
    print_note="654 mm across and 3 m long: far above FT-1 at any useful scale. A full-size coupon of the clad layer and a few millimeters of the substrate "
               "(up to 110 x 20 x 11 mm) fits T3 and can test 316L over a steel base; the part itself is cladding, not powder bed.",
    notes="Only the 3 m around the clad zone is modeled; the real shaft is 11.2 m, so the model's mass is about a quarter of the stated 26.2 t. "
          "Deposited volume in the model: the 10 mm clad ring, 2 m long. S1's 316L and 410L layers are not separated in the solid.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=1.0, angtol=0.3)
