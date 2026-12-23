"""Titanium compressor blade with a LENS directed-energy-deposition tip repair (Optomec CS-250 cladding cell with
Acme Manufacturing's automated blade-tip repair line, 2022). Reconstruction for issue 430: grade D, a representative
compressor blade with the as-clad tip deposit; no blade geometry is published. Every number is a Dim with its source.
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
    Source("S1", "Two companies unveil automated work cell for additive repair of turbine parts",
           "Digital Engineering 24/7", "2022-09-16",
           "https://www.digitalengineering247.com/article/two-companies-unveil-automated-work-cell-for-additive-repair-of-turbine-parts/Additive-Manufacturing",
           "copyrighted, cited only",
           "Optomec CS-250 5-axis LENS DED cladding machine plus Acme blade-tip grinding and post-clad finishing "
           "stations, pallet and robot handling; argon atmosphere; tool paths adapt to each blade's wear and distortion; "
           "capacity 85,000 titanium compressor blades a year; process certified by civil aviation authorities"),
]
EST = "est.: representative mid-stage titanium compressor blade; no published value"
d = {
    "span": Dim(50.0, EST, "+-50 %"),
    "chord": Dim(30.0, EST, "+-50 %"),
    "tc_root": Dim(0.08, EST + "; thickness/chord at the root", "+-0.02", unit="-"),
    "tc_tip": Dim(0.04, EST + "; thickness/chord at the tip", "+-0.015", unit="-"),
    "camber": Dim(0.05, EST + "; NACA-style camber", "+-0.02", unit="-"),
    "twist": Dim(22.0, EST + "; stagger change root to tip", "+-10", unit="deg"),
    "ground": Dim(1.5, "est.: worn tip ground back before cladding (S1: a tip-grinding station precedes cladding)",
                  "+-1"),
    "clad_h": Dim(2.3, "est.: deposit height, the ground-off 1.5 mm plus about 0.8 mm overbuild for finishing", "+-1"),
    "clad_over": Dim(0.25, "est.: as-clad bead stands proud of each airfoil face before post-clad finishing", "+-0.15"),
    "root_w": Dim(34.0, EST + "; dovetail root length", "+-40 %"),
    "root_h": Dim(10.0, EST, "+-40 %"),
    "platform_t": Dim(2.5, EST, "+-1"),
}
v = lambda k: float(d[k].value)


def naca(chord, tc, m, p=0.4, n=24):
    """Closed NACA 4-digit-style section (upper then lower surface), centered at mid-chord."""
    pts_u, pts_l = [], []
    for i in range(n + 1):
        x = 0.5 * (1 - math.cos(math.pi * i / n))
        yt = 5 * tc * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1036 * x ** 4)
        yc = m / p ** 2 * (2 * p * x - x ** 2) if x < p else m / (1 - p) ** 2 * ((1 - 2 * p) + 2 * p * x - x ** 2)
        pts_u.append(((x - 0.5) * chord, (yc + yt) * chord))
        pts_l.append(((x - 0.5) * chord, (yc - yt) * chord))
    pts = pts_u[::-1] + pts_l[1:-1]
    return pts


def section(z, tc, ang, grow=0.0):
    pts = naca(v("chord"), tc, v("camber"))
    a = math.radians(ang)
    out = []
    for x, y in pts:
        out.append(cq.Vector(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z))
    w = cq.Wire.makePolygon(out + [out[0]])
    if grow:
        w = w.offset2D(grow, "arc")[0]
    return w


sp, gr, ch = v("span"), v("ground"), v("clad_h")
z_gr = sp - gr  # ground plane
secs = []
for f in (0.0, 0.5, 1.0):
    z = f * z_gr
    tc = v("tc_root") + (v("tc_tip") - v("tc_root")) * f * z_gr / sp
    secs.append(section(z, tc, -v("twist") * f * z_gr / sp))
blade = cq.Workplane("XY").add(cq.Solid.makeLoft(secs, False))
# as-clad tip deposit: the tip section grown by clad_over, from the ground plane up clad_h
tc_t = v("tc_tip")
w0 = section(z_gr, tc_t, -v("twist") * z_gr / sp, grow=v("clad_over"))
w1 = section(z_gr + ch, tc_t, -v("twist") * (z_gr + ch) / sp, grow=v("clad_over"))
deposit = cq.Workplane("XY").add(cq.Solid.makeLoft([w0, w1], True)).translate((0, 0, 0))
# platform and dovetail root (axial dovetail along x)
pt, rw, rh = v("platform_t"), v("root_w"), v("root_h")
platform = cq.Workplane("XY").box(rw, 16.0, pt, centered=(True, True, False)).translate((0, 0, -pt))
dove = (cq.Workplane("YZ").polyline([(-4.0, -pt), (4.0, -pt), (7.0, -pt - rh), (-7.0, -pt - rh)]).close()
        .extrude(rw / 2, both=True))
body = blade.union(deposit.translate((0, 0, -0.05))).union(platform).union(dove)

part = Part(
    slug="optomec-acme-blade-tip-repair",
    name="Titanium compressor blade with a LENS DED tip repair (Optomec CS-250 / Acme automated cell, 2022)",
    catalog_id="optomec-acme-blade-tip-repair",
    material="Ti-6Al-4V",
    process="DED-powder (LENS) repair",
    grade="D",
    grade_reason="no blade or deposit geometry is published (S1 names only the cell, titanium compressor blades and "
                 "the capacity); the blade, its dovetail and the as-clad tip deposit are representative estimates.",
    sources=S,
    dims=d,
    plausible=["the blade: 50 mm span, 30 mm chord, NACA-style cambered sections thinning from 8 % to 4 %, 22 deg "
               "twist, platform and axial dovetail", "the repair: the worn tip ground back 1.5 mm, then 2.3 mm of "
               "deposit standing 0.25 mm proud of each face before finishing",
               "Ti-6Al-4V: S1 says titanium only"],
    pins_down=["the repair sequence: tip grinding, 5-axis LENS cladding in argon with tool paths adapted to each "
               "blade, then post-clad finishing (S1)", "titanium compressor blades, 85,000 a year (S1)"],
    still_guessed=["which engine, stage and blade", "deposit height and overbuild", "alloy grade"],
    min_wall=round(v("chord") * v("tc_tip"), 2), min_hole=None,
    section_axis="x", section_at=0.0, view=(1.0, -1.2, 0.5),
    role="Restores the worn tips of titanium compressor blades, so blades whose tips were rubbed short by the casing "
         "go back into service instead of being scrapped. Acme's line grinds the damaged tip flat, Optomec's CS-250 "
         "5-axis LENS cell lays titanium back on in argon along tool paths fitted to each blade's measured wear and "
         "distortion, and a finishing station blends the deposit to the airfoil; capacity is 85,000 blades a year, "
         "for commercial MRO and U.S. DoD engine repair centers (S1).",
    method="""
1. S1 gives the process and capacity only, so the blade is representative: a mid-stage titanium compressor blade,
   50 mm span and 30 mm chord, cambered sections thinning from 8 % to 4 % thick with 22 deg of twist, on a platform
   and axial dovetail.
2. The repair is drawn as delivered by the cladding station: the airfoil ends at the 1.5 mm ground plane and a
   2.3 mm deposit (the restored tip plus about 0.8 mm overbuild) stands 0.25 mm proud of each face, ready for
   post-clad finishing.
""",
    section_suggestion="the blade's top 11 mm with the deposit (about 32 x 8 x 11 mm) on the T3 or D40 plate, as a "
                       "thin-airfoil tip coupon",
    print_note="""
The whole blade (about 34 x 16 x 64 mm) is too tall for FT-1, but the airfoil's top 11 mm, tip deposit included,
fits either plate full size. Its 1.2 mm tip thickness is printable; the sharp leading and trailing edges are below
FT-1's resolution and print rounded. This is a stand-in geometry for DED tip repair, not a specific engine's blade.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.02, angtol=0.15)
