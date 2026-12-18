# ORNL/TVA RAPID Francis runner, the largest one (about 15 ft, wire-arc AM in TVA 410 stainless): reconstruction

Runner of a Francis turbine, the rotating wheel that turns water flow into shaft power in a hydropower plant. ORNL and TVA are building Francis runners by robotic wire-arc AM (the largest about 15 ft across and over 46 tons) to cut the lead time of large castings (S1).

Catalog row `ornl-tva-rapid-runners-francis-runners` in [`../catalog.md`](../catalog.md). Process robotic wire-arc AM, then machining, material 420 stainless. **Fidelity D**: ORNL states the diameter (about 15 ft), height (about 8 ft), mass (over 46 tons) and the steel; the crown, band and blade shapes are sized from typical Francis proportions.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-tva-rapid-runners-francis-runners.step`](ornl-tva-rapid-runners-francis-runners.step), [`ornl-tva-rapid-runners-francis-runners.stl`](ornl-tva-rapid-runners-francis-runners.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Novel ORNL-led manufacturing effort focuses on large parts for clean energy in hydropower](https://www.ornl.gov/news/novel-ornl-led-manufacturing-effort-focuses-large-parts-hydropower) (ORNL news release, n.d.) | copyrighted, cited only | Francis runners made by robotic wire arc AM then machining, in TVA 410 stainless; prototype about 5 ft, largest about 15 ft diameter and 8 ft tall, over 46 tons (catalog row; page not re-read) |
| S2 | [Edison literature search: geothermal, hydro and plant spares]() (this repository, edison/geothermal-hydro-plant-spares/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the diameter (4.57 m), height (2.44 m), mass (over 46 t) and steel; nothing about the shape.
2. The runner is revolved crown and band around a hub flange, with 15 blades built from 20 radial slabs, each
   rotated to follow a 65 deg wrap from outlet to inlet. The contours are plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 4570 mm | S1 (stated): about 15 ft diameter | +-3 % |
| `height` | 2440 mm | S1 (stated): about 8 ft tall | +-3 % |
| `mass` | 46000 kg | S1 (stated): over 46 tons | lower bound |
| `blades` | 15 count | est.: typical Francis runner of this size | +-3 |
| `blade_t` | 100 mm | est. | +-30 % |
| `wrap` | 65 deg | est.: blade wrap from the outlet to the inlet edge | +-20 |
| `crown_t` | 130 mm | est. | +-30 % |
| `band_t` | 120 mm | est. | +-30 % |
| `hub_r` | 620 mm | est.: hub (shaft flange) outer radius | +-25 % |
| `hub_bore` | 330 mm | est. | +-30 % |

## What the evidence pins down

- Francis runners by robotic wire-arc AM then machining, TVA 410 stainless; largest about 15 ft diameter and 8 ft tall, over 46 tons; prototype about 5 ft (S1)

## Still guessed

- blade count and shape
- crown and band contours
- hub
- how much is machined away
- **Plausible, not from evidence:** 15 blades, 100 mm thick, 65 deg wrap, stepped in 20 radial slabs
- **Plausible, not from evidence:** 130 mm crown and 120 mm band
- **Plausible, not from evidence:** the hub flange and bore
- **Plausible, not from evidence:** 420 stainless density stands for TVA 410 (a 13Cr martensitic grade, 7.74 g/cm3)

## Model and FT-1

- Bounding box 4577.5 × 4573.9 × 2440.0 mm, volume 6704116.2 cm³ (51889859.1 g in 420 stainless by handbook density; 17899990.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0061x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0045 (up axis z, height 2440.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0061 (up axis z, height 2440.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0045 (up axis z, height 2440.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slab of a blade section across its 100 mm thickness (about 100 x 75 mm), full size on the T3 plate

## Printing it on FT-1

At 4.6 m the runner is far beyond FT-1. A full-size 11 mm block of the blade-to-crown joint fits the T3 plate.
