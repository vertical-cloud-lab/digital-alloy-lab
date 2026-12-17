# Additive Orthopaedics bone wedge (mid-size, AM Ti-6Al-4V ELI): reconstruction

Placed in an opening-wedge osteotomy in the foot (for example calcaneus or cuneiform) to hold the opening and carry bone graft while the bone heals.

Catalog row `additive-orthopaedics-bone-wedge-system` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V ELI. **Fidelity D**: the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `additive-orthopaedics-bone-wedge-system.step`, `additive-orthopaedics-bone-wedge-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K153207 Additive Orthopaedics Bone Wedge System](https://www.accessdata.fda.gov/cdrh_docs/pdf15/K153207.pdf) (FDA, 2016-09-07) | US-gov public record | 510(k) summary: Ti-6Al-4V ELI, additively manufactured, 18 sizes and configurations |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Trapezoidal wedge from medlib.wedge with one central through window and fine teeth on both faces.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 20 mm | est.: length along the taper | +-4 |
| `W` | 18 mm | est.: width | +-4 |
| `t_small` | 3 mm | est.: thin edge | +-1 |
| `t_big` | 9 mm | est.: thick edge | +-3 |
| `win_l` | 9 mm | est.: graft window length | +-2 |
| `win_w` | 8 mm | est.: graft window width | +-2 |
| `teeth_pitch` | 1.5 mm | est. | +-0.4 |
| `teeth_depth` | 0.5 mm | est. | +-0.2 |

## What the evidence pins down

- Ti-6Al-4V ELI, additively manufactured, 18 sizes and configurations (S1)

## Still guessed

- all dimensions, window and teeth
- **Plausible, not from evidence:** graft window
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** corner radius
- **Plausible, not from evidence:** all sizes

## Model and FT-1

- Bounding box 20.0 × 18.0 × 8.7 mm, volume 1.6 cm³ (7.1 g in Ti-6Al-4V ELI by handbook density; 4.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.26 (up axis z, height 8.73 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.42 (up axis z, height 8.73 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.833 (up axis y, height 18.0 mm)
- Fine features: none flagged
- Full-size section that fits: The whole wedge, on its side.

## Printing it on FT-1

Fits FT-1 at full size lying on its side (20 x 18 x 9 mm).

## Regulatory route

- Regulator: FDA 510(k) K153207 (2016-09-07)
