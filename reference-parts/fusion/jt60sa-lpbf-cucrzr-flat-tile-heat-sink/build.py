"""JT-60SA enhanced tungsten divertor: CEA's LPBF CuCrZr hypervapotron heat-sink mock-up "HV Chevron", as printed
(S3). A 260 mm bar with a pentagonal section; inside, a hypervapotron channel whose heated wall carries V-shaped fins
(60 degree included angle, 3 mm fins and 3 mm grooves with round roots, 4 mm tall) over 146 mm, flow-straightening
transitions and solid ends with 5 mm apertures, later machined into 12/15 mm pipes. Printed on a Farsoon FS271M,
HIPed at 980 C, gas quenched and aged; tested unarmored in HADES at 40 C, 20 bar, 7 m/s water: stable for 100 cycles at
10 and 15 MW/m2, then taken to 25 MW/m2 in the second flow direction without structural failure (S3).
Grade B: S3 figs. 1 and 3 are dimensioned drawings of the printed part; the transition lofts, the aperture height and
the apex flat are scaled. Groove roots are drawn round, as in S3 fig. 1d. The sister "HV Diagonal" (45 degree straight
fins) is not modeled. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Actively cooled plasma facing components design for W7-X and JT-60SA in support of the ITER divertor "
           "(IAEA FEC 2025 pre-print, IAEA-CN-316/3023)", "CEA IRFM, CEA LITEN, IPP, FZJ, F4E and partners", "2025",
           "https://conferences.iaea.org/event/392/contributions/35734/", "copyrighted, cited only",
           "sec. 3: LPBF CuCrZr chevron and diagonal mock-ups, HIP, HADES up to 24 MW/m2 without CHF; fig. 7 mock-ups"),
    Source("S2", "Technological developments for the W7-X and JT-60SA metallic actively cooled divertors (slides)",
           "CEA IRFM for EUROfusion WPDIV", "2024-10-15",
           "https://conferences.iaea.org/event/381/contributions/32162/attachments/18250/30759/2024_10_IAEA%20LONG%20pulse_WPDIV_final_share.pdf",
           "copyrighted, cited only", "enhanced flat-tile concept; 15 MW/m2 target; earlier 98 x 98 mm LPBF mock-up"),
    Source("S3", "Promising cooling concepts for enhanced JT-60SA tungsten actively cooled divertor (Nucl. Mater. Energy, "
           "102030)", "CEA IRFM, CEA LITEN, F4E, Universidad Politecnica de Madrid (EUROfusion WPDIV)", "2025",
           "https://doi.org/10.1016/j.nme.2025.102030", "CC BY 4.0",
           "fig. 1 fin layouts (21 mm channel, 18 mm fins span, 1.5 mm side slots, 3 mm fins and gaps, 4 mm tall, R1.5 "
           "roots, 60 deg chevron); fig. 3a section (32 x 32.7 mm, 5.5 mm walls, 55 deg roof, 9 mm heated wall); fig. 3b "
           "lengths 32 + 25 + 146 + 25 + 32 mm and 5 mm apertures; table 2 LPBF parameters; fig. 6 hardness; fig. 7 HADES"),
]
d = {
    "length": Dim(260.0, "S3 fig. 3b: 260 mm overall (32 + 25 + 146 + 25 + 32)", "+-0"),
    "end_len": Dim(32.0, "S3 fig. 3b: 32 mm solid end each side", "+-0"),
    "trans_len": Dim(25.0, "S3 fig. 3b: 25 mm transition each side", "+-0"),
    "fin_len": Dim(146.0, "S3 fig. 3b: 146 mm finned length", "+-0"),
    "width": Dim(32.0, "S3 fig. 3a: 32 mm wide", "+-0"),
    "height": Dim(32.7, "S3 fig. 3a: 32.7 mm high", "+-0"),
    "wall": Dim(5.5, "S3 text and fig. 3a: 5.5 mm walls", "+-0"),
    "roof": Dim(55.0, "S3 fig. 3a: 55 deg roof faces (self-supporting)", "+-0", unit="deg"),
    "heated": Dim(9.0, "S3 fig. 3a: 9 mm from the heated face to the groove roots", "+-0"),
    "ch_w": Dim(21.0, "S3 fig. 1: 21 mm channel at the fins", "+-0"),
    "fin_span": Dim(18.0, "S3 fig. 1: 18 mm finned width", "+-0"),
    "fin_t": Dim(3.0, "S3 fig. 1: 3 mm fins, normal to the fin", "+-0"),
    "gap": Dim(3.0, "S3 fig. 1: 3 mm grooves, normal to the fin", "+-0"),
    "fin_h": Dim(4.0, "S3 fig. 1d: 4 mm fin height", "+-0"),
    "arm": Dim(30.0, "S3 fig. 1a: 60 deg included angle, so arms 30 deg from the axis (S3's text says 60 deg to the "
                     "flow; the figure is followed)", "+-2", unit="deg"),
    "apex_z": Dim(27.2, "derived: 32.7 - 5.5; inner apex flattened there", "+-0.5"),
    "ap_d": Dim(5.0, "S3 fig. 3b: 5 mm apertures through the ends", "+-0"),
    "ap_z": Dim(18.0, "est.: aperture height above the heated face, scaled from S3 fig. 3a", "+-1"),
    "tr_d": Dim(11.0, "est.: small end of each transition, S3 fig. 3a", "+-1.5"),
}
v = {k: x.value for k, x in d.items()}
L, Wd, H, t = v["length"], v["width"], v["height"], v["wall"]
tan_r = math.tan(math.radians(v["roof"]))
side_h = H - (Wd / 2 - 3.45) * tan_r            # vertical side height with a 6.9 mm top flat
top_half = Wd / 2 - (H - side_h) / tan_r
outer = [(-Wd / 2, 0), (Wd / 2, 0), (Wd / 2, side_h), (top_half, H), (-top_half, H), (-Wd / 2, side_h)]
body = cq.Workplane("YZ").polyline(outer).close().extrude(L)

x0 = v["end_len"] + v["trans_len"]               # start of the finned channel
x1 = x0 + v["fin_len"]
zf = v["heated"] + v["fin_h"]                    # fin tops = channel floor (z = 13)
hw = v["ch_w"] / 2
apex_hw = (zf + hw * tan_r - v["apex_z"]) / tan_r
chan = [(-hw, v["heated"]), (hw, v["heated"]), (hw, zf), (apex_hw, v["apex_z"]), (-apex_hw, v["apex_z"]), (-hw, zf)]


def chan_wire(x):
    return cq.Wire.makePolygon([cq.Vector(x, y, z) for (y, z) in chan], close=True)


def round_wire(x):
    return cq.Wire.makeCircle(v["tr_d"] / 2, cq.Vector(x, 0, v["ap_z"]), cq.Vector(1, 0, 0))


void = cq.Workplane("YZ").workplane(offset=x0).polyline(chan).close().extrude(v["fin_len"])
for (xa, xb) in ((v["end_len"], x0), (x1, x1 + v["trans_len"])):  # transitions: round end to channel section
    wa, wb = (round_wire(xa), chan_wire(xb)) if xa < x0 else (chan_wire(xa), round_wire(xb))
    void = void.union(cq.Workplane("XY").add(cq.Solid.makeLoft([wa, wb], ruled=True)))
for (xa, ln) in ((-1.0, v["end_len"] + 1.5), (x1 + v["trans_len"] - 0.5, v["end_len"] + 1.5)):  # 5 mm apertures
    void = void.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(v["ap_d"] / 2, ln, cq.Vector(xa, 0, v["ap_z"]),
                                                                     cq.Vector(1, 0, 0))))
body = body.cut(void)

# fin layer: start solid between z = 9 and 13 over the finned length, then cut the side slots and V grooves
fin_layer = cq.Workplane("XY").workplane(offset=v["heated"]).center((x0 + x1) / 2, 0) \
    .rect(v["fin_len"], v["ch_w"]).extrude(v["fin_h"])
body = body.union(fin_layer)
slot_w = (v["ch_w"] - v["fin_span"]) / 2
for sy in (-1, 1):
    body = body.cut(cq.Workplane("XY").workplane(offset=v["heated"]).center((x0 + x1) / 2, sy * (hw - slot_w / 2))
                    .rect(v["fin_len"], slot_w).extrude(v["fin_h"] + 0.01))
a = math.radians(v["arm"])
pitch = (v["fin_t"] + v["gap"]) / math.sin(a)     # axial repeat (12 mm)
half_span = v["fin_span"] / 2
arm_len = half_span / math.sin(a) + 1.0           # past the fin ends into the side slot
r = v["gap"] / 2
grooves = None
xk = x0 + half_span / math.tan(a) + 1.5           # apex of the first groove (apex points +x, the WD1 flow)
while xk <= x1 - 1.5:
    for sy in (-1, 1):
        ang = math.pi - sy * a                     # arm runs back from the apex toward -x
        dx, dy = math.cos(ang), math.sin(ang)
        box = (cq.Workplane("XY").box(arm_len + r, v["gap"], v["fin_h"] - r + 0.01, centered=(False, True, False))
               .translate((-r, 0, v["heated"] + r)))
        cyl = cq.Workplane("XY").add(cq.Solid.makeCylinder(r, arm_len + r, cq.Vector(-r, 0, v["heated"] + r),
                                                            cq.Vector(1, 0, 0)))
        g = box.union(cyl).rotate((0, 0, 0), (0, 0, 1), math.degrees(ang)).translate((xk, 0, 0))
        grooves = g if grooves is None else grooves.union(g)
    xk += pitch
clip = cq.Workplane("XY").workplane(offset=v["heated"] - 0.01).center((x0 + x1) / 2, 0) \
    .rect(v["fin_len"], v["ch_w"]).extrude(v["fin_h"] + 0.02)
body = body.cut(grooves.intersect(clip))
body = body.translate((-L / 2, 0, 0))

part = Part(
    slug="jt60sa-lpbf-cucrzr-flat-tile-heat-sink",
    name="JT-60SA enhanced W divertor: CEA LPBF CuCrZr hypervapotron heat-sink mock-up 'HV Chevron' (260 mm, "
         "HADES-tested to 25 MW/m2)",
    catalog_id="jt60sa-lpbf-cucrzr-flat-tile-heat-sink", material="CuCrZr", process="LPBF", grade="B",
    grade_reason="S3 figs. 1 and 3 are dimensioned drawings of the printed part (section, lengths, fin layout); the "
                 "transition lofts, the aperture height and the apex flat are scaled from S3 fig. 3.",
    sources=S, dims=d,
    plausible=["ruled lofts from a 11 mm round end to the channel section", "aperture axis 18 mm above the heated face",
               "flat apex at 27.2 mm"],
    pins_down=["260 x 32 x 32.7 mm pentagonal bar, 5.5 mm walls, 55 deg self-supporting roof, 9 mm heated wall (S3)",
               "chevron fins: 60 deg included, 3 mm fins and grooves, 4 mm tall, R1.5 roots, 18 mm span, 1.5 mm side "
               "slots, 146 mm long (S3)", "FS271M; HIP 980 C/2 h, 150 C/min gas quench, 580 C/2 h age; 99.6 % dense (S3)",
               "HADES: 100 cycles each at 10 and 15 MW/m2; 25 MW/m2 in the second flow direction (S3)"],
    still_guessed=["the transition shape", "the machined outer shape after HIP (2.5 mm stock on each face)"],
    min_wall=v["fin_t"], min_hole=v["ap_d"], section_axis="y", section_at=0.0,
    method="A 260 mm prism of S3's pentagonal section. Inside, the 146 mm finned channel (21 mm wide at the fin tops, "
           "55 deg walls to an apex 5.5 mm under the top) sits on a 4 mm fin layer over a 9 mm heated wall; the fin layer "
           "has two 1.5 mm side slots and V grooves 3 mm wide with round roots at 12 mm axial pitch, leaving 3 mm chevron "
           "fins. Ruled lofts take the channel to an 11 mm round section over 25 mm at each end, and 5 mm apertures run "
           "through the 32 mm solid ends.",
    print_note="Print a full-size 100 mm piece of the finned channel, heated face down, on T3 (32 mm wide, cut to 11 mm "
               "tall it keeps the 9 mm heated wall and the fin roots), or the whole bar's middle 100 mm standing on D40 "
               "at reduced height. The chevron grooves and the 55 deg roof are the features to check.",
    section_suggestion="a 100 x 32 x 11 mm piece of the heated wall and fin layer, face down",
    role="Hypervapotron heat sink for a flat-tile tungsten divertor target, printed in CuCrZr with self-supporting "
         "chevron fins.",
    view=(1.0, -1.3, 0.9),
)
finish(part, body, HERE)
