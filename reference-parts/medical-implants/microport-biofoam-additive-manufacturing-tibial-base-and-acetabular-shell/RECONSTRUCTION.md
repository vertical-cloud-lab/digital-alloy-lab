# MicroPort DYNASTY BIOFOAM acetabular shell DBFPGE54, 54 mm primary, group E (BIOFOAM additive manufacturing, K170288): reconstruction

The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous BIOFOAM surface and optional screws, and carries the liner that the femoral head articulates in.

Catalog row `microport-biofoam-additive-manufacturing-tibial-base-and-acetabular-shell` in [`../catalog.md`](../catalog.md). Process additive manufacturing (BIOFOAM; process not detailed), material Ti-6Al-4V. **Fidelity B**: the outer diameter of the drawn shell (54 mm) is stated in its GUDID record (S2, DBFPGE54); the wall, holes, rim and porous layer are estimates, and the row's tibial bases (not drawn) have only size numbers in GUDID

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `microport-biofoam-additive-manufacturing-tibial-base-and-acetabular-shell.step`, `microport-biofoam-additive-manufacturing-tibial-base-and-acetabular-shell.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K170288, BIOFOAM Additive Manufacturing](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K170288.pdf) (US FDA (510(k) summary), 2017-06-15) | US-gov public record | process change to additive manufacturing for BIOFOAM devices, including the DYNASTY BIOFOAM shell |
| S2 | [GUDID record DBFPGE54: DYNASTY BF SHELL PRIMARY 54MM GROUP E](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22DBFPGE54%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | outer diameter of the drawn shell (Outer Diameter=54 Millimeter; primary shell, group E); the DYNASTY BF shells are listed 46-68 mm (primary) and 46-76 mm (revision). The record lists no 510(k), so it does not say whether the shell is made by the additive process |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical shell at the 54 mm OD stated for DYNASTY BF shell DBFPGE54 (S2) (medlib.acetabular_shell), with an estimated 5 mm wall, three radial screw holes 40 deg from the pole and 40 deg apart, an apex hole, a liner taper band and twelve scallops; the build checks that neighboring holes keep at least 1.5 mm of metal between them at the inner surface. The row's ADVANCE and EVOLUTION tibial bases are not drawn: their GUDID records give only size numbers.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 54 mm | S2 GUDID DBFPGE54 (stated: 54MM, Outer Diameter=54 Millimeter, group E) | exact |
| `wall` | 5 mm | est.: comparable porous shells measure 5-6.4 mm overall (Trident II 4.96 mm, Delta TT 5.97 mm) | +-1 |
| `n_holes` | 3 count | est.: a primary shell with a small superior cluster of screw holes; count not published | +-2 |
| `hole_polar` | 40 deg | est.: the cluster sits 40 deg from the pole; layout not published | +-10 |
| `hole_step` | 40 deg | est.: azimuth step between neighboring holes, which leaves about 2.8 mm of metal between them at the inner surface | +-8 |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm bone screws | +-0.3 |
| `apex_hole_d` | 6 mm | est.: apical hole for the introducer, typical of the cup family | +-1.5 |
| `rim_band` | 5 mm | est.: liner taper seat at the rim | +-2 |
| `rim_taper` | 9 deg | est.: liner taper half-angle | +-3 |
| `n_scallops` | 12 count | est.: anti-rotation scallops for the liner | +-4 |

## What the evidence pins down

- OD 54 mm (S2 GUDID DBFPGE54: DYNASTY BF SHELL PRIMARY 54MM GROUP E, Outer Diameter=54 Millimeter)
- BIOFOAM devices moved to additive manufacturing (S1)

## Still guessed

- wall, rim band and liner taper
- hole count and positions
- porous layer (no pore size or porosity is sourced)
- material (not read)
- whether DBFPGE54 is made by the additive process (its record lists no 510(k))
- the tibial bases of the row are not drawn
- **Plausible, not from evidence:** 5 mm wall
- **Plausible, not from evidence:** three screw holes in a superior cluster, with about 2.8 mm of metal between neighbors at the inner surface
- **Plausible, not from evidence:** apex hole
- **Plausible, not from evidence:** liner taper band and scallops
- **Plausible, not from evidence:** porous BIOFOAM layer drawn solid in the envelope

## Model and FT-1

- Bounding box 54.0 × 54.0 × 26.8 mm, volume 17.8 cm³ (78.9 g in Ti-6Al-4V by handbook density; 47.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.559x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.41 (up axis z, height 26.83 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.559 (up axis z, height 26.83 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.385 (up axis z, height 26.83 mm)
- Fine features: smallest channel/hole 0.559 mm at 0.559 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.55x, on D40 (39.8 mm, 15 mm tall). Print a full-size section of the polar cap; the apex hole, the screw holes and the liner taper seat are the features to check.

## Regulatory route

- Regulator: FDA 510(k) K170288 (2017-06-15)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 14 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
