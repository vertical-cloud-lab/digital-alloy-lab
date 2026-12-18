# ORNL/TVA RAPID Francis runner, the largest one (about 15 ft, wire-arc AM in TVA 410 stainless): reconstruction

Runner of a Francis turbine, the rotating wheel that turns water flow into shaft power in a hydropower plant. ORNL and TVA are building Francis runners by robotic wire-arc AM (the largest about 15 ft across and over 46 tons) to cut the lead time of large castings (S1).

Catalog row `ornl-tva-rapid-runners-francis-runners` in [`../catalog.md`](../catalog.md). Process robotic wire-arc AM, then machining, material 420 stainless. **Fidelity D**: ORNL states the diameter (about 15 ft), height (about 8 ft), mass (over 46 tons) and the steel. The blade count and thickness are from an ORNL case-study runner (S4) that is not stated to be this runner; the crown, band and blade shapes are sized from typical Francis proportions.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-tva-rapid-runners-francis-runners.step`](ornl-tva-rapid-runners-francis-runners.step), [`ornl-tva-rapid-runners-francis-runners.stl`](ornl-tva-rapid-runners-francis-runners.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Novel ORNL-led manufacturing effort focuses on large parts for clean energy in hydropower](https://www.ornl.gov/news/novel-ornl-led-manufacturing-effort-focuses-large-parts-hydropower) (ORNL news release, n.d.) | copyrighted, cited only | three Francis runners by robotic wire-arc AM then machining, in 410 stainless: a test prototype (no size given); a second about 5 ft in diameter for possible installation at TVA's Ocoee Dam; a third for TVA's Wilson Dam, about 15 ft in diameter, 8 ft tall, more than 46 tons, to be printed at HII Newport News Shipbuilding (release dated 2024-09-05, re-read 2026-12-18) |
| S2 | [Edison literature search: geothermal, hydro and plant spares]() (this repository, edison/geothermal-hydro-plant-spares/answer.md, 2026-12-17) | search summary (ours) | summary |
| S3 | [Innovative Large Parts Manufacturing to Revolutionize America's Clean Energy Future](https://www.energy.gov/cmei/ammto/articles/innovative-large-parts-manufacturing-revolutionize-americas-clean-energy-future) (US DOE Advanced Materials & Manufacturing Technologies Office (article), 2024-02-16) | US government work | names Wilson Dam as the installation site of the robotic hybrid AM project; no runner dimensions |
| S4 | [A quality-agnostic combinatoric cost estimation model for large-format directed energy deposition metal additive manufacturing (Progress in Additive Manufacturing)](https://www.osti.gov/biblio/3682564) (ORNL (accepted manuscript on OSTI, id 3682564); doi 10.1007/s40964-025-01335-7, 2025-12-05) | copyrighted, cited only | Fig. 3: a 31-ton hydropower runner from ORNL (DOE AMMTO, CRADA NFE-24-10361) split by wall thickness: 3,679 kg at 0-30 mm, 6,767 kg at 30-60 mm, 21,078 kg at 60-500 mm; its section A-A (through the band) shows 13 blades (counted by us). Not stated to be the Wilson runner, and lighter than the release's 46 tons |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the Wilson runner's diameter (4.57 m), height (2.44 m), mass (over 46 t) and steel; nothing about the
   shape.
2. S4, a 2025 ORNL cost paper, shows a 31.5 t runner from the same group (Fig. 3): 13 blades (counted in section
   A-A), blades no thicker than 60 mm, two thirds of the mass in walls 60-500 mm thick. It is not stated to be the
   Wilson runner, so only the blade count and thickness are borrowed.
3. The runner is revolved crown and band around a hub flange, with 13 blades 45 mm thick built from 20 radial
   slabs, each rotated to follow a 65 deg wrap from outlet to inlet. The contours are plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 4570 mm | S1 (stated): about 15 ft diameter | +-3 % |
| `height` | 2440 mm | S1 (stated): about 8 ft tall | +-3 % |
| `mass` | 46000 kg | S1 (stated): over 46 tons | lower bound |
| `blades` | 13 count | S4 Fig. 3 section A-A (counted): the ORNL case-study runner, not stated to be the Wilson runner | may differ for Wilson |
| `blade_t` | 45 mm | est. within S4 Fig. 3: blades fall in the 0-30 mm (edges) and 30-60 mm (body) bins; 45 mm is our midpoint | +-15 |
| `case_mass` | 31524 kg | S4 Fig. 3 (stated): the case-study runner's mass, two thirds of it in walls 60-500 mm thick (crown, band, hub); not drawn | reference |
| `wrap` | 65 deg | est.: blade wrap from the outlet to the inlet edge | +-20 |
| `crown_t` | 130 mm | est.: inside S4's 60-500 mm bin | +-30 % |
| `band_t` | 120 mm | est.: inside S4's 60-500 mm bin | +-30 % |
| `hub_r` | 620 mm | est.: hub (shaft flange) outer radius | +-25 % |
| `hub_bore` | 330 mm | est. | +-30 % |

## What the evidence pins down

- three runners by robotic wire-arc AM then machining, in 410 stainless: a test prototype, an about 5 ft runner for Ocoee Dam and an about 15 ft, 8 ft tall, over 46 ton runner for Wilson Dam (S1, S3)
- an ORNL case-study runner of 31.5 t has 13 blades no thicker than 60 mm and two thirds of its mass in the crown, band and hub (S4)

## Still guessed

- whether the Wilson runner has 13 blades
- blade shape
- crown and band contours
- hub
- how much is machined away
- **Plausible, not from evidence:** 13 blades 45 mm thick (count and thickness range from S4's case-study runner), 65 deg wrap, stepped in 20 radial slabs
- **Plausible, not from evidence:** 130 mm crown and 120 mm band
- **Plausible, not from evidence:** the hub flange and bore
- **Plausible, not from evidence:** crown and band contours: in S4's CAD the crown disk is narrower than the band (about 0.73x), which this model does not follow
- **Plausible, not from evidence:** 420 stainless density stands for 410 (a 13Cr martensitic grade, 7.74 g/cm3)

## Model and FT-1

- Bounding box 4576.7 × 4568.7 × 2440.0 mm, volume 5708478.3 cm³ (44183621.9 g in 420 stainless by handbook density; 15241637.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0061x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0045 (up axis z, height 2440.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0061 (up axis z, height 2440.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0045 (up axis z, height 2440.0 mm)
- Fine features: smallest wall 0.275 mm at 0.0061 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm slab of a blade section across its 45 mm thickness (about 100 x 45 mm), full size on the T3 plate

## Printing it on FT-1

At 4.6 m the runner is far beyond FT-1. A full-size 11 mm block of the blade-to-crown joint fits the T3 plate.
