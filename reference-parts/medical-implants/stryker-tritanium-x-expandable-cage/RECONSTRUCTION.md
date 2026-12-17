# Stryker Tritanium X expandable TL cage, 12 x 32 mm, collapsed 8 mm (AM Ti-6Al-4V): reconstruction

Curved cage inserted collapsed through a small opening from behind, then expanded in the disc space to set height; it holds graft while the vertebrae fuse.

Catalog row `stryker-tritanium-x-expandable-cage` in [`../catalog.md`](../catalog.md). Process LPBF (Stryker's laser rapid manufacturing), material Ti-6Al-4V. **Fidelity B**: 12 x 32 mm and the 8 mm collapsed / 10 mm expanded heights are stated (S2); the expansion mechanism is not public and is not modeled.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`stryker-tritanium-x-expandable-cage.step`](stryker-tritanium-x-expandable-cage.step), [`stryker-tritanium-x-expandable-cage.stl`](stryker-tritanium-x-expandable-cage.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Tritanium X Expandable cages 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K183249.pdf) (US FDA, 2019-07-25) | US-gov public record | 510(k) summary |
| S2 | [Tritanium X TL Expandable Curved cage 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K200613.pdf) (US FDA, 2020-04-15) | US-gov public record | TL expandable curved cage: 12 x 32 mm, 8 to 10 mm |
| S3 | [FDA GUDID device records, brand Tritanium X (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22Tritanium%20X%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | sizes |
| S4 | [openFDA 510(k) database record for K183249 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K183249%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Banana outline, flat 8 mm height (collapsed state), two windows and teeth. Expansion in situ raises the height to 10 mm.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 32 mm | S2 (stated) | exact |
| `W` | 12 mm | S2 (stated) | exact |
| `H` | 8 mm | S2 (stated collapsed height; 10 mm expanded) | exact |
| `lordosis` | 0 deg | est.: collapsed body modeled without lordosis | +-6 |
| `radius_k` | 0.75 mm | est.: arc radius as a fraction of the chord | +-0.2 |
| `win_l` | 8 mm | est. | +-2 |
| `win_w` | 3.6 mm | est. | +-1 |
| `tooth_pitch` | 1.6 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 12 x 32 mm; 8 mm collapsed and 10 mm expanded (S2)

## Still guessed

- arc radius
- windows
- the whole expansion mechanism
- lordosis
- **Plausible, not from evidence:** banana outline
- **Plausible, not from evidence:** two windows
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** the expansion wedge and screw are not modeled: the cage is in its collapsed state; expanded it is 10 mm tall

## Model and FT-1

- Bounding box 34.0 × 15.7 × 8.0 mm, volume 2.7 cm³ (11.9 g in Ti-6Al-4V by handbook density; 7.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.38 (up axis z, height 8.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.02 (up axis z, height 8.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.596 (up axis y, height 15.69 mm)
- Fine features: smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: Full part fits FT-1; print whole.

## Printing it on FT-1

Fits FT-1 at full size; print the whole cage and the lattice coupon.

## Regulatory route

- Regulator: FDA 510(k) K183249 (2019-07); K200613 (2020-04)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (Tritanium is a randomized (stochastic) structure; a periodic Voronoi foam stands in for it)
- Sourced pore um: 450 (S1 (Tritanium family, TL) sell sheet: 400-500 um (midpoint))
- Sourced porosity pct: 60 (S1 (Tritanium family, TL) sell sheet: 55-65 % (midpoint))
- Modeled: cell 2.01 x 2.01 x 2.01 mm, strut 0.373 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 60.0 %, pore size 451 um (mean local thickness), largest sphere 827 um, mean void intercept 771 um
- FT-1 coupon [`print/lattice-coupon.stl`](print/lattice-coupon.stl) (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.373 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.451 mm full size: near FT-1's resolution (< 0.8 mm, est.)
