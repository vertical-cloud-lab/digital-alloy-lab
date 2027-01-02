"""DIII-D high-field-side scrape-off-layer reflectometer: one of the two LPBF GRCop-84 double-ridged horn antennas
(transmit and receive) set side by side into a graphite tile on DIII-D's inner wall, operating since 2022 (S1). A short
double-ridged rectangular waveguide, fed by a coaxial pin, opens into a 27 mm flared horn whose two ridges recede
from the center by S1's exponential law, gap = 2 (exp(lambda x) - 1) + s0. This is the 41.5 mm version; a 57 mm
version (S1 table A.1, second column) was installed behind thicker tiles for 2024.
Grade B: every internal design variable is in S1 table A.1 and the ridge law in S1 eq. 6; the wall thickness, the
outer body and the mounting ears are estimated from S1 fig. 4. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Automated design of an additive manufactured compact broadband antenna for plasma reflectometry "
           "(Fusion Eng. Des. 211, 114810)", "MIT Plasma Science and Fusion Center; Oak Ridge National Laboratory",
           "2025-02", "https://doi.org/10.1016/j.fusengdes.2025.114810",
           "copyrighted, cited only (DOE accepted manuscript: https://www.osti.gov/biblio/3027582)",
           "table A.1 design variables of both printed versions; eq. 6 ridge law; sec. 3: 41.5 mm tall, 19.6 x 24.5 mm "
           "aperture; fig. 2 variable definitions; fig. 4 3D model with mounting and coax holes; fig. 7 build plate; "
           "fig. 13 the 57 mm pair installed; GRCop-84 by SLM, chemo-mechanically finished (Ra 0.83 um)"),
]
d = {
    "total": Dim(41.5, "S1 sec. 3: total height 41.5 mm", "+-0"),
    "ap_h": Dim(19.6, "S1 sec. 3: aperture 19.6 x 24.5 mm inside the walls (19.6 across the ridges)", "+-0"),
    "ap_w": Dim(24.5, "S1 table A.1: horn width 24.5 mm", "+-0"),
    "horn_len": Dim(27.0, "S1 table A.1: horn height (axial length of the flare) 27 mm", "+-0"),
    "wg_len": Dim(12.5, "S1 table A.1: waveguide length 12.5 mm", "+-0"),
    "wg_w": Dim(14.5, "S1 table A.1: waveguide width (ridge side) 14.5 mm", "+-0"),
    "wg_h": Dim(5.8, "S1 table A.1: waveguide height 5.8 mm", "+-0"),
    "wg_ridge_w": Dim(7.22, "S1 table A.1: waveguide ridge width 7.22 mm", "+-0"),
    "s0": Dim(1.74, "S1 table A.1: slot width between the ridges 1.74 mm (s0 in eq. 6)", "+-0"),
    "cavity": Dim(5.0, "S1 table A.1: cavity length, back wall to the coax pin center, 5 mm", "+-0"),
    "ridge_w": Dim(5.0, "S1 table A.1: ridge width in the horn 5 mm", "+-0"),
    "lam": Dim(0.085, "S1 table A.1: ridge decay constant 0.085 (per mm; gives the 19.6 mm aperture at 27 mm)", "+-0",
               unit="1/mm"),
    "wall": Dim(2.0, "est.: back wall 41.5 - 27 - 12.5 = 2 mm; side walls taken the same", "+-1"),
    "pin_d": Dim(1.8, "est.: coax pin hole; S1 gives the pin as '0.7 inch' (read as 0.07 in, 1.78 mm)", "+-0.5"),
    "ear_w": Dim(32.0, "est.: mounting ears at the back with four holes (S1 fig. 4)", "+-6"),
    "ear_t": Dim(3.0, "est.", "+-1"),
    "ear_hole": Dim(2.2, "est.: M2 clearance", "+-0.5"),
}
v = {k: x.value for k, x in d.items()}
t = v["wall"]
z_wg0, z_th, z_ap = t, t + v["wg_len"], v["total"]       # waveguide start, horn throat, mouth
assert abs(z_ap - (z_th + v["horn_len"])) < 1e-6


def rect(w, h, z):
    return cq.Workplane("XY").workplane(offset=z).rect(w, h)


# outer body: block around the waveguide, flared shell around the horn
outer_wg = cq.Workplane("XY").box(v["wg_w"] + 2 * t, v["wg_h"] + 2 * t, z_th, centered=(True, True, False))
outer_horn = cq.Workplane("XY").add(cq.Solid.makeLoft([
    rect(v["wg_w"] + 2 * t, v["wg_h"] + 2 * t, z_th).wires().val(),
    rect(v["ap_w"] + 2 * t, v["ap_h"] + 2 * t, z_ap).wires().val()]))
ears = cq.Workplane("XY").box(v["ear_w"], v["wg_h"] + 2 * t + 6.0, v["ear_t"], centered=(True, True, False))
body = outer_wg.union(outer_horn).union(ears)
# cavity: waveguide, then flared horn
inner_wg = cq.Workplane("XY").workplane(offset=z_wg0).rect(v["wg_w"], v["wg_h"]).extrude(v["wg_len"] + 0.01)
inner_horn = cq.Workplane("XY").add(cq.Solid.makeLoft([
    rect(v["wg_w"], v["wg_h"], z_th).wires().val(),
    rect(v["ap_w"], v["ap_h"], z_ap + 0.01).wires().val()]))
body = body.cut(inner_wg.union(inner_horn))

# ridges: in the waveguide a 7.22 mm ridge from each broad wall, 1.74 mm apart; in the horn a 5 mm ridge whose tip
# follows gap(x) = 2 (exp(lam x) - 1) + s0, from the throat (x = 0) to the mouth, where it meets the flared wall
for sy in (-1, 1):
    wr = (cq.Workplane("XY").workplane(offset=z_wg0 - 0.01)
          .center(0, sy * (v["s0"] / 2 + (v["wg_h"] / 2 + 0.5 - v["s0"] / 2) / 2))
          .rect(v["wg_ridge_w"], v["wg_h"] / 2 + 0.5 - v["s0"] / 2).extrude(v["wg_len"] + 0.02))
    body = body.union(wr)
    n = 28
    tip, base = [], []
    for i in range(n + 1):
        x = v["horn_len"] * i / n
        gap = 2 * (math.exp(v["lam"] * x) - 1) + v["s0"]
        wall_h = v["wg_h"] + (v["ap_h"] - v["wg_h"]) * x / v["horn_len"]
        tip.append((z_th + x, sy * min(gap, wall_h) / 2))
        base.append((z_th + x, sy * (wall_h / 2 + 0.6)))
    prof = tip + base[::-1]
    # profile in the plane x = 0 (local coords: z along the axis, y across); extrude 5 mm in x
    pts3 = [cq.Vector(0, yy, zz) for (zz, yy) in prof]
    wire = cq.Wire.makePolygon(pts3, close=True)
    face = cq.Face.makeFromWires(wire)
    ridge = cq.Workplane("XY").add(cq.Solid.extrudeLinear(face, cq.Vector(v["ridge_w"], 0, 0))) \
        .translate((-v["ridge_w"] / 2, 0, 0))
    body = body.union(ridge)

# coax pin hole through the +y wall and its ridge at the pin plane
body = body.cut(cq.Workplane("XZ").workplane(offset=-(v["wg_h"] / 2 + t + 1)).center(0, z_wg0 + v["cavity"])
                .circle(v["pin_d"] / 2).extrude(-(v["wg_h"] / 2 + t + 1 - v["s0"] / 2)))
# four mounting holes in the ears
for sx in (-1, 1):
    for sy in (-1, 1):
        body = body.cut(cq.Workplane("XY").workplane(offset=-0.5).center(sx * (v["ear_w"] / 2 - 3.0),
                                                                       sy * (v["wg_h"] / 2 + t + 1.5))
                        .circle(v["ear_hole"] / 2).extrude(v["ear_t"] + 1))

part = Part(
    slug="diii-d-grcop84-reflectometer-horn-antennas",
    name="DIII-D high-field-side reflectometer: LPBF GRCop-84 double-ridged horn antenna (41.5 mm version)",
    catalog_id="diii-d-grcop84-reflectometer-horn-antennas", material="GRCop-84", process="LPBF", grade="B",
    grade_reason="every internal design variable of the printed antenna (waveguide, slot, ridges, cavity, horn length and "
                 "aperture) is in S1 table A.1 and the ridge law in S1 eq. 6; the wall thickness, outer body and "
                 "mounting ears are estimated from S1 fig. 4.",
    sources=S, dims=d,
    plausible=["2 mm walls throughout", "straight-flared outer shell", "mounting ears with four M2 holes at the back",
               "waveguide ridges running from the back wall to the throat"],
    pins_down=["41.5 mm tall; 24.5 x 19.6 mm aperture; 27 mm horn on a 12.5 mm double-ridged waveguide (S1)",
               "1.74 mm slot between 7.22 mm waveguide ridges; 5 mm horn ridges receding by gap = 2(exp(0.085x)-1)+1.74 (S1)",
               "SLM GRCop-84, chemo-mechanically finished to Ra 0.83 um; pair installed in an HFS tile, operating since "
               "2022 (S1)"],
    still_guessed=["wall thickness and outer shape", "the coax boss and mounting", "the ridge transition at the throat"],
    min_wall=v["wall"], min_hole=v["s0"], section_axis="x", section_at=0.0,
    method="Rectangular block around a 14.5 x 5.8 x 12.5 mm waveguide, then a lofted shell flaring over 27 mm to a "
           "24.5 x 19.6 mm mouth (2 mm walls, est.). Two 7.22 mm ridges leave a 1.74 mm slot in the waveguide; in the "
           "horn, two 5 mm ridges follow S1's exponential gap law until they meet the walls at the mouth. A coax-pin "
           "hole enters one broad wall 5 mm in front of the back wall; mounting ears with four holes sit at the back.",
    print_note="Too tall to stand on FT-1 (41.5 mm). Print an 11 mm slab through the antenna's center, lying on its cut "
               "face: it holds the whole exponential ridge profile, the 1.74 mm slot and the flare at full size.",
    section_suggestion="an 11 mm center slab (both ridges, slot and flare), lying on its cut face",
    role="Microwave horn of DIII-D's high-field-side scrape-off-layer reflectometer, printed in GRCop-84 for the ridges.",
    view=(1.0, -1.4, 0.9),
)
finish(part, body, HERE)
