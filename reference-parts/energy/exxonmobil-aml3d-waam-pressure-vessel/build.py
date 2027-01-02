"""ExxonMobil / AML3D WAAM high-pressure piping vessel, about 8 m long and about 8 t, from an order reported July 2022
(first version certified by LRQA). Reconstruction for issue 578 (grade D): S1 states the length, mass, process, machine
and certifier only; this is the outer form of a typical horizontal vessel (shell, 2:1 elliptical heads, four nozzles,
two saddles), at true size, with the wall tuned to the stated mass. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "ExxonMobil Orders World's Largest 3D Printed Pressure Vessel From AML3D", "3DPrint.com", "2022-07-01",
           "https://3dprint.com/292418/exxonmobil-orders-worlds-largest-3d-printed-pressure-vessel-from-aml3d/",
           "copyrighted, cited only",
           "ExxonMobil Asia Pacific order to AML3D (Adelaide) for a high-pressure piping vessel about 8 m long and about 8 t by wire arc AM on an Arcemy system; first version certified by LRQA; material and diameter not stated"),
    Source("S2", "ASME Boiler and Pressure Vessel Code, Section VIII Division 1 (2:1 elliptical heads, UG-32)", "ASME", "2023",
           "https://www.asme.org/codes-standards/find-codes-standards/bpvc-viii-1-bpvc-section-viii-rules-construction-pressure-vessels-division-1",
           "copyrighted, cited only", "2:1 elliptical head proportion used for the heads"),
    Source("S3", "AML3D to WAM 3D print colossal eight tonne pressure vessel for ExxonMobil", "3D Printing Industry", "2022-07-05",
           "https://3dprintingindustry.com/news/aml3d-to-wam-3d-print-colossal-eight-tonne-pressure-vessel-for-exxonmobil-211834/",
           "copyrighted, cited only",
           "an entire 8 m x 1.5 m pressure vessel, eight metric tons, printed in Adelaide on five of AML3D's eight ARCEMY systems from wire with "
           "a yield strength above 450 MPa; hydrostatic pressure testing, verification for compliance with ASME VIII and API 20S under "
           "AML3D's Lloyd's Register facility accreditation; lead time 12 weeks instead of 12 months, delivery deadline September 2022"),
]
d = {
    "length": Dim(8000.0, "S1 (stated: about 8 m long, overall)", "+-300"),
    "mass_kg": Dim(8000.0, "S1 (stated: about 8 t)", "+-800", unit="kg"),
    "od": Dim(1500.0, "S3 (stated: 8 m x 1.5 m; the 1.5 m taken as the shell OD)", "+-50"),
    "wall": Dim(24.0, "est.: tuned so the model mass, saddles included, lands near the stated 8 t", "+-6"),
    "head_depth": Dim(375.0, "S2 (2:1 elliptical head: depth = OD/4)", "+-5"),
    "nozzle_od": Dim(273.1, "est.: two 10 in top nozzles", "+-30"),
    "nozzle_flange_od": Dim(420.0, "est.: Class 900 10 in flange", "+-30"),
    "manway_od": Dim(610.0, "est.: 24 in head manway", "+-60"),
    "drain_od": Dim(114.3, "est.: 4 in bottom drain", "+-15"),
    "saddle_w": Dim(300.0, "est.", "+-80"),
}
L, OD, T, HD = d["length"].value, d["od"].value, d["wall"].value, d["head_depth"].value
RO, RI = OD / 2, OD / 2 - T
LC = L - 2 * HD  # tangent-to-tangent
X0 = LC / 2


def prof(r, depth, n=28, inner=False):
    pts = []
    for i in range(n + 1):
        th = math.pi / 2 * i / n
        pts.append((X0 + depth * math.sin(th), r * math.cos(th)))
    return pts


def vessel(r, depth):
    right = prof(r, depth)
    left = [(-x, y) for x, y in right][::-1]
    wp = cq.Workplane("XY").moveTo(*left[0])
    wp = wp.spline(left[1:], includeCurrent=True).lineTo(*right[0]).spline(right[1:], includeCurrent=True).close()
    return wp.revolve(360, (0, 0, 0), (1, 0, 0))


outer = vessel(RO, HD)
inner = vessel(RI, HD * RI / RO)
body = outer.cut(inner)
V = cq.Vector


def nozzle(x, ang_deg, od, fod, neck_len, fl_t, bore):
    """Nozzle along a direction in the YZ plane (0 deg = +Z), with neck, flange and bore."""
    a = math.radians(ang_deg)
    dr = V(0, math.sin(a), math.cos(a))
    start = V(x, 0, 0) + dr * (RO - 60)
    neck = cq.Solid.makeCylinder(od / 2, neck_len + 60, start, dr)
    fl = cq.Solid.makeCylinder(fod / 2, fl_t, V(x, 0, 0) + dr * (RO + neck_len - fl_t), dr)
    hole = cq.Solid.makeCylinder(bore / 2, neck_len + 200, V(x, 0, 0) + dr * (RI - 100), dr)
    return neck.fuse(fl), hole


def add(body, n):
    s, h = n
    return body.union(cq.Workplane().add(s)).cut(cq.Workplane().add(h))


body = add(body, nozzle(-1900, 0, d["nozzle_od"].value, d["nozzle_flange_od"].value, 380, 70, d["nozzle_od"].value - 2 * 30))
body = add(body, nozzle(1900, 0, d["nozzle_od"].value, d["nozzle_flange_od"].value, 380, 70, d["nozzle_od"].value - 2 * 30))
body = add(body, nozzle(0, 180, d["drain_od"].value, 230.0, 300, 45, d["drain_od"].value - 2 * 17))
# head manway: boss along +X at the right head apex
mw, mf = d["manway_od"].value, 760.0
xm = X0 + HD
boss = cq.Workplane("YZ").circle(mw / 2).extrude(300).translate((xm - 220, 0, 0))
mfl = cq.Workplane("YZ").circle(mf / 2).extrude(80).translate((xm + 80 - 0, 0, 0))
body = body.union(boss).union(mfl)
body = body.cut(cq.Workplane("YZ").circle(mw / 2 - 30).extrude(500).translate((xm - 330, 0, 0)))
# two saddles: a curved cradle plate and a base
for sx in (-2700, 2700):
    cradle = cq.Workplane("YZ").circle(RO + 20).circle(RO - 1).extrude(d["saddle_w"].value).translate((sx - d["saddle_w"].value / 2, 0, 0))
    cradle = cradle.intersect(cq.Workplane("XY").box(d["saddle_w"].value + 2, OD + 60, RO).translate((sx, 0, -RO / 2 - 0.0)))
    ribs = cq.Workplane("XY").box(d["saddle_w"].value, OD + 60, 25).translate((sx, 0, -RO - 160))
    for ry in (-RO * 0.55, 0, RO * 0.55):
        ribs = ribs.union(cq.Workplane("XY").box(d["saddle_w"].value, 20, 160).translate((sx, ry, -RO - 80 + 0)))
    body = body.union(cradle).union(ribs)

part = Part(
    slug="exxonmobil-aml3d-waam-pressure-vessel",
    name="ExxonMobil / AML3D WAAM high-pressure piping vessel (8 m x 1.5 m, about 8 t): outer form at true size",
    catalog_id="exxonmobil-aml3d-waam-pressure-vessel",
    material="Steel (grade not stated)",
    process="WAAM (AML3D Arcemy)",
    grade="D",
    grade_reason="S1 and S3 state the envelope (8 m x 1.5 m), the mass (about 8 t), the process and machines (WAAM on five Arcemy systems), the wire strength and the code routes (ASME VIII, API 20S, LRQA); no wall, head type, nozzle layout, alloy or drawing is public. The model is a typical horizontal vessel in that envelope with the wall set to the stated mass: shell, 2:1 heads, three nozzles, a head manway and two saddles, outer form and wall only.",
    sources=S,
    dims=d,
    plausible=["24 mm wall (tuned to the stated 8 t)", "2:1 elliptical heads", "two 10 in top nozzles, one 4 in drain, one 24 in head manway", "two saddles under the shell", "no internals, no weld-bead texture, material not stated"],
    pins_down=["8 m long and 1.5 m in diameter, about 8 t, by wire arc AM on five AML3D Arcemy systems from wire above 450 MPa yield (S1, S3)", "ExxonMobil Asia Pacific order, called the largest 3D printed pressure vessel; hydrostatic test and verification to ASME VIII and API 20S under Lloyd's Register accreditation; first version certified by LRQA (S1, S3)"],
    still_guessed=["wall and head type", "nozzle count, sizes and positions", "material (steel is assumed)", "whether the vessel is one piece or welded from printed sections"],
    min_wall=T - 0.0,
    min_hole=round(d["drain_od"].value - 34, 1),
    section_axis="y",
    section_at=0.5,
    view=(0.6, -1.4, 0.55),
    role="High-pressure piping vessel for an ExxonMobil Asia Pacific site, ordered from AML3D as the largest 3D printed pressure vessel: the case is printed steel for pressure containment, with the first version certified by LRQA (S1).",
    method="""
1. S1 and S3 give 8 m x 1.5 m and about 8 t, WAAM on Arcemy systems, ASME VIII and API 20S verification and LRQA certification.
2. A horizontal vessel in that envelope: 1,500 mm OD shell, 2:1 elliptical heads (S2), two 10 in nozzles on top, a 4 in bottom drain, a 24 in manway on one head, two saddles.
3. The wall (24 mm) was tuned so the model's mass in steel lands near 8 t.
""",
    section_suggestion="a 108 x 47 mm full-size axial slab (11 mm thick) through the shell wall at a nozzle neck and its weld transition on T3",
    print_note="""
The vessel is 8 m long and does not scale to FT-1 (0.01x on T3). What is printable at full size is a slab through the
shell wall and one nozzle neck, 24 mm wall by 108 mm, which shows the thick-wall form but is far from FT-1's resolution
limits; WAAM beads are about 5 to 8 mm wide, so LPBF is a different process from the real one.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.5, angtol=0.3)
