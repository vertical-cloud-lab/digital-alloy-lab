"""MT-LB armored personnel carrier "fastener" (an angle bracket with two counterbored bolt holes, an upright back wall
and a center rib), printed by the Finnish Defence Forces by laser powder bed fusion in a batch of 20 with no supports
(2 h preparation, 33 h printing, 2 h post-processing), then examined and installed. Reconstruction for issue 575 from
Picture 3(b) of Rautio and Valtonen (2022), the photo of the 20 printed fasteners on the build plate, scaled so the
model's volume equals the stated 20.6 cm3 per fastener. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Supporting military maintenance and repair with additive manufacturing (J. Military Studies 11(1): "
           "23-36, Rautio and Valtonen)", "National Defence University (Finland) and Aalto University, in the "
           "Journal of Military Studies", "2022", "https://doi.org/10.2478/jms-2022-0003",
           "CC BY-NC-ND 4.0 (not committed)",
           "Picture 3(b), '20 printed Fasteners' on the build plate (shape and proportions); 'The fastener has optimal "
           "size and dimensions for AM. It was possible to build 20 parts at the same time. The printing volume of all "
           "these spare parts was 20 x 20.6 cm3', no supports, 2 h + 33 h + 2 h; SLM280 Twin and EOS M290; maraging "
           "steel 18Ni(300) and stainless steel ('361L', read as 316L); parts examined and installed"),
    Source("S2", "Simulation analysis of additive manufacturing support for military maintenance during operations "
           "(J. Defense Modeling and Simulation, Rautio, Vehvilainen and Lehtonen)", "National Defence University "
           "(Finland), in SAGE's JDMS", "2026-08-27", "https://doi.org/10.1177/15485129261473305",
           "CC BY (publisher refused the runner, HTTP 403; read through the Edison excerpts in S3)",
           "the MT-LB fleet of a mechanized battalion (77 vehicles); 18.5 % of the spare parts catalog judged printable, "
           "300 metal and 30 plastic parts found suitable on closer inspection, 20 metal parts printed (1-67 h)"),
    Source("S3", "Edison literature search: gap check for missing parts (edison/gap-check-missing-parts/)",
           "Edison Scientific", "2026-12-17", "../edison/gap-check-missing-parts/answer.md", "search summary",
           "pointer to S1 and S2, and S2's text excerpts"),
]


def make(W):
    """The bracket at base width W (mm). Proportions are fractions of W read from S1 Picture 3(b)."""
    hb, depth, t, hw = 0.30 * W, 0.64 * W, 0.15 * W, 0.65 * W
    # base: a block with rounded front corners, back face at y = 0, front at y = -depth
    base = cq.Workplane("XY").box(W, depth, hb).translate((0, -depth / 2, hb / 2))
    base = base.edges("|Z and <Y").fillet(0.12 * W)
    try:
        base = base.faces(">Z").edges("<Y").fillet(0.06 * W)
    except Exception:
        pass
    # upright back wall with rounded top corners
    wall = cq.Workplane("XY").box(W, t, hb + hw).translate((0, -t / 2, (hb + hw) / 2))
    wall = wall.edges("|Y and >Z").fillet(0.16 * W)
    body = base.union(wall)
    # center rib: a sloped buttress from the wall down to the base top
    rib = (cq.Workplane("YZ").polyline([(-t + 0.5, hb - 0.5), (-t + 0.5, hb + 0.45 * hw), (-t - 0.08 * W, hb + 0.45 * hw),
                                         (-t - 0.33 * W, hb - 0.5)]).close().extrude(0.08 * W, both=True))
    body = body.union(rib)
    # two counterbored bolt holes through the base
    yh = -t - 0.55 * (depth - t)
    for sx in (-1, 1):
        body = body.cut(cq.Workplane("XY").center(sx * 0.28 * W, yh).circle(0.085 * W).extrude(hb + 2)
                        .translate((0, 0, -1)))
        body = body.cut(cq.Workplane("XY").center(sx * 0.28 * W, yh).circle(0.12 * W).extrude(0.05 * W + 1)
                        .translate((0, 0, hb - 0.05 * W)))
        # two small holes through the wall near its top corners
        body = body.cut(cq.Workplane("XZ").center(sx * 0.305 * W, hb + 0.6 * hw).circle(0.0325 * W).extrude(t + 2,
                        both=True))
    return body


V_STATED = 20600.0  # mm3, S1
W0 = 40.0
W = W0 * (V_STATED / make(W0).val().Volume()) ** (1 / 3)
body = make(W)

d = {
    "volume": Dim(20.6, "S1 'The printing volume of all these spare parts was 20 x 20.6 cm3' (stated, per fastener)",
                  "+-0.1 cm3 (stated); the model is scaled to it", unit="cm3"),
    "W": Dim(round(W, 2), "set so the model's volume is the stated 20.6 cm3 (S1), with the proportions below from S1 "
                          "Picture 3(b)", "+-12 % (from the proportions' uncertainty)",
             note="base and wall width; every other dimension is a fraction of it"),
    "base_h": Dim(round(0.30 * W, 2), "S1 Picture 3(b): base block about 0.30 of the width tall (front face, "
                                      "corrected for the camera's about 35 deg elevation)", "+-20 %"),
    "depth": Dim(round(0.64 * W, 2), "S1 Picture 3(b): base about 0.64 of the width deep, wall included (top face "
                                     "corrected for the elevation)", "+-20 %"),
    "wall_t": Dim(round(0.15 * W, 2), "S1 Picture 3(b): back wall about 0.15 of the width thick (its top face)",
                  "+-30 %"),
    "wall_h": Dim(round(0.65 * W, 2), "S1 Picture 3(b): wall about 0.65 of the width above the base", "+-15 %"),
    "bolt_hole": Dim(round(0.17 * W, 2), "S1 Picture 3(b): through hole about 0.17 of the width (about M6 "
                                         "clearance)", "+-20 %"),
    "cbore": Dim(round(0.24 * W, 2), "S1 Picture 3(b): counterbore about 0.24 of the width, shallow", "+-20 %"),
    "hole_pitch": Dim(round(0.56 * W, 2), "S1 Picture 3(b): bolt holes about 0.56 of the width apart", "+-10 %"),
    "wall_hole": Dim(round(0.065 * W, 2), "S1 Picture 3(b): two small holes near the wall's top corners", "+-30 %"),
    "rib_w": Dim(round(0.16 * W, 2), "S1 Picture 3(b): center rib about 0.16 of the width, reaching about half the "
                                     "wall's height", "+-30 %"),
}

part = Part(
    slug="fdf-mt-lb-fastener-lpbf",
    name="MT-LB armored personnel carrier fastener (angle bracket), LPBF printed in a batch of 20 by the Finnish "
         "Defence Forces",
    catalog_id="fdf-mt-lb-fastener-lpbf", material="Maraging 300",
    process="LPBF (SLM280 Twin or EOS M290), 20 per build, no supports",
    grade="C",
    grade_reason="shape read from the photo of the 20 printed fasteners on the build plate (S1 Picture 3(b)) and "
                 "sized so the model's volume equals the stated 20.6 cm3 per fastener (S1). The photo is oblique, so "
                 "the proportions carry +-15-30 %. S1 names two alloys for the five parts, maraging steel 18Ni(300) "
                 "and 316L, without saying which part used which; maraging steel is assumed for the mass.",
    sources=S, dims=d,
    plausible=["the rib's exact slope", "the hole positions in depth", "fillet radii", "the hidden back face (plain)"],
    pins_down=["an angle bracket: a thick base with two counterbored holes, an upright wall with two small holes near "
               "its rounded top corners and a center rib (S1 Picture 3(b))", "20.6 cm3 each, 20 per build, no "
               "supports, 2 h + 33 h + 2 h (S1)", "examined and installed on an MT-LB (S1)"],
    still_guessed=["which alloy", "the bolt size (about M6 from the scaled hole)", "where on the MT-LB it goes and "
                   "what it fastens (S1 does not say)"],
    min_wall=0.15 * W, min_hole=0.065 * W, section_axis="x", section_at=0.28 * W, view=(1.0, -1.5, 0.9),
    role="A bracket ('fastener' in S1) from the MT-LB armored personnel carrier's spare parts catalog, one of five "
         "spares the Finnish Defence Forces printed in metal, examined and installed in a 2018 feasibility study; "
         "chosen with the vehicle's mechanics, and the one part printed as a batch (20 in one build, no supports) to "
         "measure print time for maintenance simulations (S1, S2).",
    method="""
1. S1 Picture 3(b) shows the 20 fasteners standing on the build plate after printing: a thick base with two
   counterbored holes, an upright back wall with rounded top corners and two small holes, and a center rib from the
   base to about half the wall's height. The front row is seen at about 35 deg from above; heights and depths are
   corrected for that.
2. Every dimension is a fraction of the width W, and W is set so the model's volume is the stated 20.6 cm3 (S1). The
   result, about 43 mm wide, makes the bolt holes about M6 clearance, a plausible check.
""",
    section_suggestion="the back 11 mm of the bracket lying on its back (the wall with its two holes and the root of "
                       "the rib, about 43 x 40 x 11 mm), full size on the T3 plate",
    print_note="""
At about 43 x 28 x 41 mm the bracket does not fit FT-1 whole at full size (both build heights are under its
smallest side); whole, it fits at about 0.55x on the D40 plate lying on its back. At full size, the back 11 mm (the
wall with its two holes and the root of the rib, lying on its back) fits the T3 plate. The real part was LPBF in
maraging steel or 316L; 316L on FT-1 is the closer match.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.02, angtol=0.15)
