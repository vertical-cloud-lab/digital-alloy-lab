"""Blue Origin BE-4 oxidizer boost pump (OBP) housing: a single printed aluminum part with integral flow passages; the
hydraulic-turbine stages, nozzle and rotors are printed Monel. Envelope reconstruction for issue 430 (grade D): no
dimension is public, so the housing is sized from the BE-4's LOX flow.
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
    Source("S1", "Blue Origin's Liquid-Fueled BE-4 Rocket Engine Utilizes Additive Manufacturing to Make Boost Pump Components",
           "3DPrint.com (quoting Blue Origin)", "2017-02-02", "https://3dprint.com/163811/additive-manufacturing-blue-origin/",
           "copyrighted, cited only", "printed aluminum housing with integral flow passages, printed Monel turbine stages; OBP photo"),
    Source("S2", "Edison answer, rocket propulsion, part 12 (BE-4)", "Edison Scientific (lab query)", "2026", "",
           "lab-generated summary", "BE-4 thrust about 2,400 kN (550,000 lbf); first Vulcan flight January 2024"),
]
thrust = 2.4e6  # N
isp, mr, rho_lox = 310.0, 3.6, 1141.0
mdot_ox = thrust / (isp * 9.81) * mr / (1 + mr)
q = mdot_ox / rho_lox
d = {
    "thrust": Dim(2400.0, "S2 (stated, about 550,000 lbf)", "+-5 %", unit="kN"),
    "lox_flow": Dim(round(mdot_ox), "derived: thrust / (Isp 310 s est. x g) x O/F 3.6/(1+3.6) (est.)", "+-15 %", unit="kg/s"),
    "bore": Dim(300.0, "derived: about 8 m/s inlet velocity at the LOX volume flow (est.)", "+-60 mm",
                note=f"volume flow {q:.2f} m3/s"),
    "wall": Dim(8.0, "est.: aluminum pressure wall of a low-pressure boost pump", "+-4 mm"),
    "length": Dim(400.0, "est.: inducer plus hydraulic-turbine stages, about 1.3 bore diameters", "+-100 mm"),
    "flange_od": Dim(380.0, "est.: inlet and outlet bolted flanges", "+-40 mm"),
    "flange_t": Dim(20.0, "est.", "+-6 mm"),
    "hub_dia": Dim(110.0, "est.: bearing and shaft hub carried on struts", "+-30 mm"),
    "strut_t": Dim(12.0, "est.: six inlet struts", "+-4 mm"),
    "torus_r": Dim(185.0, "est.: turbine-drive manifold (annular box ring) centerline radius", "+-30 mm"),
    "torus_tube": Dim(50.0, "est.: manifold ring section, 50 x 50 mm with 4 mm walls", "+-15 mm"),
    "drive_port": Dim(40.0, "est.: turbine drive-flow inlet bore", "+-10 mm"),
    "nozzle_hole": Dim(10.0, "est.: six feed holes from the manifold to the turbine nozzle ring", "+-4 mm"),
}
B, w, L = d["bore"].value / 2, d["wall"].value, d["length"].value
fo, ft = d["flange_od"].value / 2, d["flange_t"].value
rh, st = d["hub_dia"].value / 2, d["strut_t"].value
Rt, rt = d["torus_r"].value, d["torus_tube"].value / 2
zt = 0.78 * L
body = cq.Workplane("XY").circle(B + w).extrude(L)
for z0 in (0.0, L - ft):
    body = body.union(cq.Workplane("XY").circle(fo).extrude(ft).translate((0, 0, z0)))
# turbine drive manifold (torus) and its inlet pipe
ring = (cq.Workplane("XY").circle(Rt + rt).circle(Rt - rt).extrude(2 * rt).translate((0, 0, zt - rt)))
body = body.union(ring)
body = body.union(cq.Workplane("YZ").circle(d["drive_port"].value / 2 + 5).extrude(Rt + 80).translate((0, 0, zt)))
# six webs tie the manifold to the barrel
for k in range(6):
    a = math.radians(30 + 60 * k)
    web = (cq.Workplane("XY").rect(Rt - B, 10).extrude(30).translate(((Rt + B) / 2, 0, zt - 15))
           .rotate((0, 0, 0), (0, 0, 1), math.degrees(a)))
    body = body.union(web)
# bore, then hub on struts
body = body.cut(cq.Workplane("XY").circle(B).extrude(L + 2).translate((0, 0, -1)))
hub = cq.Workplane("XY").circle(rh).extrude(0.55 * L).translate((0, 0, 0.3 * L))
hub = hub.union(cq.Workplane("XY").add(cq.Solid.makeCone(rh, 0.0, 0.18 * L, cq.Vector(0, 0, 0.3 * L), cq.Vector(0, 0, -1))))
for k in range(6):
    hub = hub.union(cq.Workplane("XY").rect(B - rh + 2, st).extrude(0.2 * L)
                    .translate(((B + rh) / 2, 0, 0.35 * L)).rotate((0, 0, 0), (0, 0, 1), 60 * k))
body = body.union(hub)
# hollow manifold, drive bore, feed holes into the barrel, flange bolt holes
body = body.cut(cq.Workplane("XY").circle(Rt + rt - 4.0).circle(Rt - rt + 4.0).extrude(2 * rt - 8.0).translate((0, 0, zt - rt + 4.0)))
body = body.cut(cq.Workplane("YZ").circle(d["drive_port"].value / 2).extrude(80 + rt).translate((Rt, 0, zt)))
for k in range(6):
    a = 30 + 60 * k
    hole = (cq.Workplane("YZ").circle(d["nozzle_hole"].value / 2).extrude(Rt - B + 2 * w).translate((B - w, 0, zt))
            .rotate((0, 0, 0), (0, 0, 1), a))
    body = body.cut(hole)
pts = [((fo - 18) * math.cos(math.radians(a)), (fo - 18) * math.sin(math.radians(a))) for a in range(0, 360, 22)]
for z0 in (0.0, L - ft):
    body = body.cut(cq.Workplane("XY").pushPoints(pts).circle(5.5).extrude(ft + 2).translate((0, 0, z0 - 1)))

part = Part(
    slug="blue-origin-be4-ox-boost-pump",
    name="Blue Origin BE-4 oxidizer boost pump housing (one-piece printed aluminum with integral flow passages; Monel turbine stages)",
    catalog_id="blue-origin-be4-ox-boost-pump",
    material="AlSi10Mg",
    process="LPBF (est.; source says 3-D additive manufacturing)",
    grade="D",
    grade_reason="the source names the printed parts and materials but gives no dimension; the housing is sized from the "
                 "engine's LOX flow and its layout is a generic boost-pump arrangement.",
    sources=S,
    dims=d,
    plausible=["the whole layout: barrel, strut-mounted hub, annular turbine-drive manifold with six feed holes, two flanges",
               "every dimension (sized from an estimated 600 kg/s LOX flow)", "AlSi10Mg: the source says aluminum"],
    pins_down=["a single printed aluminum housing with integral internal flow passages (S1)",
               "printed Monel hydraulic-turbine stages, nozzle and rotors (not drawn) (S1)"],
    still_guessed=["size, flange and port positions", "the real internal passage routing", "rotor and turbine parts (not drawn)"],
    min_wall=4.0, min_hole=d["nozzle_hole"].value,
    section_axis="y", view=(1.0, -1.0, 0.7),
    role="The BE-4's oxidizer boost pump raises the pressure of the liquid oxygen arriving from the tank so the main "
         "oxidizer turbopump does not cavitate; it is driven by a multi-stage hydraulic turbine. Blue Origin printed the "
         "housing as one aluminum part with integral flow passages and printed the turbine stages, nozzle and rotors in "
         "Monel; the printed OBP was tested in 2016-2017 (S1). The BE-4 powers Vulcan Centaur (first flight January 2024) "
         "and New Glenn (S2).",
    method="""
1. S1 gives the materials and the printed pieces; no size. S2 gives the thrust (about 2,400 kN).
2. LOX flow is estimated as about 600 kg/s (Isp 310 s and mixture ratio 3.6 assumed), 0.54 m3/s; an 8 m/s inlet
   velocity gives a 300 mm bore.
3. The housing is drawn as an 8 mm wall barrel 400 mm long with two flanges, a strut-mounted hub, and a toroidal
   turbine-drive manifold with a side inlet and six feed holes into the barrel. All of this is a plausible layout.
""",
    section_suggestion="a 0.1x model (38 x 38 x 40 mm) on the D40 plate, or a full-size 11 mm slice of the manifold wall and feed hole",
    print_note="""
The housing (about 0.4 m across, est.) is far beyond FT-1's beds. A 0.1x model on the D40 plate keeps the barrel,
struts and manifold but its 0.4 mm manifold wall is at FT-1's limit; a full-size 11 mm slice through the manifold
and one feed hole on the T3 plate shows the integral passage at true wall thickness.
""",
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.1, angtol=0.25)
