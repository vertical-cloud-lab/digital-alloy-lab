# Aurora Spine DEXA-C cervical cage, typical size (3D-printed Ti): reconstruction

Placed from the front of the neck into the disc space (ACDF) to restore height and hold graft.

Catalog row `aurora-spine-dexa-c` in [`../catalog.md`](../catalog.md). Process powder bed fusion (3D printed; process not named), material Ti-6Al-4V. **Fidelity D**: no size stated; a typical cervical envelope

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `aurora-spine-dexa-c.step`, `aurora-spine-dexa-c.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [DEXA-C Cervical Interbody 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K210521.pdf) (US FDA, 2021-08-02) | US-gov public record | 510(k) summary |
| S2 | [openFDA 510(k) database record for K210521 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K210521%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded rectangle extruded and cut by a wedge; window and teeth.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 14 mm | est.: typical cervical cage width | +-2 |
| `W` | 12 mm | est.: typical cervical depth | +-2 |
| `H` | 7 mm | est. | +-2 |
| `lordosis` | 6 deg | est. | +-4 |
| `window_l` | 7.7 mm | est.: central graft window, about 55 % of the length | +-3 |
| `window_w` | 6 mm | est.: about 50 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- porous, three density options (S1)

## Still guessed

- all dimensions
- titanium alloy grade (S1 says Ti per ASTM F3001, taken as Ti-6Al-4V)
- **Plausible, not from evidence:** rounded rectangle
- **Plausible, not from evidence:** window
- **Plausible, not from evidence:** teeth

## Model and FT-1

- Bounding box 14.0 × 12.0 × 6.9 mm, volume 0.7 cm³ (3.0 g in Ti-6Al-4V by handbook density; 1.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.59 (up axis z, height 6.91 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 2.17 (up axis z, height 6.91 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.27 (up axis z, height 6.91 mm)
- Fine features: none flagged

## Printing it on FT-1

Fits FT-1 at full size.

## Regulatory route

- Regulator: FDA 510(k) K210521 (2021-08)
