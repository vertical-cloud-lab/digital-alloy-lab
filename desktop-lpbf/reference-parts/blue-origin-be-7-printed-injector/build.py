"""Blue Origin BE-7 (10,000 lbf LOX/LH2 dual-expander lunar lander engine): printed main injector, one piece.
Reconstruction for issue 430: grade D, a plausible 61-element coaxial injector sized from the stated thrust with an
estimated chamber pressure; Blue Origin has published no injector design. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402


S = [
    Source("S1", "Blue Origin and Aerojet Rocketdyne 3D printing to push NASA's space exploration", "3DPrint.com",
           "2023-04-28", "https://3dprint.com/299780/blue-origin-and-aerojet-rocketdyne-3d-printing-to-push-nasas-space-exploration-with-3d-printing/",
           "copyrighted, cited only", "the catalog row's source: says only that Blue Origin uses powder bed fusion "
           "for engine components; nothing on BE-7 or a one-piece injector"),
    Source("S3", "Blue Origin 3D printed lunar lander engine could take first woman to the Moon", "3DPrint.com", "2020-12",
           "https://3dprint.com/276466/blue-origin-3d-printed-lunar-lander-engine-could-take-first-woman-to-the-moon/",
           "copyrighted, cited only", "BE-7 is additively manufactured, LOX/LH2 dual expander, 10,000 lbf throttling "
           "to 2,000 lbf; fourth thrust-chamber test series at NASA Marshall from 2020-12-04, 1,245 s cumulative"),
    Source("S2", "BE-7", "Wikipedia", "2026", "https://en.wikipedia.org/wiki/BE-7", "CC BY-SA (text, cited)",
           "10,000 lbf, LOX/LH2 dual expander, 40-100 % throttle"),
]
d = {
    "thrust": Dim(10000 * 4.44822, "S3, S2: 10,000 lbf (vacuum lander engine)", "nominal", unit="N"),
    "pc": Dim(5.5, "est.: 800 psi, plausible for a dual-expander engine (the RL10 runs 4.4 MPa); not published",
              "+-30 %", unit="MPa"),
    "cf_vac": Dim(1.90, "est.: vacuum Cf for a large-area-ratio lander nozzle", "+-0.05", unit="-"),
    "Dt": Dim(0.0, "derived: At = F / (Cf Pc)", "+-15 %"),
    "CR": Dim(4.0, "est.", "3-5", unit="-"),
    "Dc": Dim(0.0, "derived: Dt sqrt(CR); the injector face diameter", "+-20 %"),
    "isp": Dim(450.0, "est.: LOX/LH2 expander vacuum Isp", "+-10 s", unit="s"),
    "of": Dim(5.5, "est.: mixture ratio", "+-0.5", unit="-"),
    "elements": Dim(61, "plausible: rings of 1, 6, 12, 18 and 24 coaxial elements", "unknown", unit="count"),
    "lox_bore": Dim(0.0, "derived: LOX per element at 15 m/s", "+-25 %"),
    "post_wall": Dim(0.6, "est.", "+-0.2"),
    "h2_gap": Dim(0.0, "derived: gaseous H2 per element at about 8.5 kg/m3 and 200 m/s", "+-30 %"),
    "faceplate_t": Dim(6.0, "est.", "+-2"),
    "h2_plenum_h": Dim(12.0, "est.", "+-4"),
    "lox_plate_t": Dim(8.0, "est.", "+-3"),
    "dome_h": Dim(40.0, "est.: LOX dome", "+-12"),
    "body_wall": Dim(10.0, "est.", "+-3"),
    "flange_extra": Dim(25.0, "est.: flange beyond the body", "+-8"),
    "flange_t": Dim(12.0, "est.", "+-4"),
    "bolts": Dim(16, "est.", "+-4", unit="count"), "bolt_hole": Dim(8.6, "est.: M8 clearance", "+-1"),
    "lox_inlet_bore": Dim(32.0, "est.: LOX inlet on the dome", "+-8"),
    "h2_inlet_bore": Dim(24.0, "est.: hydrogen inlet into the plenum", "+-6"),
}
F, PC = d["thrust"].value, d["pc"].value * 1e6
At = F / (d["cf_vac"].value * PC)
Dt = math.sqrt(4 * At / math.pi) * 1000
Dc = Dt * math.sqrt(d["CR"].value)
d["Dt"].value, d["Dc"].value = round(Dt, 1), round(Dc, 1)
mdot = F / (d["isp"].value * 9.80665)
m_lox = mdot * d["of"].value / (1 + d["of"].value) / d["elements"].value
m_h2 = mdot / (1 + d["of"].value) / d["elements"].value
dl = math.sqrt(4 * m_lox / 1141.0 / 15.0 / math.pi) * 1000
dp = dl + 2 * d["post_wall"].value
da = math.sqrt(dp ** 2 + 4 * m_h2 / 8.5 / 200.0 / math.pi * 1e6)
d["lox_bore"].value, d["h2_gap"].value = round(dl, 2), round((da - dp) / 2, 2)
Rf = Dc / 2
pitch = (Rf - 6.0) / 4
pts = [(0.0, 0.0)]
for k, n in ((1, 6), (2, 12), (3, 18), (4, 24)):
    for i in range(n):
        a = 2 * math.pi * (i + 0.5 * (k % 2)) / n
        pts.append((k * pitch * math.cos(a), k * pitch * math.sin(a)))
tf, hp, tl, hd = d["faceplate_t"].value, d["h2_plenum_h"].value, d["lox_plate_t"].value, d["dome_h"].value
z_pl0, z_pl1 = tf, tf + hp
z_lp1 = z_pl1 + tl
Rb = Rf + d["body_wall"].value
Rfl = Rb + d["flange_extra"].value
# outer body: cylinder to the top of the LOX plate, then a dome
prof = [(0, 0), (Rfl, 0), (Rfl, d["flange_t"].value), (Rb, d["flange_t"].value), (Rb, z_lp1 + 0.3 * hd),
        (0.45 * Rb, z_lp1 + hd), (0, z_lp1 + hd)]
body = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
lox_boss = cq.Solid.makeCylinder(d["lox_inlet_bore"].value / 2 + 6.0, 25.0, cq.Vector(0, 0, z_lp1 + hd - 5.0))
h2_boss = cq.Solid.makeCylinder(d["h2_inlet_bore"].value / 2 + 6.0, 30.0, cq.Vector(Rb - 3.0, 0, (z_pl0 + z_pl1) / 2),
                                cq.Vector(1, 0, 0))
body = body.fuse(lox_boss, h2_boss).clean()
tools = []
# LOX dome cavity
dome = (cq.Workplane("XZ").polyline([(0, z_lp1), (Rf, z_lp1), (Rf, z_lp1 + 0.25 * hd), (0.4 * Rb, z_lp1 + hd - 6.0),
                                     (0, z_lp1 + hd - 6.0)]).close().revolve(360, (0, 0, 0), (0, 1, 0)).val())
tools.append(dome)
tools.append(cq.Solid.makeCylinder(d["lox_inlet_bore"].value / 2, 40.0, cq.Vector(0, 0, z_lp1 + hd - 12.0)))
# hydrogen plenum, with the LOX posts left standing through it
plen = cq.Solid.makeCylinder(Rf, hp, cq.Vector(0, 0, z_pl0))
posts = [cq.Solid.makeCylinder(dp / 2, hp + 2, cq.Vector(x, y, z_pl0 - 1)) for x, y in pts]
p_all = posts[0]
for p in posts[1:]:
    p_all = p_all.fuse(p)
tools.append(plen.cut(p_all))
tools.append(cq.Solid.makeCylinder(d["h2_inlet_bore"].value / 2, 40.0, cq.Vector(Rf - 4.0, 0, (z_pl0 + z_pl1) / 2),
                                   cq.Vector(1, 0, 0)))
# LOX bores (dome to face) and hydrogen annuli (plenum to face)
for x, y in pts:
    tools.append(cq.Solid.makeCylinder(dl / 2, z_lp1 + 2, cq.Vector(x, y, -1)))
    tools.append(cq.Solid.makeCylinder(da / 2, tf + 1.5, cq.Vector(x, y, -1))
                 .cut(cq.Solid.makeCylinder(dp / 2, tf + 4, cq.Vector(x, y, -2))))
nb = int(d["bolts"].value)
rbc = (Rfl + Rb) / 2
for k in range(nb):
    a = math.radians(k * 360.0 / nb)
    tools.append(cq.Solid.makeCylinder(d["bolt_hole"].value / 2, d["flange_t"].value + 2,
                                       cq.Vector(rbc * math.cos(a), rbc * math.sin(a), -1)))
tool = tools[0]
for t in tools[1:]:
    tool = tool.fuse(t)
inj = body.cut(tool)
inj = max(inj.Solids(), key=lambda s_: s_.Volume()) if hasattr(inj, "Solids") else inj

part = Part(
    slug="blue-origin-be-7-printed-injector",
    name="Blue Origin BE-7 lunar lander engine: printed one-piece main injector (LOX/LH2 coaxial)",
    catalog_id="blue-origin-be-7-printed-injector",
    material="IN625",
    process="LPBF",
    grade="D",
    grade_reason="only the thrust, propellants, cycle and that the engine is additively manufactured are public "
                 "(S3, S2); the injector is a plausible 61-element coaxial design sized from the thrust with an "
                 "estimated chamber pressure.",
    sources=S,
    dims=d,
    plausible=["61 shear-coaxial elements (LOX post, gaseous-hydrogen annulus) in five rings", "faceplate, hydrogen "
               "plenum, LOX plate and dome stacked in one print, with one LOX and one hydrogen inlet",
               "flange with 16 M8 bolts", "IN625: the alloy is not published"],
    pins_down=[f"10,000 lbf at an estimated 5.5 MPa: throat {Dt:.0f} mm, chamber (face) {Dc:.0f} mm at contraction "
               "ratio 4", f"flows at 450 s and O/F 5.5: {mdot:.1f} kg/s, so {m_lox * 1000:.0f} g/s of LOX and "
               f"{m_h2 * 1000:.0f} g/s of hydrogen per element: LOX bore {dl:.1f} mm, hydrogen gap {(da - dp) / 2:.2f} mm",
               "the engine is additively manufactured and its thrust chamber had 1,245 s of hot fire at NASA Marshall "
               "by December 2020 (S3)"],
    still_guessed=["chamber pressure and so every size", "element type and count", "whether the injector is in fact "
                   "a single printed piece: neither S1 nor S3 says so"],
    min_wall=d["post_wall"].value,
    min_hole=round((da - dp) / 2, 2),
    section_axis="y",
    view=(1.0, -1.3, 0.9),
    role="BE-7 is Blue Origin's 10,000 lbf LOX/LH2 dual-expander engine for the Blue Moon lander (throttling to "
         "2,000 lbf for landing). Blue Origin calls the engine additively manufactured; its thrust chamber completed "
         "a fourth test series at NASA Marshall in December 2020, reaching 1,245 s of cumulative hot fire (S3). The "
         "injector meters LOX and hydrogen (heated in the cooling jacket) into the chamber.",
    method=f"""
1. Thrust 10,000 lbf (S3, S2). Chamber pressure is not published; 5.5 MPa is assumed. With a vacuum Cf of 1.90 the
   throat is {Dt:.0f} mm; at contraction ratio 4 the chamber, and so the injector face, is {Dc:.0f} mm across.
2. Flow at an assumed 450 s and O/F 5.5 is {mdot:.1f} kg/s. Split over 61 coaxial elements: LOX at 15 m/s needs a
   {dl:.1f} mm bore; gaseous hydrogen at about 8.5 kg/m3 and 200 m/s needs a {(da - dp) / 2:.2f} mm annular gap
   round a {dp:.1f} mm post.
3. The stack (faceplate, hydrogen plenum, LOX plate, LOX dome, flange) and inlets are plausible proportions.
""",
    section_suggestion="the whole injector does not fit; a full-size 15 mm slice of the faceplate and hydrogen plenum "
                       "(about 150 mm across) does not either, so print a 36 mm-wide strip of the face with 3 "
                       "element rows on the D40 plate",
    print_note=f"""
The injector is about {2 * Rfl:.0f} mm across the flange. FT-1 can take a full-size face strip (faceplate, plenum
and posts, 15 mm tall) on the D40 plate, which tests the {(da - dp) / 2:.2f} mm hydrogen gaps and
{d['post_wall'].value} mm post walls: both near FT-1's limits. The whole part at about 0.18x fits the D40 plate as a
shape model only.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(inj), HERE, tol=0.03, angtol=0.2)
