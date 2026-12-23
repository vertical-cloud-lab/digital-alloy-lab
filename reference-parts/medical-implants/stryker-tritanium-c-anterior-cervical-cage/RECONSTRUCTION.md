# Stryker Tritanium C cervical cage, 14 x 17 mm, 6 mm, 6 deg (AM Ti-6Al-4V): reconstruction

Placed from the front in the disc space of the neck (anterior cervical discectomy and fusion), it restores disc height and holds bone graft while two vertebrae fuse; usually with a plate or integrated screws.

Catalog row `stryker-tritanium-c-anterior-cervical-cage` in [`../catalog.md`](../catalog.md). Process LPBF (Stryker's laser rapid manufacturing), material Ti-6Al-4V. **Fidelity B**: footprint, height and lordosis of the representative size are the stated sell-sheet values (S1); the window, teeth and inserter are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `stryker-tritanium-c-anterior-cervical-cage.step`, `stryker-tritanium-c-anterior-cervical-cage.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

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

Rounded rectangle extruded, cut by the lordotic wedge across the AP depth; central window, teeth and the anterior inserter hole cut from it.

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
| `inserter_depth` | 4 mm | est.: through the anterior wall into the graft window | +-1 |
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

- Bounding box 17.0 × 14.0 × 6.0 mm, volume 0.8 cm³ (3.8 g in Ti-6Al-4V by handbook density; 2.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.83 (up axis z, height 6.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.83 (up axis z, height 6.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.07 (up axis y, height 14.0 mm)
- Fine features: smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: Full part fits FT-1; print whole.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall) and D25 (24.8 mm, 15 mm tall). Print the whole cage lying flat, and the lattice coupon.

## Regulatory route

- Regulator: FDA 510(k) K171496 (2017-09)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (Tritanium is a randomized (stochastic) structure; a periodic Voronoi foam stands in for it)
- Sourced pore um: 450 (S1 sell sheet: 400-500 um (midpoint))
- Sourced porosity pct: 60 (S1 sell sheet: 55-65 % (midpoint))
- Modeled: cell 2.01 x 2.01 x 2.01 mm, strut 0.373 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 60.0 %, pore size 451 um (mean local thickness), largest sphere 827 um, mean void intercept 771 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.373 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.451 mm full size: near FT-1's resolution (< 0.8 mm, est.)
