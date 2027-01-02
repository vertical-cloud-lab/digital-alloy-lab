"""ORNL / CEA water-cooled head of the long-pulse reciprocating collector probe for WEST: the 100 mm plasma-facing tip,
additively manufactured. The 2023 design (S1, sec. 2) is a closed cylinder 40 mm across with a 1.5 mm wall, an
11.5 mm radius on its plasma-facing edge (chosen to cut the peak heat flux from 19 to 7.2 MW/m2), and a central
tube that brings water down to impinge on the end face before it returns up the annulus. S1 planned the tip in AM
TZM; by 2025 it was printed in GRCop-42 with a thin tungsten coating (S2).
Grade C: the tip's length, diameter, wall and edge radius are stated for the 2023 design; the inlet tube is sized
from the stated flow, and the as-built GRCop-42 head, its sample slots and probe pins are not dimensioned.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Design and analysis of actively-cooled, edge-transport diagnostic for long-pulsed operation in WEST "
           "(Fusion Engineering and Design 201 (2024) 114287; ISFNT-15, 2023), accepted manuscript",
           "Oak Ridge National Laboratory with CEA", "2024-04", "https://www.osti.gov/biblio/2438961",
           "US government-funded accepted manuscript (DOE Public Access Plan); journal DOI "
           "10.1016/j.fusengdes.2024.114287",
           "sec. 2: 100 mm tip, 40 mm OD, 1.5 mm wall, central inlet tube impinging on the bottom face, interior gap for "
           "temperature diagnostics; sec. 3: 0.68 kg/s at 3 m/s inlet, 3 MPa and 70 C water; figs. 8-9 and table: "
           "11.5 mm edge radius, 7.2 MW/m2 peak (19 MW/m2 with a flat end)"),
    Source("S2", "Tungsten coatings on an actively-cooled, additively-manufactured, reciprocating probe in the long-pulse "
           "WEST device (APS DPP 2025, BO05.10)", "Oak Ridge National Laboratory", "2025-11",
           "https://meetings-archive.aps.org/dpp/2025/bo05/10",
           "conference abstract; the page shows a browser check to the runner, so it was read through a search "
           "engine's quotation of the abstract",
           "the probe end printed in GRCop-42 with a thin W coating; 2.6 m long, about 0.05 m across, about 0.5 m of "
           "travel; coating integrity being checked by off-line high-heat-flux tests"),
]
d = {
    "tip_len": Dim(100.0, "S1 sec. 2: the 100 mm length of the probe tip", "+-0 (2023 design)"),
    "tip_od": Dim(40.0, "S1 sec. 2: outer diameter of 40 mm", "+-0 (2023 design; S2 gives about 50 mm for the probe)"),
    "wall": Dim(1.5, "S1 sec. 2: wall thickness of 1.5 mm", "+-0 (2023 design)"),
    "end_wall": Dim(1.5, "est.: the stated 1.5 mm wall, taken for the impingement face too", "+-0.5"),
    "edge_r": Dim(11.5, "S1 figs. 8-9: 11.5 mm radius on the plasma-facing edge (7.2 MW/m2 peak)", "+-0"),
    "tube_id": Dim(17.0, "est.: 0.68 kg/s at 3 m/s (S1) in 70 C water (978 kg/m3) needs a 17.2 mm bore", "+-2"),
    "tube_wall": Dim(1.0, "est.: thin central tube", "+-0.5"),
    "impinge_gap": Dim(4.0, "est.: gap between the tube's end and the impingement face", "+-2"),
    "web_t": Dim(1.0, "est.: four webs that hold the tube on the axis, so the head prints as one piece", "+-0.5"),
    "web_len": Dim(20.0, "est.: webs at the open (shaft) end", "+-10"),
}
v = {k: x.value for k, x in d.items()}
R, L, t, tb = v["tip_od"] / 2, v["tip_len"], v["wall"], v["end_wall"]
r_in = R - t

# outer cup: closed end at z = 0 (facing the plasma below the probe), open at z = L
outer = cq.Workplane("XY").circle(R).extrude(L).faces("<Z").edges().fillet(v["edge_r"])
inner = cq.Workplane("XY").workplane(offset=tb).circle(r_in).extrude(L).faces("<Z").edges().fillet(v["edge_r"] - t)
cup = outer.cut(inner)

# central inlet tube, ending impinge_gap above the end face
z0 = tb + v["impinge_gap"]
ri, ro = v["tube_id"] / 2, v["tube_id"] / 2 + v["tube_wall"]
tube = cq.Workplane("XY").workplane(offset=z0).circle(ro).circle(ri).extrude(L - z0)
body = cup.union(tube)
# four webs from the tube to the wall at the open end (two along +-y, so an axial slab through x = 0 keeps both)
for k in range(4):
    a = math.radians(90 * k)
    mid = (ro + r_in) / 2
    web = (cq.Workplane("XY").box(r_in - ro + 0.4, v["web_t"], v["web_len"])
           .translate((mid, 0, L - v["web_len"] / 2)).rotate((0, 0, 0), (0, 0, 1), math.degrees(a)))
    body = body.union(web)

part = Part(
    slug="west-ornl-am-grcop42-actively-cooled-probe-head",
    name="WEST long-pulse reciprocating collector probe: water-cooled AM head (2023 design dimensions; printed in "
         "GRCop-42 with a W coating by 2025)",
    catalog_id="west-ornl-am-grcop42-actively-cooled-probe-head", material="GRCop-42", process="LPBF", grade="C",
    grade_reason="S1 states the tip's length (100 mm), diameter (40 mm), wall (1.5 mm) and edge radius (11.5 mm) for the "
                 "2023 design; the inlet tube is sized from the stated flow and velocity; the as-built GRCop-42 head "
                 "(S2) may differ, and its sample slots and probe pins are not dimensioned.",
    sources=S, dims=d,
    plausible=["the 1.5 mm impingement face", "the 17 mm central tube, its 1 mm wall and the 4 mm impingement gap",
               "four webs holding the tube, so the head is one printed piece", "the open end with no flange"],
    pins_down=["a closed 100 mm tip, 40 mm across, 1.5 mm wall (S1)",
               "an 11.5 mm radius on the plasma-facing edge, which cuts the peak heat flux from 19 to 7.2 MW/m2 (S1)",
               "water enters through a central tube, impinges on the end face and returns up the annulus (S1)",
               "0.68 kg/s at 3 m/s, 3 MPa and 70 C at the inlet (S1)"],
    still_guessed=["the as-built GRCop-42 head's size (S2 gives about 50 mm for the probe)",
                   "the sample slots and Langmuir probe pins (not dimensioned) and the gap S1 leaves for "
                   "temperature diagnostics (not modeled)", "how the inlet tube is held", "the W coating (not modeled)"],
    min_wall=v["web_t"], min_hole=v["tube_id"], section_axis="x", section_at=0.0,
    method="A closed cylinder 40 mm across and 100 mm long with a 1.5 mm wall and end face, its plasma-facing edge "
           "rounded at 11.5 mm (10 mm inside); a central 17/19 mm tube that stops 4 mm short of the end face, held at "
           "the open end by four 1 mm webs.",
    print_note="About 40 x 40 x 100 mm, so it does not fit FT-1 whole. An 11 mm slab through the axis, laid on its cut "
               "face, fits T3 at full size: both 1.5 mm walls, the 11.5 mm edge radius, the end face and the central "
               "tube with its impingement gap. FT-1's powders don't include GRCop-42, so this checks the geometry only.",
    section_suggestion="an 11 mm axial slab (100 x 40 x 11 mm) laid on its cut face",
    role="Water-cooled plasma-facing head of a reciprocating collector probe that exposes tungsten samples in WEST's "
         "scrape-off layer for pulses up to 1000 s.",
    view=(1.0, -1.2, -0.6),
)
finish(part, body, HERE)
