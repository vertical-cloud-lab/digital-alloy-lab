# K2M Cascadia Lateral 3D interbody, 22 x 55 mm, 15 mm, 8 deg (AM titanium alloy): reconstruction

Long cage placed from the patient's side (lateral lumbar interbody fusion) so it rests on the strong outer rim of the vertebrae and spans the disc space.

Catalog row `k2m-cascadia-lateral-3d-interbody` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; process not named), material Ti-6Al-4V. **Fidelity B**: 22 x 55 mm, 15 mm and 8 deg are stated GUDID values (S7); windows, corner radius and teeth are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `k2m-cascadia-lateral-3d-interbody.step`, `k2m-cascadia-lateral-3d-interbody.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Cascadia Interbody System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf15/K150481.pdf) (US FDA, 2015-08-20) | US-gov public record | 510(k) summary |
| S2 | [Cascadia TL 3D Interbody System sell sheet](https://www.stryker.com/content/dam/stryker/spine/products/cascadiatl/resources/CASCADIA%20TL%20Sell%20Sheet.pdf) (Stryker (K2M), 2021) | copyrighted, cited only | channel width |
| S3 | [CASCADIA Lateral 3D Interbody System sell sheet](https://www.stryker.com/content/dam/stryker/spine/campaigns/niagara/resources/CASCADIA-Lateral-3D-Sell-Sheet.pdf) (Stryker (K2M), 2020) | copyrighted, cited only | sell sheet |
| S4 | [CASCADIA AN 3D Interbody System sell sheet](https://www.stryker.com/content/dam/stryker/spine/products/cascadia-an-3d/resources/CASCADIA%20AN%203D%20Sell%20Sheet.pdf) (Stryker (K2M), 2021) | copyrighted, cited only | AN footprints and heights |
| S5 | [Cascadia TL 3D page (EMEA)](https://stryker.com/pl/en/spine/products/cascadia-tl/index-emea.html) (Stryker, 2021) | copyrighted, cited only | about 70 % porosity |
| S6 | [CASCADIA Interbody System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K172941.pdf) (US FDA, 2018-02-12) | US-gov public record | 510(k) summary |
| S7 | [FDA GUDID device records, brand Cascadia (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22Cascadia%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | GUDID: 22 x 55 mm, 15 mm, 8 deg |
| S8 | [openFDA 510(k) database record for K150481 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K150481%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded rectangle, lordotic wedge across the width, two graft windows, teeth.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 55 mm | S7 GUDID (stated) | exact |
| `W` | 22 mm | S7 GUDID (stated) | exact |
| `H` | 15 mm | S7 GUDID (stated); taken as the tall edge (est.) | exact |
| `lordosis` | 8 deg | S3, S7 (stated) | exact |
| `corner_r` | 5 mm | est. | +-2 |
| `win_l` | 20 mm | est. | +-4 |
| `win_w` | 12 mm | est. | +-2 |
| `tooth_pitch` | 1.6 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 22 x 55 mm, 15 mm, 8 deg (S7)
- channels and porosity (S2, S5)

## Still guessed

- window layout
- corner radius
- **Plausible, not from evidence:** corner radius
- **Plausible, not from evidence:** two windows with a central bridge
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** hourglass and channels not drawn

## Model and FT-1

- Bounding box 55.0 × 22.0 × 15.0 mm, volume 9.3 cm³ (41.4 g in Ti-6Al-4V by handbook density; 25.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.733x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.733 (up axis z, height 15.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.633 (up axis z, height 15.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.368 (up axis z, height 15.0 mm)
- Fine features: smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.293 mm at 0.733 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: Half-length section (22 x 27 mm) at full size on T3.

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.73x, on T3 (112 x 51 mm, 11 mm tall). Laid flat it is too tall for T3 and too long for D40. Print the half-length piece (print/half-length.stl) at full size, and the lattice coupon (print/lattice-coupon.stl).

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

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/half-length.stl` ([preview](print/half-length.png)) | 27.6 x 22 x 15 | D40 | half of the lateral cage at full size and full height: both toothed endplates, the graft window and the lattice walls |
