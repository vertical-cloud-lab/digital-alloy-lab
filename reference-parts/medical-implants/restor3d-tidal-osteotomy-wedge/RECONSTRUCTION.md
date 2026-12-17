# restor3d TiDAL osteotomy wedge (mid-size, round window, strike plate, AM Ti-6Al-4V): reconstruction

Opened into a cut in the foot (calcaneal or cuneiform osteotomy) and struck home by the plate on its thick end, it holds the correction while graft in the window and the porous body integrate.

Catalog row `restor3d-tidal-osteotomy-wedge` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V. **Fidelity D**: the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `restor3d-tidal-osteotomy-wedge.step`, `restor3d-tidal-osteotomy-wedge.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K191047 ADI TiDAL Osteotomy Wedge](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K191047.pdf) (FDA, 2019-11-05) | US-gov public record | 510(k) summary: Ti-6Al-4V additive, circular graft window, varied footprints and heights |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Trapezoidal wedge from medlib.wedge, a round vertical bore for graft, and a small strike plate added on the thick end.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 22 mm | est.: length along the taper | +-4 |
| `W` | 20 mm | est.: width | +-4 |
| `t_small` | 3 mm | est.: thin edge | +-1 |
| `t_big` | 10 mm | est.: thick edge | +-3 |
| `win_d` | 8 mm | est.: round graft window diameter (S1: circular window) | +-2 |
| `plate_t` | 1.5 mm | est.: strike plate thickness on the thick end | +-0.5 |

## What the evidence pins down

- single continuous additively manufactured Ti-6Al-4V piece with a circular graft window (S1)

## Still guessed

- all dimensions
- **Plausible, not from evidence:** strike plate size
- **Plausible, not from evidence:** window position
- **Plausible, not from evidence:** all dimensions
- **Plausible, not from evidence:** porous body drawn solid

## Model and FT-1

- Bounding box 23.3 × 20.0 × 9.7 mm, volume 2.6 cm³ (11.6 g in Ti-6Al-4V by handbook density; 7.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.13 (up axis z, height 9.71 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.27 (up axis z, height 9.71 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.75 (up axis y, height 20.0 mm)
- Fine features: none flagged
- Full-size section that fits: The whole wedge, on its side.

## Printing it on FT-1

Fits FT-1 at full size lying on its side (about 23 x 20 x 10 mm).

## Regulatory route

- Regulator: FDA 510(k) K191047 (2019-11-05)
