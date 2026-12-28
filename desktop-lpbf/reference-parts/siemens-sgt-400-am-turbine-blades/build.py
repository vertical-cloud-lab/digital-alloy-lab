"""Siemens SGT-400 (13 MW) additively manufactured turbine blade, printed by Materials Solutions (Worcester, UK) and
run at full load in 2017. Reconstruction for issue 430: proportions from the Siemens press photo (S1, copyrighted,
cited only), absolute size from the stated 180 g blade mass (S3), checked against the stated tip speed and load
(S1, S2). Airfoil drawn as three lofted sections. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Siemens achieves breakthrough with 3D printed gas turbine blades (press release, reposted)",
           "Siemens AG via idw-online", "2017-03-14", "https://idw-online.de/de/news669487", "copyrighted, cited only",
           "SGT-400, 13,000 rpm, gas over 1,250 C, over 1,600 km/h, 11 t load, cooling air over 400 C; polycrystalline "
           "nickel superalloy powder; Materials Solutions, Worcester; photos idw newsimage 285588 (blades in a disc) "
           "and 285589 (single blade)"),
    Source("S2", "Emerging technology awards: manufacturing", "ASME Mechanical Engineering magazine", "2017",
           "https://www.asme.org/", "copyrighted, cited only", "13,600 rpm and a blade tip speed of 480 m/s"),
    Source("S3", "Siemens 3D prints power turbine blades", "Digital Engineering 24/7 (Reuters interview)", "2017",
           "https://digitalengineering247.com/article/siemens-3d-prints-power-turbine-blades", "copyrighted, cited only",
           "'the blade weighs 180 grams' (Siemens AM team lead)"),
    Source("S4", "A review on the processing of aero-turbine blade using 3D print techniques", "J. Manuf. Mater. Process.",
           "2022", "https://doi.org/10.3390/jmmp6010016", "CC BY 4.0", "summary of the Siemens test conditions"),
]
# S1 photo 285589 (413 x 550 px): airfoil 220 px tall, platform with seal wings 240 px axially, shank and root
# 255 px tall and 190 px axially. Scale K (mm/px) from the 180 g mass (S3): a first build at 0.194 mm/px came to
# 36.2 cm3 (309 g in Mar-M-247), so every length was scaled by (21.08 / 36.2)^(1/3) = 0.835: K = 0.162 mm/px.
K = 0.162
F = 0.835  # the same factor applied to the estimated (non-photo) lengths
d = {
    "mass_ref": Dim(180.0, "S3 (stated 180 g)", "+-5 %", unit="g"),
    "tip_radius": Dim(335.0, "derived: 480 m/s at 13,600 rpm (S2) gives 337 mm; 1,600 km/h at 13,000 rpm (S1) 326 mm",
                      "+-10"),
    "span": Dim(round(220 * K, 1), "S1 photo 220 px x 0.162 mm/px (scale from the 180 g mass)", "+-12 %"),
    "hub_chord": Dim(round(34.0 * F, 1), "S1 photo, airfoil root about 0.8 x the platform's axial length (foreshortened est.)",
                     "+-20 %"),
    "tip_chord": Dim(round(30.0 * F, 1), "S1 photo, slight taper", "+-20 %"),
    "hub_turning": Dim(105.0, "est.: HP rotor blade (inlet 40 deg, exit -65 deg)", "+-15 deg", unit="deg"),
    "tip_turning": Dim(90.0, "est.", "+-15 deg", unit="deg"),
    "hub_tmax": Dim(0.22, "est.: thickness/chord at the hub", "+-0.04", unit="-"),
    "tip_tmax": Dim(0.16, "est.", "+-0.04", unit="-"),
    "te_thk": Dim(1.0, "est.: cooled trailing edge with a slot row (S1 photo)", "+-0.3"),
    "platform_ax": Dim(round(200 * K, 1), "S1 photo, platform 200 px axially without the seal wings", "+-12 %"),
    "platform_tan": Dim(round(28.0 * F, 1), "derived: pitch at the platform radius for about 65 blades (est.)", "+-20 %"),
    "platform_t": Dim(round(4.0 * F, 1), "S1 photo", "+-1.5"),
    "seal_wing": Dim(round(20 * K + 2, 1), "S1 photo, seal wings project about 20 px fore and aft", "+-2"),
    "shank_h": Dim(round(95 * K, 1), "S1 photo, shank 95 px tall", "+-15 %"),
    "shank_tan": Dim(round(12.0 * F, 1), "est.", "+-3"),
    "root_h": Dim(round(160 * K, 1), "S1 photo, root block 160 px tall", "+-15 %"),
    "root_ax": Dim(round(190 * K, 1), "S1 photo, root 190 px axially", "+-12 %"),
    "root_tan": Dim(round(26.0 * F, 1), "est.: fir-tree width (the disc photo shows about 3 lobes per side)", "+-5"),
    "fir_lobes": Dim(3, "S1 photo 285588 (blades in a disc), about 3 lobes per side", "+-1", unit="count"),
    "cavity_wall": Dim(1.3, "plausible: hollow airfoil, cavity offset 1.3 mm inside the section from 12 to 70 % of the camber", "unknown"),
    "te_slots": Dim(14, "S1 photo, a row of slots along the trailing edge (about 14 visible)", "+-4", unit="count"),
    "te_slot": Dim(0.8, "est.", "+-0.3"),
}
V = cq.Vector


def section(c, turn, tmax, te, z, n=12):
    """Rotor-blade section in the XY plane at height z: circular-arc camber turning `turn` deg from an inlet at +40
    deg, NACA-like thickness; returns (upper pts, lower pts, TE point, exit unit vector), centered on mid-camber."""
    a_in = math.radians(40.0)
    a_out = a_in - math.radians(turn)
    m = 60
    xs, ys = [0.0], [0.0]
    for i in range(m):
        ph = a_in + (a_out - a_in) * (i + 0.5) / m
        xs.append(xs[-1] + math.cos(ph) / m)
        ys.append(ys[-1] + math.sin(ph) / m)
    L = c / math.hypot(xs[-1], ys[-1])
    xs = [x * L for x in xs]
    ys = [y * L for y in ys]
    cx, cy = xs[m // 2], ys[m // 2]
    up, lo = [], []
    for i in range(n + 1):
        s = (i / n) ** 1.5
        k = min(int(round(s * m)), m)
        ph = a_in + (a_out - a_in) * k / m
        yt = 5 * tmax * c * (0.2969 * math.sqrt(s) - 0.1260 * s - 0.3516 * s**2 + 0.2843 * s**3 - 0.1015 * s**4)
        yt += 0.5 * te * s
        nx, ny = -math.sin(ph), math.cos(ph)
        up.append((xs[k] - cx + nx * yt, ys[k] - cy + ny * yt))
        lo.append((xs[k] - cx - nx * yt, ys[k] - cy - ny * yt))
    return up, lo, (xs[-1] - cx, ys[-1] - cy), (math.cos(a_out), math.sin(a_out))


def cavity_section(c, turn, tmax, wall, s0=0.12, s1=0.70, n=10):
    """Inner offset of section(): same camber line, half-thickness reduced by `wall`, between s0 and s1."""
    a_in = math.radians(40.0)
    a_out = a_in - math.radians(turn)
    m = 60
    xs, ys = [0.0], [0.0]
    for i in range(m):
        ph = a_in + (a_out - a_in) * (i + 0.5) / m
        xs.append(xs[-1] + math.cos(ph) / m)
        ys.append(ys[-1] + math.sin(ph) / m)
    L = c / math.hypot(xs[-1], ys[-1])
    xs = [x * L for x in xs]
    ys = [y * L for y in ys]
    cx, cy = xs[m // 2], ys[m // 2]
    up, lo = [], []
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n
        k = min(int(round(s * m)), m)
        ph = a_in + (a_out - a_in) * k / m
        yt = 5 * tmax * c * (0.2969 * math.sqrt(s) - 0.1260 * s - 0.3516 * s**2 + 0.2843 * s**3 - 0.1015 * s**4)
        yt = max(yt - wall, 0.35)
        nx, ny = -math.sin(ph), math.cos(ph)
        up.append((xs[k] - cx + nx * yt, ys[k] - cy + ny * yt))
        lo.append((xs[k] - cx - nx * yt, ys[k] - cy - ny * yt))
    return up, lo


def cav_wire(up, lo, z):
    wp = cq.Workplane(cq.Plane(origin=(0, 0, z), xDir=(1, 0, 0), normal=(0, 0, 1)))
    return (wp.moveTo(*up[0]).spline(up[1:], includeCurrent=True).lineTo(*lo[-1])
            .spline(lo[::-1][1:], includeCurrent=True).close().val())


def wire(up, lo, z, scale=1.0):
    sc = lambda p: (p[0] * scale, p[1] * scale)  # noqa: E731
    u = [sc(p) for p in up]
    w_ = [sc(p) for p in lo]
    wp = cq.Workplane(cq.Plane(origin=(0, 0, z), xDir=(1, 0, 0), normal=(0, 0, 1)))
    return (wp.moveTo(*u[0]).spline(u[1:], includeCurrent=True).lineTo(*w_[-1])
            .spline(w_[::-1][1:], includeCurrent=True).close().val())


span = d["span"].value
levels = [(0.0 - 1.0, 0.0), (span / 2, 0.5), (span, 1.0)]
secs = []
for z, f in levels:
    c = d["hub_chord"].value + f * (d["tip_chord"].value - d["hub_chord"].value)
    tr = d["hub_turning"].value + f * (d["tip_turning"].value - d["hub_turning"].value)
    tm = d["hub_tmax"].value + f * (d["tip_tmax"].value - d["hub_tmax"].value)
    secs.append((z, section(c, tr, tm, d["te_thk"].value, z)))
airfoil = cq.Workplane().add(cq.Solid.makeLoft([wire(s[0], s[1], z) for z, s in secs], False))
cav_wires = []
for z, f in [(-d["platform_t"].value - 1.0, 0.0), (span / 2, 0.5), (span + 1.0, 1.0)]:
    c = d["hub_chord"].value + f * (d["tip_chord"].value - d["hub_chord"].value)
    tr = d["hub_turning"].value + f * (d["tip_turning"].value - d["hub_turning"].value)
    tm = d["hub_tmax"].value + f * (d["tip_tmax"].value - d["hub_tmax"].value)
    cu, cl = cavity_section(c, tr, tm, d["cavity_wall"].value)
    cav_wires.append(cav_wire(cu, cl, z))
cavity = cq.Workplane().add(cq.Solid.makeLoft(cav_wires, False))

# platform with seal wings, shank, fir-tree root (axial along X, tangential along Y, radial along Z)
pa, ptan, pt = d["platform_ax"].value, d["platform_tan"].value, d["platform_t"].value
plat = cq.Workplane("XY").box(pa, ptan, pt).translate((0, 0, -pt / 2))
sw = d["seal_wing"].value
for sgn in (-1, 1):
    plat = plat.union(cq.Workplane("XY").box(sw, ptan, 1.6).translate((sgn * (pa / 2 + sw / 2 - 0.5), 0, -pt - 2.0)))
    plat = plat.union(cq.Workplane("XY").box(2.0, ptan, 4.0).translate((sgn * (pa / 2 - 1.0), 0, -pt - 1.5)))
sh_h, ra, rh = d["shank_h"].value, d["root_ax"].value, d["root_h"].value
shank = cq.Workplane("XY").box(ra, d["shank_tan"].value, sh_h).translate((0, 0, -pt - sh_h / 2 + 0.01))
rw = d["root_tan"].value
nl = int(d["fir_lobes"].value)
pts = [(-d["shank_tan"].value / 2, 0.0)]
lob_h = rh / (nl + 0.3)
for i in range(nl):
    z0 = -i * lob_h
    w_out = rw / 2 - i * (rw / 2 - d["shank_tan"].value / 2 - 1.5) / max(nl - 1, 1) * 0.8
    pts += [(-w_out, z0 - lob_h * 0.35), (-w_out + 2.2, z0 - lob_h * 0.75), (-(w_out - 3.0), z0 - lob_h)]
pts += [(-(rw / 2 - 6.0), -rh), ((rw / 2 - 6.0), -rh)]
pts += [(-x, z) for x, z in reversed(pts[1:-2])] + [(d["shank_tan"].value / 2, 0.0)]
fir = (cq.Workplane("YZ").workplane(offset=-ra / 2).polyline(pts).close().extrude(ra)
       .translate((0, 0, -pt - sh_h + 0.02)))
body = airfoil.union(plat).union(shank).union(fir)
# hollow airfoil open at the tip rim, cooling feed from the root bottom, trailing-edge slots
body = body.cut(cavity)
z_root_bottom = -pt - sh_h - rh
body = body.cut(cq.Workplane("XY").workplane(offset=z_root_bottom - 1).rect(8.0, 3.0).extrude(rh + sh_h + 0.5))
ns = int(d["te_slots"].value)
for i in range(ns):
    z = 3.0 + (span - 7.0) * i / (ns - 1)
    f = z / span
    sec = secs[0][1] if f < 0.5 else secs[1][1]
    te, ex = sec[2], sec[3]
    L_ = 9.0
    p = V(te[0] - ex[0] * (L_ / 2 - 0.5), te[1] - ex[1] * (L_ / 2 - 0.5), z)
    slot = (cq.Workplane("XY").box(L_, d["te_slot"].value, 2.0)
            .rotate((0, 0, 0), (0, 0, 1), math.degrees(math.atan2(ex[1], ex[0]))).translate(p))
    body = body.cut(slot)

part = Part(
    slug="siemens-sgt-400-am-turbine-blades",
    name="Siemens SGT-400 additively manufactured turbine blade (Materials Solutions, full-load engine test 2017)",
    catalog_id="siemens-sgt-400-am-turbine-blades",
    material="Mar-M-247",
    process="LPBF (EOS)",
    grade="C",
    grade_reason="proportions read off the Siemens press photo (S1); absolute size from the stated 180 g blade mass "
                 "(S3), consistent with the stated 480 m/s tip speed and 11 t load (S1, S2); airfoil sections, "
                 "cavity and fir-tree detail are estimates.",
    sources=S,
    dims=d,
    plausible=["airfoil sections (circular-arc camber, 105-90 deg turning, NACA-like thickness) and their stacking",
               "the hollow cavity (1.3 mm walls, 12-70 % of the camber) open at the tip rim and fed by a slot through the root",
               "three-lobe fir tree (S1's own blade photo shows an unmachined block root)",
               "alloy: S1 says only 'polycrystalline nickel superalloy'; Mar-M-247 is used for the mass estimate"],
    pins_down=["blade mass 180 g (S3), matched by the model's volume; tip radius about 0.33 m from the stated tip "
               "speed (S1, S2)",
               "layout from S1's photo: tapered, twisted airfoil with a slot row along the trailing edge, platform "
               "with seal wings fore and aft, a shank and a root about as tall as the airfoil",
               "full-load test at 13,000-13,600 rpm, gas over 1,250 C, 11 t centrifugal load (S1, S2)"],
    still_guessed=["stage, blade count (about 65 from the platform pitch, est.)", "internal cooling layout (S1: a "
                   "new design with revised internal cooling was tested)", "fir-tree profile"],
    min_wall=d["te_slot"].value,  # trailing-edge lands between slots; cavity walls are 1.3 mm
    min_hole=d["te_slot"].value,
    section_axis="z",
    section_at=span * 0.4,
    view=(0.8, -1.2, 0.5),
    role="Rotor blade of the turbine of the Siemens SGT-400 13 MW industrial gas turbine: 180 g, run at 13,000+ rpm "
         "with gas over 1,250 C and an 11 t centrifugal load. In 2017 Siemens and Materials Solutions ran printed "
         "blades of the conventional design and of a new design with revised internal cooling at full load, the "
         "first full-load engine test of AM turbine blades (S1).",
    method="""
1. Proportions from S1's single-blade photo (413 x 550 px): airfoil 220 px, platform 200 px (240 with seal
   wings), shank and root 255 px tall and 190 px axially.
2. Scale from the 180 g mass (S3): a first build at 0.194 mm/px weighed 309 g in Mar-M-247 (8.54 g/cm3), so all
   lengths were scaled by 0.835 to 0.162 mm/px (+-10 %): span 36 mm, platform 32 mm, root 31 mm axially,
   overall about 80 mm, 21 cm3.
3. Check: with the center of mass near 0.29-0.30 m, 180 g at 13,600 rpm pulls about 10.5-11 t, as S1 states, and
   the tip sits at about 0.33 m, as the 480 m/s tip speed (S2) gives.
4. The airfoil is three lofted spline sections (hub, mid, tip); the cavity is an inner offset of them (1.3 mm
   walls) fed by a slot up through the root; 14 trailing-edge slots follow the photo.
""",
    section_suggestion="an 11 mm span slice of the airfoil (28 mm chord, cavity and trailing-edge slots), full size on the T3 plate",
    print_note="""
At about 41 x 23 x 80 mm the blade is beyond FT-1 whole. Full size, an 11 mm slice of the airfoil (28 mm chord,
cavity and trailing-edge slots) lies on the T3 plate and tests the 0.8 mm slots and the thin trailing edge; or
the platform and root (32 x 23 mm, cut 11 mm thick) as a fir-tree accuracy check. Lying on its side the whole
blade needs about 0.45x on the T3 plate.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
