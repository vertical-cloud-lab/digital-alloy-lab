"""Safran Arrius 2E hydro-mechanical unit (HMU), additively manufactured housing (Safran Helicopter Engines; the
Arrius 2E powers the Airbus H140). Reconstruction for issue 430: grade D, a plausible HMU housing topology (gearbox
drive flange, gear-pump cavity, smooth suction passage, metering-valve and shutoff-valve bores, ports, motor pad)
with conformal walls around the passages. Every number is a Dim with its source. Run with the CadQuery env:
python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Arrius 2E helicopter engine HMU in additive manufacturing", "Safran", "c. 2025",
           "https://www.safran-group.com/products-services/hmu-arrius-2e.md", "copyrighted, cited only",
           "the Arrius 2E (Airbus H140) has an additively manufactured HMU, almost 2 kg lighter than the milled unit "
           "with the same functionality; AM-only shapes improve rigidity and suction capacity"),
    Source("S2", "Safran obtains certification for LEAP engine lubrication unit made using additive manufacturing",
           "Safran", "2019-06-17",
           "https://www.safran-group.com/pressroom/safran-obtains-certification-leapr-engine-lubrication-unit-made-using-additive-manufacturing-2019-06-17.md",
           "copyrighted, cited only",
           "context only: Safran's certified AM fluid-equipment housings are aluminum (LEAP lubrication unit casing); "
           "the HMU's alloy is not stated"),
]
EST = "est.: plausible for a small-turboshaft HMU housing; no published value"
d = {
    "mass_saving": Dim(2.0, "S1 (stated): 'almost 2 kg' lighter than the milled unit", "", unit="kg"),
    "flange_d": Dim(110.0, EST + "; accessory-gearbox mounting flange", "+-30 %"),
    "flange_t": Dim(8.0, EST, "+-3"),
    "flange_bolt": Dim(6.6, "est.: M6 clearance, 6 bolts", "+-1"),
    "pump_gear_d": Dim(34.0, EST + "; gear-pump bores (two meshing gears)", "+-30 %"),
    "pump_depth": Dim(28.0, EST, "+-30 %"),
    "wall": Dim(4.0, EST + "; conformal wall around passages", "+-1.5"),
    "suction_d": Dim(14.0, EST + "; smooth suction passage (S1: AM improves suction capacity)", "+-30 %"),
    "disch_d": Dim(8.0, EST + "; discharge and bypass passages", "+-30 %"),
    "mv_bore": Dim(16.0, EST + "; metering-valve bore", "+-30 %"),
    "mv_len": Dim(90.0, EST, "+-30 %"),
    "sov_bore": Dim(14.0, EST + "; shutoff / pressurizing valve bore", "+-30 %"),
    "port_bore": Dim(14.0, EST + "; inlet and outlet fitting ports", "+-30 %"),
    "motor_pad": Dim(50.0, EST + "; metering-valve actuator (stepper or torque motor) pad", "+-30 %"),
}
v = lambda k: float(d[k].value)


def cyl(p, q, r):
    p = cq.Vector(*p)
    q = cq.Vector(*q)
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, (q - p).Length, p, q - p))


w = v("wall")
fd, ft = v("flange_d"), v("flange_t")
gr, pd = v("pump_gear_d") / 2, v("pump_depth")
# nodes (mm): x along the unit, y across, z up from the gearbox face
PUMP_IN, PUMP_OUT = (0.0, -gr - 2, ft + pd / 2), (0.0, gr + 2, ft + pd / 2)
INLET = (-78.0, -26.0, ft + 16)  # inlet port face center, opening -x
MV0, MV1 = (30.0, 44.0, 52.0), (30.0 + v("mv_len"), 44.0, 52.0)  # metering valve axis
SOV0, SOV1 = (112.0, -24.0, 26.0), (112.0, -24.0, 74.0)  # shutoff valve axis (vertical)
OUTLET = (112.0, -24.0, 86.0)  # outlet port face, opening +z

solid = []
# gearbox flange with the drive-shaft spigot
solid.append(cq.Workplane("XY").circle(fd / 2).extrude(ft))
# gear-pump body: a stadium boss around two meshing gear bores (axes along z)
solid.append(cq.Workplane("XY").slot2D(2 * gr + 2 * w + 2 * gr, 2 * gr + 2 * w, 90).extrude(pd + 2 * w).translate((0, 0, ft)))
# suction passage tube (inlet port to pump inlet), discharge tube (pump outlet to metering valve), bypass tube
tubes = [(INLET, (-40.0, -30.0, ft + 18), v("suction_d")), ((-40.0, -30.0, ft + 18), PUMP_IN, v("suction_d")),
         (PUMP_OUT, (14.0, 40.0, 40.0), v("disch_d")), ((14.0, 40.0, 40.0), MV0, v("disch_d")),
         ((MV1[0] - 10, 44.0, 52.0), (MV1[0] - 10, -24.0, 40.0), v("disch_d")),
         ((70.0, 44.0, 52.0), (-40.0, -30.0, ft + 18), v("disch_d"))]
for a, b, dia in tubes:
    solid.append(cyl(a, b, dia / 2 + w))
# metering-valve and shutoff-valve housings
solid.append(cyl((MV0[0] - 6, MV0[1], MV0[2]), (MV1[0] + 4, MV1[1], MV1[2]), v("mv_bore") / 2 + w + 2))
solid.append(cyl(SOV0, OUTLET, v("sov_bore") / 2 + w + 2))
# inlet port boss and outlet boss
solid.append(cyl((INLET[0] + 22, INLET[1], INLET[2]), INLET, v("port_bore") / 2 + w + 3))
# actuator (motor) pad on top of the metering-valve housing
mp = v("motor_pad")
solid.append(cq.Workplane("XY").box(mp, mp * 0.8, 8, centered=(True, True, False)).translate((75.0, 44.0, 52.0 + 8)))
# two ribs tying the valve housings to the flange (AM 'rigidity' shapes, S1; layout est.)
solid.append(cyl((40.0, 30.0, ft - 1), (60.0, 44.0, 46.0), 5.0))
solid.append(cyl((40.0, -20.0, ft - 1), (104.0, -24.0, 30.0), 5.0))
body = solid[0]
for s_ in solid[1:]:
    body = body.union(s_)
# internal passages and cavities
cuts = []
for yc in (-gr, gr):
    cuts.append(cyl((0, yc * 0.92, ft), (0, yc * 0.92, ft + pd), gr))
cuts.append(cyl((0, -gr * 0.92, -1), (0, -gr * 0.92, ft + 1), 10.0))  # drive spigot bore
for a, b, dia in tubes:
    cuts.append(cyl(a, b, dia / 2))
cuts.append(cyl(MV0, MV1, v("mv_bore") / 2))
cuts.append(cyl((MV1[0], MV1[1], MV1[2]), (MV1[0] + 5, MV1[1], MV1[2]), v("mv_bore") / 2 + 2))  # plug counterbore
cuts.append(cyl(SOV0, (OUTLET[0], OUTLET[1], OUTLET[2] + 1), v("sov_bore") / 2))
cuts.append(cyl((INLET[0] - 1, INLET[1], INLET[2]), (INLET[0] + 18, INLET[1], INLET[2]), v("port_bore") / 2))
for i in range(6):
    import math
    a = math.radians(60 * i + 30)
    cuts.append(cyl((47 * math.cos(a), 47 * math.sin(a), -1), (47 * math.cos(a), 47 * math.sin(a), ft + 1),
                    v("flange_bolt") / 2))
for dx in (-1, 1):
    for dy in (-1, 1):
        cuts.append(cyl((75 + dx * mp * 0.36, 44 + dy * mp * 0.28, 52), (75 + dx * mp * 0.36, 44 + dy * mp * 0.28, 69),
                        2.1))
cuts.append(cyl((75.0, 44.0, 52.0), (75.0, 44.0, 69.0), 9.0))  # actuator shaft into the metering valve
for c in cuts:
    body = body.cut(c)

part = Part(
    slug="safran-arrius-2e-additive-hmu",
    name="Safran Arrius 2E hydro-mechanical unit (HMU), additively manufactured housing (plausible topology)",
    catalog_id="safran-arrius-2e-additive-hmu",
    material="AlSi10Mg",
    process="metal AM (process not named; LPBF assumed)",
    grade="D",
    grade_reason="the OEM page states only that the HMU is additively manufactured, almost 2 kg lighter than the "
                 "milled unit, stiffer and better at suction (S1); the housing layout, sizes and alloy are estimates.",
    sources=S,
    dims=d,
    plausible=["the whole housing: a 110 mm gearbox flange, a two-gear pump cavity, a smooth 14 mm suction passage, "
               "a 16 mm metering-valve bore under an actuator pad, a shutoff-valve bore with the outlet port, "
               "discharge and bypass passages, two stiffening struts",
               "AlSi10Mg: Safran's certified AM fluid-equipment casings are aluminum (S2); the HMU alloy is not stated"],
    pins_down=["the HMU is additively manufactured, almost 2 kg lighter than the milled unit, with the same function; "
               "its AM-only shapes improve rigidity and suction (S1)"],
    still_guessed=["every dimension and passage", "whether the pump is inside the HMU", "alloy and process"],
    min_wall=v("wall"), min_hole=v("flange_bolt"),
    section_axis="z", section_at=52.0, view=(1.0, -1.2, 0.9),
    role="The fuel control of the Arrius 2E turboshaft (Airbus H140): the hydro-mechanical unit pumps fuel from the "
         "aircraft system and meters it to the injectors on the FADEC's command, with shutoff and overspeed functions. "
         "Safran makes its housing by additive manufacturing, almost 2 kg lighter than the milled unit, with shapes "
         "only AM allows that improve rigidity and the pump's suction capacity (S1).",
    method="""
1. S1 gives the function (an HMU with the same function as the milled unit), the 2 kg saving and the reasons
   (rigidity, suction). No figure or dimension is public.
2. The model is a plausible HMU housing for a small turboshaft: a 110 mm accessory-gearbox flange, a two-gear pump
   cavity, a smooth 14 mm suction passage from the inlet port, a metering-valve bore under an actuator pad, a
   shutoff-valve bore leading to the outlet port, discharge and bypass passages, and conformal 4 mm walls around
   every passage (the shape AM allows in place of a milled block).
3. Every size is an estimate.
""",
    section_suggestion="the inlet port with the first 40 mm of the 14 mm suction passage and its 4 mm wall, full size, "
                       "lying along the passage (about 40 x 30 x 22 mm) on the D40 plate",
    print_note="""
The housing (about 210 x 120 x 90 mm) is far beyond FT-1. A full-size coupon of the suction passage (14 mm bore, 4 mm
conformal wall, about 22 mm tall lying down) fits the D40 plate and tests a self-supporting round channel in
AlSi10Mg; print the passage with its axis horizontal and a teardrop top if the 14 mm round sags.
""",
)

if __name__ == "__main__":
    print("solids in body:", len(body.solids().vals()))
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
