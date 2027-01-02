"""Aluminum bronze cover ("cover box") for a cable junction box aboard MV Asterix, cold spray printed and machined ashore
by the University of Tennessee's DARC and the Tennessee Army National Guard on a SPEE3D Expeditionary Manufacturing Unit
(reachback from Knoxville) and installed on the ship during RIMPAC 2026.
Grade C: two SPEE3D photos show the cover fitted (head-on) and in a hand beside the opened box; the outline (a round lid
with two diagonal bolt ears, a flat rim, a domed center with a flat top boss, a gasket ring and a bowl-shaped inside) is
read from them, and the size is scaled from the fingers holding it and from the bolt heads (taken as M8). Wall, depth and
height are estimates. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

PHOTO = "https://www.spee3d.com/wp-content/uploads/2026/08/"
S = [
    Source("S1", "SPEE3D joint-force partners use cold spray to produce parts at sea", "SPEE3D", "2026-08-25",
           "https://www.spee3d.com/spee3d-joint-force-partners-use-cold-spray-to-produce-parts-at-sea/", "copyrighted, cited only",
           "32 parts at RIMPAC 2026 (24 by reachback at the Knoxville Armory, 8 at sea aboard MV Asterix), 29 heat treated and "
           "machined; caption: the aluminium bronze cover box printed and machined by UTK DARC and TNARNG and installed on MV Asterix"),
    Source("S2", "Photo: aluminium bronze cover box installed on MV Asterix (RIMPAC 2026)", "SPEE3D", "2026-08",
           PHOTO + "Aluminium-Bronze-cover-box_RIMPAC-2026-TNARNG-UTK-DARC-1200x1600.jpg", "copyrighted, cited only",
           "the cover bolted on the box, seen head-on (1200 x 1600 px): round body, two diagonal ears with 8.8 hex bolts, a flat "
           "rim, a domed center and a flat top boss"),
    Source("S3", "Photo: the cover in a hand beside the opened junction box", "SPEE3D", "2026-08",
           PHOTO + "Aluminium-Bronze-cover-box_RIMPAC-2026-TNARNG-UTK-DARC-2.jpg", "copyrighted, cited only",
           "the underside (768 x 1024 px): a black gasket ring near the rim, a bowl-shaped inside, the bolts through the ears; "
           "the bronze box with a terminal block and cable glands"),
    Source("S4", "Aluminum Bronze (material page)", "SPEE3D", "accessed 2026-12-18",
           "https://www.spee3d.com/material/cual8-2/", "copyrighted, cited only",
           "SPEE3D's cold spray aluminum bronze: Al 7-8 %, Cu balance; heat treated YS 165 MPa, UTS 350 MPa (XY) and 300 MPa (Z), "
           "elongation 16 % (XY) and 9 % (Z), 95 HB, corrosion rate 0.048 mm/yr"),
    Source("S5", "Cold spray metal 3D printing goes to sea", "Marine Link", "2026-08-19",
           "https://www.marinelink.com/news/cold-spray-metal-d-printing-goes-sea-542225", "copyrighted, cited only",
           "the same captions; the EMU is an XSPEE3D printer with a SPEE3Dcell post-processing and machining unit"),
    Source("S6", "SPEE3D's cold spray AM helps to produce 32 mission-critical parts at sea", "3D ADEPT Media", "2026-08-31",
           "https://3dadept.com/spee3ds-cold-spray-am-helps-to-produce-32-mission-critical-parts-at-sea/", "copyrighted, cited only",
           "the two photos, described as a bronze cover fitted to an electrical enclosure"),
]
# Scale. S2 (head-on, 1200 x 1600 px): the round body is about 343 px across and the hex bolt heads about 45 px; with the
# bolts taken as M8 (13 mm across flats, 14.4 mm across corners) that is about 0.30 mm/px and a body about 102 mm across.
# S3 (768 x 1024 px): the body's long axis is about 233 px, the fingers wrapped round it 40-47 px wide (17-18 mm), so
# about 0.40 mm/px and a body about 92 mm across; the bolt shanks (about 21 px) read as 8 mm give 89 mm. Taken as 95 mm.
DIA = 95.0
d = {
    "dia": Dim(DIA, "S2 and S3 photos: scaled from the M8 bolt heads (S2, about 102 mm) and the fingers and bolt shanks (S3, 89-92 mm)", "+-10 %"),
    "flange_t": Dim(6.0, "S3 photo: rim and ear edge about 5 mm at the bolt-shank scale; est.", "+-2 mm"),
    "dome_d": Dim(68.0, "S2 photo: the dome starts at about 0.67 of the body diameter (64 mm); drawn at 68 mm so the bowl inside keeps a wall", "+-6 mm"),
    "boss_d": Dim(25.6, "S2 photo: flat top boss about 0.27 of the body diameter", "+-3 mm"),
    "height": Dim(24.0, "est.: the dome's rise is not visible head-on; S3's bowl looks about a fifth of the diameter deep", "+-6 mm"),
    "cup_d": Dim(60.0, "S3 photo: bowl mouth inside the gasket seat (0.62-0.77 of the body diameter); drawn at 0.63", "+-8 mm"),
    "cup_depth": Dim(18.0, "est.: S3's bowl, leaving a 6 mm top", "+-5 mm"),
    "gasket_id": Dim(79.0, "S3 photo: gasket inner edge about 0.83 of the body diameter", "+-5 mm"),
    "gasket_od": Dim(87.4, "S3 photo: gasket outer edge about 0.92 of the body diameter", "+-5 mm"),
    "gasket_seat": Dim(1.5, "est.: depth of the gasket seat (the gasket itself is not modeled)", "+-1 mm"),
    "bolt_r": Dim(51.5, "S2 photo: bolt centers about 0.54 of the body diameter from the center", "+-4 mm"),
    "ear_r": Dim(9.5, "S2 photo: ear end radius, about 1.4 bolt-head widths across", "+-2 mm"),
    "bolt_hole": Dim(9.0, "M8 clearance (ISO 273 medium), for the 8.8 hex bolts in S2", "+-0.5 mm"),
}
v = lambda k: float(d[k].value)
R, t, H = v("dia") / 2, v("flange_t"), v("height")
rd, rb, rc, zc = v("dome_d") / 2, v("boss_d") / 2, v("cup_d") / 2, v("cup_depth")
# Body of revolution about Z, gasket face at z = 0 and the dome up. Outer: flat rim, a convex dome, a flat boss on top.
# Inner: a bowl from the 60 mm mouth to a flat floor 18 mm up.
body = (cq.Workplane("XZ").moveTo(rc, 0).lineTo(R, 0).lineTo(R, t).lineTo(rd, t)
        .threePointArc((rd - 0.45 * (rd - rb), t + 0.72 * (H - t)), (rb, H)).lineTo(0, H).lineTo(0, zc)
        .lineTo(rc - 14.0, zc).threePointArc((rc - 3.5, zc - 5.5), (rc, 4.0)).close()
        .revolve(360, (0, 0, 0), (0, 1, 0)))
# two ears on the X axis (S2 shows them on a diagonal; the angle is arbitrary here), as thick as the rim; the neck is
# 1 mm narrower than the end circle so the two never meet tangentially (an open mesh edge otherwise)
for sx in (1, -1):
    ear = (cq.Workplane("XY").center(sx * (v("bolt_r") + R - 8.0) / 2, 0).rect(v("bolt_r") - R + 8.0, 2 * v("ear_r") - 1.0).extrude(t)
           .union(cq.Workplane("XY").center(sx * v("bolt_r"), 0).circle(v("ear_r")).extrude(t)))
    body = body.union(ear)
    body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(sx * v("bolt_r"), 0).circle(v("bolt_hole") / 2).extrude(t + 2))
# gasket seat on the underside
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("gasket_od") / 2).circle(v("gasket_id") / 2).extrude(v("gasket_seat") + 1))
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="rimpac2026-asterix-al-bronze-junction-box-cover", sources=S, dims=d,
    name="Junction box cover ('cover box'), MV Asterix at RIMPAC 2026: aluminum bronze, cold spray printed and machined ashore",
    catalog_id="rimpac2026-asterix-al-bronze-junction-box-cover",
    material="CuAl8 (C61000)",
    process="cold spray (SPEE3D XSPEE3D in an Expeditionary Manufacturing Unit, reachback at the Knoxville Armory), heat treated and machined (S1)",
    grade="C",
    grade_reason="the outline and features are read from two SPEE3D photos (S2, S3); the size is scaled from the bolt heads (taken as M8) "
                 "and the fingers holding the cover, which agree within 15 %; the height, dome and walls are estimates.",
    plausible=["rim and ears 6 mm thick", "dome 24 mm tall, bowl 18 mm deep with a 6 mm top", "a 1.5 mm gasket seat",
               "CuAl8 (C61000) as the density key: S1 says 'aluminium bronze', and SPEE3D's aluminum bronze is Al 7-8 %, Cu balance (S4)"],
    pins_down=["a round lid with two diagonal bolt ears, a flat rim, a domed center and a flat top boss (S2)",
               "a gasket ring near the rim and a bowl-shaped inside (S3)", "bolted to a bronze cable junction box with 8.8 hex bolts (S2, S3)",
               "aluminum bronze, printed and machined ashore, installed on MV Asterix during RIMPAC 2026 (S1)"],
    still_guessed=["diameter (+-10 %)", "height, dome profile and wall thickness", "gasket seat", "the alloy's exact grade"],
    min_wall=4.0, min_hole=9.0,
    section_axis="y", section_at=0.0, view=(0.6, -1, 1.0),
    role="Bolted lid of a cast bronze cable junction box (gland-entry type) on a bulkhead aboard MV Asterix.",
    method="S2 shows the fitted cover head-on: the body circle is about 343 px across, the dome starts at about 0.67 of it and the flat boss "
           "spans about 0.27; the bolt centers sit at about 0.54 of the diameter from the center, on two diagonal ears. With the 8.8 bolts "
           "taken as M8 (hex heads about 45 px) the body is about 102 mm across; in S3 the fingers holding it (40-47 px, read as 17-18 mm) "
           "and the bolt shanks (about 21 px, read as 8 mm) give 89-92 mm, so 95 mm is drawn. S3 also shows the underside: a black gasket "
           "ring at about 0.83-0.92 of the diameter and a smooth bowl inside it. The dome's rise is not visible in either photo and is estimated.",
    section_suggestion="an 11 mm-thick radial slice from the axis to an ear tip (61 x 24 mm: dome, bowl, gasket seat and bolt hole) fits T3 at full size",
    print_note="122 x 95 x 24 mm with the ears: too big for FT-1 at full size. Print it at about 0.46x on T3, or a full-size "
               "11 mm-thick radial slice from the axis to an ear tip (61 x 24 mm) lying on its cut face.",
    notes="The second photo also shows the box: cast bronze, four cable entries, a terminal block inside. The hatch knob made aboard "
          "the same ship is cataloged separately.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.15)
