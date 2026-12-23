# WEST long-pulse reciprocating collector probe: water-cooled AM head (2023 design dimensions; printed in GRCop-42 with a W coating by 2025): reconstruction

Water-cooled plasma-facing head of a reciprocating collector probe that exposes tungsten samples in WEST's scrape-off layer for pulses up to 1000 s.

Catalog row `west-ornl-am-grcop42-actively-cooled-probe-head` in [`../catalog.md`](../catalog.md). Process LPBF, material GRCop-42. **Fidelity C**: S1 states the tip's length (100 mm), diameter (40 mm), wall (1.5 mm) and edge radius (11.5 mm) for the 2023 design; the inlet tube is sized from the stated flow and velocity; the as-built GRCop-42 head (S2) may differ, and its sample slots and probe pins are not dimensioned.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `west-ornl-am-grcop42-actively-cooled-probe-head.step` and `west-ornl-am-grcop42-actively-cooled-probe-head.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design and analysis of actively-cooled, edge-transport diagnostic for long-pulsed operation in WEST (Fusion Engineering and Design 201 (2024) 114287; ISFNT-15, 2023), accepted manuscript](https://www.osti.gov/biblio/2438961) (Oak Ridge National Laboratory with CEA, 2024-04) | US government-funded accepted manuscript (DOE Public Access Plan); journal DOI 10.1016/j.fusengdes.2024.114287 | sec. 2: 100 mm tip, 40 mm OD, 1.5 mm wall, central inlet tube impinging on the bottom face, interior gap for temperature diagnostics; sec. 3: 0.68 kg/s at 3 m/s inlet, 3 MPa and 70 C water; figs. 8-9 and table: 11.5 mm edge radius, 7.2 MW/m2 peak (19 MW/m2 with a flat end) |
| S2 | [Tungsten coatings on an actively-cooled, additively-manufactured, reciprocating probe in the long-pulse WEST device (APS DPP 2025, BO05.10)](https://meetings-archive.aps.org/dpp/2025/bo05/10) (Oak Ridge National Laboratory, 2025-11) | conference abstract; the page shows a browser check to the runner, so it was read through a search engine's quotation of the abstract | the probe end printed in GRCop-42 with a thin W coating; 2.6 m long, about 0.05 m across, about 0.5 m of travel; coating integrity being checked by off-line high-heat-flux tests |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A closed cylinder 40 mm across and 100 mm long with a 1.5 mm wall and end face, its plasma-facing edge rounded at 11.5 mm (10 mm inside); a central 17/19 mm tube that stops 4 mm short of the end face, held at the open end by four 1 mm webs.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tip_len` | 100 mm | S1 sec. 2: the 100 mm length of the probe tip | +-0 (2023 design) |
| `tip_od` | 40 mm | S1 sec. 2: outer diameter of 40 mm | +-0 (2023 design; S2 gives about 50 mm for the probe) |
| `wall` | 1.5 mm | S1 sec. 2: wall thickness of 1.5 mm | +-0 (2023 design) |
| `end_wall` | 1.5 mm | est.: the stated 1.5 mm wall, taken for the impingement face too | +-0.5 |
| `edge_r` | 11.5 mm | S1 figs. 8-9: 11.5 mm radius on the plasma-facing edge (7.2 MW/m2 peak) | +-0 |
| `tube_id` | 17 mm | est.: 0.68 kg/s at 3 m/s (S1) in 70 C water (978 kg/m3) needs a 17.2 mm bore | +-2 |
| `tube_wall` | 1 mm | est.: thin central tube | +-0.5 |
| `impinge_gap` | 4 mm | est.: gap between the tube's end and the impingement face | +-2 |
| `web_t` | 1 mm | est.: four webs that hold the tube on the axis, so the head prints as one piece | +-0.5 |
| `web_len` | 20 mm | est.: webs at the open (shaft) end | +-10 |

## What the evidence pins down

- a closed 100 mm tip, 40 mm across, 1.5 mm wall (S1)
- an 11.5 mm radius on the plasma-facing edge, which cuts the peak heat flux from 19 to 7.2 MW/m2 (S1)
- water enters through a central tube, impinges on the end face and returns up the annulus (S1)
- 0.68 kg/s at 3 m/s, 3 MPa and 70 C at the inlet (S1)

## Still guessed

- the as-built GRCop-42 head's size (S2 gives about 50 mm for the probe)
- the sample slots and Langmuir probe pins (not dimensioned) and the gap S1 leaves for temperature diagnostics (not modeled)
- how the inlet tube is held
- the W coating (not modeled)
- **Plausible, not from evidence:** the 1.5 mm impingement face
- **Plausible, not from evidence:** the 17 mm central tube, its 1 mm wall and the 4 mm impingement gap
- **Plausible, not from evidence:** four webs holding the tube, so the head is one printed piece
- **Plausible, not from evidence:** the open end with no flange

## Model and FT-1

- Bounding box 40.0 × 40.0 × 100.0 mm, volume 24.9 cm³ (219.2 g in GRCop-42 by handbook density; 66.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.341x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.275 (up axis x, height 39.98 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.341 (up axis y, height 39.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.198 (up axis y, height 39.99 mm)
- Fine features: smallest wall 0.341 mm at 0.341 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm axial slab (100 x 40 x 11 mm) laid on its cut face

## Printing it on FT-1

About 40 x 40 x 100 mm, so it does not fit FT-1 whole. An 11 mm slab through the axis, laid on its cut face, fits T3 at full size: both 1.5 mm walls, the 11.5 mm edge radius, the end face and the central tube with its impingement gap. FT-1's powders don't include GRCop-42, so this checks the geometry only.
