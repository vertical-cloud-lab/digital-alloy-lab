"""Siemens Energy HybridTech: blade tips rebuilt by laser powder bed fusion directly on investment-cast turbine blades
(SGT-600-class blades in the source's caption), with new internal tip cooling channels. Reconstruction for issue 578
(grade D): S1 describes the repair chain (blue-light scan of each tip, build adapted per blade, blades nested in the
powder bed and printed on) and the integrated tip cooling, but gives no dimensions. The model is the tip region of a
plausible cooled turbine blade: the cast airfoil with two internal passages up to a cut-down plane, and the printed tip
above it, with a closed tip cap, a squealer rim and a chordwise cooling channel that joins the two passages and vents
through the cap and the trailing edge. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Siemens Energy uses L-PBF to repair turbine blades with new 3D printing MRO tech", "3D Printing Industry", "2021-01-31",
           "https://3dprintingindustry.com/news/siemens-energy-uses-l-pbf-to-repair-turbine-blades-with-new-3d-printing-mro-tech-183510/",
           "copyrighted, cited only",
           "HybridTech LPBF repair: blue-light scan of each tip, build adapted per blade, damaged blades nested in the powder bed and "
           "printed on; intricate internal tip cooling channels to reduce cracking; first set of hybrid blades with integrated cooling "
           "made, standard repair being converted; tip burn-off widens the gap to the ring segment; caption names SGT-600 blades"),
]
d = {
    "chord": Dim(48.0, "est.: turbine blade of a 25 MW class machine (S1's caption names the SGT-600)", "+-15"),
    "tmax": Dim(0.24, "est.: max thickness / chord near the tip", "+-0.06", unit="ratio"),
    "turning": Dim(60.0, "est.: rotor camber", "+-15", unit="deg"),
    "te_thk": Dim(1.0, "est.", "+-0.4"),
    "span_kept": Dim(30.0, "est.: cast blade height kept below the cut-down plane (the model starts there)", "+-15"),
    "tip_h": Dim(8.0, "est.: height printed by HybridTech (burned-off tip plus cap and squealer)", "+-4"),
    "wall": Dim(1.5, "est.: cast airfoil wall", "+-0.5"),
    "cap": Dim(2.4, "est.: printed tip cap thickness", "+-1"),
    "rim_t": Dim(1.0, "est.: squealer rim wall", "+-0.4"),
    "rim_h": Dim(3.0, "est.: squealer rim height", "+-1.5"),
    "chan_d": Dim(0.8, "est.: internal tip cooling channel ('intricate', S1)", "+-0.3"),
    "vent_d": Dim(0.6, "est.: vents through the cap", "+-0.3"),
}
v = {k: float(x.value) for k, x in d.items()}
c, tm, tr, te = v["chord"], v["tmax"], v["turning"], v["te_thk"]
H, TH, wall, cap, rt, rh = v["span_kept"], v["tip_h"], v["wall"], v["cap"], v["rim_t"], v["rim_h"]
M = 60


def camber():
    a1 = -math.radians(tr)
    xs, ys = [0.0], [0.0]
    for i in range(M):
        ph = a1 * (i + 0.5) / M
        xs.append(xs[-1] + math.cos(ph) / M)
        ys.append(ys[-1] + math.sin(ph) / M)
    L = c / math.hypot(xs[-1], ys[-1])
    xs, ys = [x * L for x in xs], [y * L for y in ys]
    cx, cy = xs[M // 2], ys[M // 2]
    return [(x - cx, y - cy) for x, y in zip(xs, ys)], a1


CAM, A1 = camber()


def half_t(s):
    return 5 * tm * c * (0.2969 * math.sqrt(s) - 0.1260 * s - 0.3516 * s ** 2 + 0.2843 * s ** 3 - 0.1015 * s ** 4) + 0.5 * te * s


def offs(inset, s0, s1, n):
    up, lo = [], []
    for i in range(n + 1):
        s = s0 + (s1 - s0) * ((i / n) ** 1.5 if s0 == 0 else i / n)
        k = min(int(round(s * M)), M)
        ph = A1 * k / M
        yt = max(half_t(s) - inset, 0.3)
        nx, ny = -math.sin(ph), math.cos(ph)
        up.append((CAM[k][0] + nx * yt, CAM[k][1] + ny * yt))
        lo.append((CAM[k][0] - nx * yt, CAM[k][1] - ny * yt))
    return up, lo


def profile(up, lo, z0):
    wp = cq.Workplane(cq.Plane(origin=(0, 0, z0), xDir=(1, 0, 0), normal=(0, 0, 1)))
    return wp.moveTo(*up[0]).spline(up[1:], includeCurrent=True).lineTo(*lo[-1]).spline(lo[::-1][1:], includeCurrent=True).close()


up, lo = offs(0.0, 0.0, 1.0, 14)
# cast blade (kept) and printed tip (cut-down plane at z = H), one solid
blade = profile(up, lo, 0.0).extrude(H + TH - rh)
ri_u, ri_l = offs(rt, 0.0, 1.0, 14)
rim = profile(up, lo, H + TH - rh - 0.5).extrude(rh + 0.5).cut(profile(ri_u, ri_l, H + TH - rh - 1.0).extrude(rh + 2.0))
body = blade.union(rim)
# the cast blade's two internal passages, up to the printed cap
for s0, s1 in ((0.10, 0.45), (0.52, 0.80)):
    cu, cl = offs(wall, s0, s1, 8)
    body = body.cut(profile(cu, cl, -1.0).extrude(H + 1.5))  # up to 0.5 mm above the cut-down plane
# printed tip cooling: a chordwise channel along the camber line inside the new material, from the forward passage to
# the trailing edge, with vents up through the cap into the squealer pocket
zc = H + (TH - rh - cap) / 2 + 1.0
pts = [cq.Vector(CAM[k][0], CAM[k][1], zc) for k in range(int(0.22 * M), int(0.97 * M) + 1, 3)]
path = cq.Edge.makeSpline(pts)
t0 = (pts[1] - pts[0]).normalized()
chan = cq.Workplane(cq.Plane(origin=pts[0], xDir=(0, 0, 1), normal=t0)).circle(v["chan_d"] / 2).sweep(cq.Workplane().add(cq.Wire.assembleEdges([path])))
# drops from the channel into each passage (so the channel is fed by the cast passages)
drops = [cq.Solid.makeCylinder(v["chan_d"] / 2, zc - H + 1.5, cq.Vector(CAM[k][0], CAM[k][1], H - 1.0)) for k in (int(0.25 * M), int(0.66 * M))]
vents = [cq.Solid.makeCylinder(v["vent_d"] / 2, cap + 3.0, cq.Vector(CAM[k][0], CAM[k][1], zc - 0.2)) for k in (int(0.35 * M), int(0.5 * M), int(0.75 * M))]
cutter = chan
for s in drops + vents:
    cutter = cutter.union(cq.Workplane().add(s))
body = body.cut(cutter)

part = Part(
    slug="siemens-energy-sgt-600-hybridtech-lpbf-blade-tip-repair",
    name="Siemens Energy HybridTech: LPBF tip printed onto a cast turbine blade, with internal tip cooling (SGT-600 class; tip region)",
    catalog_id="siemens-energy-sgt-600-hybridtech-lpbf-blade-tip-repair",
    material="Ni-based (alloy not stated)",
    process="LPBF onto an existing cast blade (HybridTech repair)",
    grade="D",
    grade_reason="S1 describes the repair chain and the integrated tip cooling and shows photos, with no dimensions. The blade, the "
                 "cut-down plane, the printed height, the squealer and the cooling channel layout are a plausible cooled turbine blade tip.",
    sources=S,
    dims=d,
    plausible=["48 mm chord, 24% thick, 60 degree camber airfoil; 30 mm of cast span kept", "8 mm printed tip: 2.4 mm cap, 3 mm squealer "
               "rim 1 mm thick", "a 0.8 mm channel along the camber line in the printed tip, fed from both cast passages, venting through "
               "three 0.6 mm cap holes and out at the trailing edge"],
    pins_down=["tips printed by LPBF directly on cast blades nested in the powder bed, after a blue-light scan of each tip, with the "
               "build adapted per blade (S1)", "new internal tip cooling channels to reduce cracking; first set made, standard repair "
               "being converted (S1)", "SGT-600-class blades (S1's caption)"],
    still_guessed=["every dimension", "which stage", "the cooling layout", "the alloy"],
    min_wall=rt,
    min_hole=v["vent_d"],
    section_axis="z",
    section_at=zc,
    view=(0.9, -1.2, 1.0),
    role="Rotor blade tip of an SGT-600-class turbine, restored after burn-off widened the gap to the ring segment, and upgraded with "
         "internal tip cooling printed in the same step (S1).",
    method="""
1. S1 gives the repair chain (scan, adapted build, LPBF on blades nested in the powder bed) and the integrated tip cooling; no dimension is public.
2. The cast blade is a NACA-thickness airfoil on a circular-arc camber line with two internal passages, kept up to a cut-down plane 30 mm above the model's base.
3. The printed tip adds 8 mm: a 2.4 mm cap, a squealer rim and a 0.8 mm chordwise channel inside the cap region, fed from both passages and venting through the cap and the trailing edge.
""",
    section_suggestion="the top 11 mm (the printed tip and the cut-down plane, 42 x 29 mm) on T3 at full size; or the whole tip region "
                       "at about 0.5x on D40",
    print_note="""
The modeled tip region is about 42 x 29 x 38 mm. Its top 11 mm (the cut-down plane, the printed cap with the 0.8 mm channel
and the 1 mm squealer rim) fits T3 at full size; it is too wide for D40's 35.8 mm circle, where the whole region fits at about 0.5x. On FT-1 this tests printing a thin cooled cap and rim; the
HybridTech step of registering a print on an existing part would need a fixture holding a cast stub in the bed.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.15)
