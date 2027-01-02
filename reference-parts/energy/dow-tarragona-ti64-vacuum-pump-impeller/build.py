"""Dow Chemical Iberica / Tarragona: open 16-vane Ti-6Al-4V vacuum-pump impeller (LPBF, Renishaw RenAM 500),
230 mm x 60 mm, 2.990 kg. Reconstruction for issue 578 (grade B/C-): the thesis (S1) states diameter, height, vane
count and mass; vane shape, hub and bore are estimates tuned to the stated mass. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Technical and economic feasibility study of metal 3D printing in the chemical industry: application to "
           "pump impellers (doctoral thesis, Hernandez)", "as cited by the Edison answer", "2023", "",
           "copyrighted, cited only",
           "Ti-6Al-4V impeller for pump O: 230 x 60 mm, 16 vanes, 2.990 kg (original 5.247 kg, 43% lighter), RenAM 500, 2,056 layers of 60 um, 40 h 38 min; heat treatment, machining, penetrant NDT, ISO 1940 balancing; installed June 2022; read through the Edison literature answer, not the full text"),
    Source("S2", "Edison literature search: oil and gas", "this repository, edison/oil-gas/answer.md", "2026-12-17",
           "edison/oil-gas/answer.md", "search summary (ours)", "summary"),
    Source("S3", "Edison literature search: geothermal, hydropower, wind, grid and plant spares",
           "this repository, edison/geothermal-hydro-plant-spares/answer.md", "2026-12-17",
           "edison/geothermal-hydro-plant-spares/answer.md", "search summary (ours)", "summary; table row 'Ti-6Al-4V impeller for centrifugal pump O'"),
]
d = {
    "od": Dim(230.0, "S1 (stated)", "+-1"),
    "height": Dim(60.0, "S1 (stated)", "+-1"),
    "vane_count": Dim(16, "S1 (stated)", "0", unit="count"),
    "mass_kg": Dim(2.990, "S1 (stated)", "+-0.005", unit="kg"),
    "back_disc_t": Dim(6.5, "est.: tuned so the model mass matches S1's 2.990 kg", "+-4"),
    "vane_t": Dim(4.5, "est.: typical for a cast/printed open impeller of this size", "+-2"),
    "vane_r_in": Dim(42.0, "est.", "+-8"),
    "vane_wrap": Dim(70.0, "est.: backward-swept vane wrap angle", "+-20", unit="deg"),
    "vane_h_out": Dim(36.0, "est.: vane height at the rim (tapered open vanes)", "+-8"),
    "boss_od": Dim(70.0, "est.", "+-10"),
    "bore": Dim(35.0, "est.: shaft bore for ~11-12 kW (S1 shaft power)", "+-8"),
}
OD, H, NV = d["od"].value, d["height"].value, int(d["vane_count"].value)
R = OD / 2
tb, tv = d["back_disc_t"].value, d["vane_t"].value
ri, wrap, ho = d["vane_r_in"].value, d["vane_wrap"].value, d["vane_h_out"].value
rb = d["boss_od"].value / 2
rbore = d["bore"].value / 2


def rev(pts):
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


# hub: back disc (slightly dished) + conical nose, bore cut at the end
hub = rev([(rbore - 1, 0), (R, 0), (R, tb * 0.7), (rb + 20, tb + 2), (rb, tb + 4), (rb - 12, H), (rbore - 1, H)])
# vane envelope: height falls from H at the inlet to ho at the rim (open vanes)
env = rev([(0, 0), (R - 0.01, 0), (R - 0.01, ho), (ri - 4, H - 3), (ri - 8, H + 0.5), (0, H + 0.5)])
npts = 40
cl = []
for i in range(npts + 1):
    s = i / npts
    r = ri + (R - 1.5 - ri) * s
    th = math.radians(-wrap * s ** 0.9)  # backward sweep
    cl.append((r * math.cos(th), r * math.sin(th)))
left, right = [], []
for i, (x, y) in enumerate(cl):
    a = cl[min(i + 1, npts)]
    b = cl[max(i - 1, 0)]
    tx, ty = a[0] - b[0], a[1] - b[1]
    n = math.hypot(tx, ty)
    nx, ny = -ty / n, tx / n
    left.append((x + nx * tv / 2, y + ny * tv / 2))
    right.append((x - nx * tv / 2, y - ny * tv / 2))
poly = left + right[::-1]
vane = cq.Workplane("XY").workplane(offset=tb * 0.4).polyline(poly).close().extrude(H)
vane = vane.intersect(env)
body = hub
for k in range(NV):
    body = body.union(vane.rotate((0, 0, 0), (0, 0, 1), 360.0 * k / NV))
bore = cq.Workplane("XY").circle(rbore).extrude(H + 2).translate((0, 0, -1))
key = cq.Workplane("XY").box(10, 4, H + 2, centered=(False, True, False)).translate((rbore - 1.5, 0, -1))
body = body.cut(bore).cut(key)

part = Part(
    slug="dow-tarragona-ti64-vacuum-pump-impeller",
    name="Dow Tarragona Ti-6Al-4V open 16-vane vacuum-pump impeller (LPBF, replacement for a stainless original)",
    catalog_id="dow-tarragona-ti64-vacuum-pump-impeller",
    material="Ti-6Al-4V",
    process="LPBF (Renishaw RenAM 500)",
    grade="C",
    grade_reason="S1 (via the Edison answer) states the diameter (230 mm), height (60 mm), vane count (16) and printed mass (2.990 kg), so the envelope and mass are pinned. No drawing or photo was scaled: the vane curve, thicknesses, hub and bore are estimates tuned to the stated mass, which is why this is closer to a D than a B.",
    sources=S,
    dims=d,
    plausible=["backward-swept vane curve (a power-law arc wrapping 70 deg)", "4.5 mm constant vane thickness, 36 mm rim height tapering to the inlet", "back-disc thickness tuned to the stated mass", "shaft bore with one keyway", "no balancing pockets or fillets"],
    pins_down=["230 mm diameter, 60 mm height, 16 vanes (S1)", "printed mass 2.990 kg in Ti-6Al-4V, 43% lighter than the 5.247 kg stainless original (S1)", "LPBF on a RenAM 500, 60 um layers, 2,056 layers (S1)", "installed 16 June 2022 and ran about four months (S1)"],
    still_guessed=["vane profile, thickness, wrap and tip height", "back-disc and hub thickness", "bore and keyway", "whether the vanes are shrouded at the rim"],
    min_wall=tv,
    min_hole=round(2 * rbore, 1),
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.1, 0.9),
    role="High-pressure-stage impeller of a vacuum pump on a hydrocarbon process line at a Dow plant, reprinted in Ti-6Al-4V as a lighter replacement for an obsolete stainless spare (S1).",
    method="""
1. S1 gives 230 mm x 60 mm, 16 vanes and 2.990 kg in Ti-6Al-4V; nothing else about the shape is published.
2. The hub is a revolved back disc with a conical nose and a keyed bore; 16 backward-swept vanes of constant thickness
   stand on it, trimmed by a revolved envelope so their tips taper from 60 mm at the inlet to 36 mm at the rim.
3. The back-disc thickness was tuned so that the model's mass in Ti-6Al-4V (4.43 g/cm3) lands near 2.990 kg (model: 3.08 kg, +3%; back disc 6.5 mm at the hub tapering to 4.5 mm at the rim, vanes 4.5 mm).
""",
    section_suggestion="a 35.8 mm circle, 15 mm tall, cut from the hub rim with two vanes (full size on the D40 plate); or one vane and rim sector 11 mm tall on T3",
    print_note="""
The impeller is 230 mm across, so it does not fit FT-1 whole. A full-size sector of the rim with two vanes fits the D40
circle. Print the back face down (as the real part was, with supports only under the vane tips if tilted); the 4.5 mm
vanes are easy for FT-1, which makes this a good Ti-6Al-4V shape benchmark rather than a resolution test.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
