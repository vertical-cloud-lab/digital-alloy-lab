# Stryker Triathlon Tritanium tibial baseplate, size 5 (about 74 x 49 mm, AM titanium): reconstruction

The cementless tibial component of a total knee: it sits on the cut proximal tibia, bone grows into its porous underside, keel and pegs, and it locks the polyethylene insert that the femoral component rides on.

Catalog row `stryker-triathlon-tritanium-tibial-baseplate` in [`../catalog.md`](../catalog.md). Process AMagine laser powder bed fusion (Tritanium), material CP Ti. **Fidelity C**: the footprint comes from a size table (S2) for the same outline, but the table is the all-poly tibia, not the Tritanium baseplate itself, and the keel and pegs are scaled from nothing published; the envelope is a figure-grade estimate

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `stryker-triathlon-tritanium-tibial-baseplate.step`, `stryker-triathlon-tritanium-tibial-baseplate.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K123486, Triathlon Tritanium Tibial Baseplate](https://www.accessdata.fda.gov/cdrh_docs/pdf12/K123486.pdf) (US FDA (510(k) summary), 2013-05-03) | US-gov public record | sizes 1-8 |
| S2 | [Triathlon Knee System surgical protocol compendium (incl. Tritanium cementless chapter and baseplate addendum)](https://stryker.com/content/dam/stryker/joint-replacement/training-and-education/orthopaedic-fellows-summit/resources/1--knees/3.pdf) (Stryker, 2023) | copyrighted, cited only | M/L and A/P size table, four cruciform pegs, 1/8 in peg drill |
| S3 | [Triathlon Tritanium Cone Augments design rationale brochure (TRITS-PG-6)](https://stryker.com/content/dam/stryker/joint-replacement/training-and-education/2023-jr-fellows-summit/resources/TRITS-PG-6_Rev-1_21969.pdf) (Stryker, 2019) | copyrighted, cited only | pore 458 um, porosity 64 %, porous layer 1.212 mm |
| S4 | [Continued Stabilization of a Cementless 3D-Printed Total Knee Arthroplasty: Five-Year Results of a Randomized Controlled Trial Using RSA](https://doi.org/10.2106/JBJS.23.00221) (van der Lelij TJN, Marang-van de Mheen PJ, Kaptein BL, Toksvig-Larsen S, Nelissen RGHH; J Bone Joint Surg Am 105(21):1686-1694, 2023) | CC BY 4.0 | four pegs, 3D printed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Kidney outline extruded as a plate with a locking rim, a tapered keel with wings and four tapered pegs from medlib.tibial_baseplate.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 74 mm | S2 size-5 M/L x A/P table (all-poly tibia, same profile; est. for the Tritanium baseplate) | +-2 |
| `AP` | 49 mm | S2 size-5 M/L x A/P table (all-poly tibia, same profile; est. for the Tritanium baseplate) | +-2 |
| `t_plate` | 3 mm | est.: tray plate thickness; trays are 2-4 mm at the plate | +-1 |
| `rim_h` | 3 mm | est.: insert locking rim height | +-1 |
| `keel_d` | 16 mm | est.: keel root diameter; typical for a stemmed tray | +-3 |
| `keel_len` | 38 mm | est.: keel length below the plate | +-5 |
| `wing_span` | 26 mm | est.: keel wing (fin) span | +-6 |
| `peg_d` | 7 mm | est.: peg root diameter | +-1.5 |
| `peg_len` | 14 mm | est.: peg length | +-4 |

## What the evidence pins down

- size 5 footprint about 74 x 49 mm (S2, shared profile)
- four pegs (S2, S4)
- porous layer 1.2 mm, pore 458 um, porosity 64 % (S3)

## Still guessed

- keel geometry
- peg shape and spacing
- the solid versus porous split on the underside
- **Plausible, not from evidence:** keel root diameter, length and wings
- **Plausible, not from evidence:** peg diameter, length and positions
- **Plausible, not from evidence:** plate thickness
- **Plausible, not from evidence:** rim
- **Plausible, not from evidence:** the porous layers are drawn solid in the envelope

## Model and FT-1

- Bounding box 74.0 × 48.5 × 44.0 mm, volume 16.4 cm³ (73.8 g in CP Ti by handbook density; 43.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.341x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.25 (up axis z, height 44.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.341 (up axis z, height 44.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.281 (up axis z, height 44.0 mm)
- Fine features: smallest wall 0.136 mm at 0.341 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.136 mm at 0.341 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 36 x 30 mm window of the plate with one peg fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.34x, on D40 (39.8 mm, 15 mm tall). Print the tray-and-keel-root-11mm piece (the whole tray at full size with the root of its keel and pegs, cut flat) on T3, and the lattice coupon at full size.

## Regulatory route

- Regulator: FDA 510(k) K123486 (2013-05-03)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (Tritanium is a randomized (stochastic) structure; a periodic Voronoi foam stands in for it (S3))
- Sourced pore um: 458 (S3 stated (Tritanium averages))
- Sourced porosity pct: 64 (S3 stated)
- Sourced porous layer mm: 1.212 (S3 stated (cone brochure averages; est. for the baseplate))
- Modeled: cell 1.91 x 1.91 x 1.91 mm, strut 0.33 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 64.0 %, pore size 460 um (mean local thickness), largest sphere 805 um, mean void intercept 774 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 2.2] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.33 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.46 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/tray-and-keel-root-11mm.stl` ([preview](print/tray-and-keel-root-11mm.png)) | 74 x 46.8 x 10.9 | T3 | the whole tray at full size with the root 7.9 mm of its keel and pegs (cut flat there): the plate, its porous underside and the junction where the keel meets the plate; the 48.5 mm depth is trimmed to 46.8 mm |
