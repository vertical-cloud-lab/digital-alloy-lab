"""Shell / B.F.E. Bonney Forge floating ball valve with printed Inconel 718 body, closure, ball and stem (PBF) and
FDM-printed PEKK seats (development, December 2025; not yet NACE certified). Reconstruction for issue 578 (grade C):
S1's photos show four-bolt flanges and a face-to-face of 1.14 flange diameters, which makes it an NPS 2 Class 150
valve (B16.10: 178 mm face to face; B16.5: 152.4 mm flanges, ratio 1.17; NPS 1-1/2 would be 1.30). The flanges and
face-to-face are then standard values, and the body and closure profile (hubs, barrel, bolted joint collar, stem boss)
is measured from S1's side photo and scaled to the 152.4 mm flange. The ball cavity, seats and the hollows S1 mentions
are not visible and stay estimates. Run through the build wrapper only.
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
           "IOGP Joint Industry Sprint 2 writing an AM valve specification; no size or class stated. Three photos: the valve "
           "from the side, flanges up and down (817 x 1080 px; read for the profile), the valve in an isometric view (four "
           "bolt holes per flange, raised faces, the bore) and the 2023 gate valves"),
    Source("S2", "ASME B16.10, Face-to-Face and End-to-End Dimensions of Valves (as tabulated by Wermac)", "ASME", "2022",
           "https://www.wermac.org/valves/dim_valves_ff.html", "copyrighted, cited only",
           "Class 150 raised-face ball valves, long and short pattern: NPS 1-1/2 165 mm, NPS 2 178 mm, NPS 3 203 mm"),
    Source("S3", "ASME B16.5, Pipe Flanges and Flanged Fittings (NPS 1/2 through NPS 24)", "ASME", "2020",
           "https://www.asme.org/codes-standards/find-codes-standards/b16-5-pipe-flanges-flanged-fittings-nps-1-2-through-nps-24-metric-inch-standard",
           "copyrighted, cited only",
           "Class 150 NPS 2 flange: OD 152.4 mm (6.00 in), minimum thickness 17.5 mm (0.69 in, raised face included), bolt "
           "circle 120.7 mm (4.75 in), 4 holes of 19.1 mm (3/4 in) for 5/8 in bolts, raised face 92.1 mm (3.62 in), 1.6 mm "
           "high; Class 150 NPS 1-1/2 is 127 mm across and NPS 3 190.5 mm, all with four bolts (Class 300 NPS 2 has eight)"),
]
# Side-photo scale (S1, 817 x 1080 px): the flanges are 437 px across = 152.4 mm (0.349 mm/px, radii) and their faces
# 500 px apart = 177.8 mm (0.356 mm/px, along the bore). The camera tilt is under 5 degrees (face ellipses 18 px deep).
d = {
    "ff": Dim(177.8, "S2 (B16.10 Class 150 ball valve, NPS 2); NPS 2 Class 150 from S1's photos (four-bolt flanges; face to face "
                     "1.14 x the flange OD measured, against 1.17 for NPS 2, 1.30 for NPS 1-1/2 and 1.07 for NPS 3)", "0"),
    "fl_od": Dim(152.4, "S3 (B16.5 Class 150 NPS 2)", "+-0.5"),
    "fl_t": Dim(17.5, "S3 (minimum, raised face included); the side photo reads 15-16 mm", "+-1.5"),
    "bolt_pcd": Dim(120.7, "S3", "+-0.3"),
    "bolt_n": Dim(4, "S3; four holes on each flange in S1's isometric photo", "0", unit="count"),
    "bolt_dia": Dim(19.1, "S3", "+-0.3"),
    "rf_dia": Dim(92.1, "S3; S1's isometric photo shows raised faces about 0.6 of the flange OD", "+-0.3"),
    "rf_h": Dim(1.6, "S3", "+-0.1"),
    "bore": Dim(50.8, "S1 isometric photo: the bore is about 0.33 of the flange OD (50 mm); full-port NPS 2", "+-2"),
    "body_hub_r": Dim(40.8, "S1 side photo: 117 px from the axis behind the body flange", "+-1.5"),
    "body_hub_x": Dim(-58.3, "S1 side photo: hub ends 150 px from the body flange face", "+-2"),
    "barrel_r": Dim(52.3, "S1 side photo: 150 px from the axis, 142 to 182 px from the body flange face", "+-1.5"),
    "barrel_x0": Dim(-38.4, "S1 side photo", "+-2"),
    "barrel_x1": Dim(-24.2, "S1 side photo", "+-2"),
    "shoulder_r": Dim(63.5, "S1 side photo: 182 px, 242 px from the body flange face", "+-1.5"),
    "collar_r": Dim(67.6, "S1 side photo: the bolted joint collar, 194 px from the axis", "+-1.5"),
    "collar_x0": Dim(4.3, "S1 side photo: collar from 262 to 342 px below the body flange face (28.4 mm wide)", "+-2"),
    "collar_x1": Dim(32.7, "S1 side photo", "+-2"),
    "joint_x": Dim(18.5, "S1 side photo: the joint taken at the collar's middle", "+-4"),
    "clos_hub_r": Dim(40.0, "S1 side photo: 115 px from the axis in front of the closure flange", "+-1.5"),
    "clos_hub_x": Dim(46.9, "S1 side photo: the closure hub starts 382 px from the body flange face", "+-2"),
    "ball_x": Dim(-10.4, "S1 side photo: the stem axis 222 px from the body flange face (the ball center sits on it)", "+-3"),
    "neck_r": Dim(19.0, "S1 side photo: the stem boss is about 37 mm wide along the bore", "+-3"),
    "neck_h": Dim(72.0, "est.: boss top; S1's side photo puts the stem top with the lever hub 84 mm from the bore axis", "+-6"),
    "stem_top": Dim(84.0, "S1 side photo: 242 px from the axis", "+-3"),
    "ball_d": Dim(86.0, "est.: about 1.7 x bore for a floating ball", "+-6"),
    "cavity_r": Dim(46.0, "est.: ball plus 3 mm clearance (spherical toward the body flange, cylindrical to the joint)", "+-3"),
    "seat_r": Dim(40.0, "est.: seat pocket in the closure", "+-3"),
    "stem_r": Dim(8.5, "est.: 17 mm stem", "+-2"),
    "void_t": Dim(4.0, "est.: radial thickness of the hub hollows (3-4 mm skins). S1 says only that the printed body is hollow; the "
                       "photo-scaled profile is already lighter than S1's printed masses when solid (about 5.5 and 4.4 kg against "
                       "6.3 and 4.7 kg), so the hollows are kept thin", "+-2"),
    "stud_n": Dim(6, "est.: joint studs", "+-2", unit="count"),
    "stud_d": Dim(11.0, "est.: M10 studs", "+-2"),
    "drain_d": Dim(2.0, "est.: powder-removal hole into each hollow, plugged after build", "+-1"),
}
v = {k: float(x.value) for k, x in d.items()}
L = v["ff"]
xf = L / 2  # raised-face plane
FO, FT, RF, RFH = v["fl_od"] / 2, v["fl_t"], v["rf_dia"] / 2, v["rf_h"]
RB = v["bore"] / 2
xb = xf - FT  # flange back face
BX, JX = v["ball_x"], v["joint_x"]
CR, R = v["cavity_r"], v["ball_d"] / 2


def revolve(pts):
    return cq.Workplane("XY").polyline(pts).close().revolve(360, (0, 0, 0), (1, 0, 0))


# ---- body: flange, hub, cone, barrel, shoulder, half the joint collar; then the stem boss
body = revolve([(-xf, RB), (-xf, RF), (-xf + RFH, RF), (-xf + RFH, FO), (-xb, FO), (-xb, v["body_hub_r"]),
                (v["body_hub_x"], v["body_hub_r"]), (v["barrel_x0"], v["barrel_r"]), (v["barrel_x1"], v["barrel_r"]),
                (v["collar_x0"] - 7.1, v["shoulder_r"]), (v["collar_x0"], v["collar_r"]), (JX, v["collar_r"]), (JX, RB)])
neck = cq.Workplane("XY").center(BX, 0).circle(v["neck_r"]).extrude(v["neck_h"])
body = body.union(neck)
# interior: bore, spherical ball cavity, and a cylindrical cavity from the ball center to the joint (the ball goes in from
# the closure side)
body = body.cut(revolve([(-xf - 1, 0), (-xf - 1, RB), (JX + 1, RB), (JX + 1, 0)]))
body = body.cut(cq.Workplane("XY").sphere(CR).translate((BX, 0, 0)))
body = body.cut(revolve([(BX, 0), (BX, CR), (JX + 1, CR), (JX + 1, 0)]))
body = body.cut(cq.Workplane("XY").workplane(offset=10).center(BX, 0).circle(v["stem_r"] + 0.5).extrude(v["neck_h"]))
# hub hollow (S1: the printed body is hollow), kept clear of the spherical cavity, with a 3 mm skin to the outside
vt = v["void_t"]
x_void1 = BX - math.sqrt(CR ** 2 - (RB + 4 + vt + 3) ** 2) - 3
body = body.cut(revolve([(-xb + 3, RB + 4), (-xb + 3, RB + 4 + vt), (x_void1, RB + 4 + vt), (x_void1, RB + 4)]))

# ---- closure: other half of the collar, step-down, hub and flange; seat pocket on the inside
clos = revolve([(JX, RB), (JX, v["collar_r"]), (v["collar_x1"], v["collar_r"]), (v["collar_x1"] + 7.1, 52.7),
                (v["clos_hub_x"], v["clos_hub_r"]), (xb, v["clos_hub_r"]), (xb, FO), (xf - RFH, FO), (xf - RFH, RF),
                (xf, RF), (xf, RB)])
clos = clos.cut(revolve([(JX - 1, RB), (JX - 1, v["seat_r"]), (BX + R + 4, v["seat_r"]), (BX + R + 4, RB)]))
clos = clos.cut(revolve([(v["clos_hub_x"] + 2, RB + 4), (v["clos_hub_x"] + 2, RB + 4 + vt), (xb - 3, RB + 4 + vt), (xb - 3, RB + 4)]))

# flange bolt holes (4, straddling the centerlines) and joint studs through the collar
nb, pr, rb_ = int(v["bolt_n"]), v["bolt_pcd"] / 2, v["bolt_dia"] / 2
fl_holes = [cq.Solid.makeCylinder(rb_, FT + 4, cq.Vector(x0, pr * math.cos(math.radians(45 + 90 * k)), pr * math.sin(math.radians(45 + 90 * k))), cq.Vector(1, 0, 0))
            for x0 in (-xf - 2, xb - 2) for k in range(nb)]
studs_r = (v["collar_r"] + CR) / 2 + 1.0
st = [cq.Solid.makeCylinder(v["stud_d"] / 2, v["collar_x1"] - v["collar_x0"] + 2, cq.Vector(v["collar_x0"] - 1, studs_r * math.cos(math.radians(30 + 60 * k)), studs_r * math.sin(math.radians(30 + 60 * k))), cq.Vector(1, 0, 0))
      for k in range(int(v["stud_n"]))]
for c in fl_holes + st:  # one at a time
    body = body.cut(cq.Workplane().add(c))
    clos = clos.cut(cq.Workplane().add(c))
# drains into the hollows (plugged after the build; plausible)
dr = v["drain_d"] / 2
body = body.cut(cq.Workplane().add(cq.Solid.makeCylinder(dr, 20, cq.Vector((-xb + 3 + x_void1) / 2, 0, -v["body_hub_r"] - 2), cq.Vector(0, 0, 1))))
clos = clos.cut(cq.Workplane().add(cq.Solid.makeCylinder(dr, 20, cq.Vector((v["clos_hub_x"] + xb) / 2, 0, -v["clos_hub_r"] - 2), cq.Vector(0, 0, 1))))

# ---- ball (open position) and stem, separate solids with clearance
ball = cq.Workplane("XY").sphere(R)
ball = ball.cut(cq.Workplane("YZ").circle(RB).extrude(2 * R + 4).translate((-R - 2, 0, 0)))
ball = ball.cut(cq.Workplane("XY").box(10, 18, 14).translate((0, 0, R - 5)))
ball = ball.translate((BX, 0, 0))
sr = v["stem_r"]
z0 = math.sqrt(R * R - sr * sr) + 0.6
stem = cq.Workplane("XY").box(9, 17, z0 - (R - 11)).translate((0, 0, (z0 + R - 11) / 2))
stem = stem.union(cq.Workplane("XY").workplane(offset=z0).circle(sr).extrude(v["stem_top"] - z0))
stem = stem.translate((BX, 0, 0))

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
    grade="C",
    grade_reason="S1's photos fix the size: four-bolt raised-face flanges and a face-to-face of 1.14 flange diameters make it an "
                 "NPS 2 Class 150 valve (1.17 by B16.10 and B16.5; NPS 1-1/2 would be 1.30 and NPS 3 1.07). The flanges and "
                 "face-to-face are standard values (S2, S3), and the outside profile of the body and closure (hubs, barrel, "
                 "shoulder, bolted joint collar, stem position and height) is measured from S1's side photo and scaled to the "
                 "152.4 mm flange. The ball cavity, seats, studs and the hollows S1 mentions are not visible and are estimates; "
                 "the model's body and closure come out lighter than S1's printed masses (see the dimension table).",
    sources=S,
    dims=d,
    plausible=["spherical ball cavity, 86 mm ball with 3 mm clearance, and a cylindrical cavity to the joint",
               "thin annular hollows in both hubs with 2 mm powder drains (S1 says only 'hollow')",
               "six M10 studs through the joint collar", "a 17 mm stem with a tang in the ball slot; no lever or seat modeled"],
    pins_down=["floating ball valve; IN718 body, closure, ball and stem by powder bed fusion; PEKK seats by FDM (S1)",
               "printed body 6.3 kg (forged 11.2 kg) and printed closure 4.7 kg (forged 7.5 kg) (S1)",
               "NPS 2 Class 150 from S1's photos, so 178 mm face to face and 152.4 mm four-bolt raised-face flanges (S2, S3)",
               "the body and closure outside profile, the joint position and the stem height, from S1's side photo"],
    still_guessed=["the ball cavity and seat pockets", "the shape and placement of the hollows (S1 says only 'hollow')",
                   "the joint studs and the stem seal", "what makes the real parts heavier than the photo-scaled profile"],
    min_wall=3.0,
    min_hole=v["drain_d"],
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.3, 0.7),
    role="Sour-service isolation valve for oil and gas and chemicals plants: Shell's printed Inconel 718 floating ball valve, "
         "with a hollow body and closure about 40% lighter than forged, built with B.F.E. Bonney Forge as a step toward an "
         "IOGP specification for printed valves and NACE acceptance of printed 718 (S1).",
    method="""
1. S1 gives the type (floating ball), the printed parts and alloys, and the masses: body 6.3 kg printed vs 11.2 kg forged,
   closure 4.7 kg vs 7.5 kg. Its isometric photo shows four bolt holes on each flange and raised faces.
2. Size: in S1's side photo the flanges are 437 px across and their faces 500 px apart (1.14). Among four-bolt flanges,
   B16.10 and B16.5 give 1.30 for NPS 1-1/2 Class 150, 1.17 for NPS 2 and 1.07 for NPS 3, so the valve is NPS 2 Class
   150: 178 mm face to face, 152.4 mm flanges 17.5 mm thick with four 19.1 mm holes on 120.7 mm and a 92.1 mm raised
   face (S2, S3).
3. The side photo, scaled to the 152.4 mm flange, gives the outside profile: an 81.6 mm hub behind the body flange, a
   cone to a 104.6 mm barrel, a shoulder to the 135 mm bolted joint collar (28 mm wide), an 80 mm hub in front of the
   closure flange, and the stem axis 79 mm from the body flange face, with the stem top 84 mm above the bore axis.
4. Inside (not visible): a spherical cavity for an 86 mm ball, a cylindrical cavity to the joint, a seat pocket in the
   closure and thin annular hollows in both hubs with 2 mm drains. The ball (full 50.8 mm bore, open position) and stem
   are separate solids. The PEKK seats and the lever are not modeled. The model's masses in IN718 are in the dimension
   table.
""",
    section_suggestion="a 104 x 40 mm slab through one flange, the hub hollow and the bore (10 mm thick) on T3 at full size; "
                       "or the closure's hub hollow and drain on D40",
    print_note="""
The valve is 178 mm face to face with 152 mm flanges, far larger than FT-1's beds. A full-size slab through one flange, its
hub hollow and the bore fits T3 and tests the closed internal hollow with its 2 mm powder drain, which is the feature S1
credits for the 40% mass saving: an enclosed void in a pressure wall has to come out clean of powder and be inspected (CT)
before the drain is plugged.
""",
)

if __name__ == "__main__":
    shape = cq.Workplane("XY").add(cq.Compound.makeCompound([body.val(), clos.val(), ball.val(), stem.val()]))
    finish(part, shape, HERE, tol=0.05, angtol=0.2)
