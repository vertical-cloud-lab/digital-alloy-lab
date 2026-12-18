# ORNL/NETL 5 kW plate pin-fin sCO2 recuperator, Design #4 core (LPBF design; pins not modeled): reconstruction

Recuperator for a 5 kW indirect supercritical CO2 power cycle: hot low-pressure CO2 (9 MPa) heats cold high-pressure CO2 (24 MPa) across 0.6 mm plates studded with 0.3 mm pins, a core LPBF can make and machining can't. ORNL and NETL optimized it for printing; the build and test were planned (S1, S2).

Catalog row `ornl-netl-plate-pin-fin-sco2-recuperator` in [`../catalog.md`](../catalog.md). Process LPBF (design; minimum feature 0.3 mm), material 316L. **Fidelity B**: S1's tables and text state the cell ellipse, the cell count, the stack height, the plate, wall and gap thicknesses and the pin shape, size and pitch of Design #4. The header pipes are not dimensioned and are plausible, and the pins, though stated, are not modeled (about 33,000 per cell). This is the published design: no source shows it built.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-netl-plate-pin-fin-sco2-recuperator.step`](ornl-netl-plate-pin-fin-sco2-recuperator.step), [`ornl-netl-plate-pin-fin-sco2-recuperator.stl`](ornl-netl-plate-pin-fin-sco2-recuperator.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design optimization of an additively manufactured prototype recuperator for supercritical CO2 power cycles (Robey et al.)](https://doi.org/10.1016/j.energy.2022.123961) (Energy 251 (accepted manuscript OSTI 1864463; ORNL, NETL), 2022) | copyrighted, cited only | plate pin-fin (PPF) counterflow recuperator of elliptical cells stacked into an elliptical prism, hot and cold cells alternating; Table 3 Design #4 (the paper's 5 kW concept, 'most likely to fit' an LPBF platform): 1.08 kg, cells 256 x 51.2 mm, 14 cells, core length 23 mm, diamond pins 0.3 x 0.415 mm, 1 mm tall, ST - Lmin 0.3 mm, plates 0.6 mm; perimeter walls 0.6 mm and pin-free end zones Yf/a = 0.25 (sec. 3.3.2); SL/ST 0.75 (Table 5); hot inlet 854 K at 9 MPa, cold inlet 467 K at 24 MPa (Table 1); 316L assumed (sec. 3.3.3) |
| S2 | [Design optimization of an additively manufactured prototype recuperator for supercritical CO2 power cycles (conference slides)](https://www.osti.gov/biblio/1827887) (NETL (OSTI 1827887), 2021) | US government work | cut-away of a cell stack with header pipes through it (slide 6); 'prototype AM build at ORNL and test at NETL' listed under future work (slide 12) |
| S3 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](../edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's Table 3 gives Design #4, the 5 kW concept its conclusions single out: 14 elliptical cells 256 x 51.2 mm, a
   23 mm stack (14 x (1 + 0.6) + 0.6 mm), 0.6 mm plates, 1 mm tall diamond pins 0.3 x 0.415 mm with 0.3 mm between pins
   in a row, and 1.08 kg. Its text sets the perimeter walls to 0.6 mm and the pin-free ends to a quarter of the
   semi-major axis (32 mm); Table 5 fixes SL / ST at 0.75.
2. The model is the elliptical prism with its 14 cell cavities. S1 and S2 show header pipes through the stack near the
   cell ends without dimensions; four 8 mm pipes are placed in the pin-free ends, each walled off from the other
   stream's cells and open into its own.
3. The pins are not drawn: at about 33,000 per cell (computed, in the dimension table) they would make a model of
   nearly half a million solids. The model's mass without them and what they would add are in the dimension table.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `major` | 256 mm | S1 Table 3 (Design #4: cell major diameter 2a) | 0 |
| `minor` | 51.2 mm | S1 Table 3 (cell minor diameter 2b; a/b = 5) | 0 |
| `cells` | 14 count | S1 Table 3 (7 hot and 7 cold, alternating, sec. 2.1) | 0 |
| `stack` | 23 mm | S1 Table 3 (core length: 14 x (1 + 0.6) + 0.6 mm) | 0 |
| `gap` | 1 mm | S1 Table 3 (pin height, the cell gap) | 0 |
| `plate` | 0.6 mm | S1 Table 3 (plate thickness) | 0 |
| `wall` | 0.6 mm | S1 sec. 3.3.2 (perimeter walls set to 0.6 mm like the plates) | 0 |
| `pin_min` | 0.3 mm | S1 Table 3 (diamond pin minor axis, across the flow) | 0 |
| `pin_maj` | 0.415 mm | S1 Table 3 (pin major axis, along the flow; Lmaj / Lmin = 1.3846) | 0 |
| `pin_st` | 0.6 mm | S1 Table 3 (ST - Lmin = 0.3 mm; the CFD domain in S1 Fig. 3 uses 0.65 mm) | +0.05 |
| `pin_sl` | 0.45 mm | S1 Table 5 (SL / ST = 0.75) | +0.04 |
| `yf` | 32 mm | S1 sec. 3.3.2 (pin-free end zones Yf / a = 0.25, so 32 mm at each end; derived) | 0 |
| `mass` | 1.08 kg | S1 Tables 3, 4 (Design #4 core, 316L at 8,440 kg/m3 as stated; 0.216 kg/kW at 5.01 kW) | 0 |
| `hdr_d` | 8 mm | plausible: header pipe bore; S1 and S2 show header pipes through the stack at the cell ends but give no size | unknown |
| `hdr_x` | 14 mm | plausible: spacing of the two headers along the major axis inside each 32 mm pin-free end | unknown |
| `pins_per_cell` | 31800 count | computed: pin-field area over ST x SL (not stated in S1) | - |
| `model_mass` | 0.806 kg | computed: this model (no pins) at S1's 8,440 kg/m3; the pins would add 0.23 kg | - |

## What the evidence pins down

- elliptical cells 256 x 51.2 mm, 14 of them (7 hot, 7 cold, alternating, counterflow), stacked 23 mm; 0.6 mm plates and perimeter walls, 1 mm gaps (S1)
- diamond pins 0.3 x 0.415 mm, 1 mm tall, staggered at ST 0.6 and SL 0.45 mm across the middle 75 % of each cell (S1)
- 1.08 kg in 316L for 5 kW; hot inlet 854 K at 9 MPa, cold inlet 467 K at 24 MPa (S1)
- printing at ORNL and testing at NETL listed as future work (S2); no build or test found

## Still guessed

- header pipes and ports
- end plates and mounting
- **Plausible, not from evidence:** four 8 mm header pipes with 0.6 mm walls, two in each pin-free end, 14 mm apart along the major axis; hot pipes open on the top face, cold pipes on the bottom
- **Plausible, not from evidence:** flat end plates 0.6 mm thick like the others

## Model and FT-1

- Bounding box 256.0 × 51.1 × 23.0 mm, volume 95.5 cm³ (758.8 g in 316L by handbook density; 254.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.451x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.451 (up axis z, height 23.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.14 (up axis z, height 23.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0813 (up axis z, height 23.0 mm)
- Fine features: smallest wall 0.27 mm at 0.451 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.3 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.135 mm at 0.451 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: none at full size: the 0.3 mm pins and 0.3 mm gaps are below FT-1's resolution

## Printing it on FT-1

The design's defining features, 0.3 mm diamond pins with 0.3 mm gaps in 1 mm cells between 0.6 mm plates, are below
FT-1's expected resolution, so no FT-1 piece is cut. A coarser pin field (1 mm pins) would test the cell and plate
structure, but not this design.
