"""STEP (UKAEA): additively deposited divertor-cassette section demonstrator in grade 91 steel (Eurofer97 surrogate). The
1.1 m x 0.762 m footprint is dimensioned in S1 fig. 8; the box-and-rib layout with flow holes follows the CAD there; the
height and wall thicknesses are estimated: grade C. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [Source("S1", "STEP exhaust system: architecture and technology development overview (IAEA FEC 2025)", "UKAEA", "2025",
            "https://conferences.iaea.org/event/392/contributions/35630/", "copyrighted, cited only",
            "sec. 3.3 and fig. 8: modified cassette section 1.1 m x 0.762 m; grade 91 deposition, PWHT, NDT, PAUT")]
d = {
    "len": Dim(1100.0, "S1 fig. 8: 1.1 m", "+-0"),
    "wid": Dim(762.0, "S1 fig. 8: 0.762 m", "+-0"),
    "height": Dim(180.0, "est.: from the proportions of the CAD and the photo", "+-60"),
    "base_t": Dim(30.0, "est.: base plate", "+-15"),
    "wall_t": Dim(25.0, "est.: deposited walls", "+-10"),
    "n_x": Dim(3, "S1 fig. 8: three chambers along the length", "+-0", unit="count"),
    "n_y": Dim(2, "S1 fig. 8: two chambers across", "+-0", unit="count"),
    "hole_d": Dim(70.0, "est.: flow holes through the walls (S1 fig. 8 shows rows of round holes)", "+-25"),
}
L, W, H, bt, wt = (d[k].value for k in ("len", "wid", "height", "base_t", "wall_t"))
nx, ny, hd = int(d["n_x"].value), int(d["n_y"].value), d["hole_d"].value
body = cq.Workplane("XY").box(L, W, bt, centered=(True, True, False))
walls = cq.Workplane("XY").box(L, W, H, centered=(True, True, False)).cut(
    cq.Workplane("XY").box(L - 2 * wt, W - 2 * wt, H, centered=(True, True, False)))
for i in range(1, nx):
    x = -L / 2 + i * L / nx
    walls = walls.union(cq.Workplane("XY").box(wt, W, H, centered=(True, True, False)).translate((x, 0, 0)))
for j in range(1, ny):
    y = -W / 2 + j * W / ny
    walls = walls.union(cq.Workplane("XY").box(L, wt, H, centered=(True, True, False)).translate((0, y, 0)))
body = body.union(walls)
zc = bt + (H - bt) / 2
for i in range(nx):  # holes through the long walls and the middle rib, one row per chamber
    xc = -L / 2 + (i + 0.5) * L / nx
    for dx in (-L / nx / 4, L / nx / 4):
        body = body.cut(cq.Workplane("XZ").workplane(offset=-W / 2 - 1).center(xc + dx, zc).circle(hd / 2).extrude(-(W + 2)))
for j in range(ny):  # holes through the end walls and the cross ribs
    yc = -W / 2 + (j + 0.5) * W / ny
    body = body.cut(cq.Workplane("YZ").workplane(offset=-L / 2 - 1).center(yc, zc).circle(hd / 2).extrude(L + 2))
part = Part(
    slug="step-divertor-cassette-section-am-demonstrator",
    name="STEP divertor-cassette section demonstrator, deposited in grade 91 steel (Eurofer97 surrogate)",
    catalog_id="step-divertor-cassette-section-am-demonstrator", material="P91", process="DED (est.)", grade="C",
    grade_reason="the 1.1 m x 0.762 m footprint is dimensioned and the chamber layout drawn in S1 fig. 8; height, walls and "
                 "holes are estimated.",
    sources=S, dims=d,
    plausible=["180 mm height", "25 mm walls on a 30 mm base", "70 mm flow holes"],
    pins_down=["modified cassette section 1.1 m x 0.762 m, three by two chambers (S1 fig. 8)",
               "grade 91 deposition, PWHT, dimensional check, NDT, metallography, mechanical tests and PAUT (S1)"],
    still_guessed=["the height and every thickness", "the hole pattern", "the deposition process"],
    min_wall=wt, min_hole=hd, section_axis="y", section_at=0.0,
    method="A base plate with an outer wall and two rib directions forming the three-by-two chambers drawn in S1 fig. 8, "
           "with round flow holes through the walls. The footprint is as dimensioned; the rest is estimated.",
    print_note="A 1.1 m deposited part: FT-1 has no use for it beyond a 0.04x model. Its value here is the material "
               "route (RAFM-class steel by deposition), not the geometry.",
    section_suggestion="none (deposition-scale part)",
    role="Structural, shielding body of a divertor cassette that holds the plasma-facing targets.",
    view=(1, -1.4, 1.0),
)
finish(part, body, HERE)
