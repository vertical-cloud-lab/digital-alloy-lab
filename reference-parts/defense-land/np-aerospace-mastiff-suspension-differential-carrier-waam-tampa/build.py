"""Mastiff protected patrol vehicle suspension and differential carrier, printed in one piece by wire-arc DED (WAAM)
in ER100 steel wire for NP Aerospace under the UK MoD's Project TAMPA Spiral 2 (Digital Manufacturing Centre, on a
Caracol Vipra XP cell), then heat treated and machined. Reconstruction for issue 575 from the stated envelope
(540 x 500 x 500 mm) and mass (90 kg delivered, 110 kg in the printer maker's account), and from two photos of the
machined carrier: DMC's photo of the bare part and Caracol's photo of it with the suspension brackets bolted on.
Kept to a few large prisms so it builds in about a minute. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "NP Aerospace produces Mastiff suspension carrier via WAAM, cutting lead times by 50%",
           "3D Printing Industry", "2026-05-24",
           "https://3dprintingindustry.com/news/np-aerospace-produces-mastiff-suspension-carrier-via-waam-cutting-lead-times-by-50-251756/",
           "copyrighted, cited only (photos kept out of the repo)",
           "'a 540 x 500 x 500 mm structure weighing 110 kg', ER100 wire on a Caracol VIPRA XP, 60 h, heat treated "
           "and machined, 'extreme overhangs and highly complex organic surfaces'; featured photo (via Caracol, "
           "1200 x 900 px) of the machined carrier with black suspension brackets, a floor plate and a front bar "
           "bolted on: two arms with long machined top pads, an open bay between them, a six-bolt front rail"),
    Source("S2", "The additive differential: learnings from the additive manufacture of a safety-critical part via "
           "Project TAMPA", "TCT Magazine", "2026-04-03",
           "https://www.tctmagazine.com/the-additive-differential-learnings-from-the-additive-manufacture-of-a-safety-critical-part-via-project-tampa/",
           "copyrighted, cited only", "'a 90kg suspension & differential carrier', DMC's largest metal AM part; the "
           "rest is for subscribers, and its header photo shows Mastiff vehicles, not the part"),
    Source("S3", "Digital Manufacturing Centre delivers 90kg 3D printed military vehicle component", "3DPrinting.com",
           "2025-09-09",
           "https://3dprinting.com/news/digital-manufacturing-centre-delivers-90kg-3d-printed-military-vehicle-component/",
           "copyrighted, cited only", "second account of the 90 kg and about 500 mm figures (page refused the runner, "
           "403; same text as S4's release)"),
    Source("S4", "Digital Manufacturing Centre (DMC) announces successful delivery of UK's Project TAMPA Spiral 2 "
           "component to NP Aerospace (photo captioned 'DMC manufactured Mastiff Suspension & Differential Carrier "
           "for NP Aerospace')", "Joint Forces News (DMC release and photo)", "2025-09",
           "https://www.joint-forces.com/?p=84987", "copyrighted (photo (c) DMC), cited only",
           "'a 3D printed 90kg Mastiff suspension and differential carrier', 'each side is approximately 500mm in "
           "cube dimensions', wire arc DED, existing performance to be replicated (no redesign); photo (900 x 600 px) "
           "of the bare machined carrier from the front right: shape and proportions are read from it"),
]
d = {
    # envelope (stated) and its assignment to axes (est.)
    "width_x": Dim(540.0, "S1 'a 540 x 500 x 500 mm structure' (stated); the 540 is taken across the two arms "
                          "(est.: the widest direction in the S1 and S4 photos)", "+-2 % (which axis: est.)"),
    "depth_y": Dim(500.0, "S1 (stated); along the arms' top pads (est.)", "+-2 %"),
    "height_z": Dim(500.0, "S1 (stated); S4 'each side is approximately 500mm'", "+-2 %"),
    "mass_delivered": Dim(90.0, "S4 (DMC's release), S2 'a 90kg ... carrier' (stated)", "+-10 %", unit="kg",
                          note="S1 says 110 kg; read here as the as-printed mass before machining (est.), so the "
                               "machined model aims at about 90-100 kg"),
    # arms and pads (S4 photo proportions, scaled from the envelope)
    "pad_w": Dim(80.0, "S4 photo: each arm's machined top pad is about 0.15 of the width across the arms", "+-20 %"),
    "pad_h": Dim(50.0, "S4 photo: pad depth about 0.1 of the height", "+-25 %"),
    "pad_notch": Dim(70.0, "S4 photo: a rectangular notch at the back of each pad's inner edge, about 0.14 of the "
                           "pad length long and half the pad wide", "+-30 %"),
    "web_t": Dim(16.0, "est.: the arm and cradle webs (S4's dark as-deposited faces) are not measurable in the photos; "
                       "16 mm, a few WAAM beads, brings the model to about the stated mass", "+-40 %"),
    "web_inset": Dim(15.0, "S4 photo: the arm web sits a little inside the pad's outer face", "+-10 mm"),
    "cradle_r": Dim(150.0, "S4 photo: the arms' inner faces turn into the floor of the bay through a bend of about "
                           "0.3 of the height", "+-30 %"),
    "back_top": Dim(110.0, "S4 photo: under the pad the arm web reaches about 0.72 of the pad length from the front; "
                           "the pad overhangs the rest (the 'extreme overhangs' of S1)", "+-30 %",
                    note="y of the web's back edge just under the pads (front edge at y = -250)"),
    "back_waist": Dim(-60.0, "S4 photo: at mid-height the arm narrows to about 0.38 of the pad length (the concave, "
                             "hourglass back edge)", "+-40 mm"),
    "back_bottom": Dim(-20.0, "S4 photo: the bay floor stops a short way behind the front rail; the concrete floor "
                              "shows through the bay behind it", "+-40 mm"),
    "front_col_w": Dim(55.0, "S4 photo: machined column down each arm's front edge, with holes in its front face, "
                             "about 0.1 of the width", "+-25 %"),
    "front_col_d": Dim(50.0, "S4 photo: column depth about 0.1 of the depth", "+-25 %"),
    "rail_d": Dim(65.0, "S1/S4 photos: the front rail joining the arms' feet, about 0.13 of the depth", "+-25 %"),
    "rail_h": Dim(72.0, "S1/S4 photos: rail height about 0.15 of the height", "+-25 %"),
    "rail_holes": Dim(6, "S1 (six bolts hold a black bar to it) and S4 (six holes in its front face)", "exact",
                      unit="holes"),
    "bolt_d": Dim(17.0, "est.: M16 clearance (or tapped M16); the holes read about 0.03 of the rail length", "+-4 mm"),
    "lug_d": Dim(56.0, "S4 photo: lobed bolting flange along the lower back edge of each arm, lobes about 0.1 of "
                       "the height across", "+-25 %"),
    "lug_n": Dim(3, "S4 photo: three lobes with a hole each on the left arm (four holes on the right arm's outer face); "
                    "drawn on the straight part of each arm, at z = 175, 255 and 335 mm (est.)",
                 "+-1", unit="lobes"),
}
v = lambda k: float(d[k].value)
W, DP, H = v("width_x"), v("depth_y"), v("height_z")
pw, ph, t = v("pad_w"), v("pad_h"), v("web_t")
y0, y1 = -DP / 2, DP / 2
z_pad = H - ph
xo = W / 2 - v("web_inset")  # outer face of the arm webs
rc = v("cradle_r")

# 1. the U-shaped web (arms plus the floor of the bay), section in XZ, extruded along Y, then cut to the arms'
#    hourglass side profile (YZ)
def u_section(xh, r, z_top):
    """Closed U outline: |x| <= xh, from z=0 to z_top, bottom corners rounded with radius r."""
    return (cq.Workplane("XZ").moveTo(-xh, z_top).lineTo(-xh, r).threePointArc((-xh + r * 0.2929, r * 0.2929),
            (-xh + r, 0)).lineTo(xh - r, 0).threePointArc((xh - r * 0.2929, r * 0.2929), (xh, r))
            .lineTo(xh, z_top).close())


outer = u_section(xo, rc, z_pad + 1).extrude(DP / 2, both=True)  # both=True spans y0..y1
inner = (u_section(xo - t, rc - t, z_pad + 10).extrude(DP / 2 + 5, both=True)
         .translate((0, 0, t)))
web = outer.cut(inner)
side = (cq.Workplane("YZ").moveTo(y0, 0).lineTo(y0, z_pad + 1).lineTo(v("back_top"), z_pad + 1)
        .threePointArc((v("back_waist"), 0.5 * z_pad), (v("back_bottom"), 0)).close()
        .extrude(W / 2 + 10, both=True))
body = web.intersect(side)


def back_edge_y(z):
    """y of the arms' concave back edge at height z: the circle through the three arc points of the side profile."""
    import math
    (ya, za), (yb, zb), (yc, zc) = (v("back_top"), z_pad + 1), (v("back_waist"), 0.5 * z_pad), (v("back_bottom"), 0.0)
    a1, b1, c1 = 2 * (yb - ya), 2 * (zb - za), yb ** 2 - ya ** 2 + zb ** 2 - za ** 2
    a2, b2, c2 = 2 * (yc - yb), 2 * (zc - zb), yc ** 2 - yb ** 2 + zc ** 2 - zb ** 2
    det = a1 * b2 - a2 * b1
    y0c, z0c = (c1 * b2 - c2 * b1) / det, (a1 * c2 - a2 * c1) / det
    r = math.hypot(ya - y0c, za - z0c)
    return y0c - math.sqrt(r * r - (z - z0c) ** 2)

# 2. top pads (full depth), with the back notch on the inner edge and tapped holes
for sx in (-1, 1):
    xc = sx * (W / 2 - pw / 2)
    pad = cq.Workplane("XY").box(pw, DP, ph).translate((xc, 0, z_pad + ph / 2))
    notch = (cq.Workplane("XY").box(pw / 2 + 1, v("pad_notch"), ph / 2 + 1)
             .translate((sx * (W / 2 - pw + pw / 4 - 0.5), y1 - 60 - v("pad_notch") / 2, H - ph / 4 + 0.5)))
    pad = pad.cut(notch)
    for yy in (-200, -110, -20, 70, 160):
        for dx in (-pw / 4, pw / 4):
            if yy == 160 and dx * sx < 0:
                continue  # that spot is in the notch
            pad = pad.cut(cq.Workplane("XY").circle(7.0).extrude(32).translate((xc + dx, yy, H - 32)))
    for zz in (H - ph / 2,):  # holes in the pad's front end face
        for dx in (-pw / 4, pw / 4):
            pad = pad.cut(cq.Workplane("XZ").center(xc + dx, zz).circle(7.0).extrude(-35).translate((0, y0, 0)))
    body = body.union(pad)

    # 3. machined column down the front edge of each arm, with holes in its front face
    cw, cd = v("front_col_w"), v("front_col_d")
    col = cq.Workplane("XY").box(cw, cd, z_pad + 1).translate((sx * (W / 2 - cw / 2), y0 + cd / 2, (z_pad + 1) / 2))
    for zz in (150, 260, 370):
        col = col.cut(cq.Workplane("XZ").center(sx * (W / 2 - cw / 2), zz).circle(v("bolt_d") / 2).extrude(-40)
                      .translate((0, y0, 0)))
    body = body.union(col)

    # 4. lobed bolting flange along the lower back edge of each arm (bolt axes along X)
    xf = sx * (xo - t / 2)
    for zz in (175, 255, 335):  # on the straight part of the arm (above the bend), straddling the back edge
        ye = back_edge_y(zz)
        lug = (cq.Workplane("YZ").center(ye + 22, zz).circle(v("lug_d") / 2).extrude(t / 2 + 6, both=True)
               .translate((xf, 0, 0)))
        lug = lug.union(cq.Workplane("YZ").center(ye - 4, zz).rect(52, v("lug_d")).extrude(t / 2 + 6, both=True)
                        .translate((xf, 0, 0)))
        lug = lug.cut(cq.Workplane("YZ").center(ye + 22, zz).circle(v("bolt_d") / 2).extrude(t, both=True)
                      .translate((xf, 0, 0)))
        body = body.union(lug)

# 5. front rail joining the arms' feet, six holes in its front face
rd, rh = v("rail_d"), v("rail_h")
rail = cq.Workplane("XY").box(W, rd, rh).translate((0, y0 + rd / 2, rh / 2))
for i in range(6):
    xx = -200 + 80 * i
    rail = rail.cut(cq.Workplane("XZ").center(xx, rh / 2).circle(v("bolt_d") / 2).extrude(-40).translate((0, y0, 0)))
body = body.union(rail)

mass_note = "machined model"
part = Part(
    slug="np-aerospace-mastiff-suspension-differential-carrier-waam-tampa",
    name="Mastiff suspension and differential carrier, wire-arc DED (WAAM) in ER100 steel for NP Aerospace (UK MoD "
         "Project TAMPA Spiral 2)",
    catalog_id="np-aerospace-mastiff-suspension-differential-carrier-waam-tampa", material="HSLA steel",
    process="Wire-arc DED (WAAM, ER100 wire, Caracol Vipra XP), heat treated and machined",
    grade="C",
    grade_reason="the envelope (540 x 500 x 500 mm) and mass (90 kg delivered, 110 kg in the printer maker's account) "
                 "are stated (S1, S4); the layout is read from DMC's photo of the bare machined carrier (S4) and "
                 "Caracol's photo of it with the suspension brackets on (S1), and every feature is a proportion of "
                 "the envelope. The webs' thickness is not visible and was set so the model weighs about what the "
                 "sources say. The organic WAAM surfaces are drawn as flat webs and round bends.",
    sources=S, dims=d,
    plausible=["flat webs of one thickness for the as-deposited arm and floor surfaces (the real ones are organic "
               "and vary)", "hole sizes and positions, and the pad notch", "which axis carries the 540 mm",
               "the lobed flanges as three plain lugs per arm"],
    pins_down=["two arms with long machined top pads, joined at the bottom by a floor that bends up into them and by "
               "a front rail with six bolt holes; the bay between the arms is open at the top and behind the floor "
               "(S4 photo)", "the arms' back edges are concave, so the pads overhang them (S4 photo; S1 'extreme "
               "overhangs')", "envelope 540 x 500 x 500 mm (S1) and mass 90-110 kg (S1, S4)", "ER100 wire, WAAM on a "
               "Caracol Vipra XP, 60 h, heat treated and machined (S1)"],
    still_guessed=["the web thickness and every bolt size", "the pads' exact length and the bay's depth",
                   "the hidden faces (the outer faces of the far arm, the underside)",
                   "whether the 90 kg and 110 kg figures are the same part before and after machining"],
    min_wall=t, min_hole=14.0, section_axis="y", section_at=-120.0, view=(1.1, -1.4, 0.9),
    role="Structural carrier between the Mastiff 6x6 protected patrol vehicle's hull and its running gear: it holds "
         "the differential in the bay between its arms and carries the suspension brackets bolted to its sides "
         "(S1, S4). A safety-critical part that the MoD's Project TAMPA Spiral 2 chose to show that AM can replace a "
         "cast, forged or fabricated structure of this size with no redesign (S4).",
    method="""
1. S1 and S4 state the envelope, 540 x 500 x 500 mm, and the mass, 110 kg (S1, from the printer maker) or 90 kg
   (S4, DMC's own release); 110 kg is read as the as-printed mass and 90 kg as the machined part (est.).
2. DMC's photo of the bare carrier (S4) shows it from the front right: two arms, each with a long machined top pad
   running front to back, joined at the bottom by a floor that bends up into the arms and by a front rail with six
   holes in its front face. The arms' back edges are concave (an hourglass in side view), so the pads overhang
   them; a lobed bolting flange runs along the lower back edge of each arm. The bay between the arms is open, and the
   concrete floor shows through it behind the bay floor. Caracol's photo (S1) shows the same carrier with black
   suspension brackets on both arms, a black floor plate with two large holes and a black bar held to the front
   rail by six bolts; those bolted-on parts are not modeled.
3. The 540 mm is taken across the arms. Each feature is a proportion of the envelope read from S4. The web
   thickness, which no photo shows, is 18 mm, which brings the model to about the stated mass.
4. The model is a U-shaped web (arms and bay floor, extruded front to back and cut to the hourglass side profile),
   two pads, two front columns, six lugs and the front rail: a few large prisms, so it builds in about a minute.
""",
    section_suggestion="a full-size 46 x 106 x 11 mm slice off the top of one pad with two of its 14 mm holes, on "
                       "the T3 plate; the whole carrier fits only at about 0.03x",
    print_note="""
At 540 x 500 x 500 mm the carrier is far beyond FT-1: whole, it fits only at about 0.03x, which loses every
feature. Useful full-size pieces are a 46 x 106 x 11 mm slice off the top of one pad (its outer half, two of its
14 mm holes) on the T3 plate, or a 47 mm wide, 11 mm thick slice of the front rail with one of its six bolt holes.
The real part is ER100 steel by wire-arc DED; FT-1's 316L or AlSi10Mg test the geometry only, and a WAAM part's
bead-scale surfaces and residual stresses are not reproduced by LPBF.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.15, angtol=0.3)
