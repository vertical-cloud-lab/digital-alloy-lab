"""Forward organizer printed in Scalmalloy by APWorks for ORACLE TEAM USA (35th America's Cup, 2017). Grade D: Metal AM says it is
a highly complex part of the system that controls the yacht's wing sail and weighs 57 % less than the conventional part,
but gives no size, so this is a typical organizer: a base carrying several sheaves side by side that lead control lines
from the wing to the deck. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additively manufactured APWorks part goes on display at America's Cup exhibition", "Metal AM", "2017-06-09",
           "https://www.metal-am.com/additively-manufactured-apworks-part-goes-display-americas-cup-exhibition/", "copyrighted, cited only",
           "a metal AM forward organizer made by APWorks for ORACLE TEAM USA, a highly complex part of the system used to control a racing "
           "yacht's wing or sail; Scalmalloy; designed for AM, with much shorter production time than machining; 57 % lighter than the "
           "conventional alternative; shown in the America's Cup exhibition at the Mariners' Museum, Virginia; a photo with no scale"),
]
d = {
    "n_sheaves": Dim(4, "est.: control lines led side by side", "+-2", unit="count"),
    "sheave_d": Dim(40.0, "est.: sheave diameter", "+-12 mm"),
    "sheave_w": Dim(10.0, "est.: sheave slot width", "+-3 mm"),
    "cheek_t": Dim(4.0, "est.: cheeks between the sheaves", "+-1.5 mm"),
    "base_l": Dim(110.0, "est.: base length along the deck", "+-30 mm"),
    "base_t": Dim(8.0, "est.", "+-3 mm"),
    "height": Dim(55.0, "est.: cheek height to the axle's top", "+-15 mm"),
    "axle_d": Dim(8.0, "est.: common sheave axle", "+-2 mm"),
    "bolt_d": Dim(6.6, "est.: M6 clearance for the base bolts", "+-1 mm"),
}
v = lambda k: float(d[k].value)
n, sw, ct = int(d["n_sheaves"].value), v("sheave_w"), v("cheek_t")
W = n * sw + (n + 1) * ct
L, bt, H = v("base_l"), v("base_t"), v("height")
base = cq.Workplane("XY").box(L, W, bt, centered=(True, True, False)).edges("|Z").fillet(6.0)
body = base
xa = 10.0  # axle a little forward of center
for i in range(n + 1):
    y0 = -W / 2 + i * (sw + ct)
    cheek = (cq.Workplane("XZ").workplane(offset=-(y0 + ct))
             .moveTo(-L / 2 + 15.0, bt).lineTo(xa + v("sheave_d") / 2 + 8.0, bt)
             .threePointArc((xa + v("sheave_d") / 2 * 0.7 + 8.0, H * 0.75), (xa, H))
             .lineTo(xa - 20.0, H).close().extrude(ct))
    body = body.union(cheek)
body = body.cut(cq.Solid.makeCylinder(v("axle_d") / 2, W + 4, cq.Vector(xa, -W / 2 - 2, H - v("sheave_d") / 2 - 2), cq.Vector(0, 1, 0)))
# lightening pockets in the cheeks' lower part
for i in range(n + 1):
    y0 = -W / 2 + i * (sw + ct)
    body = body.cut(cq.Solid.makeCylinder(7.0, ct + 2, cq.Vector(-L / 2 + 38.0, y0 - 1, bt + 16.0), cq.Vector(0, 1, 0)))
for x in (-L / 2 + 8.0, L / 2 - 8.0):
    body = body.cut(cq.Solid.makeCylinder(v("bolt_d") / 2, bt + 2, cq.Vector(x, 0, -1), cq.Vector(0, 0, 1)))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="apworks-oracle-team-usa-scalmalloy-forward-organiser", sources=S, dims=d,
    name="Forward organizer of the wing sail's control system, ORACLE TEAM USA: Scalmalloy by LPBF (typical multi-sheave organizer, size est.)",
    catalog_id="apworks-oracle-team-usa-scalmalloy-forward-organiser",
    material="Scalmalloy",
    process="LPBF (APWorks), Scalmalloy (S1)",
    grade="D",
    grade_reason="S1 names the part, its system, its alloy and its 57 % weight saving, but gives no dimension; its photo has nothing of known "
                 "size. The form is a typical multi-sheave organizer.",
    plausible=["four 10 mm sheave slots between 4 mm cheeks on a 110 mm base", "a common 8 mm axle and lightening holes"],
    pins_down=["a forward organizer in the system that controls ORACLE TEAM USA's wing sail, printed by APWorks in Scalmalloy, "
               "57 % lighter than the conventional part (S1)"],
    still_guessed=["every dimension and the form", "the number of sheaves"],
    min_wall=4.0, min_hole=6.6,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.8),
    role="Organizer: leads several control lines of the wing sail side by side over sheaves to the deck or the hydraulic controls (est. "
         "from the name; S1 says it is part of the wing or sail control system).",
    method="Only the name and system are published. A base carries five cheeks with four sheave slots on a common axle; the cheeks are "
           "lightened.",
    section_suggestion="none cut: a guessed shape (grade D); the base and cheeks' lower part as an 11 mm slab (110 x 36 mm) would fit T3 at full size",
    print_note="110 x 60 x 55 mm: the whole part fits FT-1 only at 0.27x on D40. A guessed shape (grade D), so no print piece is cut until better geometry turns up.",
    notes="Shown in the Mariners' Museum's America's Cup exhibition in 2017 (S1); S1 does not say whether it raced. Scalmalloy is "
          "an Al-Mg-Sc alloy, so it is close to the lab's aluminum work.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
