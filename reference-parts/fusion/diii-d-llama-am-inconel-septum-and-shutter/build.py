"""DIII-D LLAMA Lyman-alpha pinhole-camera head: the printed Inconel septum, a plate that splits the head into its
high-field-side and low-field-side camera bays, carries the pinholes, mirrors and detector boxes, and holds a 6 mm
water loop printed inside it whose tube ends are welded into the vacuum flange, so no water joint sits in the vessel;
plus the curved printed Inconel shutter that slides over the pinholes during bakes and glow discharges (S1). In DIII-D
since 2019; a larger twin (ALPACA, about 430 x 70 mm) was installed in the upper chamber in 2024 (S2).
Grade C: the 6 mm loop and the 2 x 8 mm and 1 x 8 mm pinholes are stated; the plate's length, width and thickness, the
tube diameter, the loop path and the shutter are scaled from S1 fig. 1 (2.5 cm scale bar).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "A 1D Lyman-alpha profile camera for plasma edge neutral studies on the DIII-D tokamak (Rev. Sci. "
           "Instrum. 92, 033523)", "MIT Plasma Science and Fusion Center; Princeton Plasma Physics Laboratory", "2021-03",
           "https://doi.org/10.1063/5.0024115", "copyrighted, cited only (DOE accepted manuscript: "
           "https://www.osti.gov/biblio/1779094)",
           "sec. II: printed Inconel septum with an embedded 6 mm cooling loop welded into the flange, 850 kPa water; "
           "curved printed Inconel shutter driven by a pneumatic actuator through the septum; 2 x 8 mm pinhole; fig. 1b-d "
           "CAD (2.5 cm scale bar) and photo; fig. 3 air side"),
    Source("S2", "Upgrade of the Lyman-alpha diagnostic system on DIII-D for main chamber edge neutral studies (Rev. Sci. "
           "Instrum. 95)", "MIT Plasma Science and Fusion Center and partners", "2024",
           "https://doi.org/10.1063/5.0219488", "copyrighted, cited only (DOE accepted manuscript: "
           "https://www.osti.gov/biblio/2447387)",
           "ALPACA head about 43 cm x 7 cm in vacuum on a 4 5/8 in ConFlat, same printed Inconel septum design; HFS "
           "pinhole 1 x 8 mm; two LLAMA heads swapped between campaigns"),
]
d = {
    "len": Dim(150.0, "est.: S1 fig. 1b-c, flange face to the front cap, scaled from the 2.5 cm bar (147-158 mm)", "+-15"),
    "tube_d": Dim(48.0, "est.: S1 fig. 1c, head height with the fig. 1b scale bar", "+-6"),
    "wid": Dim(44.0, "est.: the septum spans the tube bore (tube minus about 2 x 2 mm wall)", "+-6"),
    "thk": Dim(12.0, "est.: edge-on width in S1 fig. 1b; must enclose the 6 mm loop", "+-3"),
    "loop_d": Dim(6.0, "S1 sec. II: embedded 6 mm cooling loop", "+-0"),
    "loop_edge": Dim(6.5, "est.: loop legs along the long edges (S1 fig. 1c, blue path)", "+-3"),
    "loop_front": Dim(10.0, "est.: loop turns across the plate behind the front cap", "+-5"),
    "stub_len": Dim(12.0, "est.: tube ends past the plate, welded into the flange (S1)", "+-6"),
    "stub_od": Dim(9.0, "est.", "+-2"),
    "rod_d": Dim(4.0, "est.: channel for the shutter push rod along the septum (S1)", "+-1.5"),
    "cap_t": Dim(4.0, "est.: front end cap (S1 fig. 1b)", "+-2"),
    "pin_w": Dim(2.0, "S1 sec. II: LFS pinhole 2 x 8 mm (pinholes are waterjet cut in rotatable mounts)", "+-0"),
    "pin_h": Dim(8.0, "S1 sec. II, S2 table I", "+-0"),
    "mount_x": Dim(130.0, "est.: pinhole and mirror region near the front (S1 fig. 1b)", "+-10"),
    "box_l": Dim(34.0, "est.: detector-box seat, mid-length (S1 fig. 1b)", "+-8"),
    "box_w": Dim(26.0, "est.", "+-6"),
    "box_x": Dim(70.0, "est.", "+-15"),
    "shut_w": Dim(10.0, "est.: shutter band, S1 fig. 1b-c", "+-3"),
    "shut_t": Dim(1.5, "est.", "+-0.5"),
    "shut_arc": Dim(150.0, "est.: band wraps the pinhole side of the tube", "+-30", unit="deg"),
}
v = {k: x.value for k, x in d.items()}
L, W, T = v["len"], v["wid"], v["thk"]
R = v["tube_d"] / 2
# septum: x along the head (0 at the flange face), broad faces +-z, width along y
plate = cq.Workplane("XY").box(L, W, T, centered=(False, True, True))
cap = cq.Workplane("YZ").workplane(offset=L).circle(R - 2.0).extrude(v["cap_t"])
body = plate.union(cap)
# printed U-shaped water loop: two legs along the long edges, a cross leg near the front, tube stubs out the back
rl = v["loop_d"] / 2
yl = W / 2 - v["loop_edge"]
xf = L - v["loop_front"]
loop = None
for sy in (-1, 1):
    leg = cq.Workplane("YZ").workplane(offset=-v["stub_len"]).center(sy * yl, 0).circle(rl).extrude(xf + v["stub_len"])
    loop = leg if loop is None else loop.union(leg)
    stub = cq.Workplane("YZ").workplane(offset=-v["stub_len"]).center(sy * yl, 0).circle(v["stub_od"] / 2) \
        .extrude(v["stub_len"])
    body = body.union(stub)
cross = cq.Workplane("XY").add(cq.Solid.makeCylinder(rl, 2 * yl, cq.Vector(xf, -yl, 0), cq.Vector(0, 1, 0)))
loop = loop.union(cross)
for sy in (-1, 1):  # round the corners of the loop
    loop = loop.union(cq.Workplane("XY").add(cq.Solid.makeSphere(rl, cq.Vector(xf, sy * yl, 0))))
body = body.cut(loop)
# shutter push-rod channel along the middle of the plate
body = body.cut(cq.Workplane("YZ").workplane(offset=-0.5).circle(v["rod_d"] / 2).extrude(v["mount_x"] + v["shut_w"]))
# detector-box seats (2 mm recesses) and pinhole-mount bosses with the pinhole slots, one per face
for sz in (-1, 1):
    seat = (cq.Workplane("XY").workplane(offset=sz * (T / 2) - (2.0 if sz > 0 else 0.0))
            .center(v["box_x"], 0).rect(v["box_l"], v["box_w"]).extrude(2.0))
    body = body.cut(seat)
    boss = (cq.Workplane("XY").workplane(offset=sz * T / 2 if sz > 0 else -T / 2 - 4.0)
            .center(v["mount_x"], 0).rect(14.0, 20.0).extrude(4.0))
    body = body.union(boss)
    slot = (cq.Workplane("XY").workplane(offset=-T / 2 - 5.0).center(v["mount_x"], 0)
            .rect(v["pin_w"], v["pin_h"]).extrude(T + 10.0))
    body = body.cut(slot)
# the shutter: a curved band shaped to the outer tube, shown closed over the pinhole region
r_in, r_out = R + 0.5, R + 0.5 + v["shut_t"]
half = v["shut_arc"] / 2
band = (cq.Workplane("YZ").workplane(offset=v["mount_x"] - v["shut_w"] / 2)
        .circle(r_out).circle(r_in).extrude(v["shut_w"]))
import math  # noqa: E402
pts = [(0.0, 0.0)] + [(2 * r_out * math.cos(math.radians(a)), 2 * r_out * math.sin(math.radians(a)))
                      for a in [-half + i * (2 * half) / 12 for i in range(13)]]
sector = (cq.Workplane("YZ").workplane(offset=v["mount_x"] - v["shut_w"] / 2 - 1).polyline(pts).close()
          .extrude(v["shut_w"] + 2))
band = band.intersect(sector)
body = body.union(band)

part = Part(
    slug="diii-d-llama-am-inconel-septum-and-shutter",
    name="DIII-D LLAMA Lyman-alpha camera head: printed Inconel septum with an embedded 6 mm water loop, and its "
         "printed Inconel shutter",
    catalog_id="diii-d-llama-am-inconel-septum-and-shutter", material="Inconel (grade not stated)", process="metal AM "
    "(process not stated; LPBF, est.)", grade="C",
    grade_reason="the 6 mm cooling loop and the pinhole sizes are stated in S1 and S2; the septum's length, width and "
                 "thickness, the tube diameter, the loop path and the shutter are scaled from S1 fig. 1 (2.5 cm scale bar).",
    sources=S, dims=d,
    plausible=["U-shaped loop along both long edges", "front end cap printed with the septum",
               "detector-box seats and pinhole bosses as simple pads and recesses", "shutter band arc and width"],
    pins_down=["printed Inconel septum with an embedded 6 mm water loop, pressurized to 850 kPa, tube ends welded into "
               "the flange (S1)", "curved printed Inconel shutter, slid by a pneumatic actuator through the septum (S1)",
               "in DIII-D since 2019; two heads swapped between campaigns; ALPACA twin installed 2024 (S1, S2)"],
    still_guessed=["the overall plate size (scaled, +-10 %)", "loop routing", "mirror and detector mounts"],
    min_wall=min((W / 2 - yl) - rl, T / 2 - rl), min_hole=v["pin_w"], section_axis="z", section_at=0.0,
    method="A 150 x 44 x 12 mm plate on the head's axis with a 44 mm front cap. A 6 mm U-loop runs along both long edges "
           "and across the front, leaving through two tube stubs at the flange end; a 4 mm channel for the shutter rod runs "
           "along the middle. Each face has a detector-box seat at mid-length and a pinhole boss near the front with an "
           "8 mm slot (2 mm wide). The shutter is a 1.5 mm band on the outer tube's radius, shown closed over the pinholes.",
    print_note="150 mm long: print a full-size 11 mm slab of the plate's middle (the 6 mm loop legs and the rod channel "
               "inside 12 mm of metal), lying flat, or the whole septum at about 0.7 scale on T3.",
    section_suggestion="a 100 x 44 x 11 mm slab of the septum with both loop legs and the rod channel",
    role="Water-cooled printed backbone of DIII-D's in-vessel Lyman-alpha pinhole camera, with its printed shutter.",
    view=(1.0, -1.2, 0.9),
)
finish(part, body, HERE)
