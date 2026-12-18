"""Printed metal replica of a worn vehicle flanged housing (a bearing or hub housing, est.), shown beside the rusted
original at the Royal Netherlands Army's June 2023 additive manufacturing demonstration on battle damage repair
(Ede-Driesprong). Reconstruction for issue 575 from the Dutch Ministry of Defence photo of the two parts, with an
assumed scale (the brochures under the parts). The part and vehicle are not named. Run with the CadQuery env.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "A look at Defence 12 - 18 June (item: repairing an eliminated vehicle on site using 3D printed "
           "parts)", "Netherlands Ministry of Defence (Defensie)", "2023-06-21",
           "https://ministryofdefence.nl/latest/news/2023/06/21/a-look-at-defence-12-18-june",
           "copyrighted (Dutch government site; reuse terms not checked), cited only (photo kept out of the repo)",
           "photo captioned 'A 3D-print and the original part.' (amvillage-3897.jpg, 6048 x 4024 px): the rusted "
           "original flanged housing beside a printed, fully machined replica, both standing on brochures, front "
           "view: four corner lobes with two bolt holes each, small extra holes, a large bore with an inner stepped "
           "ring; 'A part can be printed within 15 minutes'"),
    Source("S2", "Landmacht toont nieuwe methoden om gevechtsschade te repareren", "Netherlands Ministry of Defence "
           "(Defensie)", "2023-06-16",
           "http://web.archive.org/web/20260818022334/https://www.defensie.nl/actueel/nieuws/2023/06/16/landmacht-toont-nieuwe-methoden-om-gevechtsschade-te-repareren",
           "copyrighted, cited only", "event context: international demonstration with 15 countries, organized by "
           "the Royal Netherlands Army (the page returned 404 on 2026-12-18, so the link goes to the Internet "
           "Archive's copy of 2026-08-18)"),
]
d = {
    "flange_w": Dim(172.0, "S1 photo: the flange spans about 320 px; the brochure under it, read as 210 mm wide (A4 "
                           "short side or A5 long side, assumed), spans about 390 px (0.54 mm/px)", "+-30 %",
                    note="sets the scale; every other length is a ratio read from the same photo"),
    "body_od": Dim(150.0, "S1, the round body is about 0.87 of the flange width across", "+-15 %"),
    "length": Dim(80.0, "est.: the photo is a front view and does not show the axial length (about half the flange "
                        "width assumed)", "+-40 %"),
    "flange_t": Dim(14.0, "est.", "+-40 %"),
    "bore": Dim(90.0, "S1, the inner stepped ring's opening is about 0.52 of the flange width", "+-15 %"),
    "seat_d": Dim(124.0, "S1, the front recess (bearing or seal seat) is about 0.72 of the flange width across",
                  "+-15 %"),
    "seat_depth": Dim(30.0, "est.: the inner ring sits about a third of the way in", "+-40 %"),
    "lobe_r": Dim(20.0, "S1, each corner lobe is about 0.23 of the flange width across", "+-25 %"),
    "bolt_d": Dim(11.0, "S1, two bolt holes per lobe, each about 0.065 of the flange width (M10 clearance, est.)",
                  "+-3 mm"),
}
v = lambda k: float(d[k].value)
fw, od, L, ft = v("flange_w"), v("body_od"), v("length"), v("flange_t")
lr = v("lobe_r")
# z is the housing axis; the flange is at z = 0..ft, the body runs to z = L
body = cq.Workplane("XY").circle(od / 2).extrude(L)
flange = cq.Workplane("XY").circle(od / 2 + 4).extrude(ft)
c = fw / 2 - lr  # lobe centers on the diagonals
for sx in (-1, 1):
    for sy in (-1, 1):
        flange = flange.union(cq.Workplane("XY").center(sx * c, sy * c).rect(2 * lr, 2 * lr).extrude(ft)
                              .edges("|Z").fillet(lr * 0.8))
        # web joining the lobe to the round body
        ang = math.atan2(sy, sx)
        flange = flange.union(cq.Workplane("XY").center(sx * c * 0.75, sy * c * 0.75).rect(lr * 1.6, lr * 1.6)
                              .extrude(ft).rotate((0, 0, 0), (0, 0, 1), 0))
body = body.union(flange)
body = body.cut(cq.Workplane("XY").circle(v("bore") / 2).extrude(L + 2).translate((0, 0, -1)))
body = body.cut(cq.Workplane("XY").circle(v("seat_d") / 2).extrude(v("seat_depth") + 1).translate((0, 0, -1)))
body = body.cut(cq.Workplane("XY").workplane(offset=L - v("seat_depth") * 0.8).circle(v("seat_d") / 2 - 4)
                .extrude(v("seat_depth")))
for sx in (-1, 1):
    for sy in (-1, 1):
        # two holes per lobe, either side of the diagonal
        for k in (-1, 1):
            hx = sx * c + k * (lr * 0.45) * (-sy) / math.sqrt(2) * 1.0
            hy = sy * c + k * (lr * 0.45) * (sx) / math.sqrt(2) * 1.0
            hx += sx * lr * 0.15
            hy += sy * lr * 0.15
            body = body.cut(cq.Workplane("XY").center(hx, hy).circle(v("bolt_d") / 2).extrude(ft + 2)
                            .translate((0, 0, -1)))
try:
    _f = body.faces(">Z").edges().chamfer(1.0)
    if _f.val().isValid():
        body = _f
except Exception:
    pass

part = Part(
    slug="rnla-am-demonstration-2023-printed-flanged-bearing-housing",
    name="Printed replica of a worn vehicle flanged housing (Royal Netherlands Army AM demonstration, 2023)",
    catalog_id="rnla-am-demonstration-2023-printed-flanged-bearing-housing", material="316L",
    process="Metal AM (process not stated), machined",
    grade="D",
    grade_reason="the front view in the Dutch Ministry of Defence photo (S1) gives the flange outline, the hole "
                 "pattern and the stepped bore; the scale rests on reading the brochure under the part as 210 mm "
                 "wide (+-30 %), and the axial length is not shown. Part, vehicle, process and alloy are not "
                 "published: 316L is assumed.",
    sources=S, dims=d,
    plausible=["the axial length and flange thickness", "the depth of the seat and the inner ring",
               "the small extra holes (left out)", "the webs joining the lobes to the body"],
    pins_down=["a short round housing with a four-lobed flange, two bolt holes per lobe and a large stepped bore "
               "(S1)", "a printed, fully machined replica of a worn original, shown at the June 2023 demonstration "
               "(S1)"],
    still_guessed=["absolute size", "the axial length", "which vehicle and assembly it belongs to", "the alloy"],
    min_wall=(od - v("seat_d")) / 2, min_hole=v("bolt_d"), section_axis="x", view=(1.0, -1.2, 0.9),
    role="A flanged housing (bearing or hub housing, est.) from a Royal Netherlands Army vehicle, shown as a printed "
         "and machined replica beside the worn original at the army's June 2023 international demonstration of "
         "on-site battle damage repair with 3D printed parts (S1, S2). The vehicle and assembly are not named.",
    method="""
1. S1's front view gives the flange outline (four corner lobes with two bolt holes each), the round body and the
   stepped bore as ratios of the flange width: body 0.87, front seat 0.72, inner ring opening 0.52.
2. The flange width (about 172 mm) comes from the brochure under the part, read as 210 mm wide.
3. The axial length, flange thickness and seat depth are not visible and are estimated.
""",
    section_suggestion="a full-size 11 mm ring slice of the flange with two lobes, about 110 x 47 mm, on T3",
    print_note="""
At about 172 x 172 x 80 mm the housing needs about 0.27x to fit the T3 plate whole. A full-size 11 mm slice of the
flange (cut to 110 x 47 mm, two lobes and the seat edge) fits T3. The alloy is unknown; 316L is a stand-in.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
