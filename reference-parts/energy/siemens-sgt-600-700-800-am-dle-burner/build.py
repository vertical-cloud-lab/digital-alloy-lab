"""Siemens Energy third-generation DLE burner for SGT-600/700/800, made in one piece by AM (first one in an SGT-700 at
E.ON Philippsthal in 2017). Reconstruction for issue 578 (grade D): the published facts are the consolidation (13
machined parts, 18 welds, external pilot-gas line replaced by one part), the savings and the field hours; no geometry or
size of the AM burner is published. This models the front (premix) section as the single AM part. Run through the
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
    Source("S1", "Additive manufacture and the gas turbine combustor: challenges and opportunities to enable "
           "low-carbon fuel flexibility (Runyon et al.)", "conference paper, 2021 (as cited in the Edison answer; "
           "pp. 6-9)", "2021", "", "copyrighted, cited only",
           "third-generation burner: 13 machined parts, 18 welds and an external pilot-gas feed line replaced by one AM "
           "part; 75% shorter lead time, 20% lower weight; first AM SGT-700 burner at E.ON Philippsthal in 2017, "
           "more than 8,000 h; SGT-800 AM burners at Goeteborg Energi's Rya CHP from December 2019"),
    Source("S2", "Industrialization and current field experience of additively manufactured gas turbine components "
           "(Navrotsky, Piegert, Andersson)", "Siemens, ASME Turbo Expo paper (as cited in the Edison answer; pp. 2-4)",
           "2018", "", "copyrighted, cited only",
           "burner-tip repair: DLE burners about 720 mm tall, the reason the SLM machine was customized"),
    Source("S3", "Gas turbines performance improvement enabled by additively manufactured components (Navrotsky et "
           "al.)", "Siemens Energy, E3S Web of Conferences 663, 01011 (IGTC 2025)", "2025",
           "https://doi.org/10.1051/e3sconf/202566301011", "CC BY 4.0",
           "AM burners run on fuel with up to 75 vol% hydrogen (pp. 1-2, as cited in the Edison answer)"),
]
d = {
    "total_height": Dim(720.0, "S2 pp. 2-4: DLE burner about 720 mm tall (whole burner, not the AM part)", "+-10 %"),
    "am_length": Dim(272.0, "est.: front premix section only, about 0.38 of the 720 mm burner; the rest is the "
                            "gas and air feed stem", "+-40 %"),
    "head_od": Dim(170.0, "est.: SGT-700/800 class burner head", "+-30 %"),
    "premix_od": Dim(104.0, "est.", "+-30 %"),
    "premix_wall": Dim(6.0, "est.", "+-50 %"),
    "vanes": Dim(12, "est.: swirler vane count not published", "+-4", unit="count"),
    "vane_t": Dim(5.0, "est.", "+-40 %"),
    "vane_angle": Dim(40.0, "plausible: tangential entry, from radial", "+-10", unit="deg"),
    "vane_h": Dim(50.0, "est.", "+-30 %"),
    "fuel_bore": Dim(3.2, "plausible: bore inside each vane", "unknown"),
    "fuel_hole": Dim(1.0, "plausible: gas injection hole", "unknown"),
    "lance_od": Dim(28.0, "est.: pilot-gas lance now inside the part (S1: external pilot line removed)", "+-40 %"),
    "lance_bore": Dim(16.0, "plausible", "unknown"),
}
V = cq.Vector
R = d["head_od"].value / 2
Hv = d["vane_h"].value
tp = 14.0
t_f = 8.0
Rt = d["premix_od"].value / 2
Rti = Rt - d["premix_wall"].value
L = d["am_length"].value


def ring(r1, r2, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).circle(r2).circle(r1).extrude(z1 - z0)


body = cq.Workplane("XY").circle(R).extrude(tp)                       # back plate
body = body.union(ring(Rti, R, tp + Hv, tp + Hv + t_f))                  # front plate
body = body.union(ring(Rti, Rt, tp + Hv + t_f - 0.5, L))                 # premix tube
body = body.union(cq.Workplane("XY").circle(d["lance_od"].value / 2).extrude(130.0))   # pilot lance

N = int(d["vanes"].value)
beta = d["vane_angle"].value
rc = 68.0
vane = cq.Solid.makeBox(28.0, d["vane_t"].value, Hv + 1.0, V(rc - 14.0, -d["vane_t"].value / 2, tp - 0.5))
vane = vane.rotate(V(rc, 0, 0), V(rc, 0, 1), beta)
vs = [vane.rotate(V(0, 0, 0), V(0, 0, 1), 360.0 * k / N + 15.0) for k in range(N)]
body = body.union(cq.Workplane().add(vs))

tools = [cq.Solid.makeCylinder(d["lance_bore"].value / 2, L + 10, V(0, 0, -1))]
ring_gallery = ring(rc - 3.0, rc + 3.0, 4.0, 10.0).val()
tools.append(ring_gallery)
tools.append(cq.Solid.makeCylinder(3.0, 8.0, V(rc, 0, -1.0)))      # gas inlet into the gallery
nb = math.radians(beta)
for k in range(N):
    a = math.radians(360.0 * k / N + 15.0)
    cx, cy = rc * math.cos(a), rc * math.sin(a)
    tools.append(cq.Solid.makeCylinder(d["fuel_bore"].value / 2, Hv - 4.0, V(cx, cy, 8.0)))
    nx, ny = -math.sin(a + nb), math.cos(a + nb)       # vane normal
    for z in (tp + 14.0, tp + 30.0):
        tools.append(cq.Solid.makeCylinder(d["fuel_hole"].value / 2, d["vane_t"].value + 1.0,
                                           V(cx - nx * 3.0, cy - ny * 3.0, z), V(nx, ny, 0)))
for tl in tools:                      # one cut at a time: a single compound cut left the gallery closed
    body = body.cut(cq.Workplane().add(tl))

part = Part(
    slug="siemens-sgt-600-700-800-am-dle-burner",
    name="Siemens SGT-600/700/800 third-generation DLE burner, one-piece AM (premix section)",
    catalog_id="siemens-sgt-600-700-800-am-dle-burner",
    material="Ni-based (alloy not stated)",
    process="Metal AM (SLM)",
    grade="D",
    grade_reason="the sources give the consolidation (13 machined parts and 18 welds into one), the savings and field "
                 "hours, and the 720 mm height of the whole burner, but no geometry or dimension of the AM burner; "
                 "the swirler, premix tube and fuel passages are a plausible shape of the class.",
    sources=S,
    dims=d,
    plausible=["which section is the AM part: the front 270 mm (swirler head and premix tube) of the 720 mm burner",
               "170 mm head, 104 mm premix tube, 12 tangential hollow vanes with 3.2 mm fuel bores and 1.0 mm holes, "
               "an annular fuel gallery in the back plate, an internal pilot lance (in place of the external "
               "pilot line)", "alloy (not published; Hastelloy X or IN625 class)"],
    pins_down=["one AM part replaces 13 machined parts, 18 welds and an external pilot-gas line (S1)",
               "75% shorter lead time, 20% lower weight (S1)", "first installed 2017 in an SGT-700 at E.ON "
               "Philippsthal, more than 8,000 h; SGT-800 AM burners at Rya CHP from 2019 (S1)",
               "the full DLE burner is about 720 mm tall (S2)", "up to 75 vol% hydrogen (S3)"],
    still_guessed=["every dimension of the AM part", "the swirler type and vane count", "the fuel and pilot passages",
                   "the alloy", "where the AM part ends and the stem starts"],
    min_wall=1.6,
    min_hole=d["fuel_hole"].value,
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.3, 0.6),
    role="Third-generation DLE burner of the Siemens SGT-600, SGT-700 and SGT-800 industrial gas turbines: it mixes "
         "fuel with swirling combustion air ahead of the flame. Siemens consolidated 13 machined parts and 18 welds "
         "into one AM part, installed first in 2017 at E.ON Philippsthal (S1).",
    method="""
1. S1 gives the consolidation, savings and field record; S2 gives the 720 mm burner height (from the burner-tip
   repair machine). No drawing or dimension of the AM burner is public.
2. The single AM part is taken as the front premix section, about 270 mm of the 720 mm burner (an estimate).
3. Geometry: back plate with an annular fuel gallery, 12 tangential hollow vanes (3.2 mm bore, 1.0 mm cross holes),
   a front plate, a 104 mm premix tube and an internal pilot lance, all plausible.
""",
    section_suggestion="a 30 deg sector of the swirler head sliced 11 mm thick through two vanes with their bores and "
                       "cross holes, on the T3 plate",
    print_note="""
At 170 x 170 x 272 mm the burner section is far beyond FT-1. A full-size 11 mm slice of the vane row through two
vanes (3.2 mm bores, 1.0 mm holes) fits the T3 plate. Whole part at about 0.09 scale fits D40, losing the holes.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.25)
