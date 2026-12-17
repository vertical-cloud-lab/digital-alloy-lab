# restor3d MTP Implant, first metatarsal head resurfacing, typical 14 mm size (LPBF CoCrMo, K201393): reconstruction

Resurfaces the arthritic head of the first metatarsal (big-toe joint, hallux rigidus): the polished dome articulates against the base of the proximal phalanx, and the stem is pressed into the metatarsal.

Catalog row `restor3d-mtp-implant` in [`../catalog.md`](../catalog.md). Process LPBF (S1: laser powder bed fusion, one printed part), material CoCrMo. **Fidelity D**: S1 gives the type, material, process and polish but no dimensions; the cap and stem are a typical part of the class

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `restor3d-mtp-implant.step`, `restor3d-mtp-implant.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [restor3d MTP Implant 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K201393.pdf) (US FDA, 2022-05-25) | US-gov public record | metatarsal head resurfacing, CoCr (Co28Cr6Mo) printed by LPBF as one part, mirror-polished phalanx-facing surface, press fit in the metatarsal |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Spherical cap (14 mm base, 9.5 mm radius) on a 1.2 mm rim, with a tapered stem and four fins (plain CadQuery).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `cap_d` | 14 mm | est.: diameter of the articular cap for a first metatarsal head; no sizes in S1 | +-3 |
| `dome_r` | 9.5 mm | est.: radius of curvature of the domed articular surface | +-2 |
| `rim_t` | 1.2 mm | est.: cylindrical rim under the dome | +-0.5 |
| `stem_len` | 9 mm | est.: press-fit stem into the metatarsal | +-3 |
| `stem_d0` | 4.5 mm | est.: stem diameter at the cap | +-1 |
| `stem_d1` | 3 mm | est.: stem diameter at the tip | +-1 |
| `fin_t` | 0.9 mm | est.: two anti-rotation fins along the stem | +-0.3 |
| `fin_w` | 2 mm | est.: fin height off the stem surface | +-0.8 |

## What the evidence pins down

- metatarsal head resurfacing implant in Co28Cr6Mo, LPBF as one part, polished articular surface (S1)

## Still guessed

- all dimensions and the size range
- stem shape and fixation features
- whether the bone-facing side is porous
- **Plausible, not from evidence:** 14 mm cap with a 9.5 mm dome radius
- **Plausible, not from evidence:** short tapered stem with two pairs of fins
- **Plausible, not from evidence:** a solid underside (any porous or textured bone face is not described)

## Model and FT-1

- Bounding box 14.0 × 14.0 × 13.3 mm, volume 0.6 cm³ (4.7 g in CoCrMo by handbook density; 1.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.829 (up axis z, height 13.27 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.13 (up axis z, height 13.27 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.13 (up axis z, height 13.27 mm)
- Fine features: none flagged

## Printing it on FT-1

Fits FT-1 at full size (D25 or D40, stem up or down). Print the whole implant; the polished dome is a post-processing step that a test print can skip.

## Regulatory route

- Regulator: FDA 510(k) K201393 (2022-05-25)
