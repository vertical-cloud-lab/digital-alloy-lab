"""Thales Alenia Space France / LISI Aerospace AM large multifunctional bracket for a telecom platform (ESA GSTP
"Development and test of additive manufactured space hardware", 2018; LPBF AlSi7Mg). Reconstruction for issue 430,
grade D: only the target envelope (280 x 554 x 343 mm), the mass goal (under 2 kg) and the functions are public, so
this is a plausible layout: bolted feet, struts and conductive webs carrying a tilted equipment plate (the "custom
appendix") and a ribbed radiative plate, sized to the envelope and the mass goal.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Development and test of a three and an half space applications using additive manufacturing "
           "technologies", "Centre Spatial de Liege (ULiege), Lambda-X, Safran Aero Boosters, Thales Alenia Space "
           "France and Belgium, 3D Systems, ESA-ESTEC", "2018",
           "https://orbi.uliege.be/bitstream/2268/344998/1/_1600_Bigot.pdf", "copyrighted, cited only",
           "Sec. 5: large multifunctional bracket for a telecom platform: target size 280 x 554 x 343 mm, AlSi7Mg, "
           "supports an equipment needing low temperatures, conducts heat to radiative surfaces (replacing a bonded "
           "design with a liquid-vapour system), custom appendix to switch equipment interfaces and add a tilt, final "
           "mass goal under 2 kg (over 40 % saving), LISI AM co-engineering; no figure"),
]
d = {
    "env_x": Dim(554.0, "S1 (stated target size 280 x 554 x 343 mm)", "+-1 mm", note="length"),
    "env_y": Dim(280.0, "S1 (stated)", "+-1 mm", note="width"),
    "env_z": Dim(343.0, "S1 (stated)", "+-1 mm", note="height (axis assignment is ours)"),
    "mass_goal": Dim(2000.0, "S1 (stated: 'intends to be less than 2kg', over 40 % saving)", "upper bound", unit="g"),
    "foot": Dim(30.0, "est.: six square feet with one M5 hole each", "unknown"),
    "foot_t": Dim(8.0, "est.", "unknown"),
    "hole": Dim(5.5, "est.: M5 clearance", "unknown"),
    "plate_x": Dim(220.0, "est.: equipment interface plate ('custom appendix')", "unknown"),
    "plate_y": Dim(170.0, "est.", "unknown"),
    "plate_t": Dim(5.0, "est.", "unknown"),
    "plate_tilt": Dim(10.0, "est.: S1 says the appendix can introduce an angle per mission", "unknown", unit="deg"),
    "plate_bore": Dim(110.0, "est.: central opening for the equipment", "unknown"),
    "rad_h": Dim(200.0, "est.: radiative plate height along the long side", "unknown"),
    "rad_t": Dim(1.6, "est.: radiative plate thickness (thin, ribbed)", "unknown"),
    "web_t": Dim(4.0, "est.: conductive webs from the equipment plate to the radiative plate", "unknown"),
    "strut_r": Dim(5.0, "est.: strut radius", "unknown"),
}
V = cq.Vector
X, Y, Z = d["env_x"].value, d["env_y"].value, d["env_z"].value
fs, ft, h = d["foot"].value, d["foot_t"].value, d["hole"].value
px, py, pt, pb = d["plate_x"].value, d["plate_y"].value, d["plate_t"].value, d["plate_bore"].value
tilt, rh, rt, wt, rs = d["plate_tilt"].value, d["rad_h"].value, d["rad_t"].value, d["web_t"].value, d["strut_r"].value


def strut(p0, p1, ra):
    v = V(*p1) - V(*p0)
    return cq.Solid.makeCylinder(ra, v.Length, V(*p0), v.normalized())


def ball(p, r):
    return cq.Solid.makeSphere(r, V(*p), angleDegrees1=-90, angleDegrees2=90)


# feet along the two long edges
feet_xy = [(sx * (X / 2 - fs / 2 - 20.0), sy * (Y / 2 - fs / 2)) for sx in (-1, 0, 1) for sy in (-1, 1)]
feet = (cq.Workplane("XY").pushPoints(feet_xy).rect(fs, fs).extrude(ft)
        .faces(">Z").workplane().pushPoints(feet_xy).hole(h))
# radiative plate along the +Y long side, top part, with three vertical ribs on its inner face
yr = Y / 2 - rt / 2
rad = cq.Workplane("XZ").center(0, Z - rh / 2).rect(X, rh).extrude(rt / 2, both=True).translate((0, yr, 0))
for xr in (-X / 3, 0.0, X / 3):
    rad = rad.union(cq.Workplane("XY").box(6.0, 24.0, rh).translate((xr, yr - 12.0, Z - rh / 2)))
# tilted equipment plate (custom appendix) near mid-height-top, toward -Y
pc = (0.0, -Y / 2 + py / 2 + 25.0, Z - 70.0)
plate = (cq.Workplane("XY").rect(px, py).extrude(pt).faces(">Z").workplane().hole(pb)
         .faces(">Z").workplane().rect(px - 24, py - 24, forConstruction=True).vertices().hole(h))
plate = plate.rotate((0, 0, 0), (1, 0, 0), -tilt).translate(pc)
# conductive webs from the plate's +Y edge to the radiative plate
webs = []
for xw in (-px / 2 + 20, px / 2 - 20):
    w = (cq.Workplane("YZ").polyline([(pc[1] + py / 2 - 10, pc[2] - 4), (yr, Z - rh + 10), (yr, Z - 10),
                                      (pc[1] + py / 2 - 10, pc[2] + 2)]).close()
         .extrude(wt / 2, both=True).translate((xw, 0, 0)))
    webs.append(w.val())
# struts: feet to the plate corners and the radiative plate's lower edge
def on_plate(lx, ly, lz):
    """local plate coordinates -> global (plate rotated by -tilt about X, then moved to pc)"""
    t = math.radians(-tilt)
    return (lx + pc[0], ly * math.cos(t) - lz * math.sin(t) + pc[1], ly * math.sin(t) + lz * math.cos(t) + pc[2])


corners = [on_plate(sx * (px / 2 - 8), sy * (py / 2 - 8), -2.0) for sx in (-1, 1) for sy in (-1, 1)]
F = [(x, y, ft) for x, y in feet_xy]
solids = [feet.val(), rad.val(), plate.val()] + webs
# attachment pads on the radiative plate's inner face (8 mm deep), strut nodes inside them
ra_pts = [(-X / 2 + 30, Z - rh + 12), (X / 2 - 30, Z - rh + 12), (0.0, Z - rh + 12)]
for xa, za in ra_pts:
    solids.append(cq.Solid.makeCylinder(9.0, 8.0, V(xa, yr - rt / 2, za), V(0, -1, 0)))
RA = [(xa, yr - rt / 2 - 4.5, za) for xa, za in ra_pts]
pairs = [(F[0], corners[0]), (F[2], corners[0]), (F[2], corners[2]), (F[4], corners[2]),
         (F[1], corners[1]), (F[3], corners[3]), (F[3], corners[1]),
         (F[1], RA[0]), (F[5], RA[1]), (F[3], RA[2]), (F[5], corners[3])]
for a, b in pairs:
    solids += [strut(a, b, rs), ball(b, rs + 0.5)]
body = solids[0].fuse(*solids[1:]).clean()
sols = body.Solids()
body = max(sols, key=lambda s_: s_.Volume()) if len(sols) > 1 else sols[0]

part = Part(
    slug="tas-lisi-multifunctional-telecom-bracket",
    name="Large multifunctional telecom-platform bracket (Thales Alenia Space France / LISI Aerospace AM, ESA GSTP, "
         "LPBF AlSi7Mg, 2018): plausible layout",
    catalog_id="tas-lisi-multifunctional-telecom-bracket",
    material="F357",
    process="LPBF (LISI Aerospace Additive Manufacturing)",
    grade="D",
    grade_reason="only the target envelope (280 x 554 x 343 mm), the mass goal (under 2 kg), the alloy and the "
                 "functions are published (S1); no figure. The layout (feet, struts, tilted equipment plate, "
                 "conductive webs, ribbed radiative plate) is plausible, not evidence.",
    sources=S,
    dims=d,
    plausible=["the whole layout and every member", "which stated length is the height",
               "a single ribbed radiative plate standing for the radiative surfaces of S1"],
    pins_down=["envelope 280 x 554 x 343 mm, AlSi7Mg, under 2 kg target, mechanical and thermal functions in one "
               "part, a custom appendix for equipment interfaces and tilt (S1)"],
    still_guessed=["all geometry", "the supported equipment (a unit needing low temperatures; not named)"],
    min_wall=rt, min_hole=h,
    section_axis="x", section_at=0.0, view=(1.0, -1.5, 0.8),
    role="A large aluminum secondary structure on a Thales Alenia Space telecom platform that holds an equipment unit "
         "needing low temperatures and carries its heat to radiative surfaces. The conventional design bonds the "
         "equipment and uses a liquid-vapour system and a radiator, assembled on a costly jig; the AM redesign "
         "(ESA GSTP case study with LISI Aerospace AM) makes it one AlSi7Mg part under 2 kg (over 40 % lighter) "
         "with an appendix that adapts the equipment interface and tilt to each mission (S1).",
    method="""
1. S1 states the target size (280 x 554 x 343 mm), the alloy (AlSi7Mg), the mass goal (under 2 kg, over 40 %
   saving) and the functions; it has no figure of the bracket.
2. The model fills that envelope with a plausible layout: six bolted feet, eleven struts, a tilted equipment plate
   with a central opening and four M5 holes, two conductive webs to a 1.6 mm ribbed radiative plate on the long side.
3. Member sizes were chosen so the mass stays under the 2 kg goal (part.yaml gives the model mass).
""",
    section_suggestion="a corner of the equipment plate with a bolt hole and a strut root (about 60 x 40 x 11 mm) "
                       "on the T3 plate; or a 1.6 mm radiator strip with one rib as a thin-wall test",
    print_note="""
The envelope (0.55 m) is far beyond FT-1. Useful full-size pieces: an equipment-plate corner with its M5 hole and
strut root, or a strip of the thin radiative plate with a rib, which tests FT-1 on large thin aluminum walls. AlSi7Mg
is close to FT-1's AlSi10Mg.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body), HERE, tol=0.1, angtol=0.3)
