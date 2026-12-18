"""MT-LB armored personnel carrier fuel valve handle (a two-armed key with a square drive in a round hub), printed in
metal by laser powder bed fusion by the Finnish Defence Forces, examined and installed. Reconstruction for issue 575
from Picture 3(d) of Rautio and Valtonen (2022), a render of the handle's model. No dimension is published, so the
size is set by a typical square valve drive (grade D); the proportions are read from the picture.
Run with the CadQuery env: python build.py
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
           "Picture 3(d) 'Fuel valve handle' (a render of the part's model: shape and proportions); the five parts "
           "printed on an SLM280 Twin and an EOS M290 in maraging steel 18Ni(300) or stainless steel ('361L', read "
           "as 316L), examined and installed"),
    Source("S2", "Simulation analysis of additive manufacturing support for military maintenance during operations "
           "(J. Defense Modeling and Simulation, Rautio, Vehvilainen and Lehtonen)", "National Defence University "
           "(Finland), in SAGE's JDMS", "2026-08-27", "https://doi.org/10.1177/15485129261473305",
           "CC BY (publisher refused the runner, HTTP 403; read through the Edison excerpts in S3)",
           "the MT-LB fleet and its printable spares"),
    Source("S3", "Edison literature search: gap check for missing parts (edison/gap-check-missing-parts/)",
           "Edison Scientific", "2026-12-17", "../edison/gap-check-missing-parts/answer.md", "search summary",
           "pointer to S1 and S2"),
]
d = {
    "square": Dim(12.0, "est.: across-flats of the square drive, a common size for a hand-operated fuel cock stem; "
                        "S1 gives no size", "+-30 %",
                  note="sets the scale; the rest are fractions of it read from S1 Picture 3(d)"),
    "length": Dim(131.0, "S1 Picture 3(d): overall length about 10.9 times the square (1035 of 95 px)", "+-10 % "
                         "relative (+-33 % absolute)"),
    "hub_d": Dim(28.4, "S1 Picture 3(d): round hub about 2.37 times the square", "+-10 % relative"),
    "arm_w": Dim(21.0, "S1 Picture 3(d): arm width about 0.74 of the hub (the top faces' foreshortened heights)",
                 "+-15 % relative"),
    "thick": Dim(6.6, "S1 Picture 3(d): side face about 0.47 of the square once the about 30 deg elevation is "
                      "corrected", "+-25 % relative"),
    "pad": Dim(1.0, "S1 Picture 3(d): the arms' grip faces stand a little proud of the hub (est.)", "+-0.5 mm"),
    "end_r": Dim(4.0, "S1 Picture 3(d): rounded arm ends", "+-2 mm"),
}
v = lambda k: float(d[k].value)
L, hd, aw, t, sq = v("length"), v("hub_d"), v("arm_w"), v("thick"), v("square")

arms = cq.Workplane("XY").rect(L, aw).extrude(t)
arms = arms.edges("|Z").fillet(v("end_r"))
body = arms.union(cq.Workplane("XY").circle(hd / 2).extrude(t))
# raised grip pads on each arm, from just outside the hub to near the end
pad_len = L / 2 - hd / 2 - 3.0
for sx in (-1, 1):
    pad = (cq.Workplane("XY").center(sx * (hd / 2 + 1.5 + pad_len / 2), 0).rect(pad_len, aw - 2.0).extrude(v("pad"))
           .edges("|Z").fillet(v("end_r") - 1.0).translate((0, 0, t)))
    body = body.union(pad)
# fillets where the hub meets the arms
try:
    body = body.edges("|Z").fillet(1.0)
except Exception:
    pass
body = body.cut(cq.Workplane("XY").rect(sq, sq).extrude(t + v("pad") + 2).translate((0, 0, -1)))

part = Part(
    slug="fdf-mt-lb-fuel-valve-handle-lpbf",
    name="MT-LB armored personnel carrier fuel valve handle (square-drive key), LPBF printed by the Finnish Defence "
         "Forces",
    catalog_id="fdf-mt-lb-fuel-valve-handle-lpbf", material="Maraging 300",
    process="LPBF (SLM280 Twin or EOS M290)",
    grade="D",
    grade_reason="the shape is read from S1's Picture 3(d): a flat bar with rounded ends and raised grip faces, and a "
                 "round hub with a square drive hole. No dimension is published and the picture has no scale, so the "
                 "size is set by an assumed 12 mm square drive (+-30 %). S1 names two alloys for the five parts "
                 "without saying which part used which; maraging steel is assumed for the mass.",
    sources=S, dims=d,
    plausible=["the absolute size (the square drive)", "the pad height", "the fillet radii"],
    pins_down=["a two-armed key: a square drive hole in a round hub, two flat arms with rounded ends and slightly "
               "raised grip faces (S1 Picture 3(d))", "printed in metal by LPBF, examined and installed in an MT-LB "
               "(S1)"],
    still_guessed=["every dimension", "which alloy", "which valve it turns (S1 says only 'fuel valve')"],
    min_wall=(hd - sq * 1.414) / 2, min_hole=sq, section_axis="y", section_at=0.0, view=(0.5, -1.4, 1.0),
    role="Handle (key) for a fuel valve of the MT-LB armored personnel carrier, turned on the valve's square stem. "
         "One of five MT-LB spares the Finnish Defence Forces printed in metal, examined and installed in a 2018 "
         "feasibility study (S1).",
    method="""
1. S1 Picture 3(d) is a render of the handle's model: a flat bar about 10.9 times as long as its square drive hole,
   with a round hub about 2.4 times the square, arms about three quarters of the hub's width with rounded ends and
   slightly raised grip faces, and smooth fillets where the hub meets the arms.
2. No dimension is given anywhere, so the square is set at 12 mm across flats (est.), and the rest scale with it:
   131 mm long, 6.6 mm thick.
""",
    section_suggestion="the whole handle at about 0.8x on the T3 plate, or a full-size 104 x 47 x 8 mm piece (the hub "
                       "with its square drive and most of both arms)",
    print_note="""
At about 131 x 28 x 8 mm (an estimated size) the handle fits the T3 plate's 47 mm width and 11 mm height but not its
108 mm length; whole, it fits at about 0.8x, lying flat. At full size, a 104 mm piece centered on the hub keeps the
square drive and most of both arms. LPBF in maraging steel or 316L, so a 316L print on FT-1 matches the process.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.02, angtol=0.15)
