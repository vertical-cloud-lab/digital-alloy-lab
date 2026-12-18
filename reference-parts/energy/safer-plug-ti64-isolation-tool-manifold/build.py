"""Safer Plug Ti-6Al-4V gateway manifold of a 6-inch pipeline isolation tool, LPBF, with internal channels down to 1 mm.
Reconstruction for issue 578 (grade D): the open-access review (S1) describes the CAD and section views and the 1 mm channels;
no dimension is published here, so size and channel layout are estimates for a tool that fits 6-inch pipe. Run through the
build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "A review on additive manufacturing and its way into the oil and gas industry", "RSC Advances", "2018",
           "https://doi.org/10.1039/C8RA03194K", "open access; CC BY per Europe PMC and OpenAlex (publisher page not checked); cited only",
           "Safer Plug titanium gateway manifold for a pipeline isolation tool: LPBF Ti-6Al-4V, internal hydraulic channels down to 1 mm, section views of the CAD; the tool fits 6 in pipe; read through the Edison literature answer"),
    Source("S2", "Edison literature search: oil and gas", "this repository, edison/oil-gas/answer.md", "2026-12-17",
           "edison/oil-gas/answer.md", "search summary (ours)", "summary"),
]
d = {
    "body_dia": Dim(100.0, "est.: must sit inside a tool for 6 in (152 mm) pipe", "+-30 %"),
    "body_h": Dim(60.0, "est.", "+-30 %"),
    "center_bore": Dim(26.0, "est.: through bore for the tool's actuator rod", "+-8"),
    "ports": Dim(6, "plausible", "+-2", unit="count"),
    "port_pcd": Dim(72.0, "plausible", "+-8"),
    "port_dia": Dim(4.0, "plausible: control-fluid port", "+-1"),
    "gallery_dia": Dim(3.0, "plausible: main gallery", "+-1"),
    "fine_dia": Dim(1.0, "S1 (stated: channels down to 1 mm)", "+-0.2"),
}
Db, Hb, Dc = d["body_dia"].value, d["body_h"].value, d["center_bore"].value
npt, pcd, dp, dg, df = int(d["ports"].value), d["port_pcd"].value, d["port_dia"].value, d["gallery_dia"].value, d["fine_dia"].value
V = cq.Vector
body = cq.Workplane("XY").circle(Db / 2).extrude(Hb)
body = body.cut(cq.Workplane("XY").circle(Dc / 2).extrude(Hb + 2).translate((0, 0, -1)))
# two bolt-circle flats for the tool's end plates are omitted; a groove for an O-ring on each face
for z in (0.0, Hb - 1.5):
    body = body.cut(cq.Workplane("XY").workplane(offset=z - (0.5 if z == 0 else -0.0)).circle(Dc / 2 + 6).circle(Dc / 2 + 3.5).extrude(2.0))
tools = []
zg1, zg2 = 22.0, 38.0  # two gallery levels
r_g = pcd / 2 - 8.0
for k in range(npt):
    a = math.radians(360.0 * k / npt)
    ca, sa = math.cos(a), math.sin(a)
    px, py = pcd / 2 * ca, pcd / 2 * sa
    zg = zg1 if k % 2 == 0 else zg2
    tools.append(cq.Solid.makeCylinder(dp / 2, Hb - zg + 1, V(px, py, zg)))             # port from the top face down to a gallery
    tools.append(cq.Solid.makeCylinder(dp / 2 + 2.0, 4.0, V(px, py, Hb - 3.0)))          # counterbore for a fitting
    # gallery segment: tangential 3 mm channel to the next port of the same level
# main galleries: a 3 mm ring at each level, joined to the ports above (ring radius = port circle)
for zg in (zg1, zg2):
    pass
gal = []
for lvl, zg in ((0, zg1), (1, zg2)):
    idx = [k for k in range(npt) if k % 2 == lvl]
    for i, k in enumerate(idx):
        k2 = idx[(i + 1) % len(idx)]
        a1, a2 = math.radians(360.0 * k / npt), math.radians(360.0 * k2 / npt)
        p1 = V(pcd / 2 * math.cos(a1), pcd / 2 * math.sin(a1), zg)
        p2 = V(pcd / 2 * math.cos(a2), pcd / 2 * math.sin(a2), zg)
        gal.append(cq.Solid.makeCylinder(dg / 2, (p2 - p1).Length, p1, p2 - p1))
# fine 1 mm crossover channels from each gallery level to the other, and radial 1 mm outlets through the rim
fine = []
for k in range(npt):
    a = math.radians(360.0 * k / npt + 30.0)
    fine.append(cq.Solid.makeCylinder(df / 2, 26.0, V((pcd / 2 - 7) * math.cos(a), (pcd / 2 - 7) * math.sin(a), 18.0)))
    ra = math.radians(360.0 * k / npt)
    zg = zg1 if k % 2 == 0 else zg2
    fine.append(cq.Solid.makeCylinder(df / 2, Db / 2 - pcd / 2 + 1.0, V(pcd / 2 * math.cos(ra), pcd / 2 * math.sin(ra), zg), V(math.cos(ra), math.sin(ra), 0)))
for grp in (tools, gal):
    c = cq.Workplane().add(grp[0])
    for t in grp[1:]:
        c = c.union(cq.Workplane().add(t))
    body = body.cut(c)
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(fine)))

part = Part(
    slug="safer-plug-ti64-isolation-tool-manifold",
    name="Safer Plug Ti-6Al-4V gateway manifold for a 6-inch pipeline isolation tool (LPBF, 1 mm internal channels)",
    catalog_id="safer-plug-ti64-isolation-tool-manifold",
    material="Ti-6Al-4V",
    process="LPBF",
    grade="D",
    grade_reason="S1 states the material, the process, that the manifold fits a tool for 6 in pipe and that internal channels go down to 1 mm; no dimension or drawing was read. The body size, ports, galleries and fine channels are plausible, sized to sit inside a 152 mm pipe.",
    sources=S,
    dims=d,
    plausible=["100 mm x 60 mm body with a 26 mm through bore", "six 4 mm ports on a 72 mm circle, alternating onto two 3 mm gallery levels", "1 mm crossover and radial outlet channels", "O-ring grooves on both faces"],
    pins_down=["titanium gateway manifold with internal hydraulic channels down to 1 mm (S1)", "LPBF Ti-6Al-4V; fits a pipeline isolation tool for 6 in pipe (S1)"],
    still_guessed=["body size and bore", "port count and positions", "gallery routing", "how many 1 mm channels and where they go"],
    min_wall=2.0,
    min_hole=df,
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.1, 0.9),
    role="Hydraulic manifold inside a pipeline isolation tool (a plug set in a live pipe): it routes control fluid through internal channels to the actuators; printing it in titanium put the channels inside one part (S1).",
    method="""
1. S1 gives the alloy, process, the 6 in tool and 1 mm channel size; no dimensions.
2. A 100 x 60 mm ring with a 26 mm bore carries six 4 mm ports on a 72 mm circle; alternate ports drop to galleries
   at two levels (z = 22 and 38 mm), 3 mm channels join the ports of a level, and 1 mm channels cross between levels and
   leave radially through the rim.
""",
    section_suggestion="a 35.8 mm circle, 15 mm tall, cut at a port and gallery with its 1 mm crossover, full size on D40",
    print_note="""
The manifold is 100 mm across and does not fit FT-1 whole. Cut a 35 x 15 mm block through one port, gallery and 1 mm
crossover: 1 mm channels are right at FT-1's powder-clearing threshold (0.8 mm), a direct test for titanium. Print the
channels vertical.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.04, angtol=0.2)
