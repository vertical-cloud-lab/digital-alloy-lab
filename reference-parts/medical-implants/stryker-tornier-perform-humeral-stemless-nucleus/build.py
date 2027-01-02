"""Stryker (Tornier) Perform Humeral System - Stemless: the size 1 four-fin nucleus (additively manufactured titanium,
FDA 510(k) K220418).
Reconstruction for issue 579 (grade D): S1 states that the system has new titanium nucleus components, additively
manufactured with a four-fin design, used with a humeral head coupler and modular heads (cleared in K201315); GUDID lists
four sizes of the US Anatomic Nucleus (S2). No dimensions are published, so the size 1 nucleus is modeled with typical
sizes: a tapered central core with a female socket for the head coupler, and four radial fins that taper from about
28 mm across at the cut to the core at the tip, each with one round window. The alloy is taken as Ti-6Al-4V (S1 says
titanium). No lattice is solved: no porous structure is described.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "new titanium nucleus components, additively manufactured with a four-fin design; used with a humeral head "
          "coupler and modular heads; cementless; tests (fatigue, displacement FEA, static nucleus, taper)",
    "S2": "GUDID DWM001A-DWM004A: US Anatomic Nucleus, four sizes (no dimensions)",
})
d = {
    "fin_n": Dim(4, "S1 (stated: four-fin design)", "exact", unit="count"),
    "fin_span": Dim(28.0, "est.: fin span at the humeral cut for size 1", "+-5"),
    "depth": Dim(18.0, "est.: depth below the cut", "+-5"),
    "fin_tip_r": Dim(6.5, "est.: radius the fins taper to at the nucleus' tip", "+-1.5"),
    "fin_t": Dim(1.8, "est.: fin thickness", "+-0.5"),
    "fin_window_d": Dim(2.8, "est.: one round window in each fin for bone through-growth (at least 1.5 mm of metal "
                                 "all round it)", "+-1"),
    "core_top_d": Dim(12.0, "est.: core diameter at the cut", "+-2"),
    "core_tip_d": Dim(8.0, "est.: core diameter at the tip", "+-2"),
    "socket_d": Dim(7.5, "est.: mouth of the female socket for the head coupler (S1)", "+-1.5"),
    "socket_depth": Dim(9.0, "est.", "+-2"),
}
D = {k: float(v.value) for k, v in d.items()}
H, Rf = D["depth"], D["fin_span"] / 2
# z = 0 is the humeral cut (the nucleus sits flush), the nucleus goes down (-z)
core = medlib.wp(cq.Solid.makeCone(D["core_top_d"] / 2, D["core_tip_d"] / 2, H - 1.5, cq.Vector(0, 0, 0),
                                   cq.Vector(0, 0, -1)))
tip = medlib.wp(cq.Solid.makeCone(D["core_tip_d"] / 2, D["core_tip_d"] / 2 - 1.5, 1.51, cq.Vector(0, 0, -H + 1.5),
                                  cq.Vector(0, 0, -1)))
body = core.union(tip)
# each fin: a quadrilateral in a radial plane, full span at the cut, tapering to the core near the tip, with a sloped
# lower edge so it cuts into the cancellous bone progressively
fin_pts = [(D["core_top_d"] / 2 - 0.8, 0.0), (Rf, 0.0), (Rf - 2.0, -4.0), (D["fin_tip_r"], -H + 2.0),
           (D["core_tip_d"] / 2 - 0.8, -H + 2.0)]
win_x, win_z = 8.5, -4.0  # est.: leaves at least 1.5 mm of fin all round the window
for k in range(int(D["fin_n"])):
    fin = cq.Workplane("XZ").polyline(fin_pts).close().extrude(D["fin_t"] / 2, both=True)
    fin = fin.cut(cq.Workplane("XZ").center(win_x, win_z).circle(D["fin_window_d"] / 2).extrude(D["fin_t"], both=True))
    body = body.union(fin.rotate((0, 0, 0), (0, 0, 1), 360.0 * k / D["fin_n"]))
r_bot = D["socket_d"] / 2 - D["socket_depth"] * math.tan(math.radians(3.0))
body = body.cut(medlib.wp(cq.Solid.makeCone(r_bot, D["socket_d"] / 2, D["socket_depth"] + 0.01,
                                            cq.Vector(0, 0, -D["socket_depth"]), cq.Vector(0, 0, 1))))
# metal around the socket: the core's radius at the socket's bottom minus the socket's radius there
core_r_at = D["core_top_d"] / 2 - (D["core_top_d"] - D["core_tip_d"]) / 2 * D["socket_depth"] / (H - 1.5)
assert core_r_at - r_bot >= 1.5, core_r_at - r_bot
part = Part(
    slug=SLUG,
    name="Stryker Tornier Perform Humeral System - Stemless, size 1 four-fin nucleus (AM titanium, K220418)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (S1; process not named)", grade="D",
    grade_reason="S1 gives the four-fin design and S2 four sizes, but no dimensions are published; sizes are typical of "
                 "stemless humeral anchors",
    sources=S, dims=d,
    plausible=["a 28 mm fin span and 18 mm depth", "a tapered 12 to 8 mm core with a female socket for the head "
               "coupler", "fins with a sloped lower edge and one round window each", "the alloy is taken as Ti-6Al-4V "
               "(S1 says titanium)"],
    pins_down=["four fins (S1)", "additively manufactured titanium nucleus (S1)", "four sizes (S2)", "used with a head "
               "coupler and modular heads, cementless (S1)"],
    still_guessed=["every dimension", "fin shape and windows", "the coupler interface", "any porous surface (not "
                   "described)"],
    min_wall=1.8, min_hole=2.8, section_axis="x",
    method="A tapered core cone with a short chamfered tip; four fins as polygons in radial planes, each with a round "
           "window, fused to the core; a 3 deg female socket bored from the top (plain CadQuery). The build checks 1.5 mm "
           "of metal around the socket.",
    print_note="{fit} At full size, trim the tip and print it cut face down, so the fins grow straight up as thin walls.",
    section_suggestion="the nucleus trimmed to the top 14.5 mm (28 mm across) fits D40 at full size",
    role="The humeral anchor of a stemless anatomic total shoulder: impacted into the metaphysis flush with the humeral "
         "cut, its four fins resist rotation, and it holds the head coupler that carries the humeral head.",
    view=(1, -1, 0.6),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
