"""Spacebus Neo reaction wheel bracket (Thales Alenia Space, LPBF aluminum on a Concept Laser Xline 2000R, first four
flown on Eutelsat Konnect, 2019). Reconstruction for issue 430: a truss pyramid with four machined pads in a tilted
plane (the wheel interface), a cross and a diamond of struts between them, and eight legs to four bolted feet,
sized to the stated envelope (466 x 367 x 403 mm). The four brackets per satellite are two mirror-image pairs.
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
    Source("S1", "Thales Alenia Space takes 3D printing into series production (press release)",
           "Thales Alenia Space / Thales Group", "2019-03-21",
           "https://www.thalesgroup.com/en/news-centre/press-releases/thales-alenia-space-takes-3d-printing-series-production",
           "copyrighted, cited only (read through the lab network 2026-12-13; also on thalesaleniaspace.com)",
           "466 x 367 x 403 mm, aluminum, four per Spacebus Neo as two sets of symmetrical parts, connector and "
           "cable fittings integrated, about 10 % cheaper, 1-2 months shorter, 30 % lighter; Xline 2000R (800 x 400 x "
           "500 mm chamber); first four integrated on Eutelsat Konnect"),
    Source("S2", "Thales Alenia Space takes 3D printing into series production for satellites (with Thales photos)",
           "3D Printing Industry", "2019-03",
           "https://3dprintingindustry.com/news/thales-alenia-space-takes-3d-printing-into-series-production-for-satellites-151775/",
           "copyrighted, cited only (photos kept in the private cache)",
           "photo 'the four 3D printed bracket for the Eutelsat KONNECT satellite' (four truss pyramids, each with four "
           "two-hole pads in a tilted diamond and splayed legs) and a photo of a wheel installed on a printed bracket"),
    Source("S3", "Thales Alenia Space series production (news)", "VoxelMatters", "2019-03",
           "https://www.voxelmatters.com/thales-alenia-space-series-production/", "copyrighted, cited only",
           "gives 466 x 267 x 403 mm (middle figure differs from S1)"),
]
d = {
    "env_x": Dim(367.0, "S1 (stated 466 x 367 x 403 mm; S3 gives 267 for this figure)", "+-1 mm (S3: -100 mm)",
                 note="read as the width across the wheel interface"),
    "env_y": Dim(466.0, "S1 (stated)", "+-1 mm", note="read as the depth along the tilt, feet to feet"),
    "env_z": Dim(403.0, "S1 (stated)", "+-1 mm", note="read as the height above the panel"),
    "pad_r": Dim(158.0, "S2 photo: pads at the corners of a diamond nearly as wide as the bracket; set so the "
                        "width matches env_x", "+-15 mm"),
    "tilt": Dim(45.0, "S2 photos: the wheel interface (and the installed wheel's axis) about 45 deg from the panel",
                "+-10 deg", unit="deg"),
    "pad_l": Dim(52.0, "S2 photo: machined pads about 0.14 x the bracket width", "+-10 mm"),
    "pad_w": Dim(30.0, "S2 photo", "+-8 mm"),
    "pad_t": Dim(10.0, "est.: pad thickness", "+-4 mm"),
    "pad_hole": Dim(6.6, "est.: M6 clearance, two per pad (S2 photo shows two holes per pad)", "+-1 mm"),
    "foot": Dim(30.0, "est.: foot pad size", "+-8 mm"),
    "foot_t": Dim(8.0, "est.: foot pad thickness", "+-3 mm"),
    "foot_hole": Dim(6.6, "est.: M6 clearance, one per foot", "+-1 mm"),
    "leg_r": Dim(6.0, "S2 photo: legs about 0.03 x the bracket width (12 mm)", "+-2 mm"),
    "web_r": Dim(5.0, "S2 photo: cross and diamond struts slightly thinner than the legs", "+-2 mm"),
}
V = cq.Vector
X, Y, Z = d["env_x"].value, d["env_y"].value, d["env_z"].value
R, a = d["pad_r"].value, math.radians(d["tilt"].value)
pl, pw, pt = d["pad_l"].value, d["pad_w"].value, d["pad_t"].value
rl, rw = d["leg_r"].value, d["web_r"].value
fs, fth = d["foot"].value, d["foot_t"].value


def strut(p0, p1, ra, rb_=None):
    v = V(*p1) - V(*p0)
    if rb_ is None or abs(rb_ - ra) < 1e-6:
        return cq.Solid.makeCylinder(ra, v.Length, V(*p0), v.normalized())
    return cq.Solid.makeCone(ra, rb_, v.Length, V(*p0), v.normalized())


def ball(p, r):
    return cq.Solid.makeSphere(r, V(*p), angleDegrees1=-90, angleDegrees2=90)


# wheel-interface plane: normal n tilted from +Z toward -Y by `tilt`; in-plane axes u (= X) and w (up the slope)
n = (0.0, -math.sin(a), math.cos(a))
w = (0.0, math.cos(a), math.sin(a))
zc = Z - (R + pw / 2) * math.sin(a)  # top pad's upper edge at env_z
C = (0.0, 0.0, zc)


def onplane(su, sw, off=0.0):
    return (C[0] + su, C[1] + sw * w[1] + off * n[1], C[2] + sw * w[2] + off * n[2])


pads_at = {"top": (0.0, R), "bot": (0.0, -R), "left": (-R, 0.0), "right": (R, 0.0)}
solids = []
P = {}
for k, (su, sw) in pads_at.items():
    long_along_u = k in ("top", "bot")
    L_, W_ = (pl, pw) if long_along_u else (pw, pl)
    pad = (cq.Workplane("XY").rect(L_, W_).extrude(pt).faces(">Z").workplane()
           .pushPoints([(-(pl / 2 - 10), 0), (pl / 2 - 10, 0)] if long_along_u else [(0, -(pl / 2 - 10)), (0, pl / 2 - 10)])
           .hole(d["pad_hole"].value))
    pad = pad.translate((0, 0, -pt)).rotate((0, 0, 0), (1, 0, 0), d["tilt"].value)
    c = onplane(su, sw, 0.0)
    pad = pad.translate(c)
    solids.append(pad.val())
    P[k] = onplane(su, sw, -pt - 2.0)  # node just under the pad
# feet: four pads spanning the stated width and depth
xf, yf = X / 2 - fs / 2, Y / 2 - fs / 2
F = {"fl": (-xf, -yf, fth), "fr": (xf, -yf, fth), "bl": (-xf, yf, fth), "br": (xf, yf, fth)}
feet = (cq.Workplane("XY").pushPoints([(p[0], p[1]) for p in F.values()]).rect(fs, fs).extrude(fth)
        .faces(">Z").workplane().pushPoints([(p[0], p[1]) for p in F.values()]).hole(d["foot_hole"].value))
solids.insert(0, feet.val())
Cn = onplane(0.0, 0.0, -pt - 2.0)
# cross (pads to the center node), diamond ring, legs
for k in P:
    solids += [strut(P[k], Cn, rw), ball(P[k], rl)]
solids.append(ball(Cn, rw + 2))
ring = [("top", "left"), ("left", "bot"), ("bot", "right"), ("right", "top")]
solids += [strut(P[i], P[j], rw) for i, j in ring]
legs = [("bot", "fl"), ("bot", "fr"), ("top", "bl"), ("top", "br"), ("left", "fl"), ("left", "bl"),
        ("right", "fr"), ("right", "br")]
solids += [strut(P[i], F[j], rl) for i, j in legs]

body = solids[0].fuse(*solids[1:]).clean()
sols = body.Solids()
body = max(sols, key=lambda s_: s_.Volume()) if len(sols) > 1 else sols[0]

part = Part(
    slug="thales-spacebus-neo-reaction-wheel-bracket",
    name="Spacebus Neo reaction wheel bracket (Thales Alenia Space, LPBF aluminum, Eutelsat Konnect, 2019)",
    catalog_id="thales-spacebus-neo-reaction-wheel-bracket",
    material="AlSi10Mg",
    process="LPBF (Concept Laser Xline 2000R, in-house)",
    grade="C",
    grade_reason="envelope stated (466 x 367 x 403 mm, S1; S3 gives 267 for the middle figure); topology (truss "
                 "pyramid, four two-hole pads in a tilted plane, splayed legs) read off Thales's photo of the four "
                 "Konnect brackets (S2) and fitted to that envelope; member sizes and the tilt are photo estimates.",
    sources=S,
    dims=d,
    plausible=["the alloy grade (S1 says aluminum; AlSi10Mg or AlSi7Mg are the usual LPBF grades, not stated)",
               "which stated length is which axis", "the integrated connector and cable fittings (S1) are not drawn",
               "member paths drawn straight; the real members are freeform with oval slots near the pads (S2 photo)"],
    pins_down=["envelope (S1) and the count: four per satellite, two mirror-image pairs (S1)",
               "topology: four machined two-hole pads forming the wheel interface on a tilted plane, cross and diamond "
               "struts between them, legs splayed to the panel (S2 photo)"],
    still_guessed=["tilt (45 deg), pad and foot sizes, fasteners", "leg count and foot positions (eight legs to four "
                   "feet drawn; the photo suggests five or six legs per part)"],
    min_wall=2 * rw, min_hole=d["pad_hole"].value,
    section_axis="x", section_at=0.0, view=(1.2, -1.0, 0.7),
    role="One of four brackets that hold the reaction wheels (attitude control) on Thales Alenia Space's all-electric "
         "Spacebus Neo telecom platform, each wheel tilted on its own bracket; the four are printed as two mirror-image "
         "pairs. Printed in aluminum on an in-house Concept Laser Xline 2000R, the bracket is 30 % lighter, about 10 % "
         "cheaper and 1-2 months quicker than the machined design and carries integrated connector and cable "
         "fittings. The first four flew on Eutelsat Konnect (launched January 2020) (S1).",
    method="""
1. Envelope from S1: 466 x 367 x 403 mm (S3 prints 267 for the middle figure). Read as 367 mm across the wheel
   interface, 466 mm feet to feet along the tilt and 403 mm tall.
2. S2's photo of the four Konnect brackets shows truss pyramids: four machined pads with two holes each at the corners
   of a diamond in a tilted plane, struts from each pad to the center and between neighboring pads, and legs splayed
   down to the panel.
3. Pad radius (158 mm) is set so the width fits 367 mm; the tilt (45 deg) follows the installed-wheel photo in S2;
   the top pad's edge is placed at the 403 mm height and the feet at the 466 mm depth.
4. Member radii are photo estimates (legs about 12 mm, webs about 10 mm); no mass is published.
""",
    section_suggestion="one two-hole wheel-interface pad with its strut roots (about 60 x 40 x 11 mm) on the T3 plate",
    print_note="""
At 0.47 m the bracket is far beyond FT-1's beds (best whole-part scale about 0.025x). Print a full-size pad with its
strut and leg roots (about 60 x 40 x 11 mm) on the T3 plate, or a foot with its leg roots. Aluminum matches FT-1's
AlSi10Mg.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body), HERE, tol=0.1, angtol=0.3)
