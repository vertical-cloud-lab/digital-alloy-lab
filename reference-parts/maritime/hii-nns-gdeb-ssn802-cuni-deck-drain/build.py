"""Copper-nickel deck drain assembly for the Virginia-class submarine Oklahoma (SSN 802), printed by Newport News
Shipbuilding (2023), machined by AMMCON, installed 2025. Grade C: proportions read from HII's two photos (the
as-printed part on its plate, and the finished part held at chest height), scaled from an adult head height.
Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "HII Partners to Advance Additive Manufacturing on a Virginia-Class Submarine", "HII", "2023-09-25",
           "https://hii.com/news/hii-additive-manufacturing-virginia-class-submarine-newport-news-shipbuilding-2023/",
           "copyrighted, cited only",
           "photo 1 (DCS_23_263_38): the as-printed drain on its build plate with witness bars; photo 2 (DCS_23_280_25): the "
           "finished drain held by two people in front of a 3D Systems DMP Flex 350 (used for the scale and the process)"),
    Source("S2", "One Small Part for the Virginia-Class Submarine Program, One Giant Leap for Additive Manufacturing",
           "Newport News Shipbuilding (NNS TO GO)", "2025-09-17",
           "https://www.nnstogo.com/articles/one-small-part-for-the-virginia-class-submarine-program-one-giant-leap-for-additive-manufacturing/",
           "copyrighted, cited only", "installation on a new-construction submarine; approval steps with NAVSEA"),
    Source("S3", "Navy Expands 3D Printing to Frontline Fleet Operations in 2025", "NSWC Carderock / NAVSEA via DVIDS",
           "2026-01-21", "https://www.dvidshub.net/news/556479/navy-expands-3d-printing-frontline-fleet-operations-2025",
           "US-gov public domain", "Navy's 2025 review calls the installation a 'giant leap'"),
]
# Scale: in photo 2 an adult head (chin to crown, about 230 mm) spans about 130 px, so about 1.77 mm/px at the
# part's distance (+-20 %). The finished drain is about 100 px tall and 62 px wide at its widest.
d = {
    "height": Dim(177.0, "S1 photo 2, scaled (100 px at 1.77 mm/px)", "+-35 mm"),
    "cone_top_d": Dim(110.0, "S1 photo 2, scaled (62 px)", "+-22 mm"),
    "cone_h": Dim(85.0, "S1 photos 1 and 2: the funnel is about half the height", "+-20 mm"),
    "outlet_od": Dim(48.3, "est.: NPS 1-1/2 drain line (ASME B36.10 OD 48.3 mm); S1 photo 1 shows the outlet about 0.45 of the funnel top", "+-10 mm"),
    "outlet_len": Dim(22.0, "S1 photo 1: short outlet stub below the funnel", "+-10 mm"),
    "outlet_angle": Dim(25.0, "S1 photo 1: the outlet leaves the funnel at an angle", "+-10", unit="deg"),
    "lip_od": Dim(122.0, "S1 photo 1: the circular lip is a little wider than the funnel top", "+-25 mm"),
    "lip_t": Dim(8.0, "est.: seating lip for the deck fitting", "+-3 mm"),
    "lip_tilt": Dim(18.0, "S1 photo 1: the lip and cup are tilted against the funnel axis", "+-8", unit="deg"),
    "cup_od": Dim(85.0, "S1 photo 2, scaled (48 px)", "+-17 mm"),
    "cup_h": Dim(52.0, "S1 photo 2, scaled (about 30 px above the lip)", "+-12 mm"),
    "wall": Dim(4.0, "est.: cast CuNi drain wall replaced by the print (S1)", "+-1.5 mm"),
    "spoke_w": Dim(9.0, "S1 photos: four-spoke cross strainer at the cup mouth", "+-3 mm"),
    "post_d": Dim(14.0, "S1 photo 1: central post on the cross", "+-4 mm"),
    "post_h": Dim(28.0, "S1 photo 1: post stands about a third of the cup height above the cross", "+-8 mm"),
}
v = lambda k: float(d[k].value)
W = v("wall")
# funnel: cone from the lip plane (z = 0) down to the outlet, hollow
funnel = (cq.Workplane("XY").circle(v("cone_top_d") / 2).workplane(offset=-v("cone_h"))
          .circle(v("outlet_od") / 2).loft())
funnel_in = (cq.Workplane("XY").workplane(offset=1).circle(v("cone_top_d") / 2 - W).workplane(offset=-v("cone_h") - 1)
             .circle(v("outlet_od") / 2 - W).loft())
# angled outlet stub at the bottom of the funnel
a = math.radians(v("outlet_angle"))
base = cq.Vector(0, 0, -v("cone_h") + 2)
dirn = cq.Vector(math.sin(a), 0, -math.cos(a))
stub = cq.Workplane("XY").add(cq.Solid.makeCylinder(v("outlet_od") / 2, v("outlet_len") + 2, base, dirn))
stub_in = cq.Workplane("XY").add(cq.Solid.makeCylinder(v("outlet_od") / 2 - W, v("outlet_len") + 6, base + dirn * -2, dirn))
body = funnel.union(stub)
# tilted lip and cup on top (tilted about the Y axis)
t = v("lip_tilt")
lip = cq.Workplane("XY").circle(v("lip_od") / 2).extrude(v("lip_t")).rotate((0, 0, 0), (0, 1, 0), t)
cup = cq.Workplane("XY").circle(v("cup_od") / 2).extrude(v("cup_h")).rotate((0, 0, 0), (0, 1, 0), t)
cup_in = cq.Workplane("XY").workplane(offset=-30).circle(v("cup_od") / 2 - W).extrude(v("cup_h") + 30 - W * 0.0).rotate((0, 0, 0), (0, 1, 0), t)
body = body.union(lip).union(cup)
body = body.cut(funnel_in).cut(stub_in).cut(cup_in)
# cross strainer and post at the cup mouth (in the cup's tilted frame)
ztop = v("cup_h") - W
cross = (cq.Workplane("XY").workplane(offset=ztop).rect(v("cup_od") - W, v("spoke_w")).extrude(W)
         .union(cq.Workplane("XY").workplane(offset=ztop).rect(v("spoke_w"), v("cup_od") - W).extrude(W))
         .union(cq.Workplane("XY").workplane(offset=ztop).circle(v("post_d") / 2).extrude(W + v("post_h"))))
cross = cross.rotate((0, 0, 0), (0, 1, 0), t)
SHAPE = body.union(cross)

part = Part(
    slug="hii-nns-gdeb-ssn802-cuni-deck-drain", sources=S, dims=d,
    name="Copper-nickel deck drain assembly, Virginia-class submarine Oklahoma (SSN 802), Newport News Shipbuilding",
    catalog_id="hii-nns-gdeb-ssn802-cuni-deck-drain",
    material="CuNi 70/30 (C71500)",
    process="LPBF (3D Systems DMP Flex 350, from S1 photo 2), machined by AMMCON",
    grade="C",
    grade_reason="overall height and widths scaled from HII's photo of the finished part held at chest height (head-height "
                 "reference, +-20 %); the shape (funnel, angled outlet, tilted lip, cup with a cross strainer and post) is read "
                 "from the as-printed photo.",
    plausible=["4 mm walls", "NPS 1-1/2 outlet", "the cup's inside depth and the joint between cup and funnel",
               "CuNi 70/30 as the stand-in grade (the sources say copper-nickel only)"],
    pins_down=["copper-nickel deck drain assembly replacing a CuNi casting, for SSN 802, printed 2023, installed by 2025 (S1, S2)",
               "funnel with an angled outlet, a tilted lip, a cup with a four-spoke cross and a central post (S1 photos)",
               "printed on a 3D Systems DMP Flex 350 laser powder bed machine (machine visible in S1 photo 2)"],
    still_guessed=["every dimension to +-20 %", "wall thicknesses", "how the drain mounts in the deck"],
    min_wall=4.0, min_hole=40.3,
    section_axis="y", section_at=0.0, view=(1.0, -1.2, 0.7),
    role="Deck drain on a Virginia-class submarine (non-nuclear deck drainage): collects water from a deck into the drain line; "
         "Newport News Shipbuilding's first metal printed part on a submarine (S1, S2).",
    method="Two HII photos (S1). Photo 2 shows the finished part held at chest height; with an adult head (chin to crown, about "
           "230 mm) spanning about 130 px, the scale is about 1.77 mm/px, giving a height of about 177 mm (100 px), a funnel "
           "about 110 mm across (62 px) and a cup about 85 mm across and 52 mm tall. Photo 1 (as printed, on the plate with five "
           "witness bars) gives the arrangement: a funnel narrowing to an angled outlet stub, a circular lip tilted about 18 deg to "
           "the funnel axis, and a cylindrical cup on the lip with a four-spoke cross strainer and a short central post. The "
           "machine behind the group in photo 2 is labeled DMP Flex 350 (3D Systems' laser powder bed machine).",
    section_suggestion="the cup with its cross strainer and post, cut 11 mm below the mouth, fits the D40 plate only at 0.4x; at full size, a 108 x 47 x 11 mm slab through the lip and the funnel wall fits T3",
    print_note="The whole drain (about 120 x 120 x 180 mm) is far larger than FT-1's beds: about 0.09x fits T3 lying down (0.13x on D40). The "
               "useful full-size piece is a T3 slab (108 x 47 x 11 mm) through the tilted lip and the 4 mm funnel wall, which tests "
               "a copper-nickel thin wall and an inclined lip; for AlSi10Mg first, print the cup's top 11 mm with the cross and "
               "post at about 0.29x on the D40 plate (the 120 mm lip sets the scale).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
