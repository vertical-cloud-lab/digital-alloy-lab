"""ORNL/Siemens wire-arc AM steam turbine blade (steel, heavier than 25 lb, 12 h print, two weeks to finish).
Reconstruction for issue 578 (grade D): the ORNL news item gives mass, material class and process but no
dimension. Drawn as a ~13 kg free-standing last-but-one stage steel blade: fir-tree root, platform and a twisted,
tapered airfoil, solid as WAAM builds it (machined afterwards). Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Metal steam turbine blade shows cutting-edge potential for critical, large 3D-printed parts", "ORNL "
           "news release", "n.d.", "https://www.ornl.gov/news/metal-steam-turbine-blade-shows-cutting-edge-potential-"
           "critical-large-3d-printed-parts", "copyrighted, cited only",
           "large rotating steam turbine blade, steel alloy, wire arc AM with a robotic arm and Lincoln Electric wire-arc "
           "equipment, then machining; 12 h print, about two weeks to finish; mass exceeds 25 lb; photos, no "
           "dimensions (catalog row; page not re-read for this reconstruction)"),
    Source("S2", "Edison literature search: industrial and power-generation gas turbines", "this repository, "
           "edison/geothermal-hydro-plant-spares/answer.md", "2026-12-17", "", "search summary (ours)", "summary"),
]
d = {
    "length": Dim(380.0, "est.: sized so a solid steel blade weighs about 13 kg (S1: more than 25 lb = 11.3 kg)", "+-25 %"),
    "chord_root": Dim(140.0, "est.", "+-25 %"),
    "chord_tip": Dim(100.0, "est.", "+-25 %"),
    "t_root": Dim(0.27, "est.: max thickness / chord", "+-0.05", unit="-"),
    "t_tip": Dim(0.15, "est.", "+-0.04", unit="-"),
    "twist": Dim(32.0, "est.: root-to-tip stagger change", "+-12", unit="deg"),
    "platform": Dim(14.0, "est.", "+-5"),
    "root_h": Dim(60.0, "est.: fir-tree root height", "+-20 %"),
    "root_w": Dim(90.0, "est.: root width (circumferential)", "+-20 %"),
    "root_len": Dim(135.0, "est.: root axial length", "+-20 %"),
}
L = d["length"].value
c0, c1 = d["chord_root"].value, d["chord_tip"].value
t0, t1 = d["t_root"].value, d["t_tip"].value
tw = d["twist"].value
pf = d["platform"].value
rh, rw, rl = d["root_h"].value, d["root_w"].value, d["root_len"].value


def section(c, tm, turn, z, rot, n=22):
    """closed cambered section as two splines, rotated by rot about the z axis through its center."""
    a1 = -math.radians(turn)
    m = 60
    xs, ys = [0.0], [0.0]
    for i in range(m):
        ph = a1 * (i + 0.5) / m
        xs.append(xs[-1] + math.cos(ph) / m)
        ys.append(ys[-1] + math.sin(ph) / m)
    Lc = c / math.hypot(xs[-1], ys[-1])
    xs = [x * Lc for x in xs]
    ys = [y * Lc for y in ys]
    cx, cy = xs[m // 2], ys[m // 2]
    up, lo = [], []
    for i in range(n + 1):
        s = (i / n) ** 1.4
        k = min(int(round(s * m)), m)
        ph = a1 * k / m
        yt = 5 * tm * c * (0.2969 * math.sqrt(s) - 0.1260 * s - 0.3516 * s**2 + 0.2843 * s**3 - 0.1015 * s**4) + 0.4 * s
        nx, ny = -math.sin(ph), math.cos(ph)
        up.append((xs[k] - cx + nx * yt, ys[k] - cy + ny * yt))
        lo.append((xs[k] - cx - nx * yt, ys[k] - cy - ny * yt))
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    R = lambda p: (p[0] * cr - p[1] * sr, p[0] * sr + p[1] * cr)
    up, lo = [R(p) for p in up], [R(p) for p in lo]
    wp = cq.Workplane(cq.Plane(origin=(0, 0, z), xDir=(1, 0, 0), normal=(0, 0, 1)))
    return wp.moveTo(*up[0]).spline(up[1:], includeCurrent=True).lineTo(*lo[-1]).spline(lo[::-1][1:], includeCurrent=True).close()


z0 = pf
w = cq.Workplane("XY")
s0 = section(c0, t0, 55.0, z0, 0.0)
s1 = section((c0 + c1) / 2, (t0 + t1) / 2, 58.0, z0 + L / 2, tw / 2)
s2 = section(c1, t1, 60.0, z0 + L, tw)
wires = [s0.ctx.pendingWires[0], s1.ctx.pendingWires[0], s2.ctx.pendingWires[0]]
airfoil = cq.Workplane(obj=cq.Solid.makeLoft(wires, False))
body = airfoil
body = body.union(cq.Workplane("XY").workplane(offset=0).rect(rl, rw * 1.1).extrude(pf))        # platform (simplified rectangle)
# fir-tree root: profile in the XZ plane (x = circumferential), extruded along y (axial)
half = rw / 2
pts = [(-half, 0.0)]
step = (rh - 6.0) / 3.0
for i in range(3):
    zb = -(6.0 + step * i)
    zt = zb - step
    pts += [(-half + 3.0 * i, zb - 4.0), (-half + 3.0 * i + 4.0, zb - 4.0 - 0.45 * step), (-half + 3.0 * i, zt)]
pts += [(-half + 9.0, -rh)]
left = pts
right = [(-x, z) for x, z in reversed(left)]
poly = left + right
root = cq.Workplane("XZ").polyline(poly).close().extrude(rl / 2, both=True)
body = body.union(root)
body = body.translate((0, 0, 0))

part = Part(
    slug="ornl-siemens-waam-steam-turbine-blade",
    name="ORNL/Siemens wire-arc AM steam turbine blade (steel), as built and ready to machine",
    catalog_id="ornl-siemens-waam-steam-turbine-blade",
    material="Steel (grade not stated)",
    process="WAAM (wire arc AM), then machining",
    grade="D",
    grade_reason="ORNL states the mass (over 25 lb), the material class, the process and the times, with photos but no "
                 "dimension; the blade is a plausible solid steam turbine blade of about that mass.",
    sources=S,
    dims=d,
    plausible=["380 mm airfoil, 140 mm root chord tapering to 100 mm, 32 deg twist", "fir-tree root of three lobes",
               "solid section (WAAM builds near-net shapes machined afterwards)", "steel grade (S1 says steel alloy)"],
    pins_down=["large rotating steam turbine blade, steel, WAAM with a robotic arm and Lincoln Electric wire-arc "
               "equipment (S1)", "12 h print, about two weeks to finish with machining (S1)", "mass over 25 lb (S1)"],
    still_guessed=["all dimensions", "root form", "the steel grade", "how much is machined away"],
    min_wall=3.0, min_hole=None, section_axis="z", section_at=pf + 0.85 * L, view=(1.0, -1.3, 0.6),
    role="Rotating blade of a steam turbine, here a prototype that ORNL printed with Siemens by wire arc AM in steel "
         "(about two weeks including machining, over 25 lb) to show that large blade forms can be built near net "
         "shape (S1).",
    method="""
1. S1 gives mass (over 25 lb = 11.3 kg), steel, WAAM and times, with photos but no dimension.
2. A lofted airfoil (root, mid and tip sections with twist and taper), a platform and a three-lobe fir-tree root are
   sized so that the solid blade is near 13 kg of steel (S1 says more than 11.3 kg); no feature is taken from the photos.
""",
    section_suggestion="an 11 mm slab of the airfoil near the tip (100 mm chord, about 95 x 20 mm), full size on the T3 plate",
    print_note="""
At 380 mm tall the blade is far beyond FT-1. An 11 mm slab of the airfoil near the tip (100 mm chord) fits the T3 plate at full size.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.1, angtol=0.25)
