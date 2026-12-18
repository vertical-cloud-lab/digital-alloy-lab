"""Siemens SST-300 bearing oil sealing ring, metal AM, the first AM parts in an industrial steam turbine (two rings
for JSW Steel, Salem, India; lead time down up to 40 %; a two-part ring consolidated into one). Reconstruction for
issue 578 (grade D): the press feature gives count, plant and lead time only. A split-free ring with labyrinth teeth,
an oil gallery and drain holes at a plausible size. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Siemens sets innovation milestone: first 3D-printed parts for industrial steam turbine", "Siemens",
           "n.d.", "https://press.siemens.com/global/en/feature/siemens-sets-innovation-milestone-first-3d-printed-parts-"
           "industrial-steam-turbine", "copyrighted, cited only",
           "page read: two oil sealing rings 3D-printed from metal for an SST-300 at JSW Steel, Salem, India; lead time "
           "cut by up to 40 %; no size, alloy or drawing"),
    Source("S2", "Edison literature search: industrial and power-generation gas turbines", "this repository, "
           "edison/gas-turbines-power/answer.md", "2026-12-17", "edison/gas-turbines-power/answer.md",
           "search summary (ours)", "summary"),
]
d = {
    "od": Dim(300.0, "est.: bearing seal ring for the shaft of a mid-size industrial steam turbine (SST-300, up to ~ 100 MW class)", "+-35 %"),
    "bore": Dim(200.0, "est.: shaft journal diameter plus clearance", "+-35 %"),
    "width": Dim(40.0, "est.", "+-35 %"),
    "teeth": Dim(4, "plausible: labyrinth ridges in the bore", "+-2", unit="count"),
    "tooth_t": Dim(1.2, "plausible", "+-0.5"),
    "tooth_h": Dim(2.5, "plausible", "+-1"),
    "gallery_w": Dim(8.0, "plausible: oil gallery width", "unknown"),
    "feed_hole": Dim(2.0, "plausible: oil holes from gallery to bore", "unknown"),
    "feed_count": Dim(24, "plausible", "+-12", unit="count"),
    "drain_count": Dim(6, "plausible", "+-3", unit="count"),
}
Ro, Ri, W = d["od"].value / 2, d["bore"].value / 2, d["width"].value
NT, tt, th = int(d["teeth"].value), d["tooth_t"].value, d["tooth_h"].value
gw, fh, NF, ND = d["gallery_w"].value, d["feed_hole"].value, int(d["feed_count"].value), int(d["drain_count"].value)


def ring(r1, r2, a, b):
    return cq.Workplane("XY").workplane(offset=a).circle(r2).circle(r1).extrude(b - a)


body = ring(Ri + th, Ro, 0, W)
# labyrinth ridges in the bore at 4 stations (outer lip each side; two inner)
for i in range(NT):
    z = 4.0 + (W - 8.0 - tt) * i / (NT - 1)
    body = body.union(ring(Ri, Ri + th + 0.5, z, z + tt))
# outer shoulder (centering flange)
body = body.union(ring(Ro, Ro + 5.0, 0, 8.0))
tools = []
rg0 = Ri + 10.0
tools.append(ring(rg0, rg0 + 7.0, W / 2 - gw / 2, W / 2 + gw / 2).val())             # oil gallery inside the ring body
for k in range(NF):
    a = math.radians(360.0 * k / NF + 3.75)
    t = cq.Vector(math.cos(a), math.sin(a), 0)
    # feed hole from the gallery inward to the bore at the middle between ridges
    tools.append(cq.Solid.makeCylinder(fh / 2, 14.0, cq.Vector((Ri - 1.0) * t.x, (Ri - 1.0) * t.y, W / 2), t))
# gallery feed: a radial port from the outside to the gallery at 90 deg, and drain holes
tools.append(cq.Solid.makeCylinder(3.0, Ro - rg0 + 8.0, cq.Vector(0, rg0 + 3.0, W / 2), cq.Vector(0, 1, 0)))
for k in range(ND):
    a = math.radians(360.0 * k / ND + 30.0)
    tools.append(
                 cq.Solid.makeCylinder(3.0, W + 2.0, cq.Vector((Ro - 12.0) * math.cos(a), (Ro - 12.0) * math.sin(a), -1.0)))
tools = [t for t in tools if t is not None]
for t in tools:
    body = body.cut(cq.Workplane().add(t))
body = body.translate((0, 0, -W / 2))

part = Part(
    slug="siemens-sst-300-oil-sealing-rings",
    name="Siemens SST-300 bearing oil sealing ring (AM, consolidated from a two-part ring)",
    catalog_id="siemens-sst-300-oil-sealing-rings",
    material="Steel (grade not stated)",
    process="metal AM (technology not stated)",
    grade="D",
    grade_reason="The Siemens feature (read) states two rings, the plant, a metal AM process and the lead-time saving; no "
                 "size, material or drawing. The ring is a typical bearing oil seal ring at a plausible size.",
    sources=S,
    dims=d,
    plausible=["300 mm OD, 200 mm bore, 40 mm wide", "four labyrinth ridges, an internal oil gallery with 24 holes of 2 mm "
               "into the bore, six 6 mm drain holes", "material (the page says only metal; steel assumed for density)"],
    pins_down=["two oil sealing rings of an SST-300 industrial steam turbine, 3D-printed from metal, for JSW Steel at "
               "Salem, India (S1)", "lead time cut by up to 40 % (S1)"],
    still_guessed=["all dimensions", "alloy", "the internal oil channels", "process"],
    min_wall=3.0, min_hole=fh, section_axis="y", section_at=round((Ri + 6.0) * math.sin(math.radians(3.75)), 3), view=(1.0, -1.2, 0.9),
    role="Oil sealing ring at a bearing of the Siemens SST-300 industrial steam turbine: it keeps the bearing oil in "
         "the housing around the rotating shaft. Siemens printed two rings in metal for JSW Steel's plant in Salem, "
         "India, with lead time cut by up to 40 % (S1).",
    method="""
1. S1 (read) gives count, plant, the AM route and the lead-time claim; nothing about size or design.
2. A 300 x 200 x 40 mm ring with four labyrinth ridges, an internal oil gallery with 24 holes of 2 mm into the bore, a
   feed port and six drain holes is drawn at a plausible size.
""",
    section_suggestion="a 100 mm arc segment of the ring, 11 mm wide slice through the oil holes, about 100 x 50 mm, full size on the T3 plate",
    print_note="""
At 300 mm across the ring is far beyond FT-1; print a full-size 100 mm arc segment cut to 11 mm wide at the oil
gallery (the T3 plate takes 108 x 47 mm).
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.15, angtol=0.3)
