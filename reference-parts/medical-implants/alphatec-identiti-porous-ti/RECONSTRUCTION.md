# Alphatec IdentiTi LIF cage, 18 x 45 mm, 10 mm, 15 deg (additive CP Ti): reconstruction

Placed from the side (lateral lumbar interbody fusion) into the disc space, it restores height and holds bone graft while the vertebrae fuse.

Catalog row `alphatec-identiti-porous-ti` in [`../catalog.md`](../catalog.md). Process powder bed fusion (layer-wise additive porous Ti; process not named), material CP Ti. **Fidelity C**: size from a GUDID example string (S2) whose order is inferred; shape and windows plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `alphatec-identiti-porous-ti.step`, `alphatec-identiti-porous-ti.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [IdentiTi Porous Ti Interbody System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K183705.pdf) (US FDA, 2019-03-01) | US-gov public record | 510(k) summary |
| S2 | [GUDID device descriptions, IdentiTi (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22IdentiTi%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | sizes |
| S3 | [openFDA 510(k) database record for K183705 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K183705%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded rectangle extruded and cut by a wedge across the width; window and teeth cut from it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 45 mm | S2 GUDID LIF example (stated; order height x width x length inferred) | +-1 |
| `W` | 18 mm | S2 GUDID LIF example (stated) | +-1 |
| `H` | 10 mm | S2 GUDID LIF example (stated); taken as the tall side, est. | +-1 |
| `lordosis` | 15 deg | S2 GUDID LIF example (stated) | exact |
| `window_l` | 22.5 mm | est.: central graft window, about 50 % of the length | +-3 |
| `window_w` | 9 mm | est.: about 50 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 10 x 18 x 45 mm, 15 deg LIF example (S2)

## Still guessed

- number order
- window
- corner radius
- porous structure
- **Plausible, not from evidence:** rounded rectangle
- **Plausible, not from evidence:** central window
- **Plausible, not from evidence:** teeth

## Model and FT-1

- Bounding box 45.0 × 18.0 × 9.8 mm, volume 4.1 cm³ (18.7 g in CP Ti by handbook density; 11.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.13 (up axis z, height 9.76 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.782 (up axis y, height 18.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.454 (up axis y, height 18.0 mm)
- Fine features: none flagged

## Printing it on FT-1

Too long for FT-1 whole (45 mm); print a 25 mm section.

## Regulatory route

- Regulator: FDA 510(k) K183705 (2019-03); K202812 (2020-12); K242364 (2024-10)
