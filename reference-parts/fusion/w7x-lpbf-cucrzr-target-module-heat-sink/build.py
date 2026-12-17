"""Wendelstein 7-X next-generation divertor: single-piece LPBF CuCrZr heat sink of a tungsten-armored target module,
with the manifold integrated so the module has one water inlet and one outlet. Modeled at the size of the 280 x 280 mm
LPBF qualification mock-up (S2). Grade D: the envelope and the integrated-manifold layout are stated, the channel
pattern, thicknesses and ports are plausible. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Actively cooled plasma facing components design for W7-X and JT-60SA in support of the ITER divertor "
           "(IAEA FEC 2025 synopsis)", "CEA IRFM, IPP, FZJ, F4E and partners", "2025",
           "https://conferences.iaea.org/event/392/contributions/35734/attachments/19767/33819/RICHOU_TECH.pdf",
           "copyrighted, cited only", "single CuCrZr heat sink with integrated manifold, one inlet and one outlet; ~1 mm Cu "
           "interlayer; 10 MW/m2; fig. 2 AM mock-up"),
    Source("S2", "Technological developments for the W7-X and JT-60SA metallic actively cooled divertors (slides)",
           "CEA IRFM for EUROfusion WPDIV", "2024-10-15",
           "https://conferences.iaea.org/event/381/contributions/32162/attachments/18250/30759/2024_10_IAEA%20LONG%20pulse_WPDIV_final_share.pdf",
           "copyrighted, cited only", "module about 0.4 x 0.6 m x 50 mm; mock-up CuCrZr part 280 x 280 mm; 99.8 % dense"),
]
d = {
    "len": Dim(280.0, "S2: mock-up CuCrZr part 280 mm x 280 mm", "+-0"),
    "wid": Dim(280.0, "S2: mock-up CuCrZr part 280 mm x 280 mm", "+-0"),
    "thk": Dim(40.0, "S2: full module about 50 mm thick including W armor and interlayer; heat sink taken as 40 mm (est.)", "+-10"),
    "ch_w": Dim(8.0, "est.: rectangular channels under the plasma face", "+-3"),
    "ch_h": Dim(6.0, "est.", "+-3"),
    "ch_pitch": Dim(14.0, "est.: 19 channels across the 280 mm width", "+-4"),
    "ch_depth": Dim(5.0, "est.: CuCrZr between channel roof and the plasma face (a 1 mm Cu interlayer and W cover go on top)", "+-2"),
    "man_w": Dim(24.0, "est.: integrated inlet and outlet manifolds along two edges", "+-8"),
    "man_h": Dim(16.0, "est.", "+-6"),
    "port_od": Dim(28.0, "est.: one inlet and one outlet connection on the back (S1)", "+-8"),
    "port_id": Dim(20.0, "est.", "+-6"),
    "port_len": Dim(30.0, "est.", "+-10"),
}
L, W, T = d["len"].value, d["wid"].value, d["thk"].value
body = cq.Workplane("XY").box(L, W, T, centered=(True, True, False)).edges("|Z").fillet(6)
mw, mh = d["man_w"].value, d["man_h"].value
cw, chh, cp, cd = d["ch_w"].value, d["ch_h"].value, d["ch_pitch"].value, d["ch_depth"].value
zc = T - cd - chh  # channel floor
n = int((W - 2 * 20) / cp) + 1
ys = [(-(n - 1) / 2 + i) * cp for i in range(n)]
chan = None
for y in ys:  # channels along x between the two manifolds
    c = cq.Workplane("XY").box(L - 2 * 20 - 2 * mw + 8, cw, chh, centered=(True, True, False)).translate((0, y, zc))
    chan = c if chan is None else chan.union(c)
man_z = zc + chh - mh  # manifolds overlap the channel ends
for sgn in (-1, 1):
    m = cq.Workplane("XY").box(mw, W - 2 * 20, mh, centered=(True, True, False)).translate((sgn * (L / 2 - 20 - mw / 2), 0, man_z))
    chan = chan.union(m)
body = body.cut(chan)
po, pi, pl = d["port_od"].value, d["port_id"].value, d["port_len"].value
for sgn in (-1, 1):  # one inlet, one outlet on the back face, at opposite corners of the manifolds
    x, y = sgn * (L / 2 - 20 - mw / 2), sgn * (W / 2 - 50)
    body = body.union(cq.Workplane("XY").center(x, y).circle(po / 2).extrude(-pl))
    body = body.cut(cq.Workplane("XY").workplane(offset=-pl - 1).center(x, y).circle(pi / 2).extrude(pl + 1 + man_z + 2))

part = Part(
    slug="w7x-lpbf-cucrzr-target-module-heat-sink",
    name="W7-X tungsten divertor: single-piece LPBF CuCrZr target-module heat sink with integrated manifold (280 mm mock-up)",
    catalog_id="w7x-lpbf-cucrzr-target-module-heat-sink", material="CuCrZr", process="LPBF", grade="D",
    grade_reason="the 280 x 280 mm mock-up size, the ~50 mm module thickness and the one-inlet/one-outlet integrated "
                 "manifold are stated (S1, S2); channel layout, thickness split and ports are plausible.",
    sources=S, dims=d,
    plausible=["19 parallel rectangular channels between two edge manifolds", "40 mm heat-sink thickness",
               "ports on the back face"],
    pins_down=["one CuCrZr LPBF part per target module with the manifold inside, one inlet and one outlet (S1)",
               "LPBF mock-up 280 x 280 mm, 99.8 % dense, helium-leak tight without HIP (S1, S2)",
               "10 MW/m2 steady-state design load; W or W95NiFe cover on a ~1 mm Cu interlayer (S1)"],
    still_guessed=["the channel shape and count", "the plasma-face shaping (the real target follows W7-X's 3D divertor "
                   "surface)", "the port positions"],
    min_wall=d["ch_depth"].value, min_hole=chh, section_axis="y", section_at=91.0,
    method="Flat 280 x 280 mm CuCrZr plate with parallel channels fed from two integrated edge manifolds and one inlet and "
           "one outlet port on the back, following S1's description (single heat sink, integrated manifold, two "
           "connections). The W cover and the Cu interlayer go on the top face and are not modeled.",
    print_note="Far larger than FT-1. Print a full-size corner coupon (about 60 x 40 x 11 mm) that cuts through the edge "
               "manifold and three channel ends: it tests closed channels and the manifold roof without supports.",
    section_suggestion="a 60 x 40 x 11 mm corner through the manifold and three channel inlets",
    role="Water-cooled CuCrZr heat sink of a W7-X divertor target module, one printed part instead of many welded elements.",
    view=(1, -1, 0.8),
)
finish(part, body, HERE)
