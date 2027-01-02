# Western University focused 2D anti-scatter grid, cobalt-chrome (245 x 194 x 10 mm, 219 x 172 cells; corner patch of 40 x 30 cells with the frame rim): reconstruction

Sits on a flat-panel detector in cone-beam CT: each 1 mm cell is aimed at the x-ray source, so the 0.1 mm septa pass primary rays and absorb scatter, raising CNR by 14.5 % on average (S1). It stands without interseptal spacers.

Catalog row `western-u-cocr-focused-2d-antiscatter-grid` in [`../catalog.md`](../catalog.md). Process LPBF, material CoCr. **Fidelity B**: S1 table 1 and sec. 2.2 state the frame (245 x 194 x 10 mm), the cell aperture (1 mm), septa (0.1 mm), cell count (219 x 172), pitch and the 732 mm focus. Derived: the frame rim widths (2.0 and 2.35 mm) from frame minus cell field. Only a 40 x 30 cell corner patch (about 44 x 33 mm) is drawn, so the full 37,668-cell grid is not modeled; the patch is representative. The mounting flanges and label S1 mentions are not dimensioned and are not drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`western-u-cocr-focused-2d-antiscatter-grid.step`](western-u-cocr-focused-2d-antiscatter-grid.step), [`western-u-cocr-focused-2d-antiscatter-grid.stl`](western-u-cocr-focused-2d-antiscatter-grid.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D-printed large-area focused grid for scatter reduction in cone-beam CT (Cobos, Norley, Nikolov, Holdsworth), Med Phys 50:240-258](https://doi.org/10.1002/mp.16005) (Western University / Robarts Research Institute, 2023) | copyrighted, cited only | table 1: frame 245 x 194 x 10 mm, cell aperture 1 mm, septa 0.1 mm, focal distance 732 mm, build-plate clearance 1 mm; sec. 2.2: grid ratio 10:1, 0.909 lp/mm, 219 x 172 square cells, Renishaw AM400, 277 layers of 40 um, mounting flanges and a label added to the frame; measured septa 101 +- 16 um |
| S2 | [21 CFR 892.1910 Radiographic grid](https://www.ecfr.gov/current/title-21/section-892.1910) (eCFR / US FDA, 2025) | US-gov public domain | classification |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 table 1 and sec. 2.2: frame 245 x 194 x 10 mm, 219 x 172 cells at 1.1 mm pitch (1 mm aperture, 0.1 mm
   septa), focused to 732 mm.
2. Each septum is a planar plate leaning toward the focal point, two crossing families, fused in CadQuery.
3. A 40 x 30 cell corner patch is drawn with the frame's solid rim along its two outer sides (rim widths 2.0 and
   2.35 mm are derived from the frame minus the cell field). The full grid has 37,668 cells.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `frame_x` | 245 mm | S1 table 1 (stated) | stated |
| `frame_y` | 194 mm | S1 table 1 (stated) | stated |
| `height` | 10 mm | S1 table 1 (stated); grid ratio 10:1 with 1 mm apertures | stated |
| `aperture` | 1 mm | S1 table 1 (stated): cell aperture 1 mm | stated |
| `septum` | 0.1 mm | S1 table 1 (stated); measured 101 +- 16 um | +-0.016 mm |
| `pitch` | 1.1 mm | S1 (stated) 0.909 lp/mm = 1.1 mm; equals aperture + septum | exact |
| `ncx` | 219 cells | S1 sec. 2.2 (stated) | exact |
| `ncy` | 172 cells | S1 sec. 2.2 (stated) | exact |
| `focal` | 732 mm | S1 table 1 (stated): focused to a 732 mm source | stated |
| `rim_x` | 2 mm | derived: (245 - 219 x 1.1 - 0.1) / 2, solid frame beside the cell field | +-0.2 mm |
| `rim_y` | 2.35 mm | derived: (194 - 172 x 1.1 - 0.1) / 2 | +-0.2 mm |
| `patch_x` | 40 cells | est.: a 40-cell (44 mm) patch at one corner to keep the model small | est. |
| `patch_y` | 30 cells | est.: a 30-cell (33 mm) patch at the same corner | est. |

## What the evidence pins down

- frame, cell size, septa, cell count and focus (S1); LPBF in CoCr on a Renishaw AM400, single-pass septa

## Still guessed

- flange and label geometry
- the focal point's lateral position
- any base chamfer from the EDM cut
- **Plausible, not from evidence:** a plain solid rim of constant height 10 mm (S1 says a frame, no profile)
- **Plausible, not from evidence:** the focal axis at the grid center (S1 does not give the focus' lateral position)
- **Plausible, not from evidence:** plates cut flat at the patch's inner edges (a section, not a real feature)

## Model and FT-1

- Bounding box 47.1 × 36.3 × 10.0 mm, volume 4.4 cm³ (36.2 g in CoCr by handbook density; 11.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis z, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.607 (up axis z, height 10.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.413 (up axis y, height 36.29 mm)
- Fine features: smallest wall 0.1 mm full size: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: the corner patch at full size (47 x 36 mm, 10 mm tall: fits the T3 plate)

## Printing it on FT-1

The patch footprint (about 47 x 36 mm) fits the T3 plate and its 10 mm height fits under 11 mm. S1's 0.1 mm septa
are below FT-1's resolution (0.20 mm, est.); the real part was made with a single laser pass per septum, which FT-1
cannot match, so print a 0.2 mm septum, 1.2 mm pitch version. The real alloy (CoCr) prints on FT-1's class of machine.
