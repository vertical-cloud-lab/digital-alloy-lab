# MISIS LPBF pure-tungsten converging anti-scatter grid prototype (6 x 6 cells, 5 mm step, 50 mm high, 0.1 mm walls): reconstruction

Placed in front of a flat-panel x-ray detector, the grid's walls point at the source, so the primary beam passes and scatter from the patient is absorbed (grid ratio about 10). It was tested on a pelvic phantom.

Catalog row `misis-lpbf-pure-tungsten-converging-antiscatter-grid` in [`../catalog.md`](../catalog.md). Process LPBF, material W. **Fidelity B**: S1 states the height (50 mm), step (5 mm), designed wall (0.1 mm), cell count (6 x 6) and that the walls converge on a point source. The focal distance (2 m) is assumed from the stated 2 m source-detector distance, and the grid has no drawn frame (none is described). The whole grid is drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`misis-lpbf-pure-tungsten-converging-antiscatter-grid.step`](misis-lpbf-pure-tungsten-converging-antiscatter-grid.step), [`misis-lpbf-pure-tungsten-converging-antiscatter-grid.stl`](misis-lpbf-pure-tungsten-converging-antiscatter-grid.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Anti-scatter grid prototype manufactured via laser powder bed fusion of pure tungsten (D. Strekalina), arXiv:2509.03255](https://arxiv.org/abs/2509.03255) (NUST MISIS, 2025-09-03) | CC BY 4.0 | sec. 2: height 50 mm, step 5 mm, designed wall 100 um, 6 x 6 cells; Addsol D50, 350 W, 1200 mm/s, 20 um layers, single track per layer, cut from the steel plate by EDM, 50 mm base plate; sec. 3: effective wall below 200 um; walls aligned with rays from a point source (fig. 1); source at 2 m |
| S2 | [21 CFR 892.1910 Radiographic grid](https://www.ecfr.gov/current/title-21/section-892.1910) (eCFR / US FDA, 2025) | US-gov public domain | classification |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the grid: 6 x 6 cells at 5 mm step, 50 mm high, designed wall 0.1 mm, walls converging on a point source.
2. Each wall is a planar plate leaning toward a focal point 2 m above (assumed), two crossing families, fused
   in CadQuery. The grid is drawn whole: 7 + 7 plates, 30.1 x 30.1 mm at the base.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `height` | 50 mm | S1 sec. 2 (stated) | stated |
| `pitch` | 5 mm | S1 sec. 2 (stated): step of the periodic structure 5 mm | stated |
| `septum` | 0.1 mm | S1 sec. 2 (stated): designed wall 100 um (effective below 200 um from shadow width) | +0.1 mm (S1 sec. 3) |
| `ncells` | 6 cells | S1 sec. 2 (stated): 6 x 6 cells | exact |
| `focal` | 2000 mm | est.: S1 puts the source 2 m from the detector; the grid's design focus is assumed equal | +-10 % |

## What the evidence pins down

- 6 x 6 cells, 5 mm step, 50 mm height, 0.1 mm designed wall, pure tungsten, LPBF on a 50 mm base plate (S1)

## Still guessed

- focal distance
- any frame or base
- the grid's true outer margin
- **Plausible, not from evidence:** focal distance equal to the 2 m source distance
- **Plausible, not from evidence:** focusing in both directions (S1 fig. 1 sketch is read as a point-source converging grid)
- **Plausible, not from evidence:** no frame, rim or base (the part was cut off its plate by EDM)

## Model and FT-1

- Bounding box 30.1 × 30.1 × 50.0 mm, volume 2.1 cm³ (40.2 g in W by handbook density; 5.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.498x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.365 (up axis x, height 30.1 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.498 (up axis x, height 30.1 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.356 (up axis x, height 30.1 mm)
- Fine features: smallest wall 0.1 mm full size: BELOW FT-1's resolution (< 0.2 mm, est.); smallest wall 0.0498 mm at 0.498 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: the lower 10 mm of the whole grid (30 x 30 mm) on the T3 or D40 plate

## Printing it on FT-1

The grid is 30 x 30 x 50 mm; FT-1's tallest build is 15 mm (D40) or 11 mm (T3), so print the lower 10 mm. The 0.1 mm
walls are below FT-1's resolution (0.20 mm, est.); S1's own effective wall was below 0.2 mm using a single laser track
per layer. Tungsten is the real material.
