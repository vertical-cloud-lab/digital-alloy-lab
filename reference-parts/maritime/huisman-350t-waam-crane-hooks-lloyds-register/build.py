"""Huisman 350 t SWL WAAM crane hook (one of four certified by Lloyd's Register in 2021), about 170 x 130 cm and
1,700 kg. Grade C: a double (ramshorn) plate hook whose outline is scaled from S2's photo using the stated 170 cm width;
the plate thickness is solved so the solid weighs the stated 1,700 kg. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish, volume_mm3  # noqa: E402

S = [
    Source("S1", "Hooked on additive manufacturing", "Lloyd's Register", "2021-09-18",
           "https://www.lr.org/en/knowledge/press-room/press-listing/press-release/2021/hooked-on-additive-manufacturing/",
           "copyrighted, cited only", "four 350 t hooks, about 170 x 130 cm and 1,700 kg each, about 90 km of wire per hook, LR certification, Sviadnov facility"),
    Source("S2", "Huisman Scales Up 3D Printing", "MarineLink", "2021-07-13", "https://marinelink.com/news/huisman-scales-d-printing-489145",
           "copyrighted, cited only", "photo (credit Huisman, 800 x 519 px) of a printed double hook face-on: outline, pin hole and tip holes scaled from it"),
    Source("S3", "Huisman Manufactures 3D Printed Crane Hooks With 350-Ton Lifting Capacity", "3Dnatives", "2021-07-19",
           "https://www.3dnatives.com/en/huisman-crane-190720215/", "copyrighted, cited only", "cover photo of a printed hook; 350 t, 1,700 kg"),
    Source("S4", "Huisman goes large with 3D printed hooks", "KHL / International Cranes and Specialized Transport", "2021-07-15",
           "https://www.khl.com/news/huisman-goes-large-with-3d-printed-hooks/8013616.article", "copyrighted, cited only", "350 t capacity, 1,700 kg"),
]
RHO = 7.85e-6
PX = 1700.0 / 600.0  # mm per px in S2 (downscaled to 700 px wide): the traced outline is 600 px across = 170 cm
d = {
    "width": Dim(1700.0, "S1 (stated: approx. 170 cm), read as the outer width across the two horns", "+-5 %"),
    "height": Dim(1300.0, "S1 (stated: approx. 130 cm), read as the height including the shank stub", "+-5 %",
                  note="the S2 photo's width-to-body-height ratio (1.68) fits 170 cm wide; the other reading would need a 93 cm shank"),
    "mass": Dim(1700.0, "S1 (stated: 1,700 kg each)", "+-3 %", unit="kg"),
    "scale": Dim(round(PX, 3), "S2 photo: traced outer width 600 px = 1,700 mm", "+-5 %", unit="mm/px"),
    "shank_w": Dim(round(107 * PX), "S2 photo: shank 107 px wide", "+-10 %"),
    "hole_d": Dim(round(96 * PX), "S2 photo: pin hole about 96 px across", "+-10 %"),
    "hole_z": Dim(round(95 * PX), "S2 photo: pin hole center 95 px above the bottom", "+-10 %"),
    "seat_x": Dim(round(93 * PX), "S2 photo: seat bottoms 93 px either side of the load line; each seat a U about 125 px wide", "+-10 %"),
    "seat_z": Dim(round(168 * PX), "S2 photo: seat bottoms 168 px above the bottom", "+-10 %"),
    "tip_z": Dim(round(340 * PX), "S2 photo: horn tips 340 px above the bottom", "+-5 %"),
    "tip_hole": Dim(45.0, "S2 photo: small hole at each horn tip (latch or tag line), about 15 px", "+-15 mm"),
    "t": Dim(0.0, "S1 mass: plate thickness solved so the solid weighs 1,700 kg", "+-15 %", note="filled in at build time"),
    "edge_r": Dim(60.0, "S2 photo: well-rounded edges (radius est.; not drawn, OCC fails to fillet the spline outline)", "+-30 mm"),
}
v = lambda k: float(d[k].value)
top = v("height") / PX  # shank top in px above the bottom
right = [(55, 240), (58, 210), (70, 185), (93, 168), (130, 180), (158, 212), (170, 250), (176, 290), (179, 320), (184, 337),
         (198, 345), (218, 330), (250, 295), (278, 248), (296, 192), (300, 150), (292, 92), (262, 40), (205, 10), (120, 0)]
pts = right + [(0, 0)] + [(-x, z) for x, z in reversed(right)]
pts = [(x * PX, z * PX) for x, z in pts]
sw = v("shank_w") / 2


def profile():
    return (cq.Workplane("XZ").moveTo(sw, top * PX).lineTo(sw, 300 * PX).spline(pts, includeCurrent=True)
            .lineTo(-sw, 300 * PX).lineTo(-sw, top * PX).close())


def hook(t, fillet=False):  # OCC segfaults filleting this spline outline: edges are drawn sharp
    s = profile().extrude(t / 2, both=True)
    s = s.cut(cq.Workplane("XZ").center(0, v("hole_z")).circle(v("hole_d") / 2).extrude(t, both=True))
    s = s.cut(cq.Workplane("XZ").pushPoints([(192 * PX, 330 * PX), (-192 * PX, 330 * PX)]).circle(v("tip_hole") / 2).extrude(t, both=True))
    if fillet:
        try:
            f = s.faces("|Y").edges().fillet(v("edge_r"))
            if f.val().isValid():
                s = f
        except Exception:
            pass
    return s


A = volume_mm3(hook(100.0, fillet=False)) / 100.0  # profile area (mm2) net of holes
t = round(v("mass") / RHO / A, 0)
d["t"].value = t
SHAPE = hook(t)

part = Part(
    slug="huisman-350t-waam-crane-hooks-lloyds-register", sources=S, dims=d,
    name="Huisman 350 t SWL WAAM double crane hook, about 170 x 130 cm and 1,700 kg (four certified by Lloyd's Register)",
    catalog_id="huisman-350t-waam-crane-hooks-lloyds-register",
    material="HSLA steel",
    process="WAAM (wire-arc DED), about 90 km of wire per hook; machined",
    grade="C",
    grade_reason="outline, pin hole and tip holes scaled from a face-on photo (S2) using the stated 170 cm width (S1); "
                 "thickness solved from the stated 1,700 kg (S1).",
    plausible=["flat plate hook of constant thickness (the photo shows flat faces); its rounded edges are drawn sharp",
               "shank stub ending at the 130 cm height (the photo crops the shank; the crosshead or nut is not drawn)"],
    pins_down=["350 t SWL, about 170 x 130 cm, 1,700 kg, about 90 km of wire, four hooks certified by LR in 2021 (S1, S4)",
               "double (ramshorn) hook with a pin hole below the shank and small holes at the horn tips (S2 photo)"],
    still_guessed=["which stated dimension is width and which height (see notes)", "thickness (solved from the mass)",
                   "shank length and top connection", "edge radius"],
    min_wall=200.0, min_hole=45.0,
    section_axis="x", section_at=0.0, view=(0.3, -1.0, 0.3),
    role="Main hook of a Huisman offshore heavy-lift crane (vessel not named); one of four 350 t hooks printed in "
         "Sviadnov, Czech Republic, and certified by Lloyd's Register against its AM guidance notes (2021).",
    method="S2's photo (downscaled to 700 x 454 px) shows the hook face-on. Its outer width across the horns is about 600 px; "
           "with S1's 170 cm that gives 2.83 mm/px. The outline was traced as 41 points (horn tips 340 px above the bottom, "
           "seats 168 px up and 93 px either side, each a U about 125 px wide, shank 107 px wide, pin hole 96 px across with its center 95 px up) and "
           "drawn as a spline with a straight shank; it is extruded as a flat plate (edges left sharp), and the thickness "
           "is solved so the steel solid weighs 1,700 kg (see `t` in part.yaml).",
    section_suggestion="a full-size slice of a horn tip (11 mm slab, about 108 x 47 mm of the tip with its hole) fits T3; the whole hook at 0.03x",
    notes="S1 gives 'approx. 170 x 130 cm' without saying which is the width. In S2 the width is 1.68 times the height "
          "from the bottom to the horn tips, which fits a 170 cm width (horns about 100 cm tall, plus a 30 cm shank stub); "
          "reading 130 cm as the width would need a shank about 93 cm long above the horns.",
    print_note="At full size a 1.7 t WAAM part. On FT-1 print the whole hook at about 0.03x lying flat (about 50 x 38 mm, "
               "9 mm thick) on T3, or a full-size 11 mm coupon cut through a horn tip to test steel deposition.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.2)
