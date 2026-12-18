# Medyssey NeckTune SA cervical cage plate, about 15 x 8 mm (Ti-6Al-4V ELI, ASTM F3001; PEEK spacer not modeled): reconstruction

The titanium front plate of a stand-alone anterior cervical cage: it sits on the PEEK spacer in the disc space and takes the two screws and the locking plate that hold the cage to the vertebrae.

Catalog row `medyssey-necktune-sa-cervical-cage-plate` in [`../catalog.md`](../catalog.md). Process powder bed fusion (ASTM F3001; method not stated), material Ti-6Al-4V ELI (ASTM F3001). **Fidelity D**: the printed plate is stated (S1) but no dimension is public; sized from typical cervical stand-alone cages

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `medyssey-necktune-sa-cervical-cage-plate.step`, `medyssey-necktune-sa-cervical-cage-plate.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NeckTune SA Cervical Cage 510(k) summary (K262726)](https://www.accessdata.fda.gov/cdrh_docs/pdf26/K262726.pdf) (US FDA, 2026-09-29) | US-gov public record | printed Ti-6Al-4V ELI plate (ASTM F3001) on a PEEK spacer; two screws |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

CadQuery: a filleted rectangular plate with two angled screw holes (`medlib.cyl_between`) and a counterbored central seat for the locking plate.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `W` | 15 mm | est.: typical cervical stand-alone cage width (14 to 18 mm) | +-2 |
| `H` | 8 mm | est.: plate height for a mid-size cage (cages 5 to 12 mm tall) | +-2 |
| `T` | 3.5 mm | est.: anterior plate thickness | +-1 |
| `corner_r` | 2.5 mm | est. | +-1 |
| `screws` | 2 count | S1 (stated: two fixation screws) | exact |
| `screw_hole_d` | 4.3 mm | est.: hole for a 4.0 mm cervical screw | +-0.5 |
| `screw_x` | 3.8 mm | est.: hole offset from the midline | +-1 |
| `screw_angle` | 35 deg | est.: one screw up and one down, from the plate normal | +-10 |
| `lock_seat_d` | 5.5 mm | est.: seat for the locking plate | +-1 |
| `lock_seat_depth` | 1 mm | est. | +-0.5 |
| `lock_hole_d` | 2.2 mm | est.: hole for the locking plate's post | +-0.5 |

## What the evidence pins down

- plate and locking plate are Ti-6Al-4V ELI to ASTM F3001 on a PEEK spacer (S1)
- two fixation screws (S1)

## Still guessed

- every dimension
- plate outline and how it attaches to the spacer
- screw hole angles
- locking plate form
- the PEEK spacer, the locking plate and the screws are not modeled
- **Plausible, not from evidence:** rounded rectangular anterior plate
- **Plausible, not from evidence:** two screw holes, one angled up and one down
- **Plausible, not from evidence:** central seat for the locking plate

## Model and FT-1

- Bounding box 15.0 × 8.0 × 3.5 mm, volume 0.2 cm³ (None g in Ti-6Al-4V ELI (ASTM F3001) by handbook density; 0.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 3.14 (up axis z, height 3.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 2.32 (up axis z, height 3.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.35 (up axis y, height 8.0 mm)
- Fine features: none flagged

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall) and D25 (24.8 mm, 15 mm tall). Lay it on its back face; the two angled screw holes and the lock seat are the features to check.

## Regulatory route

- Regulator: FDA 510(k) K262726 (2026-09)
