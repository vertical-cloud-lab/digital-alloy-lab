"""Outhaul sheave box printed in Ti-6Al-4V ELI by Renishaw (RenAM 500Q) for INEOS Britannia (37th America's Cup, 2024).
Grade D: Renishaw names the part and says it houses the mechanics of the boom systems and needed a shape machining could
not make, but gives no size, so this is a typical sheave box: a thin-walled housing with two sheave axles and line ports.
Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Renishaw brings AM expertise to INEOS Britannia America's Cup team", "Renishaw", "2024",
           "https://www.renishaw.com/en/renishaw-brings-am-expertise-to-ineos-britannia-americas-cup-team--49395", "copyrighted, cited only",
           "names the outhaul sheave box: it houses the mechanics of the many boom systems, used to control the mainsails; it had to be an "
           "optimum shape and weight to fit the components without taking much space, which could not be made by traditional methods; "
           "10 mm support pillars kept it from peeling off the plate; RenAM 500Q, Ti6Al4V ELI-406"),
]
d = {
    "L": Dim(180.0, "est.", "+-50 mm"),
    "W": Dim(70.0, "est.", "+-20 mm"),
    "H": Dim(60.0, "est.", "+-20 mm"),
    "wall": Dim(3.0, "est.: thin walls, since S1 stresses weight", "+-1 mm"),
    "axle_d": Dim(12.0, "est.: sheave axles", "+-3 mm"),
    "port_w": Dim(30.0, "est.: line ports in the end walls", "+-10 mm"),
    "port_h": Dim(18.0, "est.", "+-6 mm"),
    "tab_hole": Dim(8.5, "est.: M8 clearance in the mounting tabs", "+-1 mm"),
}
v = lambda k: float(d[k].value)
L, W, H, t = v("L"), v("W"), v("H"), v("wall")
outer = cq.Workplane("XY").box(L, W, H, centered=(True, True, False)).edges("|Z").fillet(10.0)
inner = cq.Workplane("XY").workplane(offset=t).box(L - 2 * t, W - 2 * t, H, centered=(True, True, False)).edges("|Z").fillet(10.0 - t)
body = outer.cut(inner)
# a line port through each end wall (the box is open on top)
for sx in (-1, 1):
    x0 = L / 2 - t - 1 if sx > 0 else -L / 2 - 1
    body = body.cut(cq.Workplane("YZ").workplane(offset=x0).center(0, H / 2).rect(v("port_w"), v("port_h")).extrude(t + 2))
for x in (-L / 4, L / 4):
    body = body.cut(cq.Solid.makeCylinder(v("axle_d") / 2, W + 4, cq.Vector(x, -W / 2 - 2, H / 2), cq.Vector(0, 1, 0)))
    # bosses for the axles on the outside of the side walls
    for sy in (-1, 1):
        boss = cq.Solid.makeCylinder(v("axle_d") / 2 + 5, 3.0, cq.Vector(x, sy * W / 2, H / 2), cq.Vector(0, sy, 0))
        hole = cq.Solid.makeCylinder(v("axle_d") / 2, 5.0, cq.Vector(x, sy * (W / 2 - 1), H / 2), cq.Vector(0, sy, 0))
        body = body.union(cq.Workplane("XY").add(boss).cut(cq.Workplane("XY").add(hole)))
# four mounting tabs at the base
for sx in (-1, 1):
    for sy in (-1, 1):
        tab = cq.Workplane("XY").box(24.0, 16.0, 5.0, centered=(True, True, False)).translate((sx * (L / 2 - 20.0), sy * (W / 2 + 8.0), 0))
        tab = tab.cut(cq.Solid.makeCylinder(v("tab_hole") / 2, 7.0, cq.Vector(sx * (L / 2 - 20.0), sy * (W / 2 + 9.0), -1), cq.Vector(0, 0, 1)))
        body = body.union(tab)
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="ineos-britannia-ac75-ti64-outhaul-sheave-box", sources=S, dims=d,
    name="Outhaul sheave box, INEOS Britannia (AC75): Ti-6Al-4V ELI by LPBF (typical thin-walled sheave housing, size est.)",
    catalog_id="ineos-britannia-ac75-ti64-outhaul-sheave-box",
    material="Ti-6Al-4V",
    process="LPBF (Renishaw RenAM 500Q), Ti6Al4V ELI-406, built on 10 mm support pillars (S1)",
    grade="D",
    grade_reason="S1 names the part and what it does but gives no dimension or photo; the form is a typical sheave housing.",
    plausible=["a 180 x 70 x 60 mm open box with 3 mm walls", "two 12 mm sheave axles with bosses", "line ports in both ends and four mounting tabs"],
    pins_down=["an outhaul sheave box that houses the boom systems' mechanics in a compact, light shape, printed in Ti6Al4V ELI (S1)"],
    still_guessed=["every dimension and the form", "the number of sheaves"],
    min_wall=3.0, min_hole=8.5,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.8),
    role="Housing for the sheaves of the outhaul and other boom control lines, which set the mainsail's foot tension and shape (S1).",
    method="Only the name and purpose are published. An open thin-walled box carries two sheave axles with bosses, a line port in each end "
           "wall and four mounting tabs.",
    section_suggestion="none cut: a guessed shape (grade D); one end of the box (corner radii, 3 mm walls, line port) as an 11 mm slab would fit T3 at about 0.65x",
    print_note="180 x 102 x 60 mm: the whole part fits FT-1 only at 0.19x on D40. A guessed shape (grade D), so no print piece is cut until better geometry turns up.",
    notes="S1 does not say which boat it sailed on.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
