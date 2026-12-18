"""Runner beam end-fitting printed in Ti-6Al-4V ELI by Renishaw (RenAM 500Q) for INEOS Britannia (37th America's Cup, 2024).
Grade D: Renishaw names the part and two design details (22 mm of machining stock, a stiffening ring added inside its
cylinder) but gives no size, so this is a typical end fitting: a cylindrical socket over the beam's end and a tang with a
pin hole for the runner. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Renishaw brings AM expertise to INEOS Britannia America's Cup team", "Renishaw", "2024",
           "https://www.renishaw.com/en/renishaw-brings-am-expertise-to-ineos-britannia-americas-cup-team--49395", "copyrighted, cited only",
           "names the runner beam end-fitting; the team machined it after the build, so 22 mm of stock was added for clamping; to keep "
           "the cylinder from distorting during the build, a 'right-angle diameter' was added inside it; all parts on the RenAM 500Q in "
           "Ti6Al4V ELI-406; the runner is the rigging element from the back of the boat to the top of the rig"),
]
d = {
    "socket_od": Dim(76.0, "est.: socket over the end of the runner beam", "+-20 mm"),
    "socket_id": Dim(60.0, "est.", "+-15 mm"),
    "socket_l": Dim(110.0, "est.", "+-30 mm"),
    "ring_t": Dim(6.0, "est.: the stiffening ring S1 describes inside the cylinder ('a right-angle diameter')", "+-3 mm"),
    "ring_hole": Dim(30.0, "est.", "+-10 mm"),
    "tang_t": Dim(20.0, "est.: tang for the runner's pin", "+-6 mm"),
    "tang_l": Dim(70.0, "est.: beyond the socket's end", "+-20 mm"),
    "tang_w": Dim(60.0, "est.", "+-15 mm"),
    "pin_d": Dim(22.0, "est.: runner pin", "+-5 mm"),
    "stock": Dim(22.0, "S1: 22 mm of machining stock added for clamping; removed in the finished part modeled here", "stated"),
}
v = lambda k: float(d[k].value)
Ro, Ri, L = v("socket_od") / 2, v("socket_id") / 2, v("socket_l")
socket = cq.Workplane("YZ").circle(Ro).circle(Ri).extrude(L)
ring = cq.Workplane("YZ").workplane(offset=L * 0.55).circle(Ri + 0.5).circle(v("ring_hole") / 2).extrude(v("ring_t"))
end_cap = cq.Workplane("YZ").workplane(offset=L).circle(Ro).extrude(12.0)
tl, tw, tt = v("tang_l"), v("tang_w"), v("tang_t")
tang = (cq.Workplane("XY").workplane(offset=-tt / 2)
        .moveTo(L + 12.0, -tw / 2).lineTo(L + 12.0 + tl - tw / 2, -tw / 2).threePointArc((L + 12.0 + tl, 0), (L + 12.0 + tl - tw / 2, tw / 2))
        .lineTo(L + 12.0, tw / 2).close().extrude(tt))
body = socket.union(ring).union(end_cap).union(tang)
body = body.cut(cq.Solid.makeCylinder(v("pin_d") / 2, tt + 4, cq.Vector(L + 12.0 + tl - tw / 2, 0, -tt / 2 - 2), cq.Vector(0, 0, 1)))
# two bolt holes through the socket wall to fix it on the beam
for x in (25.0, 65.0):
    body = body.cut(cq.Solid.makeCylinder(4.25, 2 * Ro + 4, cq.Vector(x, -Ro - 2, 0), cq.Vector(0, 1, 0)))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="ineos-britannia-ac75-ti64-runner-beam-end-fitting", sources=S, dims=d,
    name="Runner beam end-fitting, INEOS Britannia (AC75): Ti-6Al-4V ELI by LPBF (typical socket-and-tang fitting, size est.)",
    catalog_id="ineos-britannia-ac75-ti64-runner-beam-end-fitting",
    material="Ti-6Al-4V",
    process="LPBF (Renishaw RenAM 500Q), Ti6Al4V ELI-406, with 22 mm of stock for finish machining (S1)",
    grade="D",
    grade_reason="S1 names the part and two design details (22 mm of machining stock; a stiffening ring inside the cylinder) but no "
                 "dimension or photo; the form is a typical socket-and-tang end fitting.",
    plausible=["a 76 mm socket 110 mm long over the beam end, with an internal stiffening ring",
               "a 20 mm tang with a 22 mm pin hole for the runner", "two bolt holes through the socket"],
    pins_down=["a runner beam end-fitting with a cylindrical body, printed in Ti6Al4V ELI on a RenAM 500Q and then machined (S1)",
               "22 mm of stock was added to clamp it for machining, and a stiffening ring inside the cylinder kept it from distorting (S1)"],
    still_guessed=["every dimension and the form", "how the runner attaches"],
    min_wall=6.0, min_hole=8.5,
    section_axis="z", section_at=0.0, view=(1.0, -1.0, 0.7),
    role="End fitting of the beam that carries the running backstay (runner), which supports the mast and controls its bend and the "
         "sails' shape (S1).",
    method="Only the name and two build details are published. A socket over the beam end, stiffened inside by a ring as S1 describes, "
           "is closed by a cap that carries a tang with a pin hole; the 22 mm of machining stock is left off, as in the finished part.",
    section_suggestion="none cut: a guessed shape (grade D); the 60 mm wide tang is wider than T3's 47 mm, so an 11 mm slab of it would fit T3 at about 0.75x",
    print_note="192 x 76 x 76 mm: the whole part fits FT-1 only at 0.18x on D40. A guessed shape (grade D), so no print piece is cut until better geometry turns up.",
    notes="The race boat Britannia, the prototype RB1 and the T5 test boat all carried Renishaw-printed parts (S1); S1 does not say "
          "which boat this fitting sailed on.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
