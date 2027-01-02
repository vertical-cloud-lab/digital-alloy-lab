"""Patient-specific canine trochlear ridge prosthesis, TRP (Nicetto and Longo, Vet Comp Orthop Traumatol 37 (2024)
98-106; DMLS Grade 5 titanium on a TRUMPF TruPrint 2000). Reconstruction for digital-alloy-lab issue 580.
The full text (PMC copy, CC BY-NC-ND) states the plate's 0.7 mm holes and its 0.5-1 mm thickness. Fig. 1A, a lateral
view of one implant, is scaled from the holes (13.5 px across: 19.3 px/mm), which gives the cap's curved outline and the
plate with its hole grid. The cap's width across the ridge is estimated from the proportions of Fig. 1D. Grade C.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

PX, X0, Y0 = 19.3, 189.0, 155.0   # Fig. 1A (800 x 535 px): px per mm, and the px origin (mid-length, cap tips)
S = [
    Source('S1', 'Trochlear Ridge Prostheses for Reshaping Femoral Trochlear Ridges in Dogs with Patellar Luxation',
           'Vet Comp Orthop Traumatol 37(02):98-106 (Nicetto T, Longo F), DOI 10.1055/s-0043-1776331', '2024',
           'https://doi.org/10.1055/s-0043-1776331', 'CC BY-NC-ND 4.0',
           'full text and figures (PMC10932614, read in PMC\'s open-data copy): Grade 5 titanium printed on a TruPrint '
           '2000; an extraosseous cap with a mirror-finished articular surface and a concave bone surface, and an '
           'intraosseous rough rectangular plate perforated with 0.7 mm holes, 0.5 to 1 mm thick by dog size, press-fit '
           'into a guided osteotomy; Fig. 1A (lateral view) is scaled here from those holes; 60 implants in 48 dogs of '
           '1.3 to 23 kg (mean 5.6 kg)'),
]
d = {
    "scale": Dim(PX, "S1 Fig. 1A (scaled): the plate's holes, stated 0.7 mm, are 13.5 px across (mean of 17 holes)",
                 "+-7 %", unit="px/mm"),
    "hole_d": Dim(0.7, "S1 (stated): the intraosseous plate is perforated with small holes, each 0.7 mm across", "exact"),
    "plate_t": Dim(0.75, "S1 (stated): plate 0.5 to 1 mm thick depending on dog size; the middle of the range is used",
                   "+-0.25 mm"),
    "len": Dim(18.4, "S1 Fig. 1A (scaled): cap tip to tip, 356 px", "+-1.3 mm"),
    "crown": Dim(7.05, "S1 Fig. 1A (scaled): crest 136 px above the line joining the cap's tips", "+-0.5 mm"),
    "cap_h": Dim(4.0, "S1 Fig. 1A (scaled): crest to rim 65-79 px where the rim shows beyond the plate (3.4-4.1 mm); "
                      "taken as 4.0 mm along the middle, tapering to the tips as traced", "+-0.5 mm"),
    "plate_w": Dim(11.9, "S1 Fig. 1A (scaled): plate 230 px long", "+-0.8 mm"),
    "plate_bot": Dim(-4.25, "S1 Fig. 1A (scaled): plate's lower edge 82 px below the cap's tips", "+-0.4 mm"),
    "hole_pitch": Dim(1.6, "S1 Fig. 1A (scaled): holes 31 px apart along and between the rows", "+-0.1 mm"),
    "holes": Dim("5 + 4 + 4 + 4", "S1 Fig. 1A (counted): four rows, the upper one of five holes, the lower three of four "
                                  "beside the embossed side letters", "as drawn", unit="-"),
    "cap_w": Dim(2.0, "est.: in S1 Fig. 1D (transverse view) each implant stands as a narrow claw about a third as wide as "
                      "it is tall; no stated width", "+-0.8 mm"),
}
v = lambda k: float(d[k].value)
mm = lambda px, py: ((px - X0) / PX, (Y0 - py) / PX)

# Fig. 1A traces (px): cap crest (top edge) and rim (lower edge; under the plate, the crest moved down by cap_h)
crest_px = [(11, 156), (14, 148), (22, 129), (30, 115), (40, 100), (55, 82), (70, 67), (85, 55), (100, 46), (115, 38),
            (130, 31), (145, 26), (160, 22), (175, 20), (190, 19), (205, 19), (220, 20), (235, 23), (250, 28), (265, 33),
            (280, 40), (295, 49), (310, 60), (325, 73), (340, 90), (355, 115), (364, 141), (367, 152)]
hp = v("cap_h") * PX
rim_px = [(364, 153), (355, 148), (340, 146), (325, 142), (310, 139)] + \
         [(x, y + hp) for (x, y) in crest_px if 85 <= x <= 295][::-1] + \
         [(70, 139), (55, 147), (40, 154), (30, 157), (22, 157), (14, 159)]
pts = [mm(*p) for p in crest_px] + [mm(*p) for p in rim_px]
W = v("cap_w")
cap = cq.Workplane("XY").workplane(offset=-W / 2).spline(pts, periodic=True).close().extrude(W)

# plate: px x 70-300, from inside the cap down to its lower edge at y 237, lower corners rounded
px0, px1 = mm(70, 0)[0], mm(300, 0)[0]
yb = v("plate_bot")
yt = 2.0
t = v("plate_t")
plate = (cq.Workplane("XY").workplane(offset=-t / 2)
         .center((px0 + px1) / 2, (yt + yb) / 2).rect(px1 - px0, yt - yb).extrude(t)
         .edges("|Z and <Y").fillet(0.8))
holes_px = [(125.6, 117.3), (156.1, 116.4), (186.4, 117.1), (218.2, 118.3), (249.6, 118.2),
            (90.8, 147.2), (122.5, 147.2), (153.8, 147.9), (184.5, 148.0),
            (89.8, 178.4), (120.7, 179.0), (151.7, 179.4), (183.0, 179.1),
            (88.8, 208.7), (119.6, 209.6), (150.3, 210.3), (181.5, 210.8)]
assert len(holes_px) == 17
cut = cq.Workplane("XY").workplane(offset=-t).pushPoints([mm(*h) for h in holes_px]).circle(v("hole_d") / 2).extrude(2 * t)
plate = plate.cut(cut)
shape = cap.union(plate)
solid = shape.val()
assert solid.isValid(), "invalid solid"
assert len(shape.solids().vals()) == 1, len(shape.solids().vals())

part = Part(
    slug="nicetto-trumpf-truprint2000-ti64-canine-trochlear-ridge-prosthesis",
    name="Canine trochlear ridge prosthesis (TRP), DMLS Grade 5 titanium on a TruPrint 2000 (Nicetto and Longo)",
    catalog_id="nicetto-trumpf-truprint2000-ti64-canine-trochlear-ridge-prosthesis", material="Ti-6Al-4V (Grade 5)",
    process="DMLS (LPBF) on a TRUMPF TruPrint 2000; articular surface mirror-finished",
    grade="C",
    grade_reason="The lateral outline and the plate are scaled from S1's Fig. 1A against the 0.7 mm holes S1 states, and the "
                 "plate's 0.5-1 mm thickness is stated. Each real implant is patient-specific; this is the one in Fig. 1A. "
                 "The cap's width across the ridge is estimated from Fig. 1D, and its concave bone surface is drawn flat.",
    sources=S, dims=d,
    plausible=["a 2.0 mm wide, square-edged cap (Fig. 1D's proportions)", "the cap's rim under the plate drawn "
               "4.0 mm below the crest, as at its ends", "a flat bone surface for the cap (S1: concave, fitted to the "
               "femur)", "plate 0.75 mm thick and centered under the cap"],
    pins_down=["0.7 mm holes in the intraosseous plate (S1)", "plate 0.5 to 1 mm thick by dog size (S1)",
               "a curved extraosseous cap over a rectangular perforated press-fit plate (S1, Figs. 1 and 3)",
               "Grade 5 titanium printed on a TRUMPF TruPrint 2000 (S1)",
               "18.4 mm long, 11.3 mm from crest to plate edge, 17 holes at 1.6 mm (S1 Fig. 1A, scaled)"],
    still_guessed=["the cap's width and cross-section (the crest is surely rounded and the articular face curved)", "the cap's concave bone surface", "where the plate sits across "
                   "the cap", "the embossed side letters (left off)"],
    min_wall=0.75, min_hole=0.7, section_axis="z", section_at=0.0, view=(0.6, -1.0, 1.2),
    role="Raises a deficient femoral trochlear ridge so the kneecap stays in its groove in a dog with patellar luxation, "
         "instead of deepening the groove (trochleoplasty). The cap covers 40 % of the patella's thickness; the plate is "
         "press-fit into a saw cut made through a printed cutting guide. S1 reports 60 implants in 48 dogs from 2016 to "
         "2022, with 59 of 60 luxations corrected.",
    method="""
1. S1 (full text) states the plate's 0.7 mm holes and its 0.5-1 mm thickness, the alloy and the printer.
2. Fig. 1A, a lateral view of one implant, is scaled at 19.3 px/mm from the 17 holes (13.5 px across on average); the
   cap's crest is traced at 28 points, and its rim where it shows beyond the plate (3.4-4.1 mm below the crest); under
   the plate the rim is drawn 4.0 mm below the crest.
3. The plate is 11.9 mm long and reaches 4.25 mm below the cap's tips, with its lower corners rounded; the holes sit as
   in Fig. 1A, five in the upper row and four in each of the three rows below (the side letters are left off).
4. The cap is the traced outline made 2.0 mm wide (estimated from Fig. 1D), with square edges; the 0.75 mm plate is
   centered under it.
""",
    section_suggestion="the whole implant, 18.4 x 11.3 x 2.0 mm, lying on its side on D25 or T3",
    print_note="""
The whole implant is 18.4 x 11.3 x 2.0 mm and fits D25 lying on its side. Its 0.75 mm perforated plate with 0.7 mm
holes on a 1.6 mm pitch tests FT-1's thin walls and small holes together; S1's plate ranges from 0.5 to 1 mm with dog
size, so printing three plate thicknesses would bracket FT-1's limit on a real implant shape.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
