"""IMI Retrofit3D DRAG disk stack (anti-surge control valve trim) for TotalEnergies EP Denmark, LPBF nickel alloy for
sour gas. Grade D: no dimension or photo of the part is published; a typical multi-stage, multi-path DRAG stack is
drawn: an annular stack whose levels each carry radial labyrinth passages of right-angle turns from bore to OD.
Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "IMI and TotalEnergies qualify printed nickel alloy trims for sour gas", "3D Printing Industry", "2026-10-30",
           "https://3dprintingindustry.com/news/imi-and-totalenergies-qualify-printed-nickel-alloy-trims-for-sour-gas-256076/",
           "copyrighted, cited only", "IMI Retrofit3D, multi-stage DRAG trim, LPBF nickel alloy, seven anti-surge valves; photos show test specimens only"),
    Source("S2", "IMI and TotalEnergies Successfully Deploy 3D-Printed Anti-Surge Valve Components for Sour-Gas Applications",
           "The Machine Maker", "2026-10-30",
           "https://themachinemaker.com/news/imi-and-totalenergies-successfully-deploy-3d-printed-anti-surge-valve-components-for-sour-gas-applications/",
           "copyrighted, cited only", "'nickel-based alloy disk stacks', DNV-ST-B203 AMC level 3, H2S partial pressure up to 3.3 kPa"),
]
d = {
    "od": Dim(200.0, "est.: disk stack of a 6 in anti-surge globe valve (anti-surge valves run about 4-24 in; size not stated)", "+-80 mm"),
    "id": Dim(120.0, "est.: plug bore about 0.6 of the stack OD", "+-40 mm"),
    "n_levels": Dim(12, "est.: number of disk levels in the active stroke", "+-6", unit="levels"),
    "level_pitch": Dim(10.0, "est.: one 'disk' per 10 mm (wrought DRAG disks are thinner, but AM can merge them)", "+-4 mm"),
    "end_ring": Dim(8.0, "est.: solid ring above and below the active disks", "+-4 mm"),
    "n_paths": Dim(20, "est.: passages per level", "+-8", unit="paths"),
    "n_turns": Dim(10, "est.: right-angle turns per passage (five jogs), each a pressure-drop stage", "+-4", unit="turns"),
    "path_w": Dim(3.0, "est.: passage width", "+-1 mm"),
    "path_h": Dim(3.0, "est.: passage height within each level", "+-1 mm"),
    "jog_deg": Dim(6.0, "est.: tangential jog of each stage", "+-2", unit="deg"),
}
v = lambda k: float(d[k].value)
OD, ID, N, P, E = v("od"), v("id"), int(v("n_levels")), v("level_pitch"), v("end_ring")
H = 2 * E + N * P


def thick_polyline(pts, w):
    """Closed outline of a polyline of width w (mitered corners)."""
    n = len(pts)

    def nrm(i):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        L = math.hypot(x1 - x0, y1 - y0)
        return (-(y1 - y0) / L, (x1 - x0) / L)
    left, right = [], []
    for i in range(n):
        if i == 0:
            nx, ny = nrm(0)
        elif i == n - 1:
            nx, ny = nrm(n - 2)
        else:
            a, b = nrm(i - 1), nrm(i)
            mx, my = a[0] + b[0], a[1] + b[1]
            L = math.hypot(mx, my)
            mx, my = mx / L, my / L
            c = mx * a[0] + my * a[1]
            nx, ny = mx / c, my / c
        left.append((pts[i][0] + nx * w / 2, pts[i][1] + ny * w / 2))
        right.append((pts[i][0] - nx * w / 2, pts[i][1] - ny * w / 2))
    return left + right[::-1]


def path_pts(th0):
    """Labyrinth from the bore to the OD: radial runs joined by tangential jogs (right-angle turns)."""
    jog = math.radians(v("jog_deg"))
    ri, ro = ID / 2, OD / 2
    stages = int(v("n_turns")) // 2
    rs = [ri + (ro - ri) * (k + 1) / (stages + 1) for k in range(stages)]
    pol = [(ri - 2.0, th0)]
    th = th0
    for r in rs:
        pol.append((r, th))
        th = th0 + jog if th == th0 else th0
        pol.append((r, th))
    pol.append((ro + 2.0, th))
    return [(r * math.cos(t), r * math.sin(t)) for r, t in pol]


stack = cq.Workplane("XY").circle(OD / 2).circle(ID / 2).extrude(H)
npth = int(v("n_paths"))
for k in range(N):
    z0 = E + k * P + (P - v("path_h")) / 2
    off = (math.pi / npth) * (k % 2)  # stagger alternate levels by half a pitch
    wp = cq.Workplane("XY").workplane(offset=z0)
    for j in range(npth):
        wp = wp.polyline(thick_polyline(path_pts(2 * math.pi * j / npth + off), v("path_w"))).close()
    stack = stack.cut(wp.extrude(v("path_h")))
SHAPE = stack

part = Part(
    slug="imi-totalenergies-denmark-anti-surge-valve-disk-stack", sources=S, dims=d,
    name="IMI Retrofit3D DRAG disk stack for TotalEnergies EP Denmark anti-surge valves (LPBF nickel alloy, sour gas)",
    catalog_id="imi-totalenergies-denmark-anti-surge-valve-disk-stack",
    material="Nickel alloy (grade not named)",
    process="LPBF, proprietary sour-service heat treatment",
    grade="D",
    grade_reason="no dimension or photo of the part is published (S1's photos are test specimens); a typical DRAG "
                 "multi-stage, multi-path disk stack of a 6 in anti-surge valve is drawn.",
    plausible=["monolithic annular stack (wrought DRAG stacks are brazed thin disks)",
               "20 passages per level, each with five tangential jogs (ten right-angle turns), staggered level to level",
               "200 mm OD, 120 mm bore, 12 active levels"],
    pins_down=["multi-stage, multi-path DRAG trim (disk stack) printed in a nickel alloy by LPBF (S1, S2)",
               "seven anti-surge valves in sour-gas compressor service, DNV-ST-B203 AMC level 3, H2S to 3.3 kPa (S2)",
               "only the trim is replaced; valve bodies and pipework stay (S1)"],
    still_guessed=["valve size and every dimension", "passage count, turn count and section", "the nickel alloy grade"],
    min_wall=3.0, min_hole=3.0,
    section_axis="z", section_at=E + 6 * P + P / 2, view=(0.55, -0.55, 1.0),
    role="Pressure-reducing trim of a gas compressor's anti-surge valve: the gas flows from the bore outward through many "
         "small passages, each turning repeatedly to break the pressure down in stages and keep velocity low.",
    method="Grade D. A DRAG trim is a stack of disks with labyrinth passages; here it is one annular solid (200 mm OD, "
           "120 mm bore, 136 mm tall) with 12 levels on a 10 mm pitch between 8 mm end rings. Each level has 20 passages "
           "3 x 3 mm that run from the bore to the OD in radial steps joined by 6 deg tangential jogs (five jogs, ten "
           "right-angle turns), mitered at the corners; alternate levels are turned half a pitch.",
    section_suggestion="a full-size 11 mm slab containing one level of passages (a 108 x 47 mm sector of the ring) fits T3; or the whole stack at 0.08x",
    notes="Neither source names the installation; TotalEnergies EP Denmark operates in the Danish North Sea, so offshore "
          "service is likely but not stated. The nickel alloy is not named (sour service suggests 625 or 718); no density "
          "key is set, so part.yaml gives no mass in the original alloy.",
    print_note="The real part is an LPBF part with small internal passages, so a full-size sector of one or two levels "
               "(T3, 11 mm tall, 3 x 3 mm passages printed horizontally) is a meaningful FT-1 test of powder removal from "
               "tortuous channels; the whole stack only fits at about 0.08x, where the passages close up.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.2)
