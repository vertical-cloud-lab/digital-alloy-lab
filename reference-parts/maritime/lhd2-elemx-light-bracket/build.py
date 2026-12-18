"""Light bracket printed aboard USS Essex (LHD 2) on an ElemX in 4008 aluminum (2022; named by the aircraft intermediate
maintenance department's officer). Grade D: nothing about its form is published, so this is a typical right-angle mounting
bracket for a small light fixture. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Navy ship gets large metal printer (Stars and Stripes)", "Stars and Stripes", "2022-07-22", "https://www.stripes.com/theaters/asia_pacific/2022-07-22/navy-3d-printer-elemx-rimpac-6729038.html", "copyrighted, cited only", "USS Essex printed 4008 aluminum parts aboard on an ADDiTEC ElemX; lists the parts; no part photo"),
    Source("S2", "Navy ship gets large metal printer (Popular Science)", "Popular Science", "2022-07-22", "https://www.popsci.com/technology/navy-ship-gets-large-metal-printer/", "copyrighted, cited only", "the Navy spokesperson names the printed parts; no part photo"),
]
d = {
    "foot_l": Dim(80.0, "est.", "+-20 mm"),
    "foot_w": Dim(50.0, "est.", "+-12 mm"),
    "arm_h": Dim(60.0, "est.", "+-15 mm"),
    "t": Dim(5.0, "est.", "+-1.5 mm"),
    "hole": Dim(6.6, "est.: M6 clearance", "+-0.5 mm"),
    "pattern": Dim(36.0, "est.: 36 mm square fixture pattern", "+-8 mm"),
    "gusset": Dim(30.0, "est.", "+-8 mm"),
}
v = lambda k: float(d[k].value)
L, W, H, t = v("foot_l"), v("foot_w"), v("arm_h"), v("t")
foot = cq.Workplane("XY").box(L, W, t, centered=(True, True, False)).edges("|Z").fillet(5.0)
arm = cq.Workplane("XY").box(L, t, H, centered=(True, False, False)).translate((0, -W / 2, 0)).edges("|Y and >Z").fillet(8.0)
body = foot.union(arm)
g = v("gusset")
for x in (-L / 2 + t / 2 + 6, L / 2 - t / 2 - 6):
    body = body.union(cq.Workplane("YZ").workplane(offset=x - t / 4).polyline([(-W / 2 + t, t), (-W / 2 + t + g, t), (-W / 2 + t, t + g)]).close().extrude(t / 2))
p = v("pattern") / 2
body = body.cut(cq.Workplane("XZ").workplane(offset=W / 2 - t - 1).pushPoints([(sx * p, H - 8 - p + sy * p) for sx in (-1, 1) for sy in (0, 1)]).circle(v("hole") / 2).extrude(t + 2))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints([(-L / 2 + 10, W / 4), (L / 2 - 10, W / 4)]).circle(v("hole") / 2).extrude(t + 2))
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="lhd2-elemx-light-bracket", sources=S, dims=d,
    name="Light bracket, USS Essex (LHD 2): 4008 aluminum on an ElemX (typical right-angle fixture bracket, size est.)",
    catalog_id="lhd2-elemx-light-bracket",
    material="AlSi10Mg",
    process="ADDiTEC ElemX liquid-metal printing (aluminum wire), aboard (S1, S2)",
    grade="D",
    grade_reason="S1 names the part only (a 'light bracket'); no photo, size or fixture is given.",
    plausible=["a right-angle bracket with two gussets, a 36 mm fixture bolt pattern and two foot holes", "5 mm thickness", "AlSi10Mg as the closest density key for 4008 aluminum"],
    pins_down=["a light bracket was printed in aluminum aboard USS Essex (S1)"],
    still_guessed=["every dimension and form"],
    min_wall=5.0, min_hole=6.6,
    section_axis="x", section_at=0.0, view=(1, -1, 0.8),
    role="Mounting bracket for a light fixture (est.).",
    method="Only the name is published. A right-angle bracket stands in: a foot with two holes, an upright with a four-hole fixture pattern and two gussets.",
    section_suggestion="the whole bracket (80 x 50 x 60 mm) is too tall for FT-1; a full-size 11 mm slab of the foot and upright's lower part, 80 x 50 mm, fits T3",
    print_note="80 x 50 x 60 mm: too tall (T3: 11 mm). print at 0.3x on D40 or a full-size 11 mm slab of the foot, gussets and base of the upright.",
    notes="A placeholder; no photo found.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
