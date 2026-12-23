"""Siemens SGT-1000F pilot-burner head (fuel-air mixer), made by SLM by Materials Solutions (a Siemens company),
proprietary Ni alloy, replaced an investment casting. Reconstruction for issue 578 (grade D): only the part's role,
process, the 0.2 mm maximum geometric deviation, the 24 burners and the 8,000 h record are published; the shape is a
typical axial-swirler pilot head. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Industrialization and current field experience of additively manufactured gas turbine components "
           "(Navrotsky, Piegert, Andersson)", "Siemens, ASME Turbo Expo paper (as cited in the Edison answer; pp. 4-5)",
           "2018", "", "copyrighted, cited only",
           "SGT-1000F pilot-burner head made by SLM (Materials Solutions): maximum geometric deviation 0.2 mm against "
           "the design, better than the investment casting it replaced; 24 burners in the annular combustor; more "
           "than 8,000 equivalent operating hours at a Czech district-heating plant by 2017; size and mass not published"),
    Source("S2", "Improving efficiency of micro gas turbine systems by integration of combustor and recuperator using additive manufacturing",
           "Int. J. Adv. Manuf. Technol., Fig. 7", "2023", "https://doi.org/10.1007/s00170-023-11396-z",
           "copyrighted, cited only", "Fig. 7 shows the SGT-1000F AM burner head (cited by the Edison answer; "
           "not scaled here)"),
]
d = {
    "head_od": Dim(84.0, "est.: pilot head of a 24-burner annular combustor of a ~70 MW engine", "+-30 %"),
    "length": Dim(70.0, "est.", "+-30 %"),
    "shell_t": Dim(8.0, "est.: thick enough for the fuel gallery", "+-40 %"),
    "hub_od": Dim(28.0, "est.", "+-30 %"),
    "vanes": Dim(8, "plausible: axial swirler vane count not published", "+-3", unit="count"),
    "vane_t": Dim(2.0, "plausible", "unknown"),
    "vane_angle": Dim(40.0, "plausible", "+-10", unit="deg"),
    "gallery_w": Dim(4.0, "plausible", "unknown"),
    "inj_hole": Dim(0.8, "plausible: gas injection hole", "unknown"),
    "inj_count": Dim(16, "plausible", "+-8", unit="count"),
    "feed_bore": Dim(4.0, "plausible", "unknown"),
    "tolerance": Dim(0.2, "S1: maximum geometric deviation of the printed part", "stated", note="not drawn"),
}
V = cq.Vector
R = d["head_od"].value / 2
Rs = R - d["shell_t"].value
Rh = d["hub_od"].value / 2
Lh = d["length"].value
z0, z1 = 12.0, 32.0


def ring(r1, r2, a, b):
    return cq.Workplane("XY").workplane(offset=a).circle(r2).circle(r1).extrude(b - a)


body = cq.Workplane("XY").circle(R).circle(Rh - 3.0).extrude(8.0)       # back plate with a central lance bore
body = body.union(ring(Rs, R, 0.0, Lh))                                  # outer shell
body = body.union(ring(Rh - 3.0, Rh, 0.0, Lh - 8.0))                     # hub tube (pilot passage)
nv = int(d["vanes"].value)
rm = (Rh + Rs) / 2
vl = Rs - Rh + 2.0
vane = cq.Solid.makeBox(vl, d["vane_t"].value, z1 - z0, V(rm - vl / 2, -d["vane_t"].value / 2, z0))
vane = vane.rotate(V(rm, 0, 0), V(rm + 1, 0, 0), d["vane_angle"].value)
body = body.union(cq.Workplane().add([vane.rotate(V(0, 0, 0), V(0, 0, 1), 360.0 * k / nv + 10.0)
                                      for k in range(nv)]))
body = body.union(ring(Rs - 3.0, Rs + 0.5, Lh - 14.0, Lh))              # thickened lip (nozzle)
tools = []
rg = Rs + d["shell_t"].value / 2
gw = d["gallery_w"].value
tools.append(ring(rg - gw / 2, rg + gw / 2, 8.0, 46.0).val())
tools.append(cq.Solid.makeCylinder(d["feed_bore"].value / 2, 12.0, V(rg, 0, -1.0)))
ni = int(d["inj_count"].value)
for k in range(ni):
    a = 2 * math.pi * k / ni + 0.1
    tools.append(cq.Solid.makeCylinder(d["inj_hole"].value / 2, (rg - Rs) + 1.0,
                                       V(rg * math.cos(a), rg * math.sin(a), 40.0), V(-math.cos(a), -math.sin(a), 0)))
for tl in tools:                      # one cut at a time: a single compound cut left the gallery closed
    body = body.cut(cq.Workplane().add(tl))

part = Part(
    slug="siemens-sgt-1000f-am-pilot-burner-head",
    name="Siemens SGT-1000F pilot-burner head (fuel-air mixer), SLM",
    catalog_id="siemens-sgt-1000f-am-pilot-burner-head",
    material="Ni-based (alloy not stated)",
    process="SLM",
    grade="D",
    grade_reason="the sources give the role, process, the 0.2 mm maximum deviation and the field hours, not a "
                 "dimension or a drawing; the size and the swirler shape are a typical pilot head of the class.",
    sources=S,
    dims=d,
    plausible=["84 mm OD and 70 mm length", "8-vane axial swirler between a hub tube and a shell", "annular fuel "
               "gallery in the shell with 16 radial 0.8 mm injection holes, fed by one 4 mm bore",
               "the alloy (proprietary Ni alloy of Materials Solutions)"],
    pins_down=["pilot-burner head = fuel-air mixer for the pilot flame; 24 burners in the annular combustor (S1)",
               "SLM by Materials Solutions; maximum geometric deviation 0.2 mm; replaced an investment casting (S1)",
               "more than 8,000 equivalent operating hours at a Czech district-heating plant by 2017 (S1)"],
    still_guessed=["all dimensions", "the swirler type and vane count", "the fuel passages", "the alloy grade"],
    min_wall=2.0,
    min_hole=d["inj_hole"].value,
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.3, 0.7),
    role="Fuel-air mixer of the pilot flame in each of the 24 burners of the Siemens SGT-1000F annular combustor. "
         "Materials Solutions printed it by SLM in a proprietary Ni alloy, within 0.2 mm of the design, replacing an "
         "investment casting (S1).",
    method="""
1. S1 gives the role, the process, the 0.2 mm maximum deviation, 24 burners and the field hours; no dimensions.
2. A typical pilot head of an F-class annular combustor is drawn at 84 mm OD and 70 mm long: a back plate, a hub
   tube for pilot gas, a shell, 8 axial swirler vanes at 40 deg and a fuel gallery in the shell with 16 injection
   holes. All sizes are estimates.
""",
    section_suggestion="the whole head at about 0.2 scale on D40, or a full-size 11 mm slice through the swirler vanes "
                       "(z 12 to 23) on the T3 plate",
    print_note="""
At 84 x 84 x 70 mm the head does not fit FT-1's D40 bed whole. A full-size 11 mm slice through the vane row on the
T3 plate shows the 2 mm vanes and 8 mm shell; the 0.8 mm injection holes sit near FT-1's clearing limit.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
