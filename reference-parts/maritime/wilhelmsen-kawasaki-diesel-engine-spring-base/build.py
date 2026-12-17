"""Spring base for diesel engines (Kawasaki Heavy Industries, Wilhelmsen printed spare; LPBF Ti-6Al-4V, 65 x 35 mm). Grade D (stated envelope, plausible shape):
S1 states the size and material; the round form with a spring seat is drawn as a typical valve-spring base. Issue 574.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402,F401
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Wilhelmsen, On-demand manufacturing of spare parts (NAMC 2023 slides)", "Wilhelmsen / SINTEF", "2023",
           "https://www.sintef.no/contentassets/2b8ec8146d3c4de2a6b0ad8143aa6444/namc-2023---wilhelmsen---on-demand-manufacturing-of-spare-parts.pdf",
           "copyrighted, cited only", "slide 8: spring base for diesel engines, Kawasaki, LPBF, Ti64, 65 x 35 mm"),
]
d = {
    "D": Dim(65.0, "S1 slide 8 (stated): 65 x 35 mm; read as the diameter (a round seat is assumed)", "stated"),
    "H": Dim(35.0, "S1 slide 8 (stated)", "stated"),
    "base_t": Dim(8.0, "est.: base flange thickness", "+-30 %"),
    "pocket_d": Dim(46.0, "est.: spring seat pocket, for a spring about 44 mm OD", "+-30 %"),
    "pocket_h": Dim(22.0, "est.: pocket depth", "+-30 %"),
    "hole_d": Dim(18.0, "est.: central through hole for the valve stem or rod", "+-30 %"),
    "stem_od": Dim(40.0, "est.: waist (outer diameter of the tapered body above the base flange)", "+-30 %"),
}
v = lambda k: float(d[k].value)
D, H, bt = v("D"), v("H"), v("base_t")
flange = cq.Workplane("XY").circle(D / 2).extrude(bt).edges().chamfer(1.0)
waist = cq.Workplane("XY").workplane(offset=bt - 0.5).circle(D * 0.42).workplane(offset=H - bt + 0.5).circle(v("pocket_d") / 2 + 4).loft()
s = flange.union(waist)
s = s.cut(cq.Workplane("XY").workplane(offset=H - v("pocket_h")).circle(v("pocket_d") / 2).extrude(v("pocket_h") + 1))
s = s.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("hole_d") / 2).extrude(H + 2))
SHAPE = s

part = Part(
    slug="wilhelmsen-kawasaki-diesel-engine-spring-base", sources=S, dims=d,
    name="Spring base for Kawasaki diesel engines (Wilhelmsen printed spare, Ti-6Al-4V)",
    catalog_id="wilhelmsen-kawasaki-diesel-engine-spring-base",
    material="Ti-6Al-4V",
    process="LPBF",
    grade="D",
    grade_reason='only the envelope is stated (S1: 65 x 35 mm, Ti64, LPBF); the round form with a spring pocket, a tapered body and a base flange is a typical part of its class, not read from a photo or drawing, so grade D under the aerospace rules (a stated envelope and a plausible shape).',
    plausible=["65 mm as the diameter and 35 mm as the height", "a base flange, tapered body, 46 mm spring pocket and 18 mm center hole"],
    pins_down=["65 x 35 mm, LPBF, Ti64, spring base for Kawasaki diesel engines (S1)"],
    still_guessed=["shape (round seat assumed)", "pocket and hole sizes"],
    min_wall=4.0, min_hole=18.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.8),
    role="Seat for the spring of a diesel engine valve or governor spring; a spare printed in titanium on demand (S1).",
    method="A 65 mm base flange (8 mm), a lofted body to a 35 mm height, a 46 mm spring pocket and an 18 mm through hole, plain CadQuery.",
    section_suggestion="the whole part at 0.42x fits D40; a full-size 11 mm slice of the base flange and waist (65 mm wide) fits T3",
    print_note="At full size 65 mm wide and 35 mm tall, it fits neither D40 (39.8 x 15) nor T3's 11 mm height. Print at 0.42x on D40 (27 x 15 mm), or the bottom 11 mm "
               "(flange and waist) on T3 at full size.",
    notes="The 65 x 35 mm reading as diameter and height is the catalog row's estimate.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.02, angtol=0.1)
