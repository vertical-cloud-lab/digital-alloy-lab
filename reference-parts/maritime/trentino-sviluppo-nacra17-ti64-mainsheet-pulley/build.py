"""Mainsail pulley system printed in grade 23 titanium (Ti-6Al-4V ELI) by Trentino Sviluppo for Italy's Nacra 17 crew, who
won the mixed multihull gold at Paris 2024. Grade D: Materialise's case study gives the alloy, process and the savings (about
60 % less volume and almost 50 % less mass than the original) but no size, so this is a typical small-boat mainsheet block:
a twin-cheek housing for a sheave with a head for its shackle. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "AM automation software helps sailing team win gold at the Paris Olympics (case study)", "Materialise", "2024",
           "https://www.materialise.com/en/inspiration/cases/am-automation-software-paris-olympics-sailing-gold-medal", "copyrighted, cited only",
           "a custom pulley system connected to the Nacra 17's mainsail, printed by Trentino Sviluppo in grade 23 titanium by metal "
           "powder bed fusion (Materialise Magics and e-Stage for Metal+ supports); about 60 % less volume and almost 50 % less weight "
           "than the original, lowering the center of gravity; the crew competed at Paris 2024 with the boat and its AM parts"),
]
d = {
    "sheave_d": Dim(45.0, "est.: sheave of a dinghy mainsheet block", "+-12 mm"),
    "sheave_w": Dim(12.0, "est.: sheave width", "+-3 mm"),
    "cheek_t": Dim(2.5, "est.: thin titanium cheeks", "+-1 mm"),
    "head_l": Dim(28.0, "est.: head with the shackle hole", "+-8 mm"),
    "head_hole": Dim(6.5, "est.: shackle pin hole", "+-1.5 mm"),
    "axle_d": Dim(6.0, "est.: sheave axle", "+-1.5 mm"),
    "becket_hole": Dim(5.0, "est.: becket at the bottom for the line's end", "+-1.5 mm"),
}
v = lambda k: float(d[k].value)
Rs, sw, ct = v("sheave_d") / 2, v("sheave_w"), v("cheek_t")
R = Rs + 5.0
hl = v("head_l")
gap = sw + 1.0
body = None
for sy in (-1, 1):
    y = sy * (gap / 2 + ct / 2)
    cheek = (cq.Workplane("XZ").workplane(offset=-y - ct / 2)
             .moveTo(-R, 0).threePointArc((0, -R), (R, 0)).lineTo(8.0, R + hl).lineTo(-8.0, R + hl).close().extrude(ct))
    for a in (210.0, 270.0, 330.0):  # three lightening holes in each cheek around the axle
        xa, za = 16.0 * math.cos(math.radians(a)), 16.0 * math.sin(math.radians(a))
        cheek = cheek.cut(cq.Solid.makeCylinder(3.0, ct + 2, cq.Vector(xa, y - ct / 2 - 1, za), cq.Vector(0, 1, 0)))
    body = cheek if body is None else body.union(cheek)
# head joining the cheeks above the sheave, with the shackle hole; becket below
head = cq.Workplane("XY").box(16.0, gap + 2 * ct, hl - 4.0, centered=(True, True, False)).translate((0, 0, R + 4.0))
becket = cq.Workplane("XY").box(10.0, gap + 2 * ct, 6.0).translate((0, 0, -R + 1.0))
body = body.union(head).union(becket)
body = body.cut(cq.Solid.makeCylinder(v("head_hole") / 2, 20.0, cq.Vector(-10.0, 0, R + hl - 9.0), cq.Vector(1, 0, 0)))
body = body.cut(cq.Solid.makeCylinder(v("axle_d") / 2, gap + 2 * ct + 4, cq.Vector(0, -(gap / 2 + ct + 2), 0), cq.Vector(0, 1, 0)))
body = body.cut(cq.Solid.makeCylinder(v("becket_hole") / 2, 20.0, cq.Vector(-10.0, 0, -R + 1.0), cq.Vector(1, 0, 0)))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="trentino-sviluppo-nacra17-ti64-mainsheet-pulley", sources=S, dims=d,
    name="Mainsail pulley (mainsheet block), Italy's Nacra 17 at Paris 2024: grade 23 titanium by PBF (typical dinghy block, size est.)",
    catalog_id="trentino-sviluppo-nacra17-ti64-mainsheet-pulley",
    material="Ti-6Al-4V",
    process="Metal powder bed fusion (Trentino Sviluppo), grade 23 titanium (Ti-6Al-4V ELI); supports generated automatically (S1)",
    grade="D",
    grade_reason="S1 gives the alloy, process and savings (about 60 % less volume, almost 50 % less mass) but no dimension or scaled photo; "
                 "the form is a typical dinghy mainsheet block.",
    plausible=["a 45 mm sheave between 2.5 mm cheeks with three 6 mm lightening holes each", "a head with a shackle hole and a becket"],
    pins_down=["a pulley system on the Nacra 17's mainsail, printed in grade 23 titanium by PBF, about 60 % smaller and almost 50 % "
               "lighter than the original, raced at Paris 2024 (S1)"],
    still_guessed=["every dimension and the form", "how many sheaves the system has"],
    min_wall=2.5, min_hole=5.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.6),
    role="Block on the mainsheet, the line that trims the mainsail; the smaller, lighter block lowers the boat's center of gravity (S1).",
    method="Only the alloy, process and savings are published. Two thin cheeks with lightening holes hold a sheave on its axle, joined by "
           "a head with a shackle hole and a becket below.",
    section_suggestion="none cut: a guessed shape (grade D); the whole block fits T3 at 0.61x",
    print_note="55 x 18 x 85 mm: the whole block fits T3 at 0.61x, lying on a cheek. A guessed shape (grade D), so no print piece is cut until better geometry turns up.",
    notes="The Nacra 17 is a foiling catamaran raced in the Olympics' mixed multihull event. The crew won gold at Paris 2024 (S1).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
