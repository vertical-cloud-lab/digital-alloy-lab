"""Shell / B.F.E. Bonney Forge floating ball valve with printed Inconel 718 body, closure, ball and stem (PBF) and
FDM-printed PEKK seats (development, December 2025; not yet NACE certified). Reconstruction for issue 578 (grade D,
with standard-pinned flanges and mass-matched hollows): S1 states the type (floating ball), the five printed
components, the alloys and the printed and forged masses of the body and closure, but no size. The size (NPS 2,
Class 300) is our estimate from those masses; face-to-face (ASME B16.10) and flanges (ASME B16.5) then follow from the
standards, and the internal hollows are sized so the printed body and closure come close to the stated 6.3 kg and
4.7 kg. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "AM Demand Signals: What a Ball Valve From Shell, Bonney Forge Says About 3DP in Oil and Gas",
           "3DPrint.com", "2025-12-02",
           "https://3dprint.com/322157/am-demand-signals-what-a-ball-valve-from-shell-bonney-forge-says-about-3dp-in-the-oil-gas-industry/",
           "copyrighted, cited only",
           "floating ball valve; body, closure, stem and ball PBF in Inconel 718, seats FDM in PEKK; body 11.2 kg forged vs "
           "6.3 kg printed (hollow), closure 7.5 kg forged vs 4.7 kg printed (about 40% lighter); not yet NACE certified; "
           "IOGP Joint Industry Sprint 2 writing an AM valve specification; photo only, no size or class"),
    Source("S2", "ASME B16.10, Face-to-Face and End-to-End Dimensions of Valves (as tabulated by Wermac)", "ASME", "2022",
           "https://www.wermac.org/valves/dim_valves_ff.html", "copyrighted, cited only",
           "Class 300 raised-face ball valve, NPS 2: face-to-face 216 mm (8.50 in)"),
    Source("S3", "ASME B16.5, Pipe Flanges and Flanged Fittings (NPS 1/2 through NPS 24)", "ASME", "2020",
           "https://www.asme.org/codes-standards/find-codes-standards/b16-5-pipe-flanges-flanged-fittings-nps-1-2-through-nps-24-metric-inch-standard",
           "copyrighted, cited only",
           "Class 300 NPS 2 flange: OD 165.1 mm (6.50 in), thickness 22.4 mm (0.88 in, raised face included), bolt circle "
           "127.0 mm (5.00 in), 8 holes of 19.1 mm (3/4 in) for 5/8 in studs, raised face 92.1 mm (3.62 in), 1.6 mm high"),
    Source("S4", "ISO 5211, Industrial valves: part-turn actuator attachments", "ISO", "2017",
           "https://www.iso.org/standard/71119.html", "copyrighted, cited only",
           "F07 top flange: 70 mm bolt circle, 4 x M8 (used for the plausible top pad)"),
]
d = {
    "ff": Dim(216.0, "S2 (ASME B16.10 Class 300 RF ball valve, NPS 2); NPS 2 Class 300 is our estimate from S1's masses", "+-0 (if NPS 2 Class 300)"),
    "fl_od": Dim(165.1, "S3", "+-0.5"),
    "fl_t": Dim(22.4, "S3 (minimum, raised face included)", "+-1"),
    "bolt_pcd": Dim(127.0, "S3", "+-0.3"),
    "bolt_n": Dim(8, "S3", "0", unit="count"),
    "bolt_dia": Dim(19.1, "S3", "+-0.3"),
    "rf_dia": Dim(92.1, "S3", "+-0.3"),
    "rf_h": Dim(1.6, "S3", "+-0.1"),
    "bore": Dim(50.8, "est.: full-port NPS 2 bore", "+-2"),
    "ball_d": Dim(86.0, "est.: about 1.7 x bore for a floating ball", "+-6"),
    "barrel_r": Dim(58.0, "est.: barrel around the ball cavity", "+-6"),
    "cavity_r": Dim(46.0, "est.: ball plus 3 mm clearance", "+-3"),
    "cavity_half": Dim(40.0, "est.", "+-4"),
    "hub_r": Dim(40.0, "est.: flange hub", "+-5"),
    "joint_x": Dim(30.0, "est.: body-closure joint, 30 mm right of the ball center", "+-10"),
    "collar_r": Dim(72.0, "est.: bolted body-closure joint collar", "+-6"),
    "collar_w": Dim(12.0, "est.: collar width on each side of the joint", "+-3"),
    "stud_n": Dim(6, "est.", "+-2", unit="count"),
    "stud_d": Dim(11.0, "est.: M10 studs", "+-2"),
    "neck_r": Dim(24.0, "est.: stem neck", "+-4"),
    "neck_h": Dim(88.0, "est.: bore centerline to top pad face", "+-12"),
    "pad_d": Dim(90.0, "S4 (F07 pad, est. size)", "+-10"),
    "pad_t": Dim(12.0, "est.", "+-3"),
    "stem_r": Dim(8.5, "est.: 17 mm stem", "+-2"),
    "void_t": Dim(6.0, "est.: radial thickness of the barrel hollow (3 mm skins), chosen to bring the printed masses toward S1's 6.3 kg and 4.7 kg", "+-2"),
    "drain_d": Dim(2.0, "est.: powder-removal hole into each hollow, plugged after build", "+-1"),
}
v = {k: float(x.value) for k, x in d.items()}
L = v["ff"]
xf = L / 2  # raised-face plane
FO, FT, RF, RFH = v["fl_od"] / 2, v["fl_t"], v["rf_dia"] / 2, v["rf_h"]
RB, BR, CR, CH, HR = v["bore"] / 2, v["barrel_r"], v["cavity_r"], v["cavity_half"], v["hub_r"]
JX, CO, CW = v["joint_x"], v["collar_r"], v["collar_w"]
xb = xf - FT  # flange back face
BARREL_HALF = 58.0  # barrel ends where the hubs start (est., part of barrel_r's sizing)


def revolve(pts):
    return cq.Workplane("XY").polyline(pts).close().revolve(360, (0, 0, 0), (1, 0, 0))


# ---- body: left flange, hub, barrel up to the joint, half the joint collar, neck and top pad
body = revolve([(-xf, RB), (-xf, RF), (-xf + RFH, RF), (-xf + RFH, FO), (-xb, FO), (-xb, HR), (-BARREL_HALF - 6, HR),
                (-BARREL_HALF, BR), (JX - CW, BR), (JX - CW, CO), (JX, CO), (JX, RB)])
neck = cq.Workplane("XY").circle(v["neck_r"]).extrude(v["neck_h"])
pad = cq.Workplane("XY").workplane(offset=v["neck_h"] - v["pad_t"]).circle(v["pad_d"] / 2).extrude(v["pad_t"])
body = body.union(neck).union(pad)
# interior: bore and ball cavity (open at the joint, so the ball goes in from the closure side)
body = body.cut(revolve([(-xf - 1, 0), (-xf - 1, RB), (-CH, RB), (-CH, CR), (JX + 1, CR), (JX + 1, 0)]))
body = body.cut(cq.Workplane("XY").workplane(offset=10).circle(v["stem_r"] + 0.5).extrude(v["neck_h"]))
# top pad bolt holes (F07: 4 x M8 on 70 mm)
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound([
    cq.Solid.makeCylinder(3.4, 14, cq.Vector(35 * math.cos(math.radians(45 + 90 * k)), 35 * math.sin(math.radians(45 + 90 * k)), v["neck_h"] - 13))
    for k in range(4)])))
# hollows (S1 says the printed body is hollow): an annular void in the barrel wall and one in the hub, each with a drain
vt = v["void_t"]
body = body.cut(revolve([(-BARREL_HALF + 4, CR + 3), (-BARREL_HALF + 4, CR + 3 + vt), (JX - CW - 4, CR + 3 + vt), (JX - CW - 4, CR + 3)]))
body = body.cut(revolve([(-xb + 4, RB + 4), (-xb + 4, HR - 4), (-BARREL_HALF - 2, HR - 4), (-BARREL_HALF - 2, RB + 4)]))

# ---- closure: other half of the collar, barrel stub, hub, right flange; seat pocket on the inside
clos = revolve([(JX, RB), (JX, CO), (JX + CW, CO), (JX + CW, BR), (BARREL_HALF, BR), (BARREL_HALF + 6, HR), (xb, HR),
                (xb, FO), (xf - RFH, FO), (xf - RFH, RF), (xf, RF), (xf, RB)])
clos = clos.cut(revolve([(JX - 1, RB), (JX - 1, 40.0), (CH, 40.0), (CH, RB)]))
clos = clos.cut(revolve([(JX + CW + 4, RB + 5), (JX + CW + 4, BR - 4), (xb - 4, HR - 4), (xb - 4, RB + 5)]))

# flange bolt holes (8, straddling the centerlines) and joint studs
nb, pr, rb_ = int(v["bolt_n"]), v["bolt_pcd"] / 2, v["bolt_dia"] / 2
fl_holes = [cq.Solid.makeCylinder(rb_, FT + 4, cq.Vector(x0, pr * math.cos(math.radians(22.5 + 45 * k)), pr * math.sin(math.radians(22.5 + 45 * k))), cq.Vector(1, 0, 0))
            for x0 in (-xf - 2, xb - 2) for k in range(nb)]
studs_r = (CO + BR) / 2
st = [cq.Solid.makeCylinder(v["stud_d"] / 2, 2 * CW + 2, cq.Vector(JX - CW - 1, studs_r * math.cos(math.radians(30 + 60 * k)), studs_r * math.sin(math.radians(30 + 60 * k))), cq.Vector(1, 0, 0))
      for k in range(int(v["stud_n"]))]
cutters = cq.Workplane().add(cq.Compound.makeCompound(fl_holes + st))
body = body.cut(cutters)
clos = clos.cut(cutters)
# drains into the hollows (plugged after the build; plausible)
dr = v["drain_d"] / 2
body = body.cut(cq.Workplane().add(cq.Solid.makeCylinder(dr, 20, cq.Vector(-20, 0, -BR - 2), cq.Vector(0, 0, 1))))
body = body.cut(cq.Workplane().add(cq.Solid.makeCylinder(dr, 20, cq.Vector(-xb + 10, 0, -HR - 2), cq.Vector(0, 0, 1))))
clos = clos.cut(cq.Workplane().add(cq.Solid.makeCylinder(dr, 30, cq.Vector(JX + CW + 12, 0, -BR - 2), cq.Vector(0, 0, 1))))

# ---- ball (open position) and stem, separate solids with clearance
R = v["ball_d"] / 2
ball = cq.Workplane("XY").sphere(R)
ball = ball.cut(cq.Workplane("YZ").circle(RB).extrude(2 * R + 4).translate((-R - 2, 0, 0)))
ball = ball.cut(cq.Workplane("XY").box(10, 18, 14).translate((0, 0, R - 5)))
sr = v["stem_r"]
z0 = math.sqrt(R * R - sr * sr) + 0.6
stem = cq.Workplane("XY").box(9, 17, z0 - (R - 11) ).translate((0, 0, (z0 + R - 11) / 2))
stem = stem.union(cq.Workplane("XY").workplane(offset=z0).circle(sr).extrude(v["neck_h"] + 25 - z0))

vb = body.val().Volume() / 1000.0
vc = clos.val().Volume() / 1000.0
print(f"body {vb:.0f} cm3 = {vb * 8.19 / 1000:.2f} kg in IN718 (S1: 6.3 kg); closure {vc:.0f} cm3 = {vc * 8.19 / 1000:.2f} kg (S1: 4.7 kg)")
d["model_body_mass"] = Dim(round(vb * 8.19 / 1000, 2), "computed from the model in IN718 (8.19 g/cm3); S1 states 6.3 kg printed", "", unit="kg")
d["model_closure_mass"] = Dim(round(vc * 8.19 / 1000, 2), "computed from the model in IN718; S1 states 4.7 kg printed", "", unit="kg")

part = Part(
    slug="shell-bonney-forge-in718-ball-valve",
    name="Shell / B.F.E. Bonney Forge floating ball valve: printed Inconel 718 body, closure, ball and stem (PEKK seats not modeled)",
    catalog_id="shell-bonney-forge-in718-ball-valve",
    material="IN718",
    process="LPBF (powder bed fusion) for the metal parts; FDM PEKK seats",
    grade="D",
    grade_reason="S1 gives the type (floating ball), the printed components, the alloys and the printed and forged masses of the "
                 "body and closure, and one photo, but no size, class or drawing. The NPS 2 Class 300 size is our estimate "
                 "from those masses; with it, face-to-face (B16.10) and the flanges (B16.5) are standard values, the hollows are "
                 "sized to bring the model's body and closure masses toward S1's 6.3 kg and 4.7 kg (the model stays heavier; see the dimension table), and everything else (barrel, "
                 "joint, neck, hollows' shape, ball and stem) is a typical two-piece floating ball valve.",
    sources=S,
    dims=d,
    plausible=["NPS 2 Class 300 size (from the masses)", "two-piece body with a bolted joint collar 30 mm from the ball center",
               "annular hollows in the barrel, hub and closure walls with 2 mm powder drains", "86 mm ball with 3 mm cavity clearance",
               "F07-style top pad and a 17 mm stem with a tang in the ball slot"],
    pins_down=["floating ball valve; IN718 body, closure, ball and stem by powder bed fusion; PEKK seats by FDM (S1)",
               "printed body 6.3 kg (forged 11.2 kg) and printed closure 4.7 kg (forged 7.5 kg) (S1)",
               "with NPS 2 Class 300: face-to-face 216 mm and the B16.5 flanges (S2, S3)"],
    still_guessed=["the valve size and class", "the shape and placement of the hollows (S1 says only 'hollow')",
                   "barrel, joint and neck proportions", "seat pockets and the stem seal"],
    min_wall=3.0,
    min_hole=v["drain_d"],
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.3, 0.7),
    role="Sour-service isolation valve for oil and gas and chemicals plants: Shell's printed Inconel 718 floating ball valve, "
         "with a hollow body and closure about 40% lighter than forged, built with B.F.E. Bonney Forge as a step toward an "
         "IOGP specification for printed valves and NACE acceptance of printed 718 (S1).",
    method="""
1. S1 gives the type (floating ball), the printed parts and alloys, and the masses: body 6.3 kg printed vs 11.2 kg forged, closure 4.7 kg vs 7.5 kg.
2. Size: a flanged two-piece floating ball valve whose body and closure weigh about 18.7 kg forged is an NPS 2 Class 300 valve (our estimate). With that, ASME B16.10 gives 216 mm face-to-face and B16.5 gives the 165.1 mm flanges with eight 19.1 mm holes on 127 mm and a 92.1 mm raised face (S2, S3).
3. The body is revolved (flange, hub, 116 mm barrel, joint collar) with a stem neck and top pad; the closure is the other half of the collar, a hub and flange. Annular hollows with 3-4 mm skins in the barrel, hub and closure walls bring the model's masses toward S1's; the model's body and closure masses in IN718 are in the dimension table (`model_body_mass`, `model_closure_mass`). They stay above S1's 6.3 and 4.7 kg, so the real hollows are larger than ours or the valve is a size smaller.
4. The ball (86 mm, full 50.8 mm bore, open position) and stem are separate solids. The PEKK seats are not modeled.
""",
    section_suggestion="a 104 x 40 mm slab through one flange, the hub hollow and the bore (10 mm thick) on T3 at full size; "
                       "or the closure's hub hollow and drain on D40",
    print_note="""
The valve is 216 x 165 x 190 mm, far larger than FT-1's beds. A full-size slab through one flange, its hub hollow and the bore
fits T3 and tests the closed internal hollow with its 2 mm powder drain, which is the feature S1 credits for the 40% mass
saving: an enclosed void in a pressure wall has to come out clean of powder and be inspected (CT) before the drain is plugged.
""",
)

if __name__ == "__main__":
    shape = cq.Workplane("XY").add(cq.Compound.makeCompound([body.val(), clos.val(), ball.val(), stem.val()]))
    finish(part, shape, HERE, tol=0.05, angtol=0.2)
