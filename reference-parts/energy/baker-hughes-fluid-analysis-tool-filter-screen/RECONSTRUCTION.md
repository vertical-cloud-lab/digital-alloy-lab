# Baker Hughes LPBF filter screen for a downhole fluid analysis tool (100 um walls): reconstruction

Inlet screen of a downhole fluid analysis tool: it keeps formation solids out of the sampled fluid's flowline and sensors. Printing allowed walls of 100 um, so more open area fits in the same footprint (S1).

Catalog row `baker-hughes-fluid-analysis-tool-filter-screen` in [`../catalog.md`](../catalog.md). Process LPBF (laser-melted metal powder), material Steel (grade not stated). **Fidelity D**: S1 states one dimension, the 100 um wall, and the benefit (a finer mesh in the same footprint). The screen's size, shape, opening size and depth are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`baker-hughes-fluid-analysis-tool-filter-screen.step`](baker-hughes-fluid-analysis-tool-filter-screen.step), [`baker-hughes-fluid-analysis-tool-filter-screen.stl`](baker-hughes-fluid-analysis-tool-filter-screen.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D Printing in the Oil Field Kicks Into Production Mode](https://jpt.spe.org/3d-printing-oil-field-kicks-production-mode) (Journal of Petroleum Technology (SPE), 2016-07-31) | copyrighted, cited only | Baker Hughes fluid analysis tool filter screen: printed walls 100 micrometers thick; a finer mesh in the same footprint raised the filtering surface, cut the price and shortened delivery; laser-melted metal powder |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the 100 um wall and the benefit; nothing else about the geometry is public.
2. The model is a 16 mm round screen with a 2 mm rim and a 12 mm meshed area, 1 mm deep, of square cells: 0.10 mm walls (stated) around 0.30 mm openings (our estimate).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wall` | 0.1 mm | S1 (stated: walls 100 micrometers thick) | +-0.02 |
| `opening` | 0.3 mm | est.: square opening (S1 gives only the wall) | +-0.15 |
| `mesh_t` | 1 mm | est.: mesh depth | +-0.5 |
| `od` | 16 mm | est.: screen diameter | +-8 |
| `active_d` | 12 mm | est.: meshed area diameter | +-6 |
| `rim_t` | 2 mm | est.: rim height | +-1 |

## What the evidence pins down

- printed walls 100 um thick; a finer mesh than the machined screen in the same footprint, with more filtering area, a lower price and a shorter delivery (S1)
- laser-melted metal powder (S1)

## Still guessed

- the screen's size and shape
- the opening size and cell shape
- the depth
- the alloy
- **Plausible, not from evidence:** round screen, 16 mm across, with a 2 mm rim
- **Plausible, not from evidence:** 12 mm meshed area, 1 mm deep, with 0.30 mm square openings at 0.40 mm pitch

## Model and FT-1

- Bounding box 16.0 × 16.0 × 2.0 mm, volume 0.2 cm³ (1.8 g in Steel (grade not stated) by handbook density; 0.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 2.94 (up axis z, height 2.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 2.24 (up axis z, height 2.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.3 (up axis z, height 2.0 mm)
- Fine features: smallest wall 0.1 mm full size: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.3 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole screen fits D25 and D40 at full size (16 mm across, 2 mm tall)

## Printing it on FT-1

The screen fits FT-1's D25 and D40 plates whole at full size. Its 0.10 mm walls are below our estimate of FT-1's limit (0.2 mm;
the laser spot is 76 um), so this is a deliberate limit test: print it at full size to find where the mesh stops resolving,
and at 2x or 3x for a mesh FT-1 should hold.
