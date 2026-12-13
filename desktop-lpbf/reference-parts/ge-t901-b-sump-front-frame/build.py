"""GE T901 B-sump front frame, LPBF (DMLM) in two pieces. D-grade envelope. Reconstruction for issue 430. Run with the CadQuery env: python build.py"""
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
    Source("S1", "Additive manufacturing and the U.S. Army's Improved Turbine Engine", "U.S. Army", "2021-07-16",
           "https://www.army.mil/article/248519/additive_manufacturing_and_the_u_s_armys_improved_turbine_engine",
           "US-gov public domain",
           "the T901's B-sump and front frame are printed by DMLM; the front frame is built in two pieces because it exceeds "
           "the build height of the qualified printer; no dimensions"),
]
d = {
    "frame_od": Dim(520.0, "est.: T901 (3,000 shp class) inlet frame, about half a meter across", "+-120 mm"),
    "ring_wall": Dim(3.0, EST, "+-1 mm"), "ring_len": Dim(130.0, EST, "+-50 mm"),
    "hub_od": Dim(190.0, EST, "+-60 mm"), "hub_wall": Dim(3.5, EST, "+-1 mm"),
    "strut_n": Dim(8, EST, "+-3", unit="count"), "strut_chord": Dim(70.0, EST, "unknown"), "strut_thk": Dim(14.0, EST, "unknown"),
    "split_gap": Dim(40.0, "layout only: the two pieces are shown 40 mm apart", "-"),
}
Lr = d["ring_len"].value
whole = frame(d["frame_od"].value / 2, d["ring_wall"].value, Lr, d["hub_od"].value / 2, d["hub_wall"].value, Lr,
              int(d["strut_n"].value), d["strut_chord"].value, d["strut_thk"].value)
front = whole.intersect(cq.Workplane("XY").box(1000, 1000, Lr / 2, centered=(True, True, False)))
rear = whole.intersect(cq.Workplane("XY").box(1000, 1000, Lr / 2, centered=(True, True, False)).translate((0, 0, Lr / 2)))
rear = rear.translate((0, 0, d["split_gap"].value))
shape = cq.Workplane("XY").add(cq.Compound.makeCompound([front.val(), rear.val()]))
part = Part(
    slug="ge-t901-b-sump-front-frame", name="GE T901 B-sump front frame (two-piece envelope)",
    catalog_id="ge-t901-b-sump-front-frame", material="not named", process="LPBF (DMLM)", grade="D",
    grade_reason="the Army article gives the process, that the part is built in two pieces for build-height reasons and "
                 "nothing else; frame size, hub and struts are plausible.",
    sources=S, dims=d,
    plausible=["520 mm outer ring, 190 mm hub, eight struts", "the axial split plane at mid length (the real joint is not public)"],
    pins_down=["built by DMLM in two pieces joined afterwards, because it is taller than the printer's z height"],
    still_guessed=["all dimensions, the alloy and the split location"],
    min_wall=d["ring_wall"].value, min_hole=None, section_axis="y", view=(1, -1, 0.8),
    role="Front frame and B-sump of the T901 (GE's engine for the Army's Black Hawk and Apache upgrade); the frame is built "
         "in two pieces because it exceeds the build height of the qualified printer (S1).",
    method="No dimensions are public. A 520 mm ring with a hub and eight lens-section struts is split at mid length into two "
           "pieces drawn 40 mm apart, as S1 says the real frame is built in two (grade D).",
    section_suggestion="a 60 mm sector of one strut with its hub and ring wall at full size on T3",
    print_note="At 520 mm across the frame is about 13x the D40 plate; a whole-part scale is about 0.07. Print a strut root "
               "with a hub and ring wall stub at full size on T3 (3 mm walls, 14 mm strut).",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.3, angtol=0.3)
