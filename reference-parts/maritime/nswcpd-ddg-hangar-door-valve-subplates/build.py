"""Valve subplates (mounting manifolds) for the helicopter hangar door valves of Flight IIA Arleigh Burke-class destroyers (USS
Shoup, Pinckney and Truxtun), made by additive manufacturing so that a roughly $100,000 legacy valve costs about $10,000
(NSWC Philadelphia Division, 2026). Grade D: the release gives no photo, size, alloy or process (it does not even say metal), so
this is a typical four-port hydraulic subplate for a D05-size directional valve, in 316L as a stand-in. Issue 574. Run with the
CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "NSWCPD helo hangar door team earns NAVSEA Readiness Generation Award", "NSWC Philadelphia Division via DVIDS", "2026-07-20",
           "https://www.dvidshub.net/news/570334/nswcpd-helo-hangar-door-team-earns-navsea-readiness-generation-award", "US-gov public domain",
           "additively manufactured valve subplates for the hangar door; per-valve cost $100,000 to $10,000, 6 valves per ship, 196 subplates planned; no geometry, alloy or process"),
]
d = {
    "L": Dim(130.0, "est.: a subplate for a D05 (NFPA D05 / ISO 4401-05) directional valve is about 130 mm long", "+-25 mm"),
    "W": Dim(75.0, "est.: D05 valve footprint about 75 mm wide", "+-12 mm"),
    "H": Dim(38.0, "est.: thick enough for side ports", "+-8 mm"),
    "port_x": Dim(18.0, "est.: port spacing along the plate (P, A, B, T about 18 mm apart, D05-like)", "+-4 mm"),
    "port_y": Dim(10.0, "est.: port offset off the long axis", "+-3 mm"),
    "valve_port": Dim(10.5, "est.: D05 valve port on the mounting face", "+-1 mm"),
    "side_bore": Dim(14.0, "plausible: cross-drilled passage to the side port", "+-3 mm"),
    "side_port": Dim(21.0, "est.: counterbore for a 3/4 in side port fitting", "+-3 mm"),
    "bolt": Dim(5.0, "standard: M6 tap drill; ISO 4401-05 (D05) valves mount with four M6 bolts (tapped blind holes, 22 mm deep, est.)", "+-0.2 mm"),
    "mount": Dim(11.0, "est.: M10 clearance for plate mounting", "+-1 mm"),
}
v = lambda k: float(d[k].value)
L, W, H = v("L"), v("W"), v("H")
body = cq.Workplane("XY").box(L, W, H, centered=(True, True, False)).edges("|Z").fillet(6.0)
px, py = v("port_x"), v("port_y")
# four valve ports on the top face (z = H), each drilled down to mid-height and cross-drilled to a side face
ports = [(-1.5 * px, py, +1), (-0.5 * px, -py, -1), (0.5 * px, py, +1), (1.5 * px, -py, -1)]
zc = H / 2
for x, y, side in ports:
    body = body.cut(cq.Workplane("XY").workplane(offset=zc).center(x, y).circle(v("valve_port") / 2).extrude(H))
    # horizontal passage along Y from the port to the +Y or -Y face
    y_far = side * (W / 2 + 1)
    pl = cq.Workplane("XZ")
    ln = abs(y_far - y)
    start = y if side > 0 else y
    c = cq.Workplane("XY").workplane(offset=zc).center(x, (y + y_far) / 2).rect(v("side_bore"), ln).extrude(0.01)
    drill = cq.Workplane("XZ").workplane(offset=-y_far if side > 0 else y_far).center(x, zc).circle(v("side_bore") / 2)
    # XZ normal is -Y: workplane offset o puts the plane at y = -o; extrude(+d) goes toward -Y
    if side > 0:
        drill = cq.Workplane("XZ").workplane(offset=-y_far).center(x, zc).circle(v("side_bore") / 2).extrude(ln)
        cb = cq.Workplane("XZ").workplane(offset=-y_far).center(x, zc).circle(v("side_port") / 2).extrude(8)
    else:
        drill = cq.Workplane("XZ").workplane(offset=-y).center(x, zc).circle(v("side_bore") / 2).extrude(ln)
        cb = cq.Workplane("XZ").workplane(offset=-y_far - 8).center(x, zc).circle(v("side_port") / 2).extrude(9)
    body = body.cut(drill).cut(cb)
# valve bolts (four, on the top face, D05-like) and two mounting holes through
# (the ISO 4401-05 bolt rectangle would cross this model's side passages, so the four bolts sit just outside the port band)
vb = [(sx * (1.5 * px + 14), sy * (py + 14)) for sx in (-1, 1) for sy in (-1, 1)]
body = body.cut(cq.Workplane("XY").workplane(offset=H - 22).pushPoints(vb).circle(v("bolt") / 2).extrude(23))
mh = [(-L / 2 + 8, -W / 2 + 8), (L / 2 - 8, W / 2 - 8)]
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(mh).circle(v("mount") / 2).extrude(H + 2))
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="nswcpd-ddg-hangar-door-valve-subplates", sources=S, dims=d,
    name="Helicopter hangar door valve subplate (DDG 86, 91, 103): typical D05-size four-port hydraulic subplate (stand-in, 316L)",
    catalog_id="nswcpd-ddg-hangar-door-valve-subplates",
    material="316L",
    process="Additive manufacturing (process and whether metal are not stated), S1",
    grade="D",
    grade_reason="S1 names the part and its cost savings only (no photo, size, alloy or process; 'metal' is not even confirmed); the model is a "
                 "typical D05 hydraulic subplate with four valve ports, cross-drilled to side ports.",
    plausible=["a D05-style hydraulic subplate with P, A, B, T ports", "316L as a stand-in (the material is not stated)", "cross-drilled passages to 3/4 in side ports"],
    pins_down=["AM valve subplates let the hangar door valves be replaced by lower-cost valves, $100,000 down to $10,000 each, six valves per ship (S1)",
               "196 subplates planned across fiscal years (S1)"],
    still_guessed=["everything about the geometry", "whether the part is metal, and its alloy and process", "the valve pattern it carries"],
    min_wall=5.0, min_hole=10.5,
    section_axis="y", section_at=-10.0, view=(1, -1, 0.8),
    role="Mounting manifold for a hangar door operating valve on an Arleigh Burke-class destroyer (S1; ship equipment, not an aircraft part).",
    method="Nothing about the shape is published. A four-port subplate stands in: a 130 x 75 x 38 mm block with four 10.5 mm valve ports on its "
           "top face, each cross-drilled to a 3/4 in side port, four tapped M6 bolt holes for the valve and two for mounting.",
    section_suggestion="the whole subplate (130 x 75 x 38 mm) is too large for T3 in height and width; a full-size 75 x 45 x 11 mm slice through two ports and their cross-drilled passages fits T3",
    print_note="130 x 75 x 38 mm: too tall for FT-1 (11 mm on T3, 15 mm on D40). Print it at about 0.29x on T3 or a full-size slice at "
               "mid-height through the cross-drilled passages, to test clearing 14 mm internal channels of powder.",
    notes="Placeholder. The subplate may not be metal (S1 does not say).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
