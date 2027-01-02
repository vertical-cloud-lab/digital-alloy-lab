"""Bowsprit end fitting printed in Ti-6Al-4V ELI by Renishaw (RenAM 500Q) for INEOS Britannia's full-size prototype RB1
(37th America's Cup campaign, 2024). Grade D: Renishaw says a structural load case on RB1's bowsprit led the team to prototype
a stronger printed end detail, re-oriented on the plate to limit supports, but gives no size, so this is a typical bowsprit
end: a socket over the spar's tip and a tack lug for the headsail. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Renishaw brings AM expertise to INEOS Britannia America's Cup team", "Renishaw", "2024",
           "https://www.renishaw.com/en/renishaw-brings-am-expertise-to-ineos-britannia-americas-cup-team--49395", "copyrighted, cited only",
           "on the prototype RB1 the team found a structural load case on the bowsprit (the spar off the bow where the headsail is "
           "attached) and prototyped a bowsprit end detail for more strength; its many overhangs were handled by changing its build "
           "orientation and supporting only critical areas; RenAM 500Q, Ti6Al4V ELI-406"),
]
d = {
    "socket_od": Dim(64.0, "est.: socket over the bowsprit's carbon tip", "+-16 mm"),
    "socket_id": Dim(54.0, "est.", "+-14 mm"),
    "socket_l": Dim(100.0, "est.", "+-30 mm"),
    "nose_l": Dim(60.0, "est.: tapered nose", "+-20 mm"),
    "nose_d": Dim(36.0, "est.: nose diameter at the lug", "+-10 mm"),
    "lug_t": Dim(16.0, "est.: tack lug for the headsail", "+-5 mm"),
    "lug_l": Dim(50.0, "est.: beyond the nose", "+-15 mm"),
    "lug_w": Dim(44.0, "est.", "+-12 mm"),
    "pin_d": Dim(18.0, "est.: tack pin", "+-5 mm"),
}
v = lambda k: float(d[k].value)
Ro, Ri, Ls = v("socket_od") / 2, v("socket_id") / 2, v("socket_l")
socket = cq.Workplane("YZ").circle(Ro).circle(Ri).extrude(Ls)
nose = cq.Workplane("YZ").workplane(offset=Ls).circle(Ro).workplane(offset=v("nose_l")).circle(v("nose_d") / 2).loft()
lw, ll, lt = v("lug_w"), v("lug_l"), v("lug_t")
x0 = Ls + v("nose_l") - 10.0
lug = (cq.Workplane("XZ").workplane(offset=-lt / 2)
       .moveTo(x0, -lw / 2).lineTo(x0 + ll - lw / 2, -lw / 2).threePointArc((x0 + ll, 0), (x0 + ll - lw / 2, lw / 2)).lineTo(x0, lw / 2).close()
       .extrude(lt))
body = socket.union(nose).union(lug)
body = body.cut(cq.Solid.makeCylinder(v("pin_d") / 2, lt + 4, cq.Vector(x0 + ll - lw / 2, -lt / 2 - 2, 0), cq.Vector(0, 1, 0)))
for x in (25.0, 70.0):
    body = body.cut(cq.Solid.makeCylinder(3.25, 2 * Ro + 4, cq.Vector(x, 0, -Ro - 2), cq.Vector(0, 0, 1)))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="ineos-britannia-rb1-ti64-bowsprit-end-fitting", sources=S, dims=d,
    name="Bowsprit end fitting, INEOS Britannia prototype RB1: Ti-6Al-4V ELI by LPBF (typical socket-and-tack-lug fitting, size est.)",
    catalog_id="ineos-britannia-rb1-ti64-bowsprit-end-fitting",
    material="Ti-6Al-4V",
    process="LPBF (Renishaw RenAM 500Q), Ti6Al4V ELI-406, oriented to limit supports to critical areas (S1)",
    grade="D",
    grade_reason="S1 names the part, its purpose and its build orientation strategy but gives no dimension or photo; the form is a typical "
                 "bowsprit end fitting.",
    plausible=["a 64 mm socket 100 mm long over the spar tip", "a tapered nose and a 16 mm tack lug with an 18 mm pin hole",
               "two fastener holes through the socket"],
    pins_down=["a bowsprit end detail prototyped on RB1 to add strength after a structural load case was found, printed in Ti6Al4V ELI (S1)"],
    still_guessed=["every dimension and the form"],
    min_wall=5.0, min_hole=6.5,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.7),
    role="End fitting of the bowsprit, the spar off the bow where the headsail's tack is attached for more power off the wind (S1).",
    method="Only the name and purpose are published. A socket over the spar's tip tapers to a nose carrying a tack lug with a pin hole.",
    section_suggestion="none cut: a guessed shape (grade D); the tack lug (44 mm wide, 16 mm thick) as an 11 mm slab with the pin hole would fit T3 at full size",
    print_note="200 x 64 x 64 mm: the whole part fits FT-1 only at 0.17x on D40. A guessed shape (grade D), so no print piece is cut until better geometry turns up.",
    notes="A prototype part on RB1, the full-size prototype AC75 (S1).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
