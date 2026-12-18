"""Sandia fractal-like light-trapping CSP receiver prototype, the 45 degree offset-tubes part (IN718, LPBF, 5 cm tall).
Reconstruction for issue 578 (grade C): Sandia's report (S1) states the 5 cm height and the 1 mm walls, and its photo
of the six first-generation parts shows five open tubes per part, tangent at the offset angle, with no base plate. The
tube diameter is scaled from that photo against the stated height and matches the 11.764 mm tube of the companion
modeling paper (S2). Only the 45 degree part is modeled. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Fractal-like materials design with optimized radiative properties for high-efficiency solar energy "
           "conversion (SAND2016-9526)", "Sandia National Laboratories", "2016-09",
           "https://doi.org/10.2172/1431480", "Sandia report approved for public release (OSTI 1431480); cited only",
           "first-generation meso-scale parts (flat plate; 0, 30 and 45 degree offset tubes; diamond tubes; offset "
           "rectangles) are all 5 cm tall, IN718 by powder bed fusion (pp. 28-29, Fig. 16 photo); the modeled pieces are "
           "hollow with 1 mm walls (p. 14); second-generation parts with manifolds, about 5 x 5 cm frontal area, 1 mm walls "
           "(pp. 31-33)"),
    Source("S2", "Coupled optical-thermal-fluid and structural analyses of novel light-trapping tubular panels for "
           "concentrating solar power receivers", "Sandia National Laboratories, Proc. SPIE 9559 (OSTI 1263966)", "2015",
           "https://www.osti.gov/biblio/1263966", "cited only",
           "light-trapping tube models: 1 mm wall, 11.764 mm OD, offsets of 0, 15, 30 and 45 degrees (Fig. 3)"),
    Source("S3", "Testing and optical modeling of novel concentrating solar receiver geometries to increase light trapping "
           "and effective solar absorptance", "Sandia National Laboratories, Proc. SPIE 9559", "2015",
           "https://doi.org/10.1117/12.2186647", "copyrighted, cited only",
           "IN718 receiver shapes made by LPBF (GPI Prototype & Manufacturing Services), each 5 cm tall; on-sun at about "
           "30 W/cm2 for up to 2 min; modeled absorptance 86 % to 92 %; its slides (OSTI 1296518) carry the same photo as "
           "S1 Fig. 16"),
    Source("S4", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)", "summary"),
]
d = {
    "height": Dim(50.0, "S1 (stated: the parts are all 5 cm tall)", "+-1"),
    "tube_od": Dim(11.76, "S2 (stated for the modeled light-trapping tubes: 11.764 mm); S1 Fig. 16 gives about 11.5 mm "
                          "(+-10 %), scaled from five tubes 173 px across against the 50 mm height with a 42 degree view "
                          "correction", "+-1"),
    "tube_wall": Dim(1.0, "S1 (stated: hollow with a wall thickness of 1 mm) and S2 (1 mm)", "+-0.2"),
    "offset": Dim(45.0, "S1 (the 45 degree offset-tubes part; S1 Fig. 16 widths match tangent tubes at 0, 30 and 45 "
                        "degrees: 0.88 and 0.785 of the 0 degree part against 0.89 and 0.77 predicted)", "0", unit="deg"),
    "count": Dim(5, "S1 Fig. 16 (five tubes per part, three in front and two behind)", "0", unit="count"),
    "overlap": Dim(0.3, "est.: adjacent tubes are tangent in S1; the model overlaps them 0.3 mm so they fuse along a strip "
                        "instead of a line", "+-0.3"),
}
H, OD, tw = d["height"].value, d["tube_od"].value, d["tube_wall"].value
a = math.radians(d["offset"].value)
cd = OD - d["overlap"].value  # center distance of neighbors
n = int(d["count"].value)
cents = [((i - (n - 1) / 2) * cd * math.cos(a), (i % 2) * cd * math.sin(a)) for i in range(n)]
body = cq.Workplane("XY").add(cq.Solid.makeCylinder(OD / 2, H, cq.Vector(*cents[0], 0)).fuse(
    *[cq.Solid.makeCylinder(OD / 2, H, cq.Vector(cx, cy, 0)) for cx, cy in cents[1:]]).clean())
for cx, cy in cents:
    body = body.cut(cq.Workplane().add(cq.Solid.makeCylinder(OD / 2 - tw, H + 2, cq.Vector(cx, cy, -1))))

part = Part(
    slug="sandia-fractal-csp-receiver-prototypes",
    name="Sandia fractal-like CSP receiver prototype, 45 degree offset tubes (IN718, LPBF, 5 cm tall)",
    catalog_id="sandia-fractal-csp-receiver-prototypes",
    material="IN718",
    process="LPBF (GPI Prototype & Manufacturing Services)",
    grade="C",
    grade_reason="S1 states the 5 cm height and the 1 mm walls; the tube count, the open ends, the missing base plate and "
                 "the tangent layout are read from S1's photo of the six parts, and the tube diameter is scaled from that "
                 "photo against the stated height, agreeing with the 11.764 mm tube S2 states for the same study's "
                 "models. No drawing of the printed parts is public.",
    sources=S,
    dims=d,
    plausible=["tubes open at both ends (the photo shows open tops; the bottoms are not visible)",
               "neighbors overlapped 0.3 mm so the solid fuses along a strip"],
    pins_down=["the six first-generation shapes, all 5 cm tall, IN718 by powder bed fusion (S1)",
               "1 mm walls (S1, S2) and 11.764 mm tubes in the companion models (S2)",
               "five tubes per offset-tubes part, three in front and two behind, tangent at the offset angle, no base "
               "plate (S1 Fig. 16)", "on-sun at about 30 W/cm2 for up to 2 min; modeled absorptance 86 % to 92 % (S3)"],
    still_guessed=["the bottom ends", "how much the tangent tubes fuse in the print"],
    min_wall=tw,
    min_hole=round(OD - 2 * tw, 2),
    section_axis="y",
    section_at=0.0,
    view=(0.7, -1.2, 0.8),
    role="Test article for a solar-tower receiver: offset tubes trap reflected sunlight, so the panel's effective "
         "absorptance rises from about 86 % to 92 % in Sandia's models; the printed IN718 parts were tested on sun (S1, S3).",
    method="""
1. S1 states that the first-generation parts are all 5 cm tall, printed in IN718, and that the meso-scale pieces have
   1 mm walls. Its photo of the six parts shows five open tubes per offset-tubes part, three in front and two behind,
   standing without a base plate.
2. In that photo five tubes span 173 px on the 0 degree part, so one tube is 34.6 px, and the tube silhouette is 132 px
   tall; correcting for the 42 degree view (from the rim ellipses) gives OD / height 0.22 to 0.24, so about 11.5 mm.
   S2's tube models use 11.764 mm, which is used here.
3. The widths of the 30 and 45 degree parts are 0.88 and 0.785 of the 0 degree part, as for five tangent tubes at those
   angles (0.89 and 0.77), so neighbors touch at the offset angle: centers 8.1 mm apart along the row and 8.1 mm deep.
""",
    section_suggestion="an 11 mm tall slice of all five tubes at full size on T3 (about 44 x 20 mm)",
    print_note="""
The part is 50 mm tall, too tall for FT-1 (11 mm on T3, 15 mm on D40), so print a full-size 11 mm slice of the five
tubes on T3 (44 x 20 mm), axes vertical. The 1 mm walls and the strip where neighbors fuse make it a thin-wall IN718 or
316L benchmark.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
