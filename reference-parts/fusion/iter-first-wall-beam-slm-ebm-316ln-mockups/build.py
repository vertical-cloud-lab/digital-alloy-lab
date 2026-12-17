"""ITER first-wall beam mock-ups printed by SLM (Stockholm University) and EBM (Mid Sweden University) in 316L(N)-IG, for
F4E. Only the overall size (about 20 x 20 x 30 cm) and a photo of an EBM corner mock-up are published (S2): grade D. This
is a plausible beam corner: a box section with a supply manifold along it and branch channels to the finger seats on top.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive manufacturing of ITER first wall panel parts by two approaches: selective laser melting and "
           "electron beam melting (Fusion Eng. Des. 116)", "Stockholm University, Mid Sweden University and partners", "2017",
           "https://doi.org/10.1016/j.fusengdes.2017.01.032", "copyrighted, cited only (not read)", "the study"),
    Source("S2", "F4E's collaboration for 3D printing develops technology and stimulates industry", "Fusion for Energy",
           "2018-01-03", "https://fusionforenergy.europa.eu/news/f4es-collaboration-for-3d-printing-develops-technology-and-stimulates-industry",
           "copyrighted, cited only", "mock-ups about 20 cm long, 20 cm wide, 30 cm high; EBM corner mock-up photo"),
]
d = {
    "len": Dim(200.0, "S2: about 20 cm long", "+-20 %"),
    "wid": Dim(200.0, "S2: about 20 cm wide", "+-20 %"),
    "height": Dim(300.0, "S2: about 30 cm high", "+-20 %"),
    "wall": Dim(20.0, "est.: box-section wall", "+-8"),
    "man_d": Dim(30.0, "est.: supply manifold bore along the beam", "+-10"),
    "branch_d": Dim(10.0, "est.: branch channels to the finger seats", "+-4"),
    "n_branch": Dim(4, "est.", "+-2", unit="count"),
    "seat_w": Dim(40.0, "est.: finger seats (ribs) on top", "+-15"),
}
L, W, H, t = (d[k].value for k in ("len", "wid", "height", "wall"))
md, bd, nb, sw = d["man_d"].value, d["branch_d"].value, int(d["n_branch"].value), d["seat_w"].value
body = cq.Workplane("XY").box(L, W, H, centered=(True, True, False))
body = body.cut(cq.Workplane("XY").box(L + 2, W - 2 * t, H - 2 * t - 2 * md, centered=(True, True, False)).translate((0, 0, t)))
# two manifolds along the beam in the thick top flange, closed at the far end (corner end)
zt = H - t - md / 2 - 6
for y in (-W / 4, W / 4):
    body = body.cut(cq.Workplane("YZ").workplane(offset=-L / 2 - 1).center(y, zt).circle(md / 2).extrude(L - 25))
# finger seats: transverse ribs on top, each fed by a branch from each manifold
pitch = L / nb
for i in range(nb):
    x = -L / 2 + (i + 0.5) * pitch
    body = body.union(cq.Workplane("XY").box(sw * 0.5, W - 20, 15, centered=(True, True, False)).translate((x, 0, H)))
    for y in (-W / 4, W / 4):
        body = body.cut(cq.Workplane("XY").workplane(offset=zt).center(x, y).circle(bd / 2).extrude(H + 15 - zt + 1))
part = Part(
    slug="iter-first-wall-beam-slm-ebm-316ln-mockups",
    name="ITER first-wall beam corner mock-up, SLM and EBM in 316L(N)-IG (grade D)",
    catalog_id="iter-first-wall-beam-slm-ebm-316ln-mockups", material="316L", process="LPBF and EB-PBF", grade="D",
    grade_reason="only the mock-up size (about 20 x 20 x 30 cm) and the beam's role (panel attachment with internal "
                 "cooling channels) are published in what was read (S2); the shape is a plausible beam corner.",
    sources=S, dims=d,
    plausible=["the box section", "two manifolds with branches to transverse finger seats", "all channel sizes"],
    pins_down=["316L(N) ITER-grade powder printed by SLM (99.9 % dense) and EBM (99.8 % dense) (S2)",
               "mock-ups about 20 x 20 x 30 cm (S2)"],
    still_guessed=["the whole internal layout"],
    min_wall=t, min_hole=bd, section_axis="y", section_at=-50.0,
    method="A 200 x 200 x 300 mm box-section beam end with a thick top flange holding two blind manifolds, branch "
           "channels rising into four transverse seats where first-wall fingers would sit.",
    print_note="Too big for FT-1 (0.17x on T3); a full-size 11 mm slice through a seat and its two branches (about 50 x "
               "45 x 11 mm) tests vertical channel quality in 316L, FT-1's second powder.",
    section_suggestion="a 50 x 45 x 11 mm slice through one finger seat and its branches, full size",
    role="Backbone of an ITER first-wall panel: carries the fingers and their cooling water.",
    view=(1, -1.3, 0.9),
)
finish(part, body, HERE)
