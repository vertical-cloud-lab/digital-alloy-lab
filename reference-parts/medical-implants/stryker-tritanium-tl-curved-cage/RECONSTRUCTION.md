# Stryker Tritanium TL curved cage, 10 x 31 mm, 10 mm, 6 deg (AM Ti-6Al-4V): reconstruction

Curved cage placed obliquely across the disc space from behind (transforaminal lumbar interbody fusion); holds disc height and graft while the vertebrae fuse, with pedicle screws and rods.

Catalog row `stryker-tritanium-tl-curved-cage` in [`../catalog.md`](../catalog.md). Process LPBF (Stryker's laser rapid manufacturing), material Ti-6Al-4V. **Fidelity B**: the 10 x 31 mm footprint, 10 mm height and 6 deg are stated table values (S1); the arc radius, window sizes and teeth are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `stryker-tritanium-tl-curved-cage.step`, `stryker-tritanium-tl-curved-cage.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Tritanium TL Curved Posterior Lumbar Cage sell sheet](https://www.stryker.com/content/dam/stryker/spine/products/tritaniumtl/resources/Tritanium%20TL%20Sell%20Sheet.pdf) (Stryker, 2018) | copyrighted, cited only | size table (31 x 10 mm, 8-14 mm, 6 deg), porosity and pore table; images show the lateral windows and the inserter attachment |
| S2 | [Tritanium TL Curved Posterior Lumbar Cage 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K173476.pdf) (US FDA, 2018-01-18) | US-gov public record | 510(k) summary |
| S3 | [Tritanium PL Cage 510(k) summary (predicate)](https://www.accessdata.fda.gov/cdrh_docs/pdf16/K162262.pdf) (US FDA, 2016-11-09) | US-gov public record | 510(k) summary |
| S4 | [Tritanium C, PL, TL Curved cage family 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K221490.pdf) (US FDA, 2023-02-14) | US-gov public record | 510(k) summary |
| S5 | [FDA GUDID device records, brand Tritanium TL (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22Tritanium%20TL%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | size fields |
| S6 | [openFDA 510(k) database record for K173476 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K173476%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Banana (arc band) outline extruded and cut by a wedge sloping across the width (convex side taller); two graft windows along the arc midline, lateral windows through both curved walls, teeth stepping along the length, and a threaded inserter hole along the arc tangent at the trailing end.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 31 mm | S1 table (stated chord length) | +-0.5 |
| `W` | 10 mm | S1 table (stated) | +-0.5 |
| `H` | 10 mm | S1 table (stated 8-14 mm at 6 deg); taken as the anterior (convex-side, tallest) height (est.) | exact |
| `lordosis` | 6 deg | S1 table (stated) | exact |
| `radius_k` | 0.75 mm | est.: arc radius as a fraction of the chord | +-0.2 |
| `win_l` | 8 mm | est.: graft windows either side of a central column | +-2 |
| `win_w` | 3.2 mm | est. | +-0.8 |
| `side_win_l` | 6 mm | est.: lateral windows through the curved walls (shown in S1; size not stated) | +-2 |
| `side_win_h` | 4 mm | est.: lateral window height, leaving solid bands under the teeth | +-1 |
| `inserter_d` | 4 mm | est.: threaded inserter hole at the trailing end (S1 shows the attachment; thread not modeled) | +-0.5 |
| `inserter_depth` | 5 mm | est.: hole depth from the end of the cage | +-1.5 |
| `tooth_pitch` | 1.6 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 31 x 10 mm, 10 mm, 6 deg (S1)
- pore and porosity (S1)
- lateral windows and a threaded inserter attachment at the trailing end (S1 images)

## Still guessed

- arc radius
- window sizes
- which side the stated height is measured on
- inserter thread
- **Plausible, not from evidence:** arc radius
- **Plausible, not from evidence:** two graft windows with a central column
- **Plausible, not from evidence:** lateral window and inserter hole sizes
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** porous body drawn solid in the envelope

## Model and FT-1

- Bounding box 31.0 × 12.5 × 10.0 mm, volume 1.8 cm³ (7.8 g in Ti-6Al-4V by handbook density; 4.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis z, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.16 (up axis z, height 10.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.671 (up axis z, height 10.0 mm)
- Fine features: smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: Full part fits FT-1; print whole.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Print the whole cage lying flat, and the lattice coupon.

## Regulatory route

- Regulator: FDA 510(k) K173476 (2018-01)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (Tritanium is a randomized (stochastic) structure; a periodic Voronoi foam stands in for it)
- Sourced pore um: 450 (S1 sell sheet: 400-500 um (midpoint))
- Sourced porosity pct: 60 (S1 sell sheet: 55-65 % (midpoint))
- Modeled: cell 2.01 x 2.01 x 2.01 mm, strut 0.373 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 60.0 %, pore size 451 um (mean local thickness), largest sphere 827 um, mean void intercept 771 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.373 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.451 mm full size: near FT-1's resolution (< 0.8 mm, est.)
