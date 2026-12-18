"""Baker Hughes reverse-engineered process-pump impeller for a refinery in France: 230 mm original external diameter, 3D
printed (type not stated), machined and balanced; six weeks from scan to installation against about 120 days.
Reconstruction for issue 578 (grade D): the page (S1) states only the 230 mm diameter; this is a typical closed
single-suction process-pump impeller of that diameter (API 610 class). Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Process pump impeller case (Baker Hughes additive manufacturing)", "Baker Hughes", "c. 2025",
           "https://bakerhughes.com/pt-br/node/114461", "copyrighted, cited only",
           "reverse-engineered refinery process-pump impeller, original external diameter 230 mm, 3D printed metal then machined and balanced, six weeks scan to installation vs about 120 days; design validated at Bari; scan and hydraulic analysis not published"),
    Source("S2", "API Standard 610, Centrifugal Pumps for Petroleum, Petrochemical and Natural Gas Industries (12th ed.)",
           "American Petroleum Institute", "2021", "https://www.api.org/products-and-services/standards/important-standards-announcements/api-610-12th-edition",
           "copyrighted, cited only", "class of pump: closed impellers, wear rings, balancing to ISO 1940 G2.5 are typical"),
]
d = {
    "od": Dim(230.0, "S1 (stated: original external diameter 230 mm)", "+-1"),
    "eye_dia": Dim(96.0, "est.: about 0.42 x OD for a single-suction process pump", "+-12"),
    "hub_dia": Dim(64.0, "est.", "+-10"),
    "bore": Dim(40.0, "est.: shaft diameter for a pump of this size", "+-10"),
    "hub_len": Dim(56.0, "est.", "+-10"),
    "b2": Dim(20.0, "est.: outlet width between shrouds", "+-5"),
    "b1": Dim(40.0, "est.: inlet width at the eye", "+-8"),
    "shroud_t": Dim(5.0, "est.: typical cast/printed shroud", "+-1.5"),
    "vane_n": Dim(6, "est.: typical for a 230 mm process impeller", "+-1", unit="count"),
    "vane_t": Dim(4.5, "est.", "+-1.5"),
    "vane_wrap": Dim(85.0, "est.: backward-swept wrap angle", "+-20", unit="deg"),
    "vane_r_in": Dim(52.0, "est.: vane leading-edge radius", "+-8"),
    "ring_od": Dim(116.0, "est.: front wear-ring land", "+-12"),
}
OD, EYE, HUB, BORE = (d[k].value for k in ("od", "eye_dia", "hub_dia", "bore"))
R, RE, RH, RB = OD / 2, EYE / 2, HUB / 2, BORE / 2
HL, B2, B1, T = d["hub_len"].value, d["b2"].value, d["b1"].value, d["shroud_t"].value
NV, VT, WR, RIN = int(d["vane_n"].value), d["vane_t"].value, d["vane_wrap"].value, d["vane_r_in"].value
RR = d["ring_od"].value / 2
ZB = T  # top face of the back shroud
z_out = ZB + B2  # front-shroud underside at the rim
z_eye = ZB + B1 + 4  # front-shroud underside at the eye radius


def rev(pts):
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def zf(r):  # underside of the front shroud along the cone
    return z_out + (z_eye - z_out) * (R - r) / (R - RE)


back = rev([(RB - 2, 0), (R, 0), (R, T * 0.8), (RH + 14, T + 3), (RH, T + 6), (RH, HL), (RB - 2, HL)])
front = rev([(RE, zf(RE)), (R - 0.0, z_out), (R, z_out + T), (RE, zf(RE) + T)])
ring = rev([(RE, zf(RE) - 1), (RR, zf(RR) - 1), (RR, zf(RR) + T + 8), (RE, zf(RE) + T + 8)])
env = rev([(RB, ZB - 1), (R - 0.01, ZB - 1), (R - 0.01, z_out + 1), (RIN - 4, zf(RIN - 4) + 1), (RIN - 8, zf(RIN - 8) + 1), (RB, zf(RIN - 8) + 1)])
npts = 36
cl = []
for i in range(npts + 1):
    s = i / npts
    r = RIN + (R - 1.5 - RIN) * s
    th = math.radians(-WR * s ** 0.85)
    cl.append((r * math.cos(th), r * math.sin(th)))
left, right = [], []
for i, (x, y) in enumerate(cl):
    a, b = cl[min(i + 1, npts)], cl[max(i - 1, 0)]
    tx, ty = a[0] - b[0], a[1] - b[1]
    n = math.hypot(tx, ty)
    nx, ny = -ty / n, tx / n
    left.append((x + nx * VT / 2, y + ny * VT / 2))
    right.append((x - nx * VT / 2, y - ny * VT / 2))
vane = cq.Workplane("XY").workplane(offset=ZB - 0.5).polyline(left + right[::-1]).close().extrude(B1 + 8).intersect(env)
body = back.union(front).union(ring)
for k in range(NV):
    body = body.union(vane.rotate((0, 0, 0), (0, 0, 1), 360.0 * k / NV))
body = body.cut(cq.Workplane("XY").circle(RB).extrude(HL + 2).translate((0, 0, -1)))
body = body.cut(cq.Workplane("XY").box(10, 4, HL + 2, centered=(False, True, False)).translate((RB - 1.5, 0, -1)))
# balancing relief: a shallow turned recess on the back shroud
body = body.cut(cq.Workplane("XY").workplane(offset=-0.01).circle(R - 12).circle(RH + 26).extrude(1.2))

part = Part(
    slug="baker-hughes-france-refinery-process-pump-impeller",
    name="Baker Hughes reverse-engineered refinery process-pump impeller (230 mm, closed, 3D printed metal, France)",
    catalog_id="baker-hughes-france-refinery-process-pump-impeller",
    material="Steel (grade not stated)",
    process="3D printed metal (type not stated), then machined and balanced",
    grade="D",
    grade_reason="S1 states only the original external diameter (230 mm), the route (scan, reverse engineering, print, machine, balance) and the schedule; the scan and hydraulic analysis are not published. Eye, hub, shroud thickness, vane count and curve are a typical closed single-suction process-pump impeller of this size; the alloy is not stated.",
    sources=S,
    dims=d,
    plausible=["closed impeller with 6 backward-swept vanes of 4.5 mm, wrap 85 deg", "96 mm eye, 64 mm hub, 40 mm bore with one keyway", "5 mm shrouds, 20 mm outlet width, conical front shroud", "front wear-ring land, back-face balancing recess", "steel alloy (not stated)"],
    pins_down=["original external diameter 230 mm (S1)", "reverse-engineered from a scan, 3D printed, machined and balanced; scan to installation in six weeks against about 120 days (S1)", "refinery process pump in France; design validated at Baker Hughes Bari (S1)"],
    still_guessed=["every dimension except the OD", "vane count, curve and widths", "alloy", "whether it is open, semi-open or closed"],
    min_wall=VT,
    min_hole=round(BORE, 1),
    section_axis="y",
    section_at=0.7,
    view=(1.0, -1.1, 0.9),
    role="Impeller of a process centrifugal pump in a refinery in France, an obsolete spare recreated by scanning the original, reverse engineering the hydraulics and printing a replacement (S1).",
    method="""
1. S1 gives the 230 mm external diameter and the route only.
2. A typical closed single-suction impeller: a 5 mm back shroud with hub and bored keyed shaft hole, a conical 5 mm front shroud with a wear-ring land at a 96 mm eye, and six backward-swept vanes of 4.5 mm that fill the gap between the shrouds (20 mm wide at the rim, 40 mm at the eye).
""",
    section_suggestion="a 35.8 mm circle, 15 mm tall, cut from the outer rim (both shrouds and one vane) on D40, or an 11 mm slab through a vane on T3, full size",
    print_note="""
The impeller is 230 mm across, beyond FT-1's beds. A full-size rim sector with both shrouds and a vane fits the D40 circle
(15 mm tall covers the 30 mm rim thickness only partly, so print the section with the back shroud down). 4.5 mm vanes and
5 mm shrouds are easy for FT-1, so this is a shape benchmark and a closed-passage cleaning test, not a resolution test.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
