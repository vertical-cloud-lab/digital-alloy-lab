"""ORNL / NETL 5 kW plate pin-fin sCO2 recuperator, Design #4 of the 2022 design-optimization paper (LPBF, 316L
assumed, 1.08 kg). Reconstruction for issue 578 (grade B for the core; a design, not a built part): the paper (S1) tables
the cell ellipse (256 x 51.2 mm), the 14 cells, the 23 mm stack, the 0.6 mm plates and perimeter walls, the 1 mm cell gap
and the diamond pins (0.3 x 0.415 mm on a 0.6 mm transverse pitch). The pins are not modeled: there are about 33,000 per
cell. The header pipes are plausible (not dimensioned in S1). No source shows the unit printed or tested: the build at
ORNL and the test at NETL are listed as future work (S2). Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Design optimization of an additively manufactured prototype recuperator for supercritical CO2 power "
           "cycles (Robey et al.)", "Energy 251 (accepted manuscript OSTI 1864463; ORNL, NETL)", "2022",
           "https://doi.org/10.1016/j.energy.2022.123961", "copyrighted, cited only",
           "plate pin-fin (PPF) counterflow recuperator of elliptical cells stacked into an elliptical prism, hot and "
           "cold cells alternating; Table 3 Design #4 (the paper's 5 kW concept, 'most likely to fit' an LPBF platform): "
           "1.08 kg, cells 256 x 51.2 mm, 14 cells, core length 23 mm, diamond pins 0.3 x 0.415 mm, 1 mm tall, ST - Lmin "
           "0.3 mm, plates 0.6 mm; perimeter walls 0.6 mm and pin-free end zones Yf/a = 0.25 (sec. 3.3.2); SL/ST 0.75 "
           "(Table 5); hot inlet 854 K at 9 MPa, cold inlet 467 K at 24 MPa (Table 1); 316L assumed (sec. 3.3.3)"),
    Source("S2", "Design optimization of an additively manufactured prototype recuperator for supercritical CO2 power "
           "cycles (conference slides)", "NETL (OSTI 1827887)", "2021", "https://www.osti.gov/biblio/1827887",
           "US government work",
           "cut-away of a cell stack with header pipes through it (slide 6); 'prototype AM build at ORNL and test at "
           "NETL' listed under future work (slide 12)"),
    Source("S3", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)", "summary"),
]
d = {
    "major": Dim(256.0, "S1 Table 3 (Design #4: cell major diameter 2a)", "0"),
    "minor": Dim(51.2, "S1 Table 3 (cell minor diameter 2b; a/b = 5)", "0"),
    "cells": Dim(14, "S1 Table 3 (7 hot and 7 cold, alternating, sec. 2.1)", "0", unit="count"),
    "stack": Dim(23.0, "S1 Table 3 (core length: 14 x (1 + 0.6) + 0.6 mm)", "0"),
    "gap": Dim(1.0, "S1 Table 3 (pin height, the cell gap)", "0"),
    "plate": Dim(0.6, "S1 Table 3 (plate thickness)", "0"),
    "wall": Dim(0.6, "S1 sec. 3.3.2 (perimeter walls set to 0.6 mm like the plates)", "0"),
    "pin_min": Dim(0.3, "S1 Table 3 (diamond pin minor axis, across the flow)", "0"),
    "pin_maj": Dim(0.415, "S1 Table 3 (pin major axis, along the flow; Lmaj / Lmin = 1.3846)", "0"),
    "pin_st": Dim(0.6, "S1 Table 3 (ST - Lmin = 0.3 mm; the CFD domain in S1 Fig. 3 uses 0.65 mm)", "+0.05"),
    "pin_sl": Dim(0.45, "S1 Table 5 (SL / ST = 0.75)", "+0.04"),
    "yf": Dim(32.0, "S1 sec. 3.3.2 (pin-free end zones Yf / a = 0.25, so 32 mm at each end; derived)", "0"),
    "mass": Dim(1.08, "S1 Tables 3, 4 (Design #4 core, 316L at 8,440 kg/m3 as stated; 0.216 kg/kW at 5.01 kW)", "0", unit="kg"),
    "hdr_d": Dim(8.0, "plausible: header pipe bore; S1 and S2 show header pipes through the stack at the cell ends but "
                      "give no size", "unknown"),
    "hdr_x": Dim(14.0, "plausible: spacing of the two headers along the major axis inside each 32 mm pin-free end", "unknown"),
}
A, B = d["major"].value / 2, d["minor"].value / 2
N, G, P, Wt = int(d["cells"].value), d["gap"].value, d["plate"].value, d["wall"].value
H = N * (G + P) + P
hr, hx = d["hdr_d"].value / 2, d["hdr_x"].value
core = cq.Workplane("XY").ellipse(A, B).extrude(H)
cells = [cq.Workplane("XY").workplane(offset=P + k * (G + P)).ellipse(A - Wt, B - Wt).extrude(G).val() for k in range(N)]
core = core.cut(cq.Workplane().add(cq.Compound.makeCompound(cells)))
# four header pipes through the stack, in the pin-free ends: hot in (x < 0, far) and hot out (x > 0, far) serve the even
# cells; cold in (x > 0, near) and cold out (x < 0, near) the odd ones (counterflow). Each pipe gets a 0.6 mm wall in the
# other stream's cells and is open into its own; hot pipes open on the top face, cold pipes on the bottom face.
xs_hot = (-(A - 10.0), A - 10.0)
xs_cold = (-(A - 10.0 - hx), A - 10.0 - hx)
rings = []
for xs, own in ((xs_hot, 0), (xs_cold, 1)):
    for x in xs:
        for k in range(N):
            if k % 2 != own:
                z = P + k * (G + P)
                rings.append(cq.Solid.makeCylinder(hr + Wt, G, cq.Vector(x, 0, z)))
core = core.union(cq.Workplane().add(cq.Compound.makeCompound(rings)))
bores = []
for x in xs_hot:
    bores.append(cq.Solid.makeCylinder(hr, H - P + 1.0, cq.Vector(x, 0, P)))
for x in xs_cold:
    bores.append(cq.Solid.makeCylinder(hr, H - P + 1.0, cq.Vector(x, 0, -1.0)))
core = core.cut(cq.Workplane().add(cq.Compound.makeCompound(bores)))
# pins: about 3.70 per mm2 over the pin field; their volume fraction of the field is (Lmin x Lmaj / 2) / (ST x SL)
frac = d["pin_min"].value * d["pin_maj"].value / 2 / (d["pin_st"].value * d["pin_sl"].value)
ya = d["yf"].value
# pin-field area of one cell (the ellipse between the two pin-free ends), integrated numerically
xs = [(-A + ya) + i * (2 * (A - ya)) / 2000 for i in range(2001)]
field = sum(2 * (B - Wt) * math.sqrt(max(0.0, 1 - (x / (A - Wt)) ** 2)) for x in xs) * (2 * (A - ya)) / 2000
d["pins_per_cell"] = Dim(round(field / (d["pin_st"].value * d["pin_sl"].value), -2),
                         "computed: pin-field area over ST x SL (not stated in S1)", "-", unit="count")
vol = core.val().Volume()
d["model_mass"] = Dim(round(vol * 8.44e-6, 3), "computed: this model (no pins) at S1's 8,440 kg/m3; the pins would add "
                      f"{N * field * G * frac * 8.44e-6:.2f} kg", "-", unit="kg")

part = Part(
    slug="ornl-netl-plate-pin-fin-sco2-recuperator",
    name="ORNL/NETL 5 kW plate pin-fin sCO2 recuperator, Design #4 core (LPBF design; pins not modeled)",
    catalog_id="ornl-netl-plate-pin-fin-sco2-recuperator",
    material="316L",
    process="LPBF (design; minimum feature 0.3 mm)",
    grade="B",
    grade_reason="S1's tables and text state the cell ellipse, the cell count, the stack height, the plate, wall and gap "
                 "thicknesses and the pin shape, size and pitch of Design #4. The header pipes are not dimensioned and are "
                 "plausible, and the pins, though stated, are not modeled (about 33,000 per cell). This is the published "
                 "design: no source shows it built.",
    sources=S,
    dims=d,
    plausible=["four 8 mm header pipes with 0.6 mm walls, two in each pin-free end, 14 mm apart along the major axis; hot "
               "pipes open on the top face, cold pipes on the bottom", "flat end plates 0.6 mm thick like the others"],
    pins_down=["elliptical cells 256 x 51.2 mm, 14 of them (7 hot, 7 cold, alternating, counterflow), stacked 23 mm; "
               "0.6 mm plates and perimeter walls, 1 mm gaps (S1)",
               "diamond pins 0.3 x 0.415 mm, 1 mm tall, staggered at ST 0.6 and SL 0.45 mm across the middle 75 % of each "
               "cell (S1)", "1.08 kg in 316L for 5 kW; hot inlet 854 K at 9 MPa, cold inlet 467 K at 24 MPa (S1)",
               "printing at ORNL and testing at NETL listed as future work (S2); no build or test found"],
    still_guessed=["header pipes and ports", "end plates and mounting"],
    min_wall=P,
    min_hole=d["pin_st"].value - d["pin_min"].value,
    section_axis="y",
    section_at=0.0,
    view=(0.8, -1.4, 1.0),
    role="Recuperator for a 5 kW indirect supercritical CO2 power cycle: hot low-pressure CO2 (9 MPa) heats cold "
         "high-pressure CO2 (24 MPa) across 0.6 mm plates studded with 0.3 mm pins, a core LPBF can make and machining "
         "can't. ORNL and NETL optimized it for printing; the build and test were planned (S1, S2).",
    method="""
1. S1's Table 3 gives Design #4, the 5 kW concept its conclusions single out: 14 elliptical cells 256 x 51.2 mm, a
   23 mm stack (14 x (1 + 0.6) + 0.6 mm), 0.6 mm plates, 1 mm tall diamond pins 0.3 x 0.415 mm with 0.3 mm between pins
   in a row, and 1.08 kg. Its text sets the perimeter walls to 0.6 mm and the pin-free ends to a quarter of the
   semi-major axis (32 mm); Table 5 fixes SL / ST at 0.75.
2. The model is the elliptical prism with its 14 cell cavities. S1 and S2 show header pipes through the stack near the
   cell ends without dimensions; four 8 mm pipes are placed in the pin-free ends, each walled off from the other
   stream's cells and open into its own.
3. The pins are not drawn: at about 33,000 per cell (computed, in the dimension table) they would make a model of
   nearly half a million solids. The model's mass without them and what they would add are in the dimension table.
""",
    section_suggestion="none at full size: the 0.3 mm pins and 0.3 mm gaps are below FT-1's resolution",
    print_note="""
The design's defining features, 0.3 mm diamond pins with 0.3 mm gaps in 1 mm cells between 0.6 mm plates, are below
FT-1's expected resolution, so no FT-1 piece is cut. A coarser pin field (1 mm pins) would test the cell and plate
structure, but not this design.
""",
)
if __name__ == "__main__":
    print(f"model {vol / 1000:.1f} cm3 = {vol * 8.44e-6:.3f} kg at 8.44 g/cm3 (S1: 1.08 kg with pins); "
          f"{d['pins_per_cell'].value:.0f} pins per cell", file=sys.stderr)
    finish(part, cq.Workplane("XY").add(core.val()), HERE, tol=0.05, angtol=0.2)
