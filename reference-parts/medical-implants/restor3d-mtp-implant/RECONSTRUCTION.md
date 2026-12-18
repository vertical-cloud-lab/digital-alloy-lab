# restor3d MTP Implant, medium 1103-161420: 16 x 14 mm head, 20 mm stem (LPBF CoCrMo, K201393): reconstruction

Resurfaces the arthritic head of the first metatarsal (big-toe joint, hallux rigidus): the polished dome articulates against the base of the proximal phalanx, and the stem is pressed into the metatarsal.

Catalog row `restor3d-mtp-implant` in [`../catalog.md`](../catalog.md). Process LPBF (S1: laser powder bed fusion, one printed part), material CoCrMo. **Fidelity B**: restor3d's sizing table (S3) states the medium head width and height, reamer, stem length and drill, and the 0.75 mm head thickness; the stem diameter and the head's exact curvature are est.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `restor3d-mtp-implant.step`, `restor3d-mtp-implant.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [restor3d MTP Implant 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K201393.pdf) (US FDA, 2022-05-25) | US-gov public record | metatarsal head resurfacing, CoCr (Co28Cr6Mo) printed by LPBF as one part, mirror-polished phalanx-facing surface, press fit in the metatarsal |
| S2 | [GUDID record 1103-161420: CoCr MTP Implant, Medium (restor3d MTP, K201393)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%221103-161420%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | three sizes (small, medium, large); modeled: medium |
| S3 | [MTP Hemiarthroplasty Implant brochure (sizing options table)](https://www.restor3d.com/wp-content/uploads/2024/07/MTP-Hemiarthroplasty-Brochure.pdf) (restor3d, 2024) | copyrighted, cited only | medium: head width 16, head height 14, reamer diameter 20, stem length 20, drill diameter 5.5 mm; 0.75 mm thick head; porous TIDAL stem; plantar lip |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 0.75 mm spherical shell (inner radius 10 mm from the 20 mm reamer) trimmed to the 16 x 14 mm head oval, with a 5.5 mm round stem running 20 mm from the underside of the head (plain CadQuery).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `head_w` | 16 mm | S3 sizing table, medium (stated: head width 16 mm) | exact |
| `head_h` | 14 mm | S3 sizing table, medium (stated: head height 14 mm) | exact |
| `reamer_d` | 20 mm | S3 sizing table, medium (stated: reamer diameter 20 mm); taken as the head's inner sphere | exact |
| `head_t` | 0.75 mm | S3 (stated: 0.75 mm thick head) | exact |
| `stem_len` | 20 mm | S3 sizing table (stated: stem length 20 mm), measured here from the underside of the head at its center | exact |
| `stem_d` | 5.5 mm | est.: stem diameter taken equal to the 5.5 mm drill (S3); a press fit would be slightly larger | +-0.5 |
| `tip_chamfer` | 1 mm | est.: chamfer on the stem tip | +-0.5 |

## What the evidence pins down

- metatarsal head resurfacing implant in Co28Cr6Mo, LPBF as one part, polished articular surface (S1)
- three sizes; medium head 16 x 14 mm, 20 mm reamer, 20 mm stem, 5.5 mm drill, 0.75 mm head (S2, S3)

## Still guessed

- stem diameter and tip
- the head's exact curvature and outline (an oval trimmed from a sphere)
- the plantar lip and the porous stem structure
- **Plausible, not from evidence:** head as a uniform 0.75 mm shell on the 20 mm reamed sphere
- **Plausible, not from evidence:** round stem the size of the drill
- **Plausible, not from evidence:** porous TIDAL stem and the plantar lip drawn as plain solid / left out

## Model and FT-1

- Bounding box 16.0 × 14.0 × 20.8 mm, volume 0.6 cm³ (5.1 g in CoCrMo by handbook density; 1.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.786 (up axis y, height 14.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.07 (up axis y, height 14.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.99 (up axis y, height 14.0 mm)
- Fine features: none flagged
- Full-size section that fits: The whole implant, on its side.

## Printing it on FT-1

The whole part fits FT-1 at full size on D40 (39.8 mm, 15 mm tall). Lay it on its side, with the head's 14 mm height vertical; the polished dome is a post-processing step that a test print can skip.

## Regulatory route

- Regulator: FDA 510(k) K201393 (2022-05-25)
