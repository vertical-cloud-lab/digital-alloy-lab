# LPBF tungsten CT detector collimator prototype, ice-tray-sized honeycomb (GE Healthcare; modeled as a 40 x 30 mm patch of 252 hexagonal cells): reconstruction

An anti-scatter collimator in front of a CT detector: the tungsten septa absorb x-rays that arrive off-axis (scatter from the patient) so each detector pixel sees mainly the primary beam. GE printed it to show that LPBF could make fine tungsten honeycomb quickly and cheaply (S1 says part cost fell 40 %).

Catalog row `ge-healthcare-lpbf-tungsten-ct-detector-collimator-prototype` in [`../catalog.md`](../catalog.md). Process LPBF, material W. **Fidelity D**: S1 gives only a size analogy ('ice tray-sized'), the word honeycomb and 'hundreds of narrow holes'. Every dimension here is estimated: the envelope, the cell size, the septum and the depth. The model is a stated representative patch (the full 250 x 100 mm envelope would carry about 5000 cells at this pitch).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge-healthcare-lpbf-tungsten-ct-detector-collimator-prototype.step`](ge-healthcare-lpbf-tungsten-ct-detector-collimator-prototype.step), [`ge-healthcare-lpbf-tungsten-ct-detector-collimator-prototype.stl`](ge-healthcare-lpbf-tungsten-ct-detector-collimator-prototype.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Powder people: 3D printing incubator liberating engineers](https://www.ge.com/news/reports/powder-people-3d-printing-incubator-liberating-engineers/) (GE Reports, 2017-05-10) | copyrighted, cited only | text: an 'ice tray-sized' tungsten collimator printed in weeks, an 'alien honeycomb' with hundreds of narrow holes; photo (not copied) shows a rectangular tray of honeycomb cells |
| S2 | [21 CFR 892.1750 Computed tomography x-ray system](https://www.ecfr.gov/current/title-21/section-892.1750) (eCFR / US FDA, 2025) | US-gov public domain | classification of the CT system the collimator belongs to (Class II) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 supplies an ice-tray size, 'honeycomb' and 'hundreds of narrow holes'. The envelope is set at 250 x 100 mm.
2. Hexagonal cells of 1.6 mm across flats with 0.25 mm septa (est.) set the pitch at 1.85 mm.
3. A 40 x 30 mm patch with a 3 mm solid rim, 30 mm deep, is drawn hole for hole; the full plate repeats it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `env_length` | 250 mm | est.: 'ice tray-sized' (S1); a home ice tray is about 250 x 100 mm | +-40 % |
| `env_width` | 100 mm | est.: 'ice tray-sized' (S1) | +-40 % |
| `thickness` | 30 mm | est.: a CT detector collimator is 20-40 mm tall so rays stay within a few degrees of the focal ray; an ice tray is about 25-30 mm deep | +-50 % |
| `cell_ff` | 1.6 mm | est.: 'narrow holes' (S1); CT detector pixel pitches are 1-1.5 mm, so a cell about 1.6 mm across flats | +-50 % |
| `septum` | 0.25 mm | est.: thinnest LPBF tungsten septum that prints reliably (compare 0.2 mm in the Wolfmet / ICR collimator) | +-0.1 mm |
| `rim` | 3 mm | est.: solid frame around the hole field for handling and mounting | +-2 mm |
| `patch_x` | 40 mm | est.: modeled patch length, chosen so the hole count is in the hundreds that S1 states | model choice |
| `patch_y` | 30 mm | est.: modeled patch width | model choice |

## What the evidence pins down

- an ice-tray-scale tungsten honeycomb printed by LPBF in weeks (S1)

## Still guessed

- everything dimensional; whether the holes were focused on the x-ray source; the alloy grade; the exact hole count (S1: hundreds)
- **Plausible, not from evidence:** hexagonal cells (S1 says only honeycomb)
- **Plausible, not from evidence:** parallel (not focused) cells, solid rim, no mounting features
- **Plausible, not from evidence:** the 1.6 mm cell and 0.25 mm septum
- **Plausible, not from evidence:** the patch size: 252 cells in 40 x 30 mm

## Model and FT-1

- Bounding box 40.0 × 30.0 × 30.0 mm, volume 19.2 cm³ (371.3 g in W by handbook density; 51.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.5x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.367 (up axis y, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.5 (up axis y, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.416 (up axis z, height 30.0 mm)
- Fine features: smallest wall 0.25 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest wall 0.125 mm at 0.5 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: the whole patch at full size (40 x 30 x 30 mm) on the T3 plate if cut to 11 mm; or the patch at 11 mm height

## Printing it on FT-1

The patch is 40 x 30 mm with 30 mm tall cells, taller than FT-1's 11 mm build, so print an 11 mm tall slab of the same
cells (holes vertical) on the T3 plate, or the patch on the D40 plate at 15 mm. The 0.25 mm septa are above FT-1's
0.20 mm 'below resolution' line but under its 0.40 mm 'near' line. Tungsten is the real alloy; 316L is a geometry stand-in.
