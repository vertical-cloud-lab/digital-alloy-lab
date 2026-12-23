"""Dawn Aerospace / Royal NLR / TNO additively manufactured titanium propellant tank for ESPA-class satellites
(self-pressurizing propellants, no PMD): the qualification tank shown on NLR's shaker ('VLAM-1'). Reconstruction for
issue 430 (grade C: proportions scaled from one photo against a 1/4 in tube). Every number is a Dim with its source;
run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "R&D case: Development of AM-propellant tanks for use in satellites", "Royal NLR", "2024-11-27",
           "https://www.nlr.org/newsroom/case/development-of-am-propellant-tanks-for-use-in-satellites",
           "copyrighted, cited only",
           "text: Dawn Aerospace (lead), NLR, TNO, 2021-2023, NSO SBIR; titanium AM tanks for ESPA and ESPA Grande "
           "satellites; self-pressurizing propellants, no PMD; proof, cyclic, burst, sine and random vibration while "
           "pressurized, leak-before-burst coupons. Photo 'VLAM-1 propellant tank on shaker' (scaled here)"),
]
d = {
    "tube_ref": Dim(6.35, "S1 photo: the plumbing loop is 1/4 in tube (nut hex about 2.3x the tube, as for 1/4 in "
                          "Swagelok); used as the scale", "+-0", note="scale about 0.71 mm/px at full resolution"),
    "diameter": Dim(190.0, "S1 photo: about 270 px across the near end at 0.71 mm/px", "+-20 %"),
    "overall_length": Dim(395.0, "S1 photo: length/diameter about 2.0 seen obliquely, about 2.1 corrected (est.)",
                          "+-25 %"),
    "dome_depth": Dim(47.5, "S1 photo: shallow end domes read as 2:1 ellipsoidal heads (depth D/4)", "+-15"),
    "wall": Dim(2.0, "est.: N2O at a 7.5 MPa MEOP x 1.5 on a 95 mm radius needs 1.2 mm of 900 MPa Ti-6Al-4V; 2 mm with "
                     "AM knock-down (pressure not published)", "+-0.7"),
    "port_boss_od": Dim(22.0, "S1 photo: bosses about 1.5x the fitting hex", "+-5"),
    "port_boss_h": Dim(12.0, "S1 photo", "+-5"),
    "port_bore": Dim(4.6, "est.: bore of a 1/4 in tube stub", "+-1"),
    "port_offset": Dim(55.0, "S1 photo: vapor port near the top and liquid port near the bottom of the same end dome",
                       "+-15"),
    "foot_count": Dim(4, "S1 photo: integral feet bolted to the shaker fixture (two seen on the near side)", "+-0",
                      unit="count"),
    "foot_l": Dim(30.0, "S1 photo", "+-10"),
    "foot_w": Dim(18.0, "S1 photo", "+-6"),
    "foot_t": Dim(8.0, "S1 photo", "+-4"),
    "foot_hole": Dim(6.6, "est.: M6 clearance", "+-1"),
    "foot_spacing": Dim(240.0, "S1 photo: feet near the ends of the cylinder", "+-40"),
}
D_ = d["diameter"].value
R = D_ / 2
Lo = d["overall_length"].value
hd = d["dome_depth"].value
Lc = Lo - 2 * hd
t = d["wall"].value


def P(r, z):
    return cq.Vector(r, 0, z)


def qe(a, b, zc, up):
    """Quarter ellipse in XZ from (a, zc) to the axis at zc +- b (a >= b)."""
    n = cq.Vector(0, -1, 0) if up else cq.Vector(0, 1, 0)
    return cq.Edge.makeEllipse(a, b, cq.Vector(0, 0, zc), n, cq.Vector(1, 0, 0), 0, 90)


# half profile (r >= 0) of the capsule wall, axis along z, revolved; the tank lies along x after rotation
zt, zb = Lc / 2, -Lc / 2
edges = [qe(R, hd, zt, True), cq.Edge.makeLine(P(0, zt + hd), P(0, zt + hd - t)), qe(R - t, hd - t, zt, True),
         cq.Edge.makeLine(P(R - t, zt), P(R - t, zb)), qe(R - t, hd - t, zb, False),
         cq.Edge.makeLine(P(0, zb - hd + t), P(0, zb - hd)), qe(R, hd, zb, False), cq.Edge.makeLine(P(R, zb), P(R, zt))]
face = cq.Face.makeFromWires(cq.Wire.assembleEdges(edges))
tank = cq.Workplane("XY").add(cq.Solid.revolve(face, 360, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1)))
tank = tank.rotate((0, 0, 0), (0, 1, 0), 90)  # axis along x, lying horizontal

# two ports on the +x end dome: vapor near the top, liquid near the bottom (axes parallel to x)
pb, ph, pbore = d["port_boss_od"].value, d["port_boss_h"].value, d["port_bore"].value
po = d["port_offset"].value
x_end = lambda z: Lc / 2 + hd * math.sqrt(max(0.0, 1 - (z / R) ** 2))  # dome surface x at height z
for zp in (po, -po):
    x0 = x_end(abs(zp) + pb / 2) - 3
    boss = cq.Workplane("YZ").workplane(offset=x0).center(0, zp).circle(pb / 2).extrude(x_end(zp) - x0 + ph)
    tank = tank.union(boss)
    tank = tank.cut(cq.Workplane("YZ").workplane(offset=x0 - 10).center(0, zp).circle(pbore / 2)
                    .extrude(x_end(zp) - x0 + ph + 12))

# integral feet under the cylinder: a web from the shell down to a bolted pad
fl, fw, ft = d["foot_l"].value, d["foot_w"].value, d["foot_t"].value
fs = d["foot_spacing"].value
zpad = -R - 2.0
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * fs / 2, sy * R * 0.55
        web = cq.Workplane("XY").box(fl * 0.6, fw, R * 0.45).translate((x, y, zpad + R * 0.225))
        pad = cq.Workplane("XY").box(fl, fw, ft).translate((x, y, zpad - ft / 2 + 0.01))
        tank = tank.union(web.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(R - t / 2, Lc, cq.Vector(-Lc / 2, 0, 0),
                                                                                    cq.Vector(1, 0, 0)))))
        tank = tank.union(pad)
        tank = tank.cut(cq.Workplane("XY").center(x + sx * fl * 0.3, y).circle(d["foot_hole"].value / 2)
                        .extrude(ft + 2).translate((0, 0, zpad - ft - 1)))

v_l = (math.pi * (R - t) ** 2 * Lc + 4 / 3 * math.pi * (R - t) ** 2 * (hd - t)) / 1e6
part = Part(
    slug="nlr-am-titanium-propellant-tank-espa",
    name="Dawn Aerospace / NLR additively manufactured titanium propellant tank for ESPA-class satellites (qual tank)",
    catalog_id="nlr-am-titanium-propellant-tank-espa",
    material="Ti-6Al-4V",
    process="LPBF",
    grade="C",
    grade_reason="shape and proportions are read off one published photo of the qualification tank and scaled from "
                 "its 1/4 in plumbing (S1); about +-20 %. The alloy grade, wall, pressure and process are not stated.",
    sources=S,
    dims=d,
    plausible=["2 mm wall", "port bores", "foot web shape"],
    pins_down=["capsule tank lying horizontal: cylinder with shallow domed ends, two ports on one end (vapor top, "
               "liquid bottom), four integral bolted feet, as-printed surface (S1 photo)",
               f"about {D_:.0f} mm diameter and {Lo:.0f} mm long, about {v_l:.1f} L inside (scaled from the 1/4 in tube)",
               "titanium, for self-pressurizing propellants (no PMD, no helium), qualified to proof, cyclic and burst "
               "pressure and pressurized sine and random vibration with no anomaly (S1)"],
    still_guessed=["exact size (single oblique photo)", "wall and MEOP (Dawn's N2O/propene would put MEOP near 6-8 MPa, "
                   "est.)", "AM process and alloy grade (S1 says titanium and metal AM only)", "inner features"],
    min_wall=t,
    min_hole=d["port_bore"].value,
    section_axis="y",
    view=(1.0, -1.4, 0.7),
    role="Propellant tank for Dawn Aerospace's propulsion systems on ESPA and ESPA Grande class satellites, which use "
         "self-pressurizing propellants (nitrous oxide and propene), so the tank needs no helium pressurant and no "
         "propellant management device; developed 2021-2023 by Dawn Aerospace with Royal NLR and TNO under a "
         "Netherlands Space Office SBIR to replace hydrazine systems and save mass (S1).",
    method="""
1. S1's photo of the qualification tank on the shaker is the only geometry evidence. The plumbing loop is 1/4 in tube
   (its Swagelok nut hex is about 2.3x the tube), which scales the photo at about 0.71 mm/px at full resolution.
2. The near end measures about 270 px across, giving about 190 mm diameter; the length/diameter ratio reads about 2.0
   in the oblique view, about 2.1 corrected, giving about 395 mm overall. Shallow domed ends drawn as 2:1 ellipsoids.
3. Ports (vapor near the top, liquid near the bottom of one end dome) and four integral feet as in the photo; the wall
   is an estimate from an assumed nitrous-oxide MEOP.
""",
    section_suggestion="a 100 x 45 mm patch of the 2 mm cylinder wall with one foot and its web, 11 mm tall, on the T3 plate",
    print_note="""
At about 395 x 190 x 210 mm the tank is far beyond FT-1 (whole-part scale about 0.07x). Print a full-size patch of
the cylinder wall with one integral foot (the load path that the pressurized vibration test checked) on the T3 plate,
or the port boss with a dome patch on the D40 plate.
""",
)

if __name__ == "__main__":
    print(f"internal volume about {v_l:.1f} L")
    finish(part, tank, HERE, tol=0.08, angtol=0.15)
