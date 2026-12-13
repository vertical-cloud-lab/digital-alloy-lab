"""Safran Aero Boosters LEAP lubrication unit casing: one-piece LPBF aluminum, EASA and FAA certified in June 2019,
printed by AGS Fusion. Envelope reconstruction for issue 430 (grade D): no dimension is published; drawn as a compact
multi-bore pump casing with integral oil galleries, a mounting pad and ports.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Safran obtains certification for LEAP engine lubrication unit made using additive manufacturing", "Safran",
           "2019-06-17",
           "https://www.safran-group.com/pressroom/safran-obtains-certification-leapr-engine-lubrication-unit-made-using-additive-manufacturing-2019-06-17",
           "copyrighted, cited only", "printed aluminum casing, same alloy and interfaces as the casting, AGS Fusion, 14 test parts "
           "(page refused the runner; via search summary)"),
    Source("S2", "AMAA 2026: Safran scales additive manufacturing across flight-critical engine parts", "3D Printing Industry",
           "2026-07-07",
           "https://3dprintingindustry.com/news/amaa-2026-safran-scales-additive-manufacturing-across-flight-critical-engine-parts-252495/",
           "copyrighted, cited only", "aluminum L-PBF class B part"),
]
d = {
    "length": Dim(260.0, "est.: casing length holding several pump stages in line", "+-80 mm"),
    "width": Dim(110.0, "est.", "+-40 mm"),
    "height": Dim(120.0, "est.", "+-40 mm"),
    "bore": Dim(56.0, "est.: pump-stage bores (three, through)", "+-15 mm"),
    "gallery": Dim(9.0, "est.: integral oil galleries", "+-3 mm"),
    "port": Dim(16.0, "est.: oil port bores on bosses", "+-5 mm"),
    "filter_dia": Dim(70.0, "est.: filter housing boss", "+-20 mm"),
    "wall": Dim(4.0, "est.: minimum casing wall around bores and galleries", "+-1.5 mm"),
    "pad_bolt": Dim(8.5, "est.: M8 clearance holes in the gearbox mounting pad", "+-1 mm"),
}
Lx, W, H = d["length"].value, d["width"].value, d["height"].value
rb, rg, rp = d["bore"].value / 2, d["gallery"].value / 2, d["port"].value / 2
body = cq.Workplane("XY").box(Lx, W, H).edges("|X").fillet(18.0)
# mounting pad on the -Z face
pad = cq.Workplane("XY").box(Lx + 40, W + 20, 12).translate((0, 0, -H / 2 - 6 + 1))
body = body.union(pad)
# filter housing boss on +Y side
filt = cq.Workplane("XZ").circle(d["filter_dia"].value / 2).extrude(-40).translate((Lx / 4, W / 2 - 2, 10))
body = body.union(filt)
# port bosses on top
for x in (-Lx / 3, 0.0, Lx / 3):
    body = body.union(cq.Workplane("XY").circle(rp + 6).extrude(18).translate((x, -W / 6, H / 2 - 2)))
# cuts: three pump bores along X axis direction? (axial through the width, along Y)
tools = []
for x in (-Lx / 3, 0.0, Lx / 3):
    tools.append(cq.Workplane("XZ").circle(rb).extrude(-(W + 4)).translate((x, -W / 2 - 2, -8)))
    tools.append(cq.Workplane("XY").circle(rp).extrude(H / 2 + 30).translate((x, -W / 6, 0)))  # port into the gallery level
# main gallery along X joining the stages, and a branch to the filter
tools.append(cq.Workplane("YZ").circle(rg).extrude(Lx - 30).translate((-Lx / 2 + 15, -W / 6, 30)))
tools.append(cq.Workplane("XZ").circle(rg).extrude(-(W / 2 + 30)).translate((Lx / 4, -W / 6, 30)))
tools.append(cq.Workplane("XZ").circle(d["filter_dia"].value / 2 - 6).extrude(-36).translate((Lx / 4, W / 2 + 4, 10)))
tool = tools[0]
for t in tools[1:]:
    tool = tool.union(t)
body = body.cut(tool)
pts = [(sx * (Lx / 2 + 10), sy * (W / 2 + 2)) for sx in (-1, 1) for sy in (-1, 1)] + [(0.0, W / 2 + 2), (0.0, -W / 2 - 2)]
body = body.cut(cq.Workplane("XY").pushPoints(pts).circle(d["pad_bolt"].value / 2).extrude(14).translate((0, 0, -H / 2 - 12)))

part = Part(
    slug="safran-leap-lubrication-unit-am-casing",
    name="Safran Aero Boosters LEAP lubrication unit casing (one-piece LPBF aluminum; EASA/FAA certified 2019)",
    catalog_id="safran-leap-lubrication-unit-am-casing",
    material="AlSi10Mg",
    process="LPBF",
    grade="D",
    grade_reason="the sources give the part, process, alloy family and certification but no dimension or drawing; the "
                 "casing layout and size are estimates.",
    sources=S,
    dims=d,
    plausible=["the whole layout: three pump-stage bores, an oil gallery joining them, three top ports, a filter boss and a "
               "gearbox mounting pad", "every dimension", "AlSi10Mg: S1 says the same aluminum alloy as the casting it replaced"],
    pins_down=["a one-piece printed aluminum casing for the LEAP lubrication unit, certified by EASA and FAA in 2019 (S1)",
               "class B criticality, alternative to casting (S2)"],
    still_guessed=["all geometry", "the internal gallery routing"],
    min_wall=d["wall"].value, min_hole=d["gallery"].value,
    section_axis="y", section_at=-110.0 / 6, view=(1.0, -1.0, 0.7),
    role="The casing of the LEAP engine's lubrication unit, which houses the oil pump stages and filtration. Safran Aero "
         "Boosters had it printed in aluminum by laser powder bed fusion (by AGS Fusion) to replace a foundry casting with "
         "the same alloy and interfaces; the unit was certified by EASA and FAA in June 2019 and the first printed unit went "
         "into service on a LEAP-1A on an A320neo (S1). Safran classes it as a class B part (S2).",
    method="""
1. No dimension is public; the casing is drawn at a plausible 260 x 110 x 120 mm with an 18 mm edge radius.
2. Three 56 mm pump-stage bores run through the width; a 9 mm gallery joins them and branches to a 70 mm filter
   boss; three 16 mm ports on bosses on top; a mounting pad with six M8 holes underneath (all est.).
""",
    section_suggestion="a full-size 11 mm slice through the gallery and two pump bores (about 108 x 47 mm cut from the casing) on the T3 plate",
    print_note="""
The casing (about 0.3 m long, est.) does not fit FT-1 whole. A full-size 11 mm slice through the gallery and two pump
bores fits the T3 plate in AlSi10Mg, close to the flight part's aluminum, and shows the integral 9 mm gallery.
""",
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.05, angtol=0.2)
