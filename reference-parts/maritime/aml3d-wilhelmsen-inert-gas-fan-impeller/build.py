"""Inert gas (IG) blower fan impeller in marine-grade stainless steel, wire-arc printed by AML3D (WAM) for
Wilhelmsen and thyssenkrupp (ordered January 2021), shown as printed: twelve backward-curved vanes deposited on a
back disc with a central boss. Grade D: no dimension is published; the vane count, curvature, boss and proportions
come from Wilhelmsen's photo, and the size (560 mm) is scaled from the printed vane wall taken as one WAAM bead wide.
Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D Printing: Offering A Stronger and More Resilient Supply Chain for Spare Parts", "Wilhelmsen", "2021-04-22",
           "https://www.wilhelmsen.com/marine-products/digital-ventures-mp/3d-printing-Offering-A-Stronger-and-More-Resilient-Supply-Chain-for-Spare-Parts/",
           "copyrighted, cited only",
           "photo captioned 'Inert Gas Fan Impeller Manufactured by AML3D': the as-printed impeller on a positioner (vane count, "
           "curvature, boss, disc and vane proportions)"),
    Source("S2", "AML3D to additively manufacture marine-grade steel impeller for thyssenkrupp and Wilhelmsen", "Metal AM magazine",
           "2021-01-13", "https://www.metal-am.com/aml3d-to-additively-manufacture-marine-grade-steel-impeller-for-thyssenkrupp-and-wilhelmsen/",
           "copyrighted, cited only", "the order: a marine-grade stainless steel impeller made with AML3D's WAM process"),
    Source("S3", "On-demand manufacturing of spare parts (NAMC 2023)", "Wilhelmsen (slides hosted by SINTEF)", "2023",
           "https://www.sintef.no/contentassets/2b8ec8146d3c4de2a6b0ad8143aa6444/namc-2023---wilhelmsen---on-demand-manufacturing-of-spare-parts.pdf",
           "copyrighted, cited only", "IG fan impeller as a made-to-order part with a 6-8 week lead time"),
]
d = {
    "D2": Dim(560.0, "est.: S1 photo, disc about 615 px across; a vane wall about 12 px thick taken as one WAAM bead (about 11 mm), "
                     "so about 0.9 mm/px", "+-25 %"),
    "Z": Dim(12, "S1 photo (about twelve vanes)", "+-1", unit="vanes"),
    "back_t": Dim(20.0, "S1 photo: disc edge about 1.7 vane thicknesses", "+-6 mm"),
    "vane_t": Dim(11.0, "est.: one WAAM bead wide (the scale reference)", "+-3 mm"),
    "vane_h": Dim(32.0, "S1 photo: vanes stand about 2.5-3 wall thicknesses above the disc", "+-10 mm"),
    "r1": Dim(84.0, "S1 photo: the long vanes start about 0.3 R2 from the axis", "+-20 mm"),
    "wrap": Dim(65.0, "S1 photo: each vane turns about 60-70 deg from its inner end to the rim (backward-curved)", "+-15", unit="deg"),
    "boss_d": Dim(85.0, "S1 photo: raised boss about 0.15 D2 across", "+-15 mm"),
    "boss_h": Dim(12.0, "S1 photo: low boss", "+-5 mm"),
    "bore_d": Dim(55.0, "S1 photo: bore about 0.1 D2", "+-12 mm"),
}
v = lambda k: float(d[k].value)
R2, bt, vt, vh = v("D2") / 2, v("back_t"), v("vane_t"), v("vane_h")
disc = cq.Workplane("XY").circle(R2).extrude(bt)
boss = cq.Workplane("XY").workplane(offset=bt).circle(v("boss_d") / 2).extrude(v("boss_h"))
body = disc.union(boss)
n = 11
for k in range(int(v("Z"))):
    a0 = 2 * math.pi * k / int(v("Z"))
    c = []
    for i in range(n):
        f = i / (n - 1)
        r = v("r1") + (R2 - 6.0 - v("r1")) * f
        a = a0 + math.radians(v("wrap")) * f ** 0.8
        c.append((r * math.cos(a), r * math.sin(a)))
    left, right = [], []
    for i, (x, y) in enumerate(c):
        x0, y0 = c[max(i - 1, 0)]
        x1, y1 = c[min(i + 1, n - 1)]
        L = math.hypot(x1 - x0, y1 - y0) or 1.0
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        left.append((x + nx * vt / 2, y + ny * vt / 2))
        right.append((x - nx * vt / 2, y - ny * vt / 2))
    vane = cq.Workplane("XY").workplane(offset=bt - 0.5).polyline(left + right[::-1]).close().extrude(vh + 0.5)
    body = body.union(vane)
SHAPE = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("bore_d") / 2).extrude(bt + v("boss_h") + 2))

part = Part(
    slug="aml3d-wilhelmsen-inert-gas-fan-impeller", sources=S, dims=d,
    name="Inert gas blower fan impeller, wire-arc printed in marine-grade stainless steel (AML3D for Wilhelmsen and thyssenkrupp)",
    catalog_id="aml3d-wilhelmsen-inert-gas-fan-impeller",
    material="316L",
    process="WAAM (AML3D WAM): vanes deposited on a back disc, as printed (machining and any front shroud not shown)",
    grade="D",
    grade_reason="no dimension is published; vane count, curvature, boss and proportions come from S1's photo, and the 560 mm size "
                 "is scaled from a printed vane wall assumed to be one WAAM bead wide.",
    plausible=["diameter 560 mm (scales every length)", "316L as the 'marine-grade stainless steel' (S2 gives no grade)",
               "all twelve vanes the same length (the photo may show splitter vanes)", "open impeller as photographed; a front shroud may be added later"],
    pins_down=["about twelve backward-curved printed vanes on a flat back disc with a low central boss and bore (S1 photo)",
               "marine-grade stainless steel, AML3D WAM process, ordered January 2021 by thyssenkrupp and Wilhelmsen (S2)"],
    still_guessed=["diameter", "vane height and inner radius", "final machined shape"],
    min_wall=11.0, min_hole=55.0,
    section_axis="y", section_at=0.0, view=(1.0, -0.9, 1.1),
    role="Fan impeller of the inert gas blower on a tanker, which pushes scrubbed flue gas into the cargo tanks to keep them below "
         "the flammable oxygen level; a made-to-order spare with a 6-8 week lead time (S3).",
    method="A flat back disc with a raised boss, and twelve vanes extruded from backward-curved centerlines (radius from 0.3 R2 to "
           "the rim, turning 65 deg) offset by half the wall on each side. In S1's photo the disc spans about 615 px and its edge "
           "is about 1.7 vane walls thick; vanes stand about 2.5-3 walls high and the boss is about 0.15 of the disc. Taking the "
           "vane wall (about 12 px) as one WAAM bead of about 11 mm gives about 0.9 mm/px and a 560 mm disc. The model shows "
           "the part as photographed, before machining.",
    section_suggestion="a full-size 108 x 47 x 11 mm slab of the disc edge with one vane root (vane cut to 11 mm) fits T3; or the whole impeller at 0.08x on T3",
    print_note="At about 0.56 m across the impeller fits FT-1 only at about 0.08x. The useful full-size piece is a T3 slab of the back "
               "disc with a vane root, testing the vane-to-disc joint where a fabricated impeller's weld would crack.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.2, angtol=0.2)
