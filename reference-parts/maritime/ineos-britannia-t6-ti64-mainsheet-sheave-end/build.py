"""Mainsheet sheave end printed in Ti-6Al-4V ELI by Renishaw (RenAM 500) for INEOS Britannia's T6 test boat (37th America's
Cup campaign, 2024). Grade D: Renishaw publishes its mass (1.9 kg finished, from 2.5 kg of powder) but no dimensions or
photo of it, so this is a typical sheave end (a socket for the spar and two cheeks carrying the sheave axle) sized to weigh
1.9 kg. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish, volume_mm3  # noqa: E402

S = [
    Source("S1", "INEOS Britannia: sailing towards a sustainable future with AM", "Renishaw", "2024",
           "https://www.renishaw.com/en/ineos-britannia-sailing-towards-a-sustainable-future-with-am--49519", "copyrighted, cited only",
           "the mainsheet sheave end for the T6 test boat, worked example table: billet 21.5 kg, final machined part 1.9 kg, waste 19.7 kg, "
           "buy-to-fly 11.6; AM: powder 2.5 kg, final printed part 1.9 kg, waste 0.7 kg, buy-to-fly 1.4; processing energy 453 kWh "
           "machined vs 57 kWh AM; embodied carbon ratio 7.9; the team used RenAM 500 systems for numerous metal parts on its race "
           "and test yachts. A depowdering photo on the page shows a twin-cheek part on a build plate, not identified"),
    Source("S2", "Renishaw brings AM expertise to INEOS Britannia America's Cup team", "Renishaw", "2024",
           "https://www.renishaw.com/en/renishaw-brings-am-expertise-to-ineos-britannia-americas-cup-team--49395", "copyrighted, cited only",
           "all parts built on the RenAM 500Q in Ti6Al4V ELI-406 powder; test boat T5, prototype RB1 and race boat Britannia"),
]
d = {
    "mass": Dim(1900.0, "S1 table: final part 1.9 kg (both routes); the model below is sized to about this mass", "+-0.05 kg", unit="g"),
    "socket_od": Dim(80.0, "est.: socket over the end of a carbon spar or strut", "+-20 mm"),
    "socket_id": Dim(68.0, "est.", "+-15 mm"),
    "socket_l": Dim(70.0, "est.", "+-20 mm"),
    "plate_t": Dim(12.0, "est.: end plate joining the socket and cheeks", "+-4 mm"),
    "cheek_t": Dim(10.0, "est.", "+-3 mm"),
    "cheek_w": Dim(100.0, "est.", "+-25 mm"),
    "cheek_h": Dim(150.0, "est.: to the top of the rounded end", "+-40 mm"),
    "gap": Dim(30.0, "est.: room for a sheave about 28 mm wide", "+-8 mm"),
    "axle_d": Dim(18.0, "est.: sheave axle", "+-4 mm"),
    "pin_d": Dim(10.0, "est.: line guard pin below the sheave", "+-3 mm"),
    "lighten_d": Dim(25.0, "est.: lightening hole in each cheek", "+-8 mm"),
}
v = lambda k: float(d[k].value)
pt, ct, cw, ch, g = v("plate_t"), v("cheek_t"), v("cheek_w"), v("cheek_h"), v("gap")
socket = cq.Workplane("XY").circle(v("socket_od") / 2).circle(v("socket_id") / 2).extrude(v("socket_l")).translate((0, 0, -v("socket_l")))
plate = cq.Workplane("XY").box(v("socket_od"), v("socket_od"), pt, centered=(True, True, False)).edges("|Z").fillet(10.0)
body = socket.union(plate)
r = cw / 2
for sy in (-1, 1):
    y0 = sy * (g / 2 + ct / 2)
    cheek = (cq.Workplane("XZ").workplane(offset=-y0 - ct / 2)
             .moveTo(-r, pt).lineTo(r, pt).lineTo(r, pt + ch - r).threePointArc((0, pt + ch), (-r, pt + ch - r)).close()
             .extrude(ct))
    body = body.union(cheek)
zc = pt + ch - r
holes = [(0, zc, v("axle_d")), (0, pt + 30.0, v("pin_d")), (0, pt + (ch - r) / 2 + 15.0, v("lighten_d"))]
for x, z, dia in holes:
    body = body.cut(cq.Solid.makeCylinder(dia / 2, g + 2 * ct + 4, cq.Vector(x, -(g / 2 + ct + 2), z), cq.Vector(0, 1, 0)))
SHAPE = cq.Workplane("XY").add(body.val())
vol = volume_mm3(SHAPE) / 1000.0

part = Part(
    slug="ineos-britannia-t6-ti64-mainsheet-sheave-end", sources=S, dims=d,
    name="Mainsheet sheave end, INEOS Britannia T6 test boat: Ti-6Al-4V ELI by LPBF (typical sheave end sized to the stated 1.9 kg)",
    catalog_id="ineos-britannia-t6-ti64-mainsheet-sheave-end",
    material="Ti-6Al-4V",
    process="LPBF (Renishaw RenAM 500), Ti6Al4V ELI; finish machining, polishing and heat treatment not costed (S1)",
    grade="D",
    grade_reason="S1 gives the part's mass (1.9 kg) and the powder and energy used, but no dimension, drawing or identified photo; the form "
                 "is a typical sheave end sized so the solid weighs about 1.9 kg.",
    plausible=["an 80 mm socket, a 12 mm end plate and two 10 mm cheeks 100 x 150 mm, 30 mm apart, with an 18 mm axle hole",
               "the line guard pin and lightening holes"],
    pins_down=["a mainsheet sheave end for the T6 test boat, printed in Ti6Al4V ELI on a RenAM 500 (S1, S2)",
               "1.9 kg finished, from 2.5 kg of powder (0.7 kg of AM waste), against a 21.5 kg billet for machining (S1)"],
    still_guessed=["every dimension and the form", "how it attaches to the spar or strut"],
    min_wall=6.0, min_hole=10.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.7),
    role="End fitting that carries a sheave (pulley) for the mainsheet, the main control line for the mainsail's trim (est. from the name).",
    method=f"Only the mass is published. A socket for a spar (80 mm outside, 70 mm long) is capped by a 12 mm plate carrying two cheeks "
           f"with an 18 mm sheave axle hole, a line guard pin hole and a lightening hole; the sizes were chosen so the solid is about "
           f"{vol:.0f} cm3, {vol * 4.43 / 1000:.2f} kg in Ti-6Al-4V, against the stated 1.9 kg.",
    section_suggestion="none cut: a guessed shape (grade D); the rounded top of one cheek with the axle hole (100 x 47 mm, 10 mm thick) would fit T3 at full size",
    print_note="100 x 80 x 232 mm: the whole part fits FT-1 only at 0.15x on D40. A guessed shape (grade D), so no print piece is cut until better geometry turns up.",
    notes="Raced only on the T6 test boat as far as S1 says. Renishaw's comparison: the machined route needs a billet 8.5 times the "
          "mass of the AM powder and makes 19.7 kg of swarf (S1).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
