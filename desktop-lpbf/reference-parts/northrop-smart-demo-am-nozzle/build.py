"""Northrop Grumman SMART Demo solid rocket motor: additively manufactured titanium nozzle structure (2023) and
primary nozzle (2025 test). Reconstruction for issue 430: grade D envelope of a titanium nozzle housing for an
assumed 29 in (BAMM-class) motor, with the ablative liner shown as the void it fills; no dimensions are public.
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
    Source("S1", "Northrop Grumman tests rocket motor with AM nozzle", "Metal AM magazine", "2025-09",
           "https://www.metal-am.com/northrop-grumman-tests-rocket-motor-with-am-nozzle/",
           "copyrighted, cited only (page refused the runner, 403; read from a search summary)",
           "second SMART Demo static test at Promontory, Utah, with an additively manufactured primary nozzle"),
    Source("S2", "Northrop Grumman tests new solid rocket motor (SMART Demo, 2023-12-07)", "SpaceNews", "2023-12",
           "https://spacenews.com/?p=213768", "copyrighted, cited only (read from a search summary; 429 on fetch)",
           "static fire on 7 December 2023 at Promontory, about half a minute; additively manufactured parts "
           "including a titanium structure in the nozzle; internally funded"),
    Source("S3", "Northrop Grumman tests solid rocket motor", "Digital Engineering 24/7", "2023-12",
           "https://www.digitalengineering247.com/article/northrop-grumman-tests-solid-rocket-motor",
           "copyrighted, cited only (search summary)", "nozzle structure components and long-lead tooling made by AM; "
           "developed in under a year; lead times cut 75 % across the demo's technologies"),
    Source("S4", "Solid Motor Annual Rocket Technology (SMART) Demonstrator", "Northrop Grumman", "2025",
           "https://northropgrumman.com/space/smart-demo", "copyrighted, cited only",
           "annual design-build-test series; additively manufactured motor components and tooling"),
    Source("S5", "2024 SMART Demo datasheet (approved for public release)", "Northrop Grumman", "2025",
           "https://media.northropgrumman.com/e1b04591-29f4-4c4b-926c-b3850018c858/SMART-Demo-datasheet-2024_Original%20file.pdf",
           "copyrighted, cited only", "2024 motor: 'additively manufactured nozzle structure' and 'high-strength "
           "nozzle structure' among its AM components; cutaway marked not to scale"),
    Source("S6", "2025 SMART Demo datasheet (NG25-2002)", "Northrop Grumman", "2025",
           "https://media.northropgrumman.com/5a6931e5-3bdc-4d91-9ec6-b427002e47b8/smart-demo-data-sheet_2025_v15_Original%20file.pdf",
           "copyrighted, cited only", "2025 motors BAMM 2.0 and SMASH!22, building on previous projects; BAMM 2.0 "
           "lists additively manufactured components"),
    Source("S7", "Northrop solid rocket motor test (BAMM!29 2.0)", "The Defense Post", "2026-02-02",
           "https://thedefensepost.com/2026/02/02/northrop-solid-rocket-motor-test/", "copyrighted, cited only",
           "BAMM!29 2.0 is a 29 in motor, static-fired two months after SMASH!22 (22 in); both in the program's "
           "third year"),
]
d = {
    "motor_dia": Dim(29 * 25.4, "est.: the 2024 motor with the AM nozzle structure (S5) is taken to be the first "
                                "BAMM, whose 2.0 version is 29 in (S7); not confirmed by the sources",
                     "22-29 in (SMASH!22 / BAMM!29)"),
    "throat_dia": Dim(0.2 * 29 * 25.4, "est.: about 0.2 x the motor diameter", "+-40 %"),
    "eps": Dim(12.0, "est.: sea-level static-test nozzle", "+-5", unit="-"),
    "entry_dia": Dim(0.0, "est.: 0.55 x motor diameter at the aft-closure joint", "+-20 %"),
    "conv_half_angle": Dim(35.0, "est.", "+-10 deg", unit="deg"),
    "exit_half_angle": Dim(17.0, "est.: conical exit cone", "+-5 deg", unit="deg"),
    "liner_throat": Dim(18.0, "est.: ablative / throat insert thickness at the throat (not part of the print)", "+-8"),
    "liner_exit": Dim(7.0, "est.: liner thickness at the exit", "+-4"),
    "shell_t": Dim(4.0, "est.: titanium housing wall", "+-2"),
    "flange_t": Dim(16.0, "est.: attach flange to the aft closure", "+-5"),
    "flange_w": Dim(30.0, "est.", "+-10"),
    "flange_bolts": Dim(24, "est.", "+-8", unit="count"),
    "bolt_hole": Dim(10.5, "est.: M10 clearance", "+-2"),
}
Dm, Dt, eps = d["motor_dia"].value, d["throat_dia"].value, d["eps"].value
De = Dt * math.sqrt(eps)
d["entry_dia"].value = round(0.55 * Dm, 1)
Rt, Re, Ri = Dt / 2, De / 2, d["entry_dia"].value / 2
tc, te = math.radians(d["conv_half_angle"].value), math.radians(d["exit_half_angle"].value)
Lc = (Ri - Rt) / math.tan(tc)
Le = (Re - Rt) / math.tan(te)
# gas-side contour (z = 0 at the entry, throat at z = Lc), then the liner, then the titanium shell outside it
gas = [(0.0, Ri), (Lc - 8.0, Rt + 8.0 * math.tan(tc)), (Lc, Rt), (Lc + 8.0, Rt + 8.0 * math.tan(te)), (Lc + Le, Re)]
lt, lx = d["liner_throat"].value, d["liner_exit"].value


def liner_t(z):
    """Liner thickness: constant through the entry and throat, tapering to the exit value (est.)."""
    if z <= Lc:
        return lt
    return lt + (lx - lt) * (z - Lc) / Le


inner = [(z, r + liner_t(z)) for z, r in gas]
ts = d["shell_t"].value
outer = [(z, r + ts / max(math.cos(math.atan2(abs(r2 - r1), z2 - z1)), 0.6)) for (z, r), (z1, r1), (z2, r2) in
         zip(inner, [inner[0]] + inner[:-1], inner[1:] + [inner[-1]])]
loop = [(r, z) for z, r in inner] + [(r, z) for z, r in reversed(outer)]
shell = cq.Workplane("XZ").polyline(loop).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
fl_ri = inner[0][1]
fl_ro = fl_ri + ts + d["flange_w"].value
flange = cq.Solid.makeCylinder(fl_ro, d["flange_t"].value).cut(cq.Solid.makeCylinder(fl_ri + 0.5, d["flange_t"].value))
ex_ring = (cq.Solid.makeCylinder(outer[-1][1] + 8.0, 10.0, cq.Vector(0, 0, Lc + Le - 10.0))
           .cut(cq.Solid.makeCylinder(inner[-1][1] + 0.5, 12.0, cq.Vector(0, 0, Lc + Le - 11.0))))
body = shell.fuse(flange, ex_ring)
# (axial ribs were tried as separate fused solids, but the fuse corrupted the body; they are left out)
rbc = fl_ri + ts + d["flange_w"].value / 2 + 2.0
holes = [cq.Solid.makeCylinder(d["bolt_hole"].value / 2, d["flange_t"].value + 2,
                               cq.Vector(rbc * math.cos(math.radians(k * 360.0 / int(d["flange_bolts"].value))),
                                         rbc * math.sin(math.radians(k * 360.0 / int(d["flange_bolts"].value))), -1))
         for k in range(int(d["flange_bolts"].value))]
tool = holes[0]
for h in holes[1:]:
    tool = tool.fuse(h)
noz = body.cut(tool).clean()
noz = max(noz.Solids(), key=lambda s_: s_.Volume()) if hasattr(noz, "Solids") else noz

part = Part(
    slug="northrop-smart-demo-am-nozzle",
    name="Northrop Grumman SMART Demo solid rocket motor: additively manufactured titanium nozzle structure (housing)",
    catalog_id="northrop-smart-demo-am-nozzle",
    material="Ti-6Al-4V",
    process="AM (process not published)",
    grade="D",
    grade_reason="the sources say only that a titanium nozzle structure (2023) and a primary nozzle (2025) were made "
                 "by AM for SMART Demo static tests; the nozzle size is not published, so this is an envelope of a "
                 "typical titanium nozzle housing for a 29 in motor (an association, not a stated fact).",
    sources=S,
    dims=d,
    plausible=["the whole size: motor diameter 29 in (737 mm) by association with BAMM!29, throat 147 mm, area ratio "
               "12 (all assumed)", "a conical "
               "convergent-divergent titanium housing outside an ablative liner (drawn as the void it fills)",
               "attach flange with 24 M10 bolts and an exit ring (any stiffening ribs or lattice are not drawn)", "Ti-6Al-4V: S2 says "
               "titanium only"],
    pins_down=["an additively manufactured titanium structure in the nozzle (S2, 2023) and an additively "
               "manufactured primary nozzle (S1, 2025), both on static tests at Promontory, Utah",
               "7 December 2023 static fire of about 30 s (S2)", "the 2024 motor's AM 'high-strength nozzle structure' "
               "(S5)"],
    still_guessed=["every dimension (which motor carried the AM nozzle, and so its scale, is inferred)", "the AM process", "the liner, "
                   "throat insert and any flex seal are not drawn"],
    min_wall=d["shell_t"].value,
    min_hole=d["bolt_hole"].value,
    section_axis="y",
    view=(1.0, -1.2, 0.7),
    role="SMART Demo (Solid Motor Annual Rocket Technology) is Northrop Grumman's internally funded series of solid "
         "rocket motor demonstrators, each designed, built and static-fired within about a year at Promontory, "
         "Utah. The 2023 motor carried an additively manufactured titanium structure in its nozzle; the 2025 motor "
         "an additively manufactured primary nozzle (S1, S2). The nozzle housing carries the pressure and thrust "
         "loads of the ablative liner and bolts to the motor's aft closure.",
    method="""
1. No nozzle size is published. The 2024 SMART Demo motor, whose nozzle structure was additively manufactured
   (S5), is taken to be the first BAMM, so 29 in across like BAMM!29 2.0 (S7); a throat of 0.2 motor diameters,
   area ratio 12 and a conical exit cone (17 deg) for a sea-level static test are assumed.
2. The titanium housing is drawn 4 mm thick outside an assumed ablative liner (18 mm at the throat, 7 mm at the
   exit), with an attach flange at the entry and an exit ring. All estimates.
""",
    section_suggestion="a 10 mm-tall, 100 mm-long arc of the throat housing (about 220 mm across) on the T3 plate",
    print_note="""
At about 0.55 m across and 0.8 m long the assumed housing is far beyond FT-1. A full-size 100 mm arc of the
throat housing, 10 mm tall, fits the T3 plate; titanium is not an FT-1 alloy, so 316L or AlSi10Mg stand in for a
geometry check.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(noz), HERE, tol=0.1, angtol=0.3)
