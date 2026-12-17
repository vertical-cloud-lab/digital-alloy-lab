"""Cooling water pipe connector for a Kawasaki-built engine on an MMA Offshore vessel (Wilhelmsen's printed spare, delivered by drone
in 2021). Grade D: the sources show a photo (not read for dimensions) and give no size or material; drawn as a short flanged
two-way connector with a stepped bore at DN50 size. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import flange  # noqa: E402

S = [
    Source("S1", "Kawasaki's 3D printed spare part flown to ship via drone", "3DPrint.com", "2021-04-27",
           "https://3dprint.com/281008/kawasakis-3d-printed-spare-part-flown-to-ship-via-drone/", "copyrighted, cited only",
           "photo 'The 3D printed cooling water pipe connector' (credit Wilhelmsen); no dimensions"),
    Source("S2", "Wilhelmsen: 3D printing, a stronger and more resilient supply chain for spare parts", "Wilhelmsen", "n.d.",
           "https://www.wilhelmsen.com/marine-products/digital-ventures-mp/3d-printing-Offering-A-Stronger-and-More-Resilient-Supply-Chain-for-Spare-Parts/",
           "copyrighted, cited only", "photo captioned '3D Printed Cooling Water Pipe Connector'"),
    Source("S3", "Wilhelmsen, On-demand manufacturing of spare parts (NAMC 2023 slides)", "Wilhelmsen / SINTEF", "2023",
           "https://www.sintef.no/contentassets/2b8ec8146d3c4de2a6b0ad8143aa6444/namc-2023---wilhelmsen---on-demand-manufacturing-of-spare-parts.pdf",
           "copyrighted, cited only", "slide 3: obsolete legacy part with a 135-day lead time"),
]
d = {
    "L": Dim(110.0, "est.: a connector between two engine cooling-water pipes; no size published", "+-40 %"),
    "pipe_od": Dim(60.3, "est.: DN50 pipe (ASME B36.10, 2 in), a usual cooling-water line on a medium-speed engine", "+-30 %"),
    "bore": Dim(46.0, "est.: pipe OD less two 7 mm walls", "+-30 %"),
    "fl_od": Dim(125.0, "est.: DN50 PN10 flange OD per EN 1092-1 (165 mm) reduced to a compact 125 mm connector flange", "+-30 %"),
    "fl_t": Dim(14.0, "est.: flange thickness", "+-30 %"),
    "bc": Dim(95.0, "est.: bolt circle for the 125 mm flange", "+-20 %"),
    "bolt": Dim(13.5, "est.: four M12 clearance holes", "+-10 %"),
    "body_od": Dim(70.0, "est.: connector body OD with a 12 mm wall", "+-30 %"),
    "mid_od": Dim(90.0, "est.: a raised central bead (sensor or drain boss, assumed)", "+-30 %"),
}
v = lambda k: float(d[k].value)
L, t = v("L"), v("fl_t")
body = cq.Workplane("YZ").workplane(offset=-L / 2).circle(v("body_od") / 2).extrude(L)
bead = cq.Workplane("YZ").workplane(offset=-12).circle(v("mid_od") / 2).extrude(24)
boss = cq.Workplane("XY").circle(14).extrude(v("mid_od") / 2 + 10)
def xfl(x_face, sign):
    f = flange(v("fl_od"), v("bore"), t, v("bc"), 4, v("bolt")).rotate((0, 0, 0), (0, 1, 0), 90 if sign > 0 else -90)
    return f.translate((x_face - sign * t, 0, 0))
s = body.union(bead).union(boss).union(xfl(L / 2, 1)).union(xfl(-L / 2, -1))
s = s.cut(cq.Workplane("YZ").workplane(offset=-L / 2 - 1).circle(v("bore") / 2).extrude(L + 2))
s = s.cut(cq.Workplane("XY").circle(5).extrude(v("mid_od") / 2 + 12))
SHAPE = s

part = Part(
    slug="wilhelmsen-kawasaki-mma-monarch-cooling-water-pipe-connector", sources=S, dims=d,
    name="Cooling water pipe connector, Kawasaki engine on an MMA Offshore vessel (Wilhelmsen printed spare)",
    catalog_id="wilhelmsen-kawasaki-mma-monarch-cooling-water-pipe-connector",
    material="Bronze (C90300)",
    process="AM (process not stated)",
    grade="D",
    grade_reason="the sources show a photo of the connector but give no dimension, process or material; the form is a typical short flanged "
                 "cooling-water connector at DN50 size.",
    plausible=["flanged two-way connector, DN50 class", "a central bead with a small port", "bronze as the alloy (not stated; the row notes the part may not be metal)"],
    pins_down=["a printed cooling water pipe connector, a legacy part with a 135-day lead time, delivered by drone to a vessel in 2021 (S1, S3)"],
    still_guessed=["all dimensions", "material and process", "flange or threaded ends"],
    min_wall=5.0, min_hole=10.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.7),
    role="Joins two sections of the engine's cooling-water piping; an obsolete part replaced by a printed one (S1, S3).",
    method="Plain CadQuery: a 70 mm tube along X with a 125 mm four-bolt flange at each end (`flange()` from `_lib`), a central bead and a "
           "10 mm port, 46 mm bore. No dimension is published and the photos were not scaled; the part is drawn at DN50 size.",
    section_suggestion="the whole connector at 0.3x fits D40 (36 mm long), or a full-size 11 mm slice through one flange and the pipe wall on T3",
    print_note="Full size (110 x 125 x 80 mm) is too wide for T3 and too tall for D40. Print at 0.35x on D40 for the form, or an 11 mm flange slice on T3.",
    notes="The row flags that the material is not stated and may not be metal; the model assumes bronze for the density only.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
