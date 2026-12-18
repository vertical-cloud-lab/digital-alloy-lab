# Stryker Trident II Tritanium acetabular shell, 54 mm Clusterhole (LPBF Ti-6Al-4V ELI, K161569): reconstruction

The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous Tritanium surface and optional screws, and carries the polyethylene or ceramic liner that the femoral head articulates in.

Catalog row `stryker-trident-ii-tritanium-acetabular-shell` in [`../catalog.md`](../catalog.md). Process LPBF (Stryker's laser rapid manufacturing), material Ti-6Al-4V ELI. **Fidelity B**: the outer diameter and the overall, dense and porous wall thicknesses are stated (S2, S3); hole positions, the apical hole and the liner seat are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `stryker-trident-ii-tritanium-acetabular-shell.step`, `stryker-trident-ii-tritanium-acetabular-shell.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K161569, Trident II Tritanium Acetabular Shells and 6.5 mm Low Profile Hex Screws](https://www.accessdata.fda.gov/cdrh_docs/pdf16/K161569.pdf) (US FDA (510(k) summary), 2016-10-14) | US-gov public record | material (Ti-6Al-4V ELI), 6.5 mm screws, laser rapid manufacturing (AM) of the shell |
| S2 | [Comparative analysis of conventionally and additively manufactured acetabular shells from a single manufacturer](https://doi.org/10.1186/s41205-024-00233-y) (Hothi H, Henckel J, Nicum A, Di Laura A, Schlueter-Brust K, Hart A; 3D Printing in Medicine, 2024) | CC BY-NC-ND 4.0, cited only | 54 mm shell: dense wall 3.8 mm, porous layer 1.12 mm; lattice medians (pore 0.36 mm, strut 0.36 mm, porosity 53.5 %) |
| S3 | [Comparative analysis of current 3D printed acetabular titanium implants](https://doi.org/10.1186/s41205-019-0052-0) (Dall'Ava L, Hothi H, Henckel J, Di Laura A, Shearing P, Hart A; 3D Printing in Medicine 5:15, 2019) | CC BY 4.0 | 54 mm shell: overall wall 4.955 mm (Table 2), five screw holes, lattice 1.04 mm; pore 521 um, strut 421 um, porosity 63 % |
| S4 | [Trident II acetabular system product page (Tritanium fixation data)](https://www.stryker.com/gb/en/joint-replacement/products/trident-ii.html) (Stryker, 2025) | copyrighted, cited only | Clusterhole pattern; Tritanium pore and porosity marketing values |
| S5 | [Trident II Tritanium Acetabular Shell Outcomes Study NCT02999009](https://clinicaltrials.gov/study/NCT02999009) (ClinicalTrials.gov, 2016) | public record | Registration: 383 enrolled, primary outcome no revision at 5 years |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical shell from the stated 54 mm OD and 4.955 mm overall wall (S3). The dense/porous split (3.8 + 1.12 mm, S2) is recorded for the lattice coupon. Holes are radial cylinders; positions are estimates, spaced so that neighbors keep at least 1.5 mm of metal between them at the inner surface (the build checks it).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 54 mm | S3 (stated, the 54 mm cup measured); S2 lists 54 mm as a nominal size | +-0.1 |
| `wall` | 4.955 mm | S3 Table 2, overall wall (dense + porous) | +-0.1 |
| `dense_wall` | 3.8 mm | S2, median dense wall of the 54 mm shell; S3 gives 3.97 mm | +-0.2 |
| `porous_layer` | 1.12 mm | S2, median porous layer of the 54 mm shell; S3 gives 1.04 mm | +-0.15 |
| `n_holes` | 5 count | S3 (stated: five screw holes on the 54 mm Clusterhole cup) | exact |
| `hole_d` | 6.9 mm | est.: clearance for S1's 6.5 mm screws | +-0.3 |
| `hole_polar_in` | 30 deg | est.: Clusterhole holes sit in one quadrant; a row of three about 30 deg from the pole; S4 names the pattern but positions are not published | +-10 |
| `hole_polar_out` | 55 deg | est.: a row of two about 55 deg from the pole, between the inner three | +-10 |
| `hole_spread` | 50 deg | est.: azimuth step between neighbors in a row, which leaves about 2.4 mm of metal between the inner three at the inner surface | +-8 |
| `apex_hole_d` | 6 mm | est.: threaded apical hole for the impactor, typical of the shell family | +-1.5 |
| `rim_band` | 5 mm | est.: liner seat (taper and locking band) at the rim | +-2 |
| `rim_taper` | 9 deg | est.: liner taper half-angle | +-3 |
| `n_scallops` | 12 count | est.: anti-rotation scallops for the polyethylene insert | +-4 |

## What the evidence pins down

- 54 mm OD and 4.96 mm overall wall (S3)
- 3.8 mm dense wall under a 1.1 mm porous layer (S2)
- five screw holes (S3)

## Still guessed

- the liner locking geometry
- hole positions and the exact apical feature
- **Plausible, not from evidence:** screw-hole positions (one cluster: three holes 30 deg from the pole and two 55 deg from it, at least 2.4 mm of metal between neighbors at the inner surface)
- **Plausible, not from evidence:** apical hole
- **Plausible, not from evidence:** liner taper band and 12 anti-rotation scallops
- **Plausible, not from evidence:** the porous layer is drawn as solid in the envelope; see the lattice section

## Model and FT-1

- Bounding box 54.0 × 54.0 × 26.8 mm, volume 17.3 cm³ (76.7 g in Ti-6Al-4V ELI by handbook density; 46.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.559x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.41 (up axis z, height 26.83 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.559 (up axis z, height 26.83 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.385 (up axis z, height 26.83 mm)
- Fine features: smallest wall 0.36 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest wall 0.201 mm at 0.559 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.36 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.201 mm at 0.559 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size

## Printing it on FT-1

The shell does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`: the dome inside a 35.8 mm circle, 15 mm tall, with the apical hole) and the lattice coupon (`print/lattice-coupon.stl`: the 1.1 mm Voronoi layer on a 3.8 mm dense disc, the cup's wall at full scale).

## Regulatory route

- Regulator: FDA 510(k) K161569 (2016-10-14)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (Tritanium is a randomized (stochastic) open-cell structure (S2, S3); a periodic Voronoi foam stands in for it)
- Sourced pore um: 360 (S2, median pore size of the 54 mm shell (S3: 521 um; S4: about 434 um))
- Sourced porosity pct: 53.5 (S2, median porosity of the 54 mm shell (S3: 63 %; S4: about 60 %))
- Sourced strut um: 360 (S2, median strut size (S3: 421 um); not used in the solve, compared below)
- Sourced porous layer mm: 1.12 (S2)
- Modeled: cell 1.69 x 1.69 x 1.69 mm, strut 0.349 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 53.6 %, pore size 359 um (mean local thickness), largest sphere 688 um, mean void intercept 598 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [10.0, 10.0, 4.92] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.349 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.359 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 13.9 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
