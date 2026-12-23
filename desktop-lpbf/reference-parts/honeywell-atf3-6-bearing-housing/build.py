"""Honeywell ATF3-6 bearing housing (first FAA-certified AM flight-critical engine component, 2020). D-grade envelope. Reconstruction for issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible for this part type, not published"


def frame(r_ring, t_ring, len_ring, r_hub, t_hub, len_hub, n, chord, thk, z0=0.0):
    """Hub, outer ring and n lens-section radial struts; axis Z."""
    ring = cq.Workplane("XY").workplane(offset=z0).circle(r_ring).circle(r_ring - t_ring).extrude(len_ring)
    hub = cq.Workplane("XY").workplane(offset=z0 + (len_ring - len_hub) / 2).circle(r_hub).circle(r_hub - t_hub).extrude(len_hub)
    out = ring.union(hub)
    span = r_ring - t_ring - r_hub + 2
    strut = (cq.Workplane("YZ").workplane(offset=r_hub - 1).center(0, z0 + len_ring / 2).ellipse(thk / 2, chord / 2).extrude(span))
    for i in range(n):
        out = out.union(strut.rotate((0, 0, 0), (0, 0, 1), 360.0 * i / n))
    return out

S = [
    Source("S1", "Honeywell receives FAA certification for its first 3D printed flight-critical engine component",
           "3D Printing Industry", "2020-08-27",
           "https://3dprintingindustry.com/news/honeywell-receives-faa-certification-for-its-first-3d-printed-flight-critical-engine-component-174980/",
           "copyrighted, cited only", "the part and engine; lead time cut from about two years to two weeks; no dimensions"),
]
d = {
    "ring_od": Dim(300.0, "est.: ATF3 is a small turbofan for the Falcon 20, about 0.8 m casing; bearing housing taken as 0.3 m", "+-80 mm"),
    "ring_wall": Dim(3.0, EST, "+-1 mm"),
    "ring_len": Dim(70.0, EST, "+-25 mm"),
    "hub_od": Dim(140.0, EST, "+-40 mm"),
    "hub_wall": Dim(4.0, EST, "+-2 mm"),
    "hub_len": Dim(110.0, EST, "+-30 mm"),
    "strut_n": Dim(8, EST, "+-4", unit="count"),
    "strut_chord": Dim(40.0, EST, "unknown"),
    "strut_thk": Dim(7.0, EST, "unknown"),
    "oil_hole": Dim(3.0, EST, "unknown"),
}
shape = frame(d["ring_od"].value / 2, d["ring_wall"].value, d["ring_len"].value, d["hub_od"].value / 2, d["hub_wall"].value,
              d["hub_len"].value, int(d["strut_n"].value), d["strut_chord"].value, d["strut_thk"].value)
# oil feed holes through the hub wall
hole = (cq.Workplane("YZ").workplane(offset=d["hub_od"].value / 2 - d["hub_wall"].value - 1)
        .center(0, d["ring_len"].value / 2).circle(d["oil_hole"].value / 2).extrude(d["hub_wall"].value + 2))
for i in range(6):
    shape = shape.cut(hole.rotate((0, 0, 0), (0, 0, 1), 60.0 * i + 30))
part = Part(
    slug="honeywell-atf3-6-bearing-housing", name="Honeywell ATF3-6 bearing housing (envelope reconstruction)",
    catalog_id="honeywell-atf3-6-bearing-housing", material="not named (a nickel or steel alloy is likely)", process="LPBF", grade="D",
    grade_reason="the only public facts are the engine, the part type and the lead-time claim; size and shape are a plausible "
                 "ring, hub and strut housing.",
    sources=S, dims=d,
    plausible=["300 mm ring, 140 mm hub, 8 lens-section struts and every size", "oil feed holes"],
    pins_down=["a bearing housing for the ATF3-6 engine, FAA-certified AM in 2020"],
    still_guessed=["all dimensions", "alloy", "strut count and shape", "oil passages"],
    min_wall=d["ring_wall"].value, min_hole=d["oil_hole"].value, section_axis="y", view=(1, -1, 0.8),
    role="Bearing housing of the Honeywell ATF3-6 turbofan (Falcon 20 business jet); the first 3D-printed flight-critical "
         "engine component FAA-certified for Honeywell, with lead time cut from about two years to two weeks (S1).",
    method="No dimensions are public. A 300 mm outer ring, a 140 mm hub and eight struts are a typical bearing-housing "
           "architecture drawn at a plausible size (grade D).",
    section_suggestion="a 60 x 40 mm arc of the ring with one strut root at full size on the T3 plate",
    print_note="At 300 mm across the housing is far beyond FT-1 (best whole-part scale about 0.1x). Print a full-size "
               "sector: one strut with its hub and ring wall (3 mm walls, 7 mm strut) on the T3 plate.",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.2, angtol=0.3)
