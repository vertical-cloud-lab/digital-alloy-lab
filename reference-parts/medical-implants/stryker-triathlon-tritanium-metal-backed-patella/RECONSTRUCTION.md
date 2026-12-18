# Stryker Triathlon Tritanium metal-backed patella: titanium back and pegs, 39 x 35 mm oval (polyethylene dome not modeled): reconstruction

Resurfaces the underside of the kneecap in a total knee: the porous titanium back and pegs (the printed part modeled here) grow into the cut patella, while the polyethylene dome molded onto the back glides in the femoral trochlear groove.

Catalog row `stryker-triathlon-tritanium-metal-backed-patella` in [`../catalog.md`](../catalog.md). Process AMagine laser powder bed fusion (Tritanium) for the back; the UHMWPE dome is molded on afterwards and is not modeled, material CP Ti. **Fidelity C**: the outline is a published trial size (S2) rather than the implant, the pegs are stated by count only, and the back-plate thickness is an estimate; a figure-grade envelope

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `stryker-triathlon-tritanium-metal-backed-patella.step`, `stryker-triathlon-tritanium-metal-backed-patella.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K132624, Triathlon Tritanium Metal-Backed Patella](https://www.accessdata.fda.gov/cdrh_docs/pdf13/K132624.pdf) (US FDA (510(k) summary), 2013-11-26) | US-gov public record | CP Ti plus UHMWPE, porous face, three porous pegs |
| S2 | [Triathlon Knee System surgical protocol compendium (incl. Tritanium cementless chapter and baseplate addendum)](https://stryker.com/content/dam/stryker/joint-replacement/training-and-education/orthopaedic-fellows-summit/resources/1--knees/3.pdf) (Stryker, 2023) | copyrighted, cited only | asymmetric trial size 35 x 39 x 10 mm |
| S3 | [Triathlon Tritanium Cone Augments design rationale brochure (TRITS-PG-6)](https://stryker.com/content/dam/stryker/joint-replacement/training-and-education/2023-jr-fellows-summit/resources/TRITS-PG-6_Rev-1_21969.pdf) (Stryker, 2019) | copyrighted, cited only | pore 458 um, porosity 64 %, layer 1.212 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The printed titanium part only: an elliptical back plate with three tapered pegs on the bone side. The polyethylene dome molded onto it is not part of the printed part and is left out.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `SI` | 35 mm | S2 asymmetric patella trial 5551-T-350 (trial size, est. for the implant) | +-1 |
| `ML` | 39 mm | S2 same trial | +-1 |
| `T` | 10 mm | S2 same trial (overall thickness with the polyethylene dome, pegs excluded; est.); not modeled: the dome is not printed | +-1 |
| `t_back` | 3 mm | est.: metal back plate and porous layer | +-1 |
| `peg_d` | 6 mm | est.: peg root diameter | +-1.5 |
| `peg_len` | 7 mm | est.: peg length | +-2 |
| `peg_r` | 11 mm | est.: peg circle radius on the back | +-3 |

## What the evidence pins down

- 35 x 39 x 10 mm size (S2, trial)
- three pegs (S1)
- pore 458 um, porosity 64 % (S3)

## Still guessed

- peg dimensions
- back plate thickness
- whether the back follows the asymmetric outline of the trial
- **Plausible, not from evidence:** back plate thickness
- **Plausible, not from evidence:** peg size and circle
- **Plausible, not from evidence:** oval outline as a plain (symmetric) ellipse
- **Plausible, not from evidence:** the porous face is drawn solid

## Model and FT-1

- Bounding box 39.0 × 35.0 × 10.0 mm, volume 3.6 cm³ (16.5 g in CP Ti by handbook density; 9.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis z, height 9.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.918 (up axis z, height 9.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.533 (up axis z, height 9.99 mm)
- Fine features: smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: none needed: the whole titanium back fits T3 at full size

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall). Lay it plate down with the pegs up. The polyethylene dome is molded on after printing, so it is not part of the printed part.

## Regulatory route

- Regulator: FDA 510(k) K132624 (2013-11-26)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (Tritanium is a randomized (stochastic) structure; a periodic Voronoi foam stands in for it (S3))
- Sourced pore um: 458 (S3 stated (est. transfer from the cones))
- Sourced porosity pct: 64 (S3 stated (est. transfer))
- Sourced porous layer mm: 1.212 (S3 stated (est. transfer))
- Modeled: cell 1.91 x 1.91 x 1.91 mm, strut 0.33 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 64.0 %, pore size 460 um (mean local thickness), largest sphere 805 um, mean void intercept 774 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 2.2] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.33 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.46 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/back-and-pegs.stl` ([preview](print/back-and-pegs.png)) | 39 x 35 x 10 | T3 | the three pegs and the 3 mm metal back at full size, without the molded polyethylene dome: the part that is printed |
