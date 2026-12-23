"""Tank track wrench (a special tool for removing tank tracks), printed on demand in 17-4PH stainless steel by
wire-laser metal deposition (Meltio) at the European Defence Agency's AM Village, Albacete, March 2026.
Reconstruction for issue 575 from Meltio's photo of the tool held in a bare hand (two views), scaled from the hand.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Point of need manufacturing: Metal Additive Manufacturing in Defense", "Meltio", "2026-05-26",
           "https://meltio3d.com/point-of-need-manufacturing-metal-additive-manufacturing-in-defense/",
           "copyrighted, cited only (photos kept out of the repo)",
           "section 'On-demand tooling: Tank track wrench': 'a specialized tool used to remove tank tracks', "
           "'conventionally manufactured by machining with excessive material waste', 'Print time: 58m 52s in SS "
           "17-4PH'; uncaptioned photo beside that section: the wrench held in a bare hand, two views (octagonal head "
           "with a machined cross bore, a ridged cylindrical stub on one side, a machined shaft with a square drive "
           "end on the other)"),
    Source("S2", "EDA boosts defence capabilities with major 3D printing workshop in Spain", "European Defence Agency",
           "2026-03-18",
           "https://eda.europa.eu/news-and-events/news/2026/03/18/eda-boosts-defence-capabilities-with-major-3d-printing-workshop-in-spain",
           "copyrighted, cited only", "event context: third AM Village, 16-20 March 2026, Albacete-Los Llanos Air Base"),
]
d = {
    "head_af": Dim(70.0, "S1 photo: the head spans about 135 px; the fingers behind it (about 19 mm wide) span about "
                         "32-36 px, and the tool is held nearer the camera than the fingers (est. 0.52 mm/px)",
                   "+-20 %", note="sets the scale; every other length is a ratio read from the same photo"),
    "head_t": Dim(36.0, "S1 right-hand view: the head's side face is about half its width deep (est.)", "+-25 %"),
    "bore": Dim(36.0, "S1, the machined cross bore is about 0.5 of the head width", "+-15 %"),
    "stub_d": Dim(38.0, "S1, the ridged stub is about 0.53 of the head width across", "+-15 %"),
    "stub_l": Dim(42.0, "S1, the stub stands about 0.6 of the head width above it (foreshortened in both views)",
                  "+-25 %"),
    "shaft_d": Dim(30.0, "S1, the machined shaft is about 0.42 of the head width across", "+-15 %"),
    "shaft_l": Dim(52.0, "S1, the round part of the shaft is about 0.75 of the head width long", "+-20 %"),
    "sq": Dim(23.0, "S1, the square drive end is slightly narrower than the shaft (about 0.33 of the head width)",
              "+-20 %"),
    "sq_l": Dim(26.0, "S1, the square drive is about 0.37 of the head width long", "+-25 %"),
}
v = lambda k: float(d[k].value)
af, ht = v("head_af"), v("head_t")
# z is the tool axis (stub up, drive down); the cross bore runs along y, through the head's thickness
octo = cq.Workplane("XZ").polygon(8, af / math.cos(math.pi / 8)).extrude(ht / 2, both=True)
octo = octo.rotate((0, 0, 0), (0, 1, 0), 22.5)  # flats on top and bottom, as in S1
body = octo
stub = cq.Workplane("XY").workplane(offset=af / 2 - 3).circle(v("stub_d") / 2).extrude(v("stub_l") + 3)
shaft = cq.Workplane("XY").workplane(offset=-af / 2 + 3).circle(v("shaft_d") / 2).extrude(-(v("shaft_l") + 3))
z_sq = -af / 2 - v("shaft_l")
sq = cq.Workplane("XY").workplane(offset=z_sq + 1).rect(v("sq"), v("sq")).extrude(-(v("sq_l") + 1))
body = body.union(stub).union(shaft).union(sq)
body = body.cut(cq.Workplane("XZ").circle(v("bore") / 2).extrude(ht, both=True))
try:
    body = body.faces(">Z").edges().chamfer(1.5)
except Exception:
    pass
try:
    body = body.faces("<Z").edges().chamfer(1.5)
except Exception:
    pass

part = Part(
    slug="meltio-eda-am-village-tank-track-wrench-17-4ph",
    name="Tank track wrench, wire-laser DED printed in 17-4PH at the EDA AM Village 2026",
    catalog_id="meltio-eda-am-village-tank-track-wrench-17-4ph", material="17-4PH",
    process="Wire-laser DED (Meltio), shaft, drive and bore machined",
    grade="C",
    grade_reason="shape and proportions read from Meltio's photo of the tool held in a bare hand (S1, two views), "
                 "scaled from the fingers (about 19 mm wide) behind it; the tool is nearer the camera than the "
                 "fingers, so the scale is uncertain (+-20 %). No dimension or mass is published.",
    sources=S, dims=d,
    plausible=["a regular octagon head (S1's head is close to regular)", "the head thickness (only the oblique view "
               "shows it)", "the stub drawn as a plain cylinder (S1 shows fine ridges: as-deposited layers or a "
               "thread)", "end chamfers"],
    pins_down=["the topology: octagonal head with a machined cross bore, a stub on one side and a machined shaft "
               "with a square drive end on the other (S1)", "17-4PH, printed in 58 min 52 s on demand at the AM "
               "Village (S1)"],
    still_guessed=["absolute size (hand scale)", "the square drive size, which must match the track hardware",
                   "whether the shaft is printed or a bar-stock insert the head was printed onto"],
    min_wall=(af - v("bore")) / 2, min_hole=v("bore"), section_axis="y", view=(1.2, -1.0, 0.6),
    role="Special maintenance tool used to remove the tracks of a tank (S1). At the EDA AM Village a Meltio team "
         "printed it on demand from its digital file in under an hour, as a substitute for a machined tool that "
         "wears and needs frequent replacement. The square end presumably engages the track or track-adjuster "
         "hardware, and a bar through the cross bore gives leverage (our reading).",
    method="""
1. S1's photo (two views in a bare hand) gives the topology and the ratios to the head width: cross bore 0.5,
   stub 0.53 across and 0.6 tall, shaft 0.42 across and 0.75 long, square drive 0.33 across and 0.37 long.
2. The head width (70 mm) comes from the fingers behind the tool (about 19 mm each), allowing for the tool being
   nearer the camera than the hand.
3. The head is an octagon with flats on top and bottom; the bore runs through its thickness.
""",
    section_suggestion="the head with its cross bore: an 11 mm slice through the bore axis, about 70 x 36 mm, on T3",
    print_note="""
At about 70 x 36 x 190 mm the whole wrench needs about 0.25x to lie flat on the T3 plate within the 11 mm build
height, or print the head alone at full size as an 11 mm slice across the bore (about 70 x 36 mm). 17-4PH is
printable by LPBF as is.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.04, angtol=0.2)
