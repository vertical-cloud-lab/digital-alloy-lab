# Zimmer Biomet G7 OsseoTi acetabular shell 110010245, 54 mm (shell size F), drawn multi-hole (additive Ti-6Al-4V, K140669): reconstruction

The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous surface and optional screws, and carries the liner that the femoral head articulates in.

Catalog row `zimmer-biomet-g7-osseoti-acetabular-shell` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; 2014 summary names no energy source), material Ti-6Al-4V. **Fidelity B**: the outer diameter of the modeled size (54 mm, shell size F) is stated in its GUDID record (S4, 110010245); the wall, porous layer and hole layout are estimates, and the lattice numbers are marketing values

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `zimmer-biomet-g7-osseoti-acetabular-shell.step`, `zimmer-biomet-g7-osseoti-acetabular-shell.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K140669, G7 OsseoTi Acetabular Shells](https://www.accessdata.fda.gov/cdrh_docs/pdf14/K140669.pdf) (US FDA (510(k) summary), 2014-12-11) | US-gov public record | Ti-6Al-4V per ASTM F2924, limited-hole and multi-hole designs |
| S2 | [OsseoTi Porous Metal Technology](https://www.zimmerbiomet.com/medical-professionals/common/our-science/osseoti-porous-metal.html) (Zimmer Biomet, 2024) | copyrighted, cited only | OsseoTi pore 475 um, porosity 70 % (marketing) |
| S3 | [510(k) summary K253515, OSS OsseoTi Sleeves and Augments](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K253515.pdf) (US FDA (510(k) summary), 2026-08-24) | US-gov public record | later OsseoTi change: 1.5 mm layer (related device) |
| S4 | [GUDID record 110010245: G7 OsseoTi Acetabular Shell, 54MM SHELL SIZE F LINER SIZE](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22110010245%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | outer diameter of the modeled size (54 mm shell, liner size F), filed under K140669; the record does not say whether 110010245 is the limited-hole or the multi-hole design (G7 OsseoTi shells are listed in two parallel 42-80 mm series, 110010239-258 and 110010259-278) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical shell at the 54 mm OD stated for 110010245 (S4), with a 5.0 mm wall and six radial holes in two rings of three (28 and 55 deg from the pole, the rings offset 60 deg), the wall and holes estimates for the class; the build checks that neighboring holes keep at least 1.5 mm of metal between them at the inner surface.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 54 mm | S4 GUDID 110010245 (stated: 54MM SHELL SIZE F LINER SIZE) | exact |
| `wall` | 5 mm | est.: comparable additive shells measure 5-6.4 mm overall (Trident II 4.96 mm, Delta TT 5.97 mm) | +-1 |
| `porous_layer` | 1.5 mm | est.: S3 gives 1.5 mm for the related OsseoTi sleeve layer; not for this shell | +-0.7 |
| `n_holes` | 6 count | est.: multi-hole variant; count not published | +-3 |
| `hole_polar_in` | 28 deg | est.: inner ring of three holes near the pole; layout not published | +-8 |
| `hole_polar_out` | 55 deg | est.: outer ring of three holes, offset 60 deg in azimuth from the inner ring, below the liner seat | +-8 |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm bone screws | +-0.3 |
| `apex_hole_d` | 6 mm | est.: apical hole for the introducer, typical of the cup family | +-1.5 |
| `rim_band` | 5 mm | est.: liner taper seat at the rim | +-2 |
| `rim_taper` | 9 deg | est.: liner taper half-angle | +-3 |
| `n_scallops` | 12 count | est.: anti-rotation scallops for the liner | +-4 |

## What the evidence pins down

- OD 54 mm (S4 GUDID 110010245: 54MM SHELL SIZE F LINER SIZE)
- Ti-6Al-4V (S1)
- OsseoTi pore 475 um and porosity 70 % (S2, marketing)

## Still guessed

- wall, porous-layer thickness, rim band and liner taper
- hole count and positions, and whether 110010245 is the limited-hole or the multi-hole design
- **Plausible, not from evidence:** 5 mm wall
- **Plausible, not from evidence:** six holes in two rings of three spread over the dome (the multi-hole layout is not published), at least 1.5 mm of metal between neighbors at the inner surface
- **Plausible, not from evidence:** liner taper band and scallops
- **Plausible, not from evidence:** porous layer drawn solid in the envelope

## Model and FT-1

- Bounding box 54.0 × 54.0 × 26.8 mm, volume 17.3 cm³ (76.4 g in Ti-6Al-4V by handbook density; 46.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.559x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.41 (up axis z, height 26.83 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.559 (up axis z, height 26.83 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.385 (up axis z, height 26.83 mm)
- Fine features: smallest wall 0.3 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest wall 0.168 mm at 0.559 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.224 mm at 0.559 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size

## Printing it on FT-1

The shell does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`) and the lattice coupon (`print/lattice-coupon.stl`) at full scale.

## Regulatory route

- Regulator: FDA 510(k) K140669 (2014-12-11)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (S2 describes a randomized (stochastic) CT-derived structure; a periodic Voronoi foam stands in)
- Sourced pore um: 475 (S2 (marketing, animal-study footnote))
- Sourced porosity pct: 70 (S2 (marketing))
- Sourced porous layer mm: 1.5 (est.: S3, related sleeve)
- Modeled: cell 1.85 x 1.85 x 1.85 mm, strut 0.283 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 70.1 %, pore size 476 um (mean local thickness), largest sphere 840 um, mean void intercept 809 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [10.0, 10.0, 6.5] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.283 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.476 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 14 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
