"""Relativity Space Terran 1: the Stargate-printed first-stage structure (aft skirt, LNG and LOX tanks with a common
dome, LOX transfer tube, forward dome and interstage) of the 2.28 m vehicle, modeled coarsely. Reconstruction for
issue 430, upgraded to grade C: the diameter and stage length are stated, the interstage is scaled from the
payload user's guide figure (S6) and the engine pattern in the aft heat shield from Relativity's aft-end photo
(S7); the tank split, domes and walls are estimates. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402


S = [
    Source("S1", "First 3D-printed rocket, created by Trojan engineers, soars into the upper atmosphere", "USC Viterbi",
           "2023-03", "https://viterbischool.usc.edu/news/2023/03/first-3d-printed-rocket-created-by-trojan-engineers-soars-into-the-upper-atmosphere/",
           "copyrighted, cited only", "launch of 22 March 2023 from LC-16; printed structure"),
    Source("S3", "Terran 1", "Wikipedia (citing Relativity Space)", "2026", "https://en.wikipedia.org/wiki/Terran_1",
           "CC BY-SA (text, cited)", "35.2 m tall, 2.3 m (7 ft 7 in) diameter, both stages 2.3 m; stage 1 24.3 m, stage 2 "
           "8.1 m; primary and secondary structures welded from aluminum alloy on Stargate; 90 % of the mass printed"),
    Source("S4", "The world's largest 3D metal printer is churning out rockets", "IEEE Spectrum", "2019",
           "https://spectrum.ieee.org/aerospace/space-flight/the-worlds-largest-3d-metal-printer-is-churning-out-rockets",
           "copyrighted, cited only", "Stargate: three robot arms, one with the wire print head and two with finishing "
           "tools; wire melted typically by a laser; 2 m and 3 m propellant tanks"),
    Source("S5", "NASA Spinoff: Relativity Space", "NASA", "2024-01-29", "https://spinoff.nasa.gov/node/11488",
           "US-gov text", "Terran 1 85 % printed by mass, including its body and engines"),
    Source("S6", "Terran 1 Payload User's Guide, version 2.0", "Relativity Space", "2020-08",
           "https://static1.squarespace.com/static/59a8fb50d2b8575fad311abb/t/5f68d35cda98575604906432/1600705386517/Relativity+Terran+1+Payload+User%27s+Guide_Rev2.0.pdf",
           "copyrighted, cited only", "pp. 7-11: vehicle 35 m x 2.3 m (7.5 ft); stage 1 24.3 m (79.8 ft), stage 2 "
           "8.1 m (26.5 ft); stage 1 = thrust structure, tank and interstage; tanks share a common dome and airframe "
           "printed as monolithic sections joined by horizontal welds; a LOX transfer tube runs through the center of "
           "the LNG tank; Stargate prints up to 3.4 m diameter x 7.6 m tall; p. 11 vehicle figure (interstage seam)"),
    Source("S7", "Nine Aeon 1 engines fill out the business end of the first stage of Terran 1 (photo, credit "
           "Relativity Space Inc.)", "NASA Spinoff (image credited to Relativity Space)", "2023-06",
           "https://spinoff.nasa.gov/sites/default/files/2023-06/Relativity_Space_4_web.jpg", "copyrighted, cited only",
           "straight-on aft end: heat shield 588 px across; eight engines on a 424 px circle plus one in the center; "
           "engine boots about 140 px across"),
]
FIG_STAGE = 1552.0  # S6 figure: stage-1 bracket (top of interstage to the engines' exits), px of the 511 x 2730 image
d = {
    "od": Dim(2280.0, "S3, S6: 2.3 m (7.5 ft) for both stages; 7.5 ft = 2.286 m", "+-10"),
    "stage1_len": Dim(24300.0, "S3, S6: stage 1 24.3 m (79.8 ft), taken as interstage top to engine exits", "+-100"),
    "engine_below": Dim(round((2697 - 2612) / FIG_STAGE * 24300, -1), "S6 figure: engines protrude 85 px of the 1552 px "
                        "bracket below the stage body", "+-300"),
    "interstage_len": Dim(5200.0, "S6 figure: interstage seam 307-350 px below the stage top (rim center or back edge) "
                          "of the 1509-1552 px bracket, so 4.9-5.5 m", "+-400"),
    "wall": Dim(5.0, "est.: plausible final wall of a printed and machined aluminum tank at this diameter; not "
                     "published", "3-8"),
    "dome_wall": Dim(5.0, "est.", "3-8"),
    "dome_k": Dim(1 / math.sqrt(2), "est.: dome height / radius of a common tank dome", "0.5-0.8", unit="-"),
    "aft_skirt": Dim(1200.0, "est.: heat shield to the aft dome's apex (room for the turbopumps)", "+-400"),
    "of_ratio": Dim(3.3, "est.: LOX/methane gas-generator mixture ratio; not published", "+-0.3", unit="-"),
    "rho_lox": Dim(1141.0, "handbook", "", unit="kg/m3"), "rho_lng": Dim(423.0, "handbook (methane)", "", unit="kg/m3"),
    "tube_od": Dim(250.0, "est.: LOX transfer tube through the LNG tank (S6 states it; size not given)", "+-80"),
    "tube_wall": Dim(4.0, "est.", "+-2"),
    "shield_t": Dim(10.0, "est.: aft heat shield / closeout plate", "+-5"),
    "ring_dia": Dim(round(424.0 / 588.0 * 2280.0, -1), "S7: eight engines on a circle 424 px of the 588 px shield",
                    "+-5 %"),
    "boot_dia": Dim(round(140.0 / 588.0 * 2280.0, -1), "S7: engine boots about 140 px across", "+-10 %"),
}
R = d["od"].value / 2
t, td = d["wall"].value, d["dome_wall"].value
h = R * d["dome_k"].value
L_body = d["stage1_len"].value - d["engine_below"].value
z_top = L_body
z_fwd = z_top - d["interstage_len"].value  # forward dome equator at the interstage seam
z_aft = d["aft_skirt"].value + h  # aft dome equator
A = math.pi * (R - t) ** 2 / 1e6
Vd = 2 / 3 * math.pi * ((R - t) / 1000) ** 2 * (h / 1000)
vr = (d["of_ratio"].value / d["rho_lox"].value) / (1 / d["rho_lng"].value)  # LOX : LNG volume
# LOX = A (z_fwd - z_c) + 2 Vd (forward dome and the common dome bulging into the LNG tank); LNG = A (z_c - z_aft)
z_c = ((z_fwd / 1000) + 2 * Vd / A + vr * z_aft / 1000) / (1 + vr) * 1000
V_lox = A * (z_fwd - z_c) / 1000 + 2 * Vd
V_lng = A * (z_c - z_aft) / 1000
d["common_dome_z"] = Dim(round(z_c, -1), f"derived: LOX:LNG volume {vr:.2f}:1 at the estimated mixture ratio", "+-1000")


def dome(z_eq, up, wall):
    """Ellipsoidal dome shell, equator at z_eq, bulging up (+1) or down (-1)."""
    pts_o, pts_i = [], []
    for i in range(0, 13):
        a = math.radians(90 * i / 12)
        pts_o.append(((R - 0.5 * t) * math.cos(a), z_eq + up * h * math.sin(a)))
        pts_i.append(((R - 0.5 * t - wall) * math.cos(a), z_eq + up * (h - wall) * math.sin(a)))
    pts_o[-1] = (0.0, pts_o[-1][1])
    pts_i[-1] = (0.0, pts_i[-1][1])
    loop = pts_o + list(reversed(pts_i))
    return cq.Workplane("XZ").polyline(loop).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()


skin = cq.Workplane("XY").circle(R).circle(R - t).extrude(z_top).val()
domes = [dome(z_aft, -1, td), dome(z_c, -1, td), dome(z_fwd, +1, td)]
tube_z0, tube_z1 = z_aft - h + td, z_c - h + td
tube = (cq.Workplane("XY").workplane(offset=tube_z0).circle(d["tube_od"].value / 2)
        .circle(d["tube_od"].value / 2 - d["tube_wall"].value).extrude(tube_z1 - tube_z0).val())
shield = cq.Workplane("XY").circle(R - t / 2).extrude(d["shield_t"].value).val()
holes = [cq.Solid.makeCylinder(d["boot_dia"].value / 2, 40, cq.Vector(0, 0, -15))]
for k in range(8):
    a = math.radians(22.5 + 45 * k)
    rr = d["ring_dia"].value / 2
    holes.append(cq.Solid.makeCylinder(d["boot_dia"].value / 2, 40, cq.Vector(rr * math.cos(a), rr * math.sin(a), -15)))
shield = shield.cut(*holes)
body = skin.fuse(*domes, tube, shield).clean()
shape = cq.Workplane("XY").add(body.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90))  # stage axis along X for the render

part = Part(
    slug="relativity-terran-1-stargate-structure",
    name="Relativity Space Terran 1: Stargate-printed first-stage structure (tanks with common dome, transfer tube, "
         "interstage), coarse",
    catalog_id="relativity-terran-1-stargate-structure",
    material="Al alloy (Relativity custom wire)",
    process="DED-wire (Stargate; heat source typically a laser per S4)",
    grade="C",
    grade_reason="the 2.28 m diameter and 24.3 m stage length are stated (S3, S6), the interstage length and the "
                 "engines' protrusion are scaled from the payload user's guide figure against that stated length "
                 "(S6), and the engine pattern in the aft heat shield is scaled from Relativity's aft-end photo (S7). "
                 "The common dome, the transfer tube and the stage make-up are stated (S6) but their sizes and "
                 "positions are estimates, as are every wall and dome height; no stiffening is drawn.",
    sources=S,
    dims=d,
    plausible=["5 mm walls everywhere (no thickness is published)", "ellipsoidal domes with height 0.71 R",
               f"common dome at {z_c / 1000:.1f} m from the LOX:LNG volume ratio at an estimated mixture ratio 3.3",
               "250 mm LOX transfer tube from the common dome to the aft dome", "a plain unstiffened skin: whether "
               "Terran 1's printed tanks had integral ribs or grids is not stated in the sources read",
               "aft skirt length and a flat 10 mm heat shield with 0.55 m engine openings"],
    pins_down=["outside diameter 2.28 m (7.5 ft) for both stages (S3, S6)", "stage 1 is 24.3 m: thrust structure, "
               "integrally printed tanks with a common dome, a LOX transfer tube through the LNG tank, and a printed "
               "interstage (S6)", f"from the S6 figure against the stated 24.3 m: interstage about "
               f"{d['interstage_len'].value / 1000:.1f} m, engines protruding about {d['engine_below'].value / 1000:.1f} m, "
               f"so a stage body about {L_body / 1000:.1f} m long", f"S7: eight engines on a {d['ring_dia'].value / 1000:.2f} m "
               "circle plus one in the center", "printed from aluminum alloy wire on Stargate, up to 3.4 m x 7.6 m per "
               "print, segments joined by horizontal welds (S4, S6)",
               f"tank volumes in this model: LOX {V_lox:.0f} m3, LNG {V_lng:.0f} m3 (about "
               f"{(V_lox * d['rho_lox'].value + V_lng * d['rho_lng'].value) / 1000:.0f} t of propellant)"],
    still_guessed=["wall thickness and any stiffening", "the common dome's position and every dome's shape",
                   "the split into printed segments and their weld lands", "the alloy (Relativity's own aluminum wire)",
                   "the thrust structure, which is drawn only as a skirt and a flat heat shield"],
    min_wall=t,
    min_hole=None,
    section_axis="y",
    view=(0.25, -1.0, 0.45),
    role="Terran 1 was Relativity Space's 35 m, 2.3 m-diameter two-stage launcher whose tanks and primary structure "
         "were printed in aluminum alloy on the Stargate wire-fed DED printer (85-90 % of the vehicle by mass). The "
         "first stage carries nine Aeon 1 engines under a thrust structure, LNG and LOX tanks with a common dome, a "
         "LOX transfer tube through the LNG tank and a printed interstage (S6). It flew once, on 22 March 2023 from "
         "LC-16; the first stage worked and the second stage failed to reach orbit (S1, S3).",
    method=f"""
1. Diameter 2.28 m (7.5 ft) and stage-1 length 24.3 m are stated (S3, S6). The stage make-up (thrust structure,
   tanks with a common dome, LOX transfer tube through the LNG tank, interstage) is stated in S6.
2. In S6's vehicle figure (p. 11) the stage-1 bracket spans 1552 px; the interstage seam lies 307-350 px below the
   stage top and the engines stick out 85 px below the body, so the interstage is about
   {d['interstage_len'].value / 1000:.1f} m and the body about {L_body / 1000:.1f} m. (The figure's width is drawn
   about 25 % too wide for its length, so only lengths along the stage are taken from it.)
3. S7 (aft end, straight on): the eight outer engines sit on a circle 0.72 of the 2.28 m shield, about
   {d['ring_dia'].value / 1000:.2f} m; the boots are about {d['boot_dia'].value / 1000:.2f} m.
4. Estimates: aft skirt 1.2 m to the aft dome's apex, domes 0.71 R high, the common dome placed for a LOX:LNG
   volume ratio of {vr:.2f} (mixture ratio 3.3), a 250 mm transfer tube and 5 mm walls throughout.
""",
    section_suggestion="a 100 x 10 mm strip of the 5 mm tank wall, 11 mm tall, on the T3 plate (wall coupon)",
    print_note="""
The structure is 2.28 m across and about 23 m long; FT-1 can only take wall coupons: a full-thickness strip of the
tank wall (100 mm long, 11 mm tall) on the T3 plate, in an aluminum alloy such as AlSi10Mg as a stand-in for
Relativity's wire alloy, or the whole stage at about 0.0005x as a shape model.
""",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=3.0, angtol=0.5)
