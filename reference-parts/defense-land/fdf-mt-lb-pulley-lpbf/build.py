"""MT-LB armored personnel carrier pulley (a single-groove pulley with a dished face and a long hub tube), printed in
metal by laser powder bed fusion by the Finnish Defence Forces, examined and installed. Reconstruction for issue 575
from Picture 3(e) of Rautio and Valtonen (2022), a render of the pulley's model. No dimension is published and the
picture has no scale, so the size is a typical small belt or cable pulley's (grade D); the proportions are read from
the picture. Run with the CadQuery env: python build.py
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
           "Picture 3(e) 'Pulley' (a render of the part's model: shape and proportions); the five parts printed on "
           "an SLM280 Twin and an EOS M290 in maraging steel 18Ni(300) or stainless steel ('361L', read as 316L), "
           "examined and installed"),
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
    "od": Dim(100.0, "est.: outside diameter of a small belt or cable pulley; S1 gives no size and does not say what "
                     "the pulley drives", "+-35 %",
              note="sets the scale; the rest are fractions of it read from S1 Picture 3(e)"),
    "rim_w": Dim(35.0, "S1 Picture 3(e): rim about 0.35 of the diameter wide, once the about 43 deg view angle is "
                       "undone", "+-25 % relative"),
    "dish_d": Dim(63.0, "S1 Picture 3(e): the front face is an annulus out to the rim, dished inside about 0.63 of the "
                        "diameter", "+-10 % relative"),
    "dish_depth": Dim(14.0, "S1 Picture 3(e): the web sits well back from the front face (est. 0.4 of the rim "
                            "width)", "+-40 %"),
    "web_t": Dim(9.0, "est.: web thickness behind the dish", "+-40 %"),
    "groove_w": Dim(12.0, "S1 Picture 3(e): one groove around the rim, a little behind its middle", "+-30 %"),
    "groove_depth": Dim(7.0, "est.: V-groove depth for a small belt or rope", "+-40 %"),
    "hub_od": Dim(30.0, "S1 Picture 3(e): hub tube about 0.30 of the diameter", "+-15 % relative"),
    "bore": Dim(18.0, "S1 Picture 3(e): bore about 0.6 of the hub tube", "+-15 % relative"),
    "hub_out": Dim(33.0, "S1 Picture 3(e): the hub tube stands about 0.33 of the diameter proud of the front face",
                   "+-30 % relative"),
}
v = lambda k: float(d[k].value)
R, W = v("od") / 2, v("rim_w")
rd = v("dish_d") / 2
zg = 0.42 * W  # groove center height from the back face (behind the middle, S1 Picture 3(e))
gw, gd = v("groove_w"), v("groove_depth")
# revolved profile (r, z): back face at z = 0, front face at z = W, hub tube to z = W + hub_out
prof = [(v("bore") / 2, 0), (R, 0), (R, zg - gw / 2), (R - gd, zg - 1.0), (R - gd, zg + 1.0), (R, zg + gw / 2),
        (R, W), (rd, W), (rd, W - v("dish_depth")), (v("hub_od") / 2, W - v("dish_depth")),
        (v("hub_od") / 2, W + v("hub_out")), (v("bore") / 2, W + v("hub_out"))]
body = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
# the back is dished too (est.), leaving the web web_t thick
web_back = W - v("dish_depth") - v("web_t")
if web_back > 2.0:
    body = body.cut(cq.Workplane("XY").circle(rd).circle(v("hub_od") / 2).extrude(web_back))

part = Part(
    slug="fdf-mt-lb-pulley-lpbf",
    name="MT-LB armored personnel carrier pulley (single groove, dished, long hub), LPBF printed by the Finnish "
         "Defence Forces",
    catalog_id="fdf-mt-lb-pulley-lpbf", material="Maraging 300",
    process="LPBF (SLM280 Twin or EOS M290)",
    grade="D",
    grade_reason="the shape is read from S1's Picture 3(e): a pulley with one groove around its rim, a dished front "
                 "face and a hub tube standing proud of it. No dimension is published, the picture has no scale and "
                 "S1 does not say what the pulley drives, so the size is a typical small pulley's (100 mm, +-35 %). "
                 "The back face is hidden; it is drawn dished like the front. S1 names two alloys for the five parts "
                 "without saying which part used which; maraging steel is assumed for the mass.",
    sources=S, dims=d,
    plausible=["the absolute size", "the groove's profile (a V with a flat bottom)", "the dished back",
               "no keyway or set-screw hole (none shows in the picture)"],
    pins_down=["a single-groove pulley: wide rim, dished front face, hub tube proud of the face (S1 Picture 3(e))",
               "printed in metal by LPBF, examined and installed in an MT-LB (S1)"],
    still_guessed=["every dimension", "which alloy", "what it drives (belt or cable) and where it sits"],
    min_wall=(v("hub_od") - v("bore")) / 2, min_hole=v("bore"), section_axis="y", view=(1.0, -1.2, 0.9),
    role="A pulley from the MT-LB armored personnel carrier's spare parts catalog (S1 does not say what it drives). "
         "One of five MT-LB spares the Finnish Defence Forces printed in metal, examined and installed in a 2018 "
         "feasibility study (S1).",
    method="""
1. S1 Picture 3(e) is a render of the pulley's model seen at about 43 deg to its axis: a wide rim with one groove a
   little behind its middle, a front face that is an annulus out to the rim and dished inside, and a hub tube that
   stands about a third of the diameter proud of the face.
2. No dimension is given anywhere, so the outside diameter is set at 100 mm (est.); the rest are fractions of it read
   from the picture once the view angle is undone. The hidden back is drawn dished like the front, leaving a 9 mm
   web.
""",
    section_suggestion="the whole pulley at about 0.22x standing on the D40 plate, or a full-size 11 mm slice just "
                       "off the axis (about 98 x 46 mm: the whole rim and the root of the hub tube) on the T3 plate",
    print_note="""
At about 100 mm across and 68 mm long (an estimated size) the pulley fits FT-1 whole only at about 0.22x, standing on
the D40 plate (its length sets the limit). At full size, an 11 mm slice just off the axis (y 9.6 to 20.4 mm, clear of
the 18 mm bore so the piece stays in one) and cut to the back 46 mm lies flat on the T3 plate as a 98 x 46 mm piece:
the groove profile, the dish, the web and the hub tube's wall in section. LPBF in maraging steel or 316L, so a 316L
print on FT-1 matches the process.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.02, angtol=0.15)
