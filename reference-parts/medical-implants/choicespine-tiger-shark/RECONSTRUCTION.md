# ChoiceSpine TiGer Shark TL curved cage S-PT46-32106, 15 x 32 mm, 10 mm, 6 deg (EBM Ti-6Al-4V ELI): reconstruction

Placed through one side into the disc space (TLIF) and turned to lie across the front of the disc, it restores height and lordosis and holds graft while the vertebrae fuse.

Catalog row `choicespine-tiger-shark` in [`../catalog.md`](../catalog.md). Process EBM (S1), material Ti-6Al-4V ELI. **Fidelity B**: length, width, height and lordosis are one GUDID record's stated size (S3); the curved shape, the band width, the windows and the teeth are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `choicespine-tiger-shark.step`, `choicespine-tiger-shark.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [TiGer Shark System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K172816.pdf) (US FDA, 2018-01-26) | US-gov public record | EBM Ti-6Al-4V ELI per ASTM F3001 |
| S2 | [openFDA 510(k) database record for K172816 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K172816%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |
| S3 | [GUDID record S-PT46-32106: Tiger Shark,TL, 15x32x10,6DEG](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22S-PT46-32106%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | length, width, height and lordosis of the modeled size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Banana outline (medlib.interbody_cage) whose arc radius is solved so the footprint is 32 x 15 mm, cut by a 6 deg wedge across the width (convex side taller), with two graft windows and teeth stepping along the length.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 32 mm | S3 GUDID S-PT46-32106 (stated 32 mm length; end to end of the curve) | exact |
| `depth` | 15 mm | S3 GUDID S-PT46-32106 (stated 15 mm width); taken as the overall depth of the curved footprint, est. | exact |
| `H` | 10 mm | S3 GUDID S-PT46-32106 (stated 10 mm height); taken as the convex (anterior, tall) side, est. | exact |
| `lordosis` | 6 deg | S3 GUDID S-PT46-32106 (stated 6 deg) | exact |
| `band` | 11 mm | est.: width of the curved band, like the 11 mm straight TiGer Shark sizes in the same GUDID list | +-2 |
| `window_l` | 8 mm | est.: two graft windows along the band | +-2 |
| `window_w` | 4.6 mm | est.: about 40 % of the band width | +-1 |
| `window_x` | 6.5 mm | est.: window centers either side of the middle | +-2 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 32 mm long, 15 mm wide, 10 mm, 6 deg (S3, GUDID S-PT46-32106)
- EBM Ti-6Al-4V ELI (S1)

## Still guessed

- whether TL is curved
- band width and curvature
- whether 10 mm is the tall side
- windows
- teeth
- **Plausible, not from evidence:** curved (banana) TLIF footprint 15 mm deep with an 11 mm band
- **Plausible, not from evidence:** lordosis across the width, convex side taller
- **Plausible, not from evidence:** two graft windows
- **Plausible, not from evidence:** teeth across the band

## Model and FT-1

- Bounding box 32.0 × 15.0 × 10.0 mm, volume 2.4 cm³ (10.5 g in Ti-6Al-4V ELI by handbook density; 6.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis z, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.12 (up axis z, height 10.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.65 (up axis z, height 10.0 mm)
- Fine features: none flagged

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Print the whole cage lying on one endplate.

## Regulatory route

- Regulator: FDA 510(k) K172816 (2018-01)
