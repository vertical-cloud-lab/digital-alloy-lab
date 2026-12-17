# Stryker Tritanium C cervical cage, 14 x 17 mm, 6 mm, 6 deg (AM Ti-6Al-4V): reconstruction

Placed from the front in the disc space of the neck (anterior cervical discectomy and fusion), it restores disc height and holds bone graft while two vertebrae fuse; usually with a plate or integrated screws.

Catalog row `stryker-tritanium-c-anterior-cervical-cage` in [`../catalog.md`](../catalog.md). Process LPBF (Stryker's laser rapid manufacturing), material Ti-6Al-4V. **Fidelity B**: footprint, height and lordosis of the representative size are the stated sell-sheet values (S1); the window, teeth and inserter are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`stryker-tritanium-c-anterior-cervical-cage.step`](stryker-tritanium-c-anterior-cervical-cage.step), [`stryker-tritanium-c-anterior-cervical-cage.stl`](stryker-tritanium-c-anterior-cervical-cage.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Tritanium C sell sheet](https://www.stryker.com/content/dam/stryker/spine/products/tritaniumc/resources/Tritanium%20C%20Sell%20Sheet.pdf) (Stryker, 2021) | copyrighted, cited only | size table: 14 x 17 mm footprint, 5-9 mm heights, 6 deg; porosity and pore size |
| S2 | [Tritanium C Anterior Cervical Cage 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K171496.pdf) (US FDA, 2017-09-06) | US-gov public record | 510(k) summary |
| S3 | [FDA GUDID device records, brand Tritanium C (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22Tritanium%20C%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | size fields |
| S4 | [Tritanium family 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K221490.pdf) (US FDA, 2023-02-14) | US-gov public record | 510(k) summary |
| S5 | [openFDA 510(k) database record for K171496 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K171496%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded rectangle extruded, cut by the lordotic wedge across the AP depth; central window and teeth cut from it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 17 mm | S1 sell sheet (stated width) | +-0.5 |
| `W` | 14 mm | S1 sell sheet (stated AP length) | +-0.5 |
| `H` | 6 mm | S1 sell sheet (stated 5-9 mm); taken as the anterior height (est.) | exact |
| `lordosis` | 6 deg | S1 sell sheet (stated) | exact |
| `corner_r` | 3 mm | est. | +-1 |
| `win_l` | 8 mm | est.: central graft window | +-2 |
| `win_w` | 6 mm | est. | +-1.5 |
| `inserter_d` | 3 mm | est.: inserter hole at the anterior face | +-0.5 |
| `tooth_pitch` | 1 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 14 x 17 mm footprint, 6 mm height, 6 deg (S1)
- pore 400-500 um, porosity 55-65 % (S1)

## Still guessed

- window size
- whether 6 mm is the anterior or the mean height
- wall thickness
- **Plausible, not from evidence:** corner radius
- **Plausible, not from evidence:** graft window size
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** inserter hole
- **Plausible, not from evidence:** porous body drawn solid in the envelope (see the lattice)

## Model and FT-1

- Bounding box 17.0 × 14.0 × 5.9 mm, volume 0.9 cm³ (3.9 g in Ti-6Al-4V by handbook density; 2.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.86 (up axis z, height 5.91 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.83 (up axis z, height 5.91 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.07 (up axis y, height 14.0 mm)
- Fine features: smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: Full part fits FT-1; print whole.

## Printing it on FT-1

Fits FT-1 at full size; print the whole cage and the lattice coupon.
