"""Aerojet Rocketdyne MR-104G (160 lbf hydrazine) RCS thruster for the Orion crew module: the additively
manufactured nozzle extension, scarfed to sit flush with the crew module's backshell. Reconstruction for issue 430
(grade D: no dimension of the G model is published). Every number is a Dim with its source; run with the CadQuery
env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

LBF = 4.448222
S = [
    Source("S1", "Thrusters with additively manufactured components qualified to fly humans on Orion spacecraft",
           "Aerojet Rocketdyne via SpaceDaily (text read through the lab network)", "2018-10-29",
           "https://www.spacedaily.com/reports/Thrusters_with_additively_manufactured_components_qualified_to_fly_humans_on_Orion_spacecraft_999.html",
           "copyrighted, cited only",
           "12 MR-104G hydrazine thrusters of 160 lbf; the nozzle extensions are printed; qual: 962 s, 619 lb of "
           "propellant, shock and vibration above EM-1 levels"),
    Source("S2", "Plume-free stream interaction heating effects during Orion crew module reentry",
           "Jacobs Technology / NASA JSC (Marichalar, Lumpkin, Boyles)", "2012",
           "https://ntrs.nasa.gov/citations/20120007843", "US-gov public domain (NASA work)",
           "RCS nozzles are extended to be flush with the outer mold line, i.e. scarfed; 12 thrusters, 4 distinct "
           "scarf geometries (roll, yaw, pitch-up, pitch-down); MR104 modeled as a conical chamber and C-D nozzle"),
    Source("S3", "MR-104 (Encyclopedia Astronautica entry, mirror)", "Encyclopedia Astronautica", "2001",
           "https://www.fplib.org/partners/mwade/engines/mr104.htm", "copyrighted, cited only",
           "heritage MR-104: chamber pressure 3.8-19 atm, expansion ratio 53:1, nozzle length 17.8 cm, max diameter "
           "15.2 cm, engine 46 cm long, 1.86 kg, 205-572 N"),
    Source("S4", "Design, Integration, Certification and Testing of the Orion Crew Module Propulsion System (abstract)",
           "Lockheed Martin / NASA JSC", "2014", "https://ntrs.nasa.gov/citations/20140006053",
           "US-gov public domain (NASA co-authors)",
           "MR-104G developed and qualified for the CM; complex thruster mounting system; operation at vacuum and sea level"),
]
F = 160 * LBF
d = {
    "thrust": Dim(F, "S1 '160 pounds of thrust' (stated)", "+-0", unit="N"),
    "chamber_pressure": Dim(1.93, "S3: top of the heritage MR-104 range (19 atm), assumed for the G model", "+-0.5",
                            unit="MPa"),
    "thrust_coeff": Dim(1.80, "est.: vacuum Cf of hydrazine products (gamma about 1.27) at area ratio 40-50", "+-0.1",
                        unit="-"),
    "throat_dia": Dim(0.0, "derived: At = F/(Cf Pc) (estimate)", "+-15 %"),
    "half_angle": Dim(15.0, "est.: conical nozzle; S3's 53:1 exit reached in 17.8 cm from this throat implies about "
                            "15 deg", "+-3", unit="deg"),
    "nozzle_length": Dim(178.0, "S3 heritage nozzle length 17.8 cm, taken throat to mean exit plane", "+-25"),
    "attach_area_ratio": Dim(6.0, "plausible: extension joins the machined throat section at area ratio 6", "unknown",
                             unit="-"),
    "scarf_angle": Dim(30.0, "plausible: one of S2's four scarf geometries; angles not published", "+-20", unit="deg"),
    "wall": Dim(0.8, "est.: radiation-cooled thin extension", "+-0.3"),
    "flange_od": Dim(64.0, "plausible, not published", "unknown"),
    "flange_thk": Dim(3.0, "plausible, not published", "unknown"),
    "flange_bolts": Dim(6, "plausible, not published", "unknown", unit="count"),
    "bolt_hole": Dim(3.4, "plausible: M3 clearance", "unknown"),
    "stiffener_rings": Dim(2, "plausible: two rings stiffen the long thin cone", "unknown", unit="count"),
}
At = d["thrust"].value / (d["thrust_coeff"].value * d["chamber_pressure"].value)  # mm^2 (N / MPa)
dt = math.sqrt(4 * At / math.pi)
d["throat_dia"].value = round(dt, 2)
a = math.radians(d["half_angle"].value)
r_att = dt / 2 * math.sqrt(d["attach_area_ratio"].value)
z_att = (r_att - dt / 2) / math.tan(a)  # axial distance throat -> attach plane
Lm = d["nozzle_length"].value
r_mean = dt / 2 + Lm * math.tan(a)
xi = math.radians(d["scarf_angle"].value)
z_long = Lm + r_mean * math.tan(xi) * 1.15  # long-lip side, with margin, before the scarf cut
w = d["wall"].value

# conical shell from the attach plane (z = 0 here) to past the long lip, plus the flange
L = z_long - z_att
r0, r1 = r_att, dt / 2 + z_long * math.tan(a)
prof = (cq.Workplane("XZ").moveTo(r0, 0).lineTo(r1, L).lineTo(r1 + w / math.cos(a), L)
        .lineTo(r0 + w / math.cos(a), 0).close())
shell = prof.revolve(360, (0, 0, 0), (0, 1, 0))
fl = (cq.Workplane("XY").circle(d["flange_od"].value / 2).circle(r0).extrude(d["flange_thk"].value)
      .cut(cq.Workplane("XY").polarArray((d["flange_od"].value / 2 + r0 + w) / 2, 0, 360, int(d["flange_bolts"].value))
           .circle(d["bolt_hole"].value / 2).extrude(d["flange_thk"].value + 1)))
part_s = shell.union(fl)
for k in range(int(d["stiffener_rings"].value)):
    zr = (k + 1) * (Lm - z_att) / 3
    rr = r0 + zr * math.tan(a)
    ring = cq.Workplane("XY").workplane(offset=zr).circle(rr + w + 1.5).circle(rr + w / 2).extrude(2.0)
    part_s = part_s.union(ring)

# scarf cut: a plane tilted by xi about the x axis through the axis point at the mean exit plane (z = Lm - z_att)
zc = Lm - z_att
big = 600.0
cutter = (cq.Workplane("XY").box(big, big, big).translate((0, 0, big / 2))
          .rotate((0, 0, 0), (1, 0, 0), math.degrees(xi)).translate((0, 0, zc)))
part_s = part_s.cut(cutter)

eps_mean = (r_mean / (dt / 2)) ** 2
part = Part(
    slug="orion-rcs-mr104g-nozzle-extension",
    name="Orion crew module RCS: MR-104G (160 lbf hydrazine) printed nozzle extension, scarfed flush with the backshell",
    catalog_id="orion-rcs-mr104g-nozzle-extension",
    material="IN625",
    process="LPBF",
    grade="D",
    grade_reason="only the thrust (S1) and the scarfed, flush-mounted topology (S2) are published for the G model; the "
                 "throat is derived from thrust and an assumed chamber pressure, the cone from heritage MR-104 data (S3), "
                 "and the alloy, scarf angle, flange and wall are plausible.",
    sources=S,
    dims=d,
    plausible=["alloy (drawn as IN625; Aerojet does not name it)", "the 6-bolt flange at area ratio 6",
               "the 30 deg scarf (S2 gives four distinct scarfs, no angles)", "two stiffener rings", "0.8 mm wall"],
    pins_down=["160 lbf thrust, hydrazine, 12 per crew module (S1)",
               "the extension reaches the backshell outer mold line and is cut (scarfed) flush with it (S2)",
               f"throat about {dt:.1f} mm from At = F/(Cf Pc) with Pc 19 atm and Cf 1.8 (estimate)",
               f"heritage conical nozzle 178 mm long at about 15 deg: mean exit {2 * r_mean:.0f} mm, area ratio "
               f"{eps_mean:.0f} (S3 states 53 for the MR-104)"],
    still_guessed=["chamber pressure and area ratio of the G model", "where the printed extension starts (attach plane)",
                   "scarf angles of the four nozzle types", "flange, wall, stiffeners and alloy",
                   "whether the extension is a cone or a bell"],
    min_wall=w,
    min_hole=d["bolt_hole"].value,
    section_axis="x",
    view=(1.0, -1.0, 0.45),
    role="Nozzle extension of one of the twelve MR-104G 160 lbf hydrazine monopropellant thrusters of the Orion crew "
         "module's reaction control system, the only attitude control after service-module separation and through "
         "reentry (S1). Each thruster sits inside the backshell and its nozzle is extended and scarfed so the exit lies "
         "flush with the outer mold line (S2). Aerojet Rocketdyne printed the extensions; twelve were built in three "
         "weeks on one machine for EM-1 (Artemis I), which flew in 2022.",
    method="""
1. Thrust 160 lbf (712 N) from S1. The throat is an estimate: At = F / (Cf Pc) with Pc = 19 atm (top of S3's heritage
   MR-104 range) and Cf = 1.8 gives about 16 mm.
2. Cone: S3 gives the heritage MR-104 a 53:1 nozzle 17.8 cm long; from a 16 mm throat that is a cone of about 15 deg,
   so the extension is drawn as a 15 deg cone to a mean exit plane 178 mm from the throat (area ratio about 47).
3. Topology from S2: the nozzles are extended to the outer mold line and cut flush with it (scarfed), with four
   distinct scarf geometries among the twelve thrusters. One is drawn with a plausible 30 deg scarf.
4. The printed piece is assumed to start at area ratio 6 with a 6-bolt flange; wall 0.8 mm and two stiffener rings
   are plausible.
""",
    section_suggestion="a full-size 100 x 40 mm patch of the 0.8 mm cone wall with one stiffener ring, 11 mm tall, "
                       "on the T3 plate",
    print_note="""
The extension is 172 mm tall with a 112 mm mean exit: the best whole-part scale is about 0.13x (D40 plate),
where the 0.8 mm wall would be 0.1 mm, below FT-1's resolution, so a whole-part print is only a shape check. Better:
a full-size coupon of the cone wall with one stiffener ring (100 x 40 mm patch, 11 mm tall) on the T3 plate, to check
a 0.8 mm wall leaning 15 deg off vertical, the overhang a vertical build of the real extension would see.
""",
)

if __name__ == "__main__":
    print(f"throat {dt:.2f} mm, attach r {r_att:.1f} at z {z_att:.1f}, mean exit d {2 * r_mean:.1f} (eps {eps_mean:.1f})")
    finish(part, part_s, HERE, tol=0.05, angtol=0.15)
