# ORNL/NETL plate pin-fin sCO2 recuperator (5 kW prototype, LPBF), representative sector: reconstruction

Recuperator of a 5 kW-scale supercritical-CO2 power cycle: pin-fin plates pass heat from 9 MPa hot CO2 to 25 MPa cold CO2 in a small, light (about 1 kg) printed core (S1).

Catalog row `ornl-netl-plate-pin-fin-sco2-recuperator` in [`../catalog.md`](../catalog.md). Process LPBF (minimum feature 0.3 mm assumed), material Steel (grade not stated). **Fidelity D**: S1 gives the duty (5 kW), the stream conditions, the optimized mass near 1 kg and the 0.3 mm minimum feature, but no drawing or dimension was read. The modeled core is a representative sector of six plates with a 0.8 mm staggered pin field and crossflow layers.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-netl-plate-pin-fin-sco2-recuperator.step`](ornl-netl-plate-pin-fin-sco2-recuperator.step), [`ornl-netl-plate-pin-fin-sco2-recuperator.stl`](ornl-netl-plate-pin-fin-sco2-recuperator.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design optimization of an additively manufactured prototype recuperator for supercritical CO2 power cycles](https://doi.org/10.1016/j.energy.2022.123961) (Energy (Elsevier), 2022) | copyrighted, cited only | 5 kW plate pin-fin counterflow recuperator; optimized mass near 1 kg; hot side 9 MPa at 800 K, cold side 25 MPa; LPBF minimum feature 0.3 mm assumed; manufactured at ORNL, tested at NETL; read through the Edison literature answer |
| S2 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the duty, pressures, the 800 K hot side, a mass near 1 kg and the 0.3 mm minimum feature of the LPBF assumption.
2. A representative sector (56 x 40 mm) has six 2.0 mm gaps: hot gaps open at the x faces, cold gaps at the y faces; 0.8 mm
   pins on a 2.0 mm staggered pitch fill each gap.
3. The sector is about a quarter of the 1 kg unit by mass; headers, ports and the shell are not modeled.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `duty_kw` | 5 kW | S1 (stated) | 0 |
| `mass_kg` | 1 kg | S1 (stated: optimized design near 1 kg for the full unit) | +-0.3 |
| `min_feature` | 0.3 mm | S1 (stated LPBF minimum feature assumed in the optimization) | 0 |
| `core_x` | 56 mm | est.: representative sector, not the full recuperator | +-40 % |
| `core_y` | 40 mm | est. | +-40 % |
| `layers` | 6 count | est.: three hot and three cold plates | +-4 |
| `layer_pitch` | 3.4 mm | est. | +-1 |
| `void_h` | 2 mm | est. | +-0.8 |
| `pin_dia` | 0.8 mm | est.: drawn at 0.8 mm for a representative field (S1 optimizes sub-mm pins) | +-0.4 |
| `pin_pitch` | 2 mm | est. | +-0.8 |

## What the evidence pins down

- 5 kW counterflow plate pin-fin recuperator for sCO2 (S1)
- hot side 9 MPa at 800 K, cold side 25 MPa (S1)
- optimized mass near 1 kg; LPBF minimum feature 0.3 mm assumed (S1)
- manufactured at ORNL, tested at NETL (S1)

## Still guessed

- plate size, count and gap
- pin shape, diameter and layout
- headers and ports
- alloy
- **Plausible, not from evidence:** 56 x 40 x 21.8 mm sector, about a quarter of the 1 kg unit's mass
- **Plausible, not from evidence:** three hot plates (flow along x) and three cold plates (flow along y), 2.0 mm gaps on a 3.4 mm pitch
- **Plausible, not from evidence:** 0.8 mm round pins on a 2.0 mm staggered pitch (the optimized design is sub-millimeter)
- **Plausible, not from evidence:** no headers, ports or pressure shell; alloy not stated (steel density used)

## Model and FT-1

- Bounding box 56.0 × 40.0 × 21.8 mm, volume 32.2 cm³ (252.5 g in Steel (grade not stated) by handbook density; 85.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.52x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.505 (up axis z, height 21.8 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.52 (up axis z, height 21.8 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.346 (up axis y, height 40.0 mm)
- Fine features: smallest channel/hole 0.624 mm at 0.52 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 40 x 40 x 11 mm slab (three layers) through the pin fields, full size on the T3 plate

## Printing it on FT-1

The sector (56 x 40 x 22 mm) does not fit T3's 11 mm height; print a full-size 40 x 40 x 11 mm slab of three layers.
0.8 mm pins with 1.2 mm clear spaces are at FT-1's wall (0.4 mm) and powder-clearing (0.8 mm) thresholds. The real design
assumes 0.3 mm features, below FT-1's resolution.
