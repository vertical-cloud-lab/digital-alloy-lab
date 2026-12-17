# K2M Cascadia AN 3D interbody, 10 x 28 mm, 10 mm, 6 deg (AM titanium alloy): reconstruction

Small lumbar interbody cage with a convex outline placed from the front or oblique approach to restore disc height and hold graft until fusion.

Catalog row `k2m-cascadia-an-3d-interbody` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; process not named), material Ti-6Al-4V. **Fidelity B**: 10 x 28 mm, 10 mm are stated sell-sheet sizes (S4) and 6 deg is the GUDID value (S7); the oval outline, windows and teeth are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `k2m-cascadia-an-3d-interbody.step`, `k2m-cascadia-an-3d-interbody.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Cascadia Interbody System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf15/K150481.pdf) (US FDA, 2015-08-20) | US-gov public record | 510(k) summary |
| S2 | [Cascadia TL 3D Interbody System sell sheet](https://www.stryker.com/content/dam/stryker/spine/products/cascadiatl/resources/CASCADIA%20TL%20Sell%20Sheet.pdf) (Stryker (K2M), 2021) | copyrighted, cited only | TL footprints, heights, lordosis, channel size |
| S3 | [CASCADIA Lateral 3D Interbody System sell sheet](https://www.stryker.com/content/dam/stryker/spine/campaigns/niagara/resources/CASCADIA-Lateral-3D-Sell-Sheet.pdf) (Stryker (K2M), 2020) | copyrighted, cited only | channel size, roughness, lordosis options |
| S4 | [CASCADIA AN 3D Interbody System sell sheet](https://www.stryker.com/content/dam/stryker/spine/products/cascadia-an-3d/resources/CASCADIA%20AN%203D%20Sell%20Sheet.pdf) (Stryker (K2M), 2021) | copyrighted, cited only | sell sheet: footprint, 7-15 mm heights, channels |
| S5 | [Cascadia TL 3D page (EMEA)](https://stryker.com/pl/en/spine/products/cascadia-tl/index-emea.html) (Stryker, 2021) | copyrighted, cited only | about 70 % porosity |
| S6 | [CASCADIA Interbody System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K172941.pdf) (US FDA, 2018-02-12) | US-gov public record | 510(k) summary |
| S7 | [FDA GUDID device records, brand Cascadia (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22Cascadia%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | GUDID: 6 deg |
| S8 | [openFDA 510(k) database record for K150481 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K150481%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Oval outline extruded, lordotic wedge, two graft windows, teeth.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 28 mm | S4 sell sheet (stated) | exact |
| `W` | 10 mm | S4 sell sheet (stated) | exact |
| `H` | 10 mm | S4 sell sheet (stated 7-15 mm); taken as the tall end (est.) | exact |
| `lordosis` | 6 deg | S7 GUDID (stated) | exact |
| `win_l` | 8 mm | est. | +-2 |
| `win_w` | 5 mm | est. | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 10 x 28 mm, 10 mm (S4); 6 deg (S7)
- 300-500 um channels, about 70 % porosity (S4, S5)

## Still guessed

- outline
- windows
- which end is taller
- **Plausible, not from evidence:** oval convex outline (the sources say convex/kidney)
- **Plausible, not from evidence:** two windows
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** channels and reverse hourglass not drawn

## Model and FT-1

- Bounding box 28.0 × 10.0 × 10.0 mm, volume 1.2 cm³ (5.2 g in Ti-6Al-4V by handbook density; 3.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis y, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.28 (up axis z, height 10.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.743 (up axis z, height 10.0 mm)
- Fine features: smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: Full part fits FT-1; print whole.

## Printing it on FT-1

Fits FT-1 at full size; print the whole cage and the lattice coupon.

## Regulatory route

- Regulator: FDA 510(k) K150481 (2015-08); K160547 (2016-03); K172009 (2017-12); K172941 (2018-02)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **cubic** (orthogonal channels crossed by windows; simple cubic cell is the nearest regular cell (est.))
- Sourced pore um: 400 (S2 sell sheet: 300-500 um channel width (a channel, not a measured pore))
- Sourced porosity pct: 70 (S5 regional page (about 70 %))
- Modeled: cell 0.463 x 0.463 x 0.463 mm, strut 0.19 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 70.1 %, pore size 399 um (mean local thickness), largest sphere 462 um, mean void intercept 315 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.19 mm full size: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.399 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.)
