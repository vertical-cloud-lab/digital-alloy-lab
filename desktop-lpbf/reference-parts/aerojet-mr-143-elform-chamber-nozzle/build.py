"""Aerojet MR-143 green-monopropellant (AF-M315E) thruster for the MPS-130 CubeSat module: the iridium-lined rhenium
chamber and nozzle made by EL-Form electrodeposition on a mandrel (Plasma Processes). Reconstruction for issue 430
(grade D: no dimension found; sized from an assumed 1 N thrust). Every number is a Dim with its source; run with the
CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "New insights into EL-Form of iridium/rhenium chambers (as cited in the Edison answer)",
           "conference paper (Plasma Processes / Aerojet)", "2013", "", "copyrighted, cited only",
           "MR-143 Ir/Re chamber-nozzle for the MPS-130 (four engines per system; 3U 4 kg and 6U 10 kg craft); MR-14X "
           "about a quarter of the volume of standard engines; component figure (not retrieved)"),
    Source("S2", "AF-M315E Propulsion System Advances & Improvements", "Aerojet Rocketdyne (Masse et al.)", "2016",
           "https://ntrs.nasa.gov/citations/20170001286", "NTRS public release (cited only)",
           "Aerojet's AF-M315E thrusters are 1 N (GR-1) and 20 N (GR-22) class; CubeSat AF-M315E module in work"),
    Source("S3", "Green Propellant Infusion Mission Program Development and Technology Maturation",
           "Ball Aerospace / Aerojet Rocketdyne / NASA", "2014", "https://ntrs.nasa.gov/citations/20140016837",
           "NTRS public release (cited only)", "1 N and 22 N AF-M315E thrusters; Ir/Re-class hot sections for the "
           "high flame temperature (context)"),
]
d = {
    "thrust": Dim(1.0, "est.: 1 N class, as Aerojet's other CubeSat-scale AF-M315E thruster (GR-1, S2); the MR-143 "
                       "thrust is not stated in what was read", "+-50 %", unit="N"),
    "chamber_pressure": Dim(1.4, "est.: typical AF-M315E monoprop chamber pressure (blow-down mid-range)", "+-40 %",
                            unit="MPa"),
    "thrust_coeff": Dim(1.75, "est.", "+-0.1", unit="-"),
    "throat_dia": Dim(0.0, "derived: At = F/(Cf Pc) (estimate)", "+-30 %"),
    "area_ratio": Dim(50.0, "est.: typical small monoprop nozzle", "+-30", unit="-"),
    "div_half_angle": Dim(15.0, "est.: conical nozzle", "+-3", unit="deg"),
    "conv_half_angle": Dim(45.0, "est.", "+-15", unit="deg"),
    "chamber_id": Dim(6.0, "est.: catalyst-bed bore about 8x the throat (quarter-volume MR-14X, S1)", "+-2"),
    "chamber_len": Dim(14.0, "est.: catalyst bed length", "+-5"),
    "wall": Dim(0.4, "est.: EL-Form rhenium wall with iridium liner", "+-0.2"),
    "skirt_od": Dim(9.0, "plausible: weld/braze skirt to the injector and bed retainer", "unknown"),
    "skirt_len": Dim(3.0, "plausible", "unknown"),
}
At = d["thrust"].value / (d["thrust_coeff"].value * d["chamber_pressure"].value)
dt = math.sqrt(4 * At / math.pi)
d["throat_dia"].value = round(dt, 3)
de = dt * math.sqrt(d["area_ratio"].value)
rt, rc, re_ = dt / 2, d["chamber_id"].value / 2, de / 2
w = d["wall"].value
ac, ad = math.radians(d["conv_half_angle"].value), math.radians(d["div_half_angle"].value)
Lch = d["chamber_len"].value
z1 = Lch                        # end of the cylindrical chamber
z2 = z1 + (rc - rt) / math.tan(ac)  # throat
z3 = z2 + (re_ - rt) / math.tan(ad)  # exit
pts_in = [(rc, 0), (rc, z1), (rt, z2), (re_, z3)]
pts_out = [(re_ + w, z3), (rt + w, z2), (rc + w, z1), (rc + w, 0)]
prof = cq.Workplane("XZ").polyline(pts_in + pts_out).close()
shell = prof.revolve(360, (0, 0, 0), (0, 1, 0))
skirt = (cq.Workplane("XY").workplane(offset=-d["skirt_len"].value).circle(d["skirt_od"].value / 2).circle(rc)
         .extrude(d["skirt_len"].value + 1.0))
chamber = shell.union(skirt)

part = Part(
    slug="aerojet-mr-143-elform-chamber-nozzle",
    name="Aerojet MR-143 (MPS-130 CubeSat, AF-M315E) iridium/rhenium chamber and nozzle by EL-Form (sized for 1 N, est.)",
    catalog_id="aerojet-mr-143-elform-chamber-nozzle",
    material="Ir/Re (iridium-lined rhenium)",
    process="other (EL-Form molten-salt electrodeposition on a mandrel)",
    grade="D",
    grade_reason="no MR-143 dimension or thrust was found in readable sources; the chamber is sized from an assumed 1 N "
                 "thrust and typical AF-M315E chamber pressure, and drawn as a plain catalyst chamber, conical throat and "
                 "15 deg nozzle.",
    sources=S,
    dims=d,
    plausible=["the attachment skirt", "the cylindrical catalyst chamber and conical nozzle"],
    pins_down=["Ir/Re chamber-nozzle made by EL-Form for the MR-143 of Aerojet's MPS-130 AF-M315E CubeSat module, four "
               "engines per system (S1)", f"throat about {dt:.2f} mm for 1 N at 1.4 MPa (estimate)"],
    still_guessed=["thrust (1 N assumed), chamber pressure and area ratio", "catalyst-bed size", "wall thickness",
                   "interfaces to the injector and valve"],
    min_wall=w,
    min_hole=dt,
    section_axis="y",
    view=(1.0, -1.0, 0.5),
    role="Combustion chamber and nozzle of the MR-143, one of four small AF-M315E (HAN-based green monopropellant) "
         "thrusters on Aerojet's MPS-130 modular CubeSat propulsion system for 3U (4 kg) and 6U (10 kg) craft (S1). The "
         "iridium-lined rhenium shell, grown by EL-Form electrodeposition on a mandrel, takes the high flame temperature "
         "of AF-M315E; the catalyst bed sits in the chamber and the injector and valve attach upstream.",
    method="""
1. Thrust assumed 1 N (Aerojet's CubeSat-scale AF-M315E class, S2); chamber pressure 1.4 MPa and Cf 1.75 assumed;
   At = F / (Cf Pc) gives a throat of about 0.72 mm.
2. Area ratio 50, 15 deg conical divergence, 45 deg convergence, a 6 mm catalyst chamber 14 mm long and a 0.4 mm
   Re wall are estimates for a 1 N monoprop of a quarter the usual volume (S1).
3. S1's component figure was not retrieved, so the outside is a plain shell plus a plausible attachment skirt.
""",
    section_suggestion="the whole part, full size, lying on its side on the D40 plate (28 mm long, 9 mm tall)",
    print_note="""
The part is tiny: about 9 x 9 x 28 mm, so it fits the D40 bed full size lying on its side (or the T3
plate). The 0.72 mm throat and 0.4 mm wall are at FT-1's limits (0.4 mm wall near resolution; a sub-0.8 mm bore
is hard to clear of powder), which makes it a good resolution test. EL-Form Ir/Re is not a powder process; print
it in 316L or IN718 as a geometry stand-in.
""",
)

if __name__ == "__main__":
    print(f"throat {dt:.3f} mm, exit {de:.2f} mm, length {z3 + d['skirt_len'].value:.1f} mm")
    finish(part, chamber, HERE, tol=0.01, angtol=0.15)
