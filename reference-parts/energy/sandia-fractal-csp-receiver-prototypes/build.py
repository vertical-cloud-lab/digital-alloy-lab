"""Sandia fractal-like light-trapping CSP receiver prototype, the "offset tubes" shape (IN718, LPBF, 5 cm tall).
Reconstruction for issue 578 (grade D): the paper (S1) states the shapes (offset tubes, diamond tubes, offset rectangles),
the height (5 cm), the alloy and the on-sun tests; the tube size, count and offset are plausible. Only the offset-tubes
variant is modeled. Run through the build wrapper only.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Testing and optical modeling of novel concentrating solar receiver geometries to increase light trapping "
           "and effective solar absorptance", "Sandia National Laboratories, Proc. SPIE 9559", "2015",
           "https://doi.org/10.1117/12.2186647", "copyrighted, cited only",
           "IN718 receiver shapes made by LPBF (GPI Prototype & Manufacturing Services): offset tubes, diamond tubes, offset rectangles; each 5 cm tall; on-sun at about 30 W/cm2 for up to 2 min; modeled absorptance 86% to 92%; read through the Edison literature answer"),
    Source("S2", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)", "summary"),
]
d = {
    "height": Dim(50.0, "S1 (stated: each prototype 5 cm tall)", "+-1"),
    "tube_od": Dim(9.0, "est.: meso-scale tubes, plausible", "+-3"),
    "tube_wall": Dim(0.8, "est.: thin-walled LPBF tubes", "+-0.3"),
    "pitch": Dim(10.5, "est.: spacing along a row", "+-2"),
    "row_dy": Dim(6.8, "est.: back row offset by half a pitch behind the front row, tubes fused where they touch", "+-2"),
    "front_count": Dim(5, "est.", "+-2", unit="count"),
    "base_t": Dim(3.0, "est.: mounting plate", "+-1"),
}
H = d["height"].value
OD, tw, P, dy, tb = d["tube_od"].value, d["tube_wall"].value, d["pitch"].value, d["row_dy"].value, d["base_t"].value
nf = int(d["front_count"].value)
cents = [((i - (nf - 1) / 2) * P, 0.0) for i in range(nf)] + [((i - (nf - 2) / 2) * P, dy) for i in range(nf - 1)]
W = nf * P + 4.0
base = cq.Workplane("XY").box(W, dy + OD + 6.0, tb, centered=(True, True, False)).translate((0, dy / 2, 0))
body = base
for cx, cy in cents:
    body = body.union(cq.Workplane("XY").center(cx, cy).circle(OD / 2).extrude(H))
bores = [cq.Solid.makeCylinder(OD / 2 - tw, H - 1.5 + 1.0, cq.Vector(cx, cy, 1.5)) for cx, cy in cents]
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(bores)))

part = Part(
    slug="sandia-fractal-csp-receiver-prototypes",
    name="Sandia fractal-like CSP receiver prototype, offset-tubes variant (IN718, LPBF, 5 cm tall)",
    catalog_id="sandia-fractal-csp-receiver-prototypes",
    material="IN718",
    process="LPBF (GPI Prototype & Manufacturing Services)",
    grade="D",
    grade_reason="S1 states the shape family, the 5 cm height, the alloy and the process, but no tube dimensions; the offset-tubes variant is modeled with plausible tube size, wall, pitch and count.",
    sources=S,
    dims=d,
    plausible=["9 mm tubes with 0.8 mm walls on a 10.5 mm pitch", "nine tubes in two rows, the back row offset half a pitch and fused to the front row", "blind bores 1.5 mm above the base", "3 mm mounting plate"],
    pins_down=["offset-tubes, diamond-tubes and offset-rectangles light-trapping shapes (S1)", "each prototype 5 cm tall (S1)", "IN718 by LPBF, on-sun at about 30 W/cm2 for up to 2 min (S1)", "modeled absorptance 86% to 92% (S1)"],
    still_guessed=["tube size, wall thickness, count and offset", "plate size", "whether the real tubes are open or closed at the bottom"],
    min_wall=round(tw, 2),
    min_hole=round(OD - 2 * tw, 1),
    section_axis="y",
    section_at=0.0,
    view=(0.7, -1.2, 0.8),
    role="Test article for a solar-tower receiver: its offset tubes trap reflected sunlight so that the effective absorptance rises from about 86% to 92% (S1).",
    method="""
1. S1 names three shapes (offset tubes, diamond tubes, offset rectangles), all 5 cm tall in IN718. The offset-tubes shape
   is modeled.
2. Five front tubes and four back tubes (9 mm OD, 0.8 mm wall, 10.5 mm pitch), the back row offset by half a pitch
   so that light entering between the front tubes strikes a back tube; adjacent tubes fuse where they touch.
3. A 3 mm plate carries the tubes; bores are blind, 1.5 mm above the plate's lower face.
""",
    section_suggestion="the three-tube front row with one back tube, 50 mm tall: too tall for FT-1, so print a 11 mm tall full-size slice of the tubes on T3 (about 55 x 20 mm)",
    print_note="""
The prototype is 50 mm tall; FT-1 builds are 11 mm (T3) or 15 mm (D40), so print a full-size 11 mm slice of the tube bank
(all nine tubes fit the 108 x 47 mm T3 plate). The 0.8 mm tube walls are above FT-1's resolution limit and make a good
IN718 or 316L thin-wall benchmark; print the axes vertical.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
