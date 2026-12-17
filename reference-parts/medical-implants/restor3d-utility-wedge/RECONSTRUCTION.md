# restor3d Utility Wedge (mid-size, AM Ti-6Al-4V): reconstruction

A general-purpose opening wedge for foot osteotomies and fusions, sized to the correction, packed with graft.

Catalog row `restor3d-utility-wedge` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V. **Fidelity D**: the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `restor3d-utility-wedge.step`, `restor3d-utility-wedge.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K201314 restor3d Utility Wedge](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K201314.pdf) (FDA, 2022-05-25) | US-gov public record | 510(k) summary: Ti-6Al-4V, varied footprints and heights |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Trapezoidal wedge from medlib.wedge with one rectangular through window.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 18 mm | est.: length along the taper | +-4 |
| `W` | 16 mm | est.: width | +-4 |
| `t_small` | 3 mm | est.: thin edge | +-1 |
| `t_big` | 8 mm | est.: thick edge | +-3 |
| `win_l` | 7 mm | est.: window length | +-2 |
| `win_w` | 6 mm | est.: window width | +-2 |

## What the evidence pins down

- Ti-6Al-4V, varied footprints and heights (S1)

## Still guessed

- all dimensions
- **Plausible, not from evidence:** window
- **Plausible, not from evidence:** all dimensions
- **Plausible, not from evidence:** porous body drawn solid

## Model and FT-1

- Bounding box 18.0 × 16.0 × 7.8 mm, volume 1.4 cm³ (6.0 g in Ti-6Al-4V by handbook density; 3.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.42 (up axis z, height 7.75 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.6 (up axis z, height 7.75 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.938 (up axis y, height 16.0 mm)
- Fine features: none flagged
- Full-size section that fits: The whole wedge, on its side.

## Printing it on FT-1

Fits FT-1 at full size lying on its side (18 x 16 x 8 mm).

## Regulatory route

- Regulator: FDA 510(k) K201314
