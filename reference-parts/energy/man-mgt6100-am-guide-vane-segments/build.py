"""MAN Diesel & Turbo (now MAN Energy Solutions) printed turbine guide vane segments for the MGT6100 industrial gas turbine,
approved for serial production in April 2017. Reconstruction for issue 578 (grade D): the sources give the part (guide
vane segments), the engine (MGT6100, a 6-8 MW class machine) and the status, but not the stage, size, alloy or process.
The model is a plausible two-vane nozzle segment of a 6-8 MW class turbine: cambered airfoils between inner and outer
platforms, with hooks for the casing and a rail on the inner platform. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "MAN Diesel & Turbo now 3D-prints gas turbine components", "Power Engineering", "2017-04-19",
           "https://www.power-eng.com/gas/turbines/man-diesel-turbo-now-3d-prints-gas-turbine-components/", "copyrighted, cited only",
           "additively manufactured guide vane segments in MGT6100 gas turbines, approved for serial production after about a decade "
           "of R&D, with Fraunhofer ILT among the partners; a Center for Additive Manufacturing planned at Oberhausen; no stage, "
           "size, alloy or process"),
    Source("S2", "Gas turbines (MGT6000 product page)", "MAN Energy Solutions", "n.d.", "https://powerplants.man-es.com/products/gas-turbines",
           "copyrighted, cited only", "MGT6000 single-shaft about 6.6-7.8 MWe; two-shaft about 6.9-8.3 MW mechanical (via search summary)"),
]
d = {
    "r_hub": Dim(210.0, "est.: hub radius of the vane row of a 6-8 MW class turbine (S2 gives only the class)", "+-40"),
    "span": Dim(50.0, "est.: vane height", "+-15"),
    "n_vanes_row": Dim(36, "est.", "+-10", unit="count"),
    "vanes_per_seg": Dim(2, "est.: a doublet (S1 says 'segments')", "+-1", unit="count"),
    "chord": Dim(56.0, "est.: true chord", "+-12"),
    "tmax": Dim(0.20, "est.: max thickness / chord", "+-0.05", unit="ratio"),
    "turning": Dim(70.0, "est.: camber (flow turning) of a first-stage nozzle", "+-10", unit="deg"),
    "plat_t": Dim(4.0, "est.: platform thickness", "+-1.5"),
    "plat_len": Dim(62.0, "est.: axial length of the platforms", "+-12"),
    "hook_h": Dim(8.0, "est.: outer hooks and inner rail height", "+-3"),
    "hook_w": Dim(5.0, "est.", "+-2"),
}
v = {k: float(x.value) for k, x in d.items()}
RI, SPAN, PT, PL = v["r_hub"], v["span"], v["plat_t"], v["plat_len"]
RO = RI + SPAN
NV, NS = int(v["n_vanes_row"]), int(v["vanes_per_seg"])
seg_deg = 360.0 * NS / NV


def airfoil(chord, tmax, turning_deg, n=36):
    """NACA-thickness airfoil on a circular-arc camber line turning 0 -> -turning; x axial, y tangential."""
    phi = lambda s: -math.radians(turning_deg) * s  # noqa: E731
    cam = [(0.0, 0.0)]
    m = 400
    for i in range(1, m + 1):
        s0 = (i - 0.5) / m
        x, y = cam[-1]
        cam.append((x + chord / m * math.cos(phi(s0)), y + chord / m * math.sin(phi(s0))))
    up, lo = [], []
    for i in range(n + 1):
        s = (1 - math.cos(math.pi * i / n)) / 2  # cosine spacing
        j = min(int(round(s * m)), m)
        x, y = cam[j]
        t = 5 * tmax * chord * (0.2969 * math.sqrt(s) - 0.1260 * s - 0.3516 * s ** 2 + 0.2843 * s ** 3 - 0.1036 * s ** 4)
        t = max(t, 0.35)  # finite trailing edge (0.7 mm)
        nx, ny = -math.sin(phi(s)), math.cos(phi(s))
        up.append((x + nx * t / 2, y + ny * t / 2))
        lo.append((x - nx * t / 2, y - ny * t / 2))
    pts = up + lo[::-1][1:-1]
    xs = [p[0] for p in pts]
    xc = (max(xs) + min(xs)) / 2
    ys = [p[1] for p in pts]
    yc = (max(ys) + min(ys)) / 2
    return [(x - xc, y - yc) for x, y in pts]


prof = airfoil(v["chord"], v["tmax"], v["turning"])
# engine axis = x, radial = z at the segment center, tangential = y
vane = cq.Workplane("XY").workplane(offset=RI - PT / 2).polyline(prof).close().extrude(SPAN + PT)


def sector(r0, r1, x0, x1, deg):
    w = cq.Workplane("XZ").polyline([(x0, r0), (x1, r0), (x1, r1), (x0, r1)]).close().revolve(deg, (0, 0, 0), (1, 0, 0))
    return w.rotate((0, 0, 0), (1, 0, 0), -deg / 2)


half = PL / 2
inner = sector(RI - PT, RI, -half, half, seg_deg)
outer = sector(RO, RO + PT, -half, half, seg_deg)
seg = inner.union(outer)
for k in range(NS):
    th = (k + 0.5) * seg_deg / NS - seg_deg / 2
    seg = seg.union(vane.rotate((0, 0, 0), (1, 0, 0), th))
# trim the airfoils to the flow path between the platforms (they were extruded straight)
seg = seg.intersect(sector(RI - PT - v["hook_h"] - 1, RO + PT + v["hook_h"] + 1, -half, half, seg_deg))
seg = seg.cut(sector(RO + PT, RO + PT + 40, -half - 1, half + 1, seg_deg + 2)).cut(sector(RI - PT - 40, RI - PT, -half - 1, half + 1, seg_deg + 2))
# outer hooks (front and back) and an inner rail (back)
hh, hw = v["hook_h"], v["hook_w"]
seg = seg.union(sector(RO + PT - 0.5, RO + PT + hh, -half, -half + hw, seg_deg))
seg = seg.union(sector(RO + PT - 0.5, RO + PT + hh, half - hw - 6, half - 6, seg_deg))
seg = seg.union(sector(RI - PT - hh, RI - PT + 0.5, half - hw - 10, half - 10, seg_deg))

part = Part(
    slug="man-mgt6100-am-guide-vane-segments",
    name="MAN MGT6100 printed turbine guide vane segment (serial production since 2017)",
    catalog_id="man-mgt6100-am-guide-vane-segments",
    material="Ni-based (alloy not stated)",
    process="Metal AM (process not stated; LPBF, est.)",
    grade="D",
    grade_reason="S1 gives the part, the engine and its serial-production status only; S2 gives the engine's power class. The stage, "
                 "size, vane count, airfoil and platform shape are a plausible first-stage nozzle doublet of a 6-8 MW turbine; cooling, "
                 "if any, is not modeled.",
    sources=S,
    dims=d,
    plausible=["two-vane segment of a 36-vane row, 210 mm hub radius, 50 mm span", "56 mm chord airfoils with 70 degrees of turning and "
               "20% thickness", "4 mm platforms, 62 mm long, with two outer hooks and one inner rail", "solid airfoils (no cooling drawn)"],
    pins_down=["printed guide vane segments for the MGT6100, approved for serial production in April 2017 (S1)",
               "the engine's class: about 6.6-8.3 MW (S2)"],
    still_guessed=["which stage", "every dimension", "the alloy and process", "whether the vanes are cooled"],
    min_wall=0.7,
    min_hole=None,
    section_axis="z",
    section_at=RI + SPAN / 2,
    view=(0.9, -1.0, 1.1),
    role="Stator (guide vane) segment of the MGT6100 turbine: it turns and accelerates the hot gas onto the next rotor row. Among the first "
         "printed hot-gas-path parts in serial production in an industrial gas turbine (S1).",
    method="""
1. S1 gives the part (guide vane segments), the engine (MGT6100) and its serial-production approval; S2 gives the 6-8 MW class. No dimension is public.
2. The model is a doublet of a 36-vane row: two cambered airfoils (circular-arc camber line turning 70 degrees, NACA thickness at 20%, 0.7 mm trailing edge) between cylindrical inner and outer platforms, with two outer hooks and an inner rail.
3. Everything is plausible for the class; the airfoils are drawn solid.
""",
    section_suggestion="the full segment at about 0.24x on D40, or a full-size 11 mm slice across the airfoils at midspan (the two airfoil sections "
                       "with the 0.7 mm trailing edges) on T3",
    print_note="""
The segment is about 62 x 94 x 77 mm, so it doesn't fit FT-1 whole at full size (about 0.24x on D40). A midspan slice 11 mm thick, laid flat on T3,
carries both airfoil sections and their 0.7 mm trailing edges, which is the feature that stresses the process (thin, sharp
edges at the near-limit wall size).
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(seg.val()), HERE, tol=0.04, angtol=0.15)
