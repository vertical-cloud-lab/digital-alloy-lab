"""SpaceX Merlin 1D main oxidizer valve (MOV) body, printed (first flown on Falcon 9 / Thaicom 6, 6 January 2014).
Reconstruction for issue 430: grade D envelope of a flanged LOX ball-valve body sized from the Merlin 1D's LOX flow;
no dimensions, drawings or openly licensed photos are public. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402


S = [
    Source("S1", "SpaceX 3D prints oxidizer valve (Falcon 9 / Thaicom 6)", "3DPrint.com (from SpaceX's 2014-07-31 "
           "release)", "2014", "https://3dprint.com/10830/spacex-3d-print-oxidizer-valve/", "copyrighted, cited only",
           "the part: MOV body of one of nine Merlin 1D engines, printed, flown 2014-01-06, qualified to fly "
           "interchangeably with cast parts; photo of the valve body (not reused)"),
    Source("S4", "SpaceX launches 3D-printed part to space, creates printed engine chamber for crewed spaceflight",
           "SpaceX", "2014-07-31",
           "https://www.spacex.com/news/2014/07/31/spacex-launches-3d-printed-part-space-creates-printed-engine-chamber-crewed",
           "copyrighted, cited only (page did not render for the runner)", "the MOV body flew on Thaicom 6; printed "
           "in under two days against months for a casting; better strength, ductility and fracture resistance than "
           "the cast part (as quoted by S1 and Wikipedia)"),
    Source("S3", "Merlin (rocket engine family)", "Wikipedia", "2026", "https://en.wikipedia.org/wiki/SpaceX_Merlin",
           "CC BY-SA (text, cited)", "Merlin 1D sea-level thrust about 845 kN, Isp about 282 s, LOX/RP-1, O/F about 2.36"),
]
d = {
    "lox_flow": Dim(214.0, "derived: 845 kN / (282 s x 9.81) = 305 kg/s total (S3), times 2.36 / 3.36 for LOX",
                    "+-10 %", unit="kg/s"),
    "line_velocity": Dim(25.0, "est.: typical LOX velocity downstream of a pump discharge", "15-30 m/s", unit="m/s"),
    "bore": Dim(0.0, "derived: area = flow / (rho_LOX 1141 kg/m3 x velocity)", "+-20 %"),
    "face_to_face": Dim(0.0, "est.: 2.2 x bore, typical of a flanged ball valve", "+-20 %"),
    "body_od": Dim(0.0, "est.: 1.6 x bore (ball housing, about 13 mm wall over the ball)", "+-15 %"),
    "ball_cavity": Dim(0.0, "est.: 1.35 x bore", "+-15 %"),
    "flange_od": Dim(0.0, "est.: bore + 80 mm", "+-15 %"),
    "flange_t": Dim(18.0, "est.", "+-5"),
    "flange_bolts": Dim(8, "est.", "+-4", unit="count"),
    "bolt_hole": Dim(13.0, "est.: M12 clearance", "+-2"),
    "actuator_boss_od": Dim(72.0, "est.: shaft boss for the actuator", "+-15"),
    "actuator_boss_h": Dim(55.0, "est.: above the body", "+-15"),
    "shaft_bore": Dim(26.0, "est.", "+-6"),
    "lug_w": Dim(30.0, "est.: mounting lugs to the engine structure", "+-10"),
    "lug_t": Dim(14.0, "est.", "+-4"),
    "wall_min": Dim(6.0, "est.: minimum wall of the body at the ball cavity", "+-2"),
}
area = d["lox_flow"].value / 1141.0 / d["line_velocity"].value
B = math.sqrt(4 * area / math.pi) * 1000
d["bore"].value = round(B, 1)
d["face_to_face"].value = round(2.2 * B, 1)
d["body_od"].value = round(1.6 * B, 1)
d["ball_cavity"].value = round(1.35 * B, 1)
d["flange_od"].value = round(B + 80.0, 1)
L, Dod, Dball, Dfl = d["face_to_face"].value, d["body_od"].value, d["ball_cavity"].value, d["flange_od"].value
tfl = d["flange_t"].value
# body along X: a revolved housing (neck, shoulder, ball housing, shoulder, neck), flanges, actuator boss, lug
rn, rh = B / 2 + 10.0, Dod / 2
prof = [(-L / 2, 0), (-L / 2, rn), (-0.30 * L, rn), (-0.20 * L, rh), (0.20 * L, rh), (0.30 * L, rn), (L / 2, rn),
        (L / 2, 0)]
housing = cq.Workplane("XY").polyline(prof).close().revolve(360, (0, 0, 0), (1, 0, 0))
fl1 = cq.Workplane("YZ").circle(Dfl / 2).extrude(tfl).translate((-L / 2, 0, 0))
fl2 = cq.Workplane("YZ").circle(Dfl / 2).extrude(tfl).translate((L / 2 - tfl, 0, 0))
boss = cq.Workplane("XY").circle(d["actuator_boss_od"].value / 2).extrude(Dod / 2 + d["actuator_boss_h"].value)
lug = (cq.Workplane("XY").box(d["lug_w"].value, d["lug_t"].value, 0.5 * Dod)
       .translate((0, -(Dod / 2 + d["lug_t"].value / 2 - 4.0), -0.15 * Dod)))
outer_keep = housing.union(fl1).union(fl2).union(boss).union(lug)
# internals: through bore, ball cavity, shaft bore, bolt holes in the flanges
bore = cq.Workplane("YZ").circle(B / 2).extrude(L + 2).translate((-L / 2 - 1, 0, 0))
ball = cq.Workplane("XY").add(cq.Solid.makeSphere(Dball / 2, cq.Vector(0, 0, 0), angleDegrees1=-90, angleDegrees2=90))
shaft = cq.Workplane("XY").circle(d["shaft_bore"].value / 2).extrude(Dod / 2 + d["actuator_boss_h"].value + 2)
nb = int(d["flange_bolts"].value)
rbc = (Dfl / 2 + rn) / 2
hl = []
for k in range(nb):
    a = math.radians(22.5 + k * 360.0 / nb)
    for x0 in (-L / 2 - 1, L / 2 - tfl - 1):
        hl.append(cq.Solid.makeCylinder(d["bolt_hole"].value / 2, tfl + 2,
                                        cq.Vector(x0, rbc * math.cos(a), rbc * math.sin(a)), cq.Vector(1, 0, 0)))
holes = cq.Workplane("XY").add(cq.Compound.makeCompound(hl))
valve = outer_keep.cut(bore).cut(ball).cut(shaft).cut(holes)

part = Part(
    slug="spacex-merlin-1d-main-oxidizer-valve-body",
    name="SpaceX Merlin 1D main oxidizer valve (MOV) body, printed (flown on Falcon 9, January 2014)",
    catalog_id="spacex-merlin-1d-main-oxidizer-valve-body",
    material="IN718",
    process="LPBF",
    grade="D",
    grade_reason="no dimensions, drawing or openly licensed photo is public; the bore is sized from the Merlin 1D's "
                 "LOX flow (S3) at a typical line velocity and the rest is a generic flanged ball-valve envelope.",
    sources=S,
    dims=d,
    plausible=["a ball valve: the MOV's valve type is not stated in the sources read", "all proportions (face to "
               "face 2.2 bores, housing 1.6 bores, ball cavity 1.35 bores)", "flanges, 8 M12 bolts, actuator boss "
               "and one mounting lug", "IN718: SpaceX did not name the alloy in the sources read"],
    pins_down=[f"LOX flow about {d['lox_flow'].value:.0f} kg/s per engine (S3) gives a {B:.0f} mm bore at 25 m/s",
               "the MOV body is a single printed piece replacing a casting, flown in one of nine Merlin 1D engines "
               "on 6 January 2014 and qualified to fly interchangeably with cast bodies (S1, S4)"],
    still_guessed=["valve type, bore, every outside dimension", "the alloy"],
    min_wall=d["wall_min"].value,
    min_hole=d["bolt_hole"].value,
    section_axis="y",
    view=(1.0, -1.3, 0.8),
    role="The main oxidizer valve admits liquid oxygen from the turbopump to the Merlin 1D's injector and is opened "
         "and closed at each start and shutdown. SpaceX printed the valve body in place of a casting (printed in "
         "under two days against months for a casting); it flew on Falcon 9's Thaicom 6 launch on 6 January 2014 "
         "and was qualified to fly interchangeably with cast bodies (S1, S4).",
    method=f"""
1. Merlin 1D: about 845 kN at Isp 282 s (S3), so about 305 kg/s of propellant, of which LOX is 2.36 / 3.36, about
   {d['lox_flow'].value:.0f} kg/s.
2. At 25 m/s (typical downstream of a LOX pump) the flow area is {area * 1e4:.0f} cm^2, a {B:.0f} mm bore.
3. A generic flanged ball-valve body is drawn round that bore: face to face 2.2 bores, housing 1.6 bores, ball cavity
   1.35 bores, flanges bore + 80 mm with 8 M12 bolts, an actuator boss and a mounting lug. All estimates.
""",
    section_suggestion="the flange and neck as a 10 mm-tall slice (about 200 mm across) do not fit; a 0.2x whole "
                       "body on the T3 plate is the practical print",
    print_note="""
The envelope (about 240 x 200 x 230 mm) is far beyond FT-1. A 0.2x model (about 48 mm) on the T3 plate, or 0.17x on
the D40 plate, shows the topology (through bore, ball cavity, actuator boss). The real part is a nickel alloy.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(valve.val()), HERE, tol=0.05, angtol=0.2)
