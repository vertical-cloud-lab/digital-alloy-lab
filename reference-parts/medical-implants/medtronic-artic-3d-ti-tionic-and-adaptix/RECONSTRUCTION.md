# Medtronic ARTiC-L 3D Ti cage 56301105, 12 x 30 mm, 11 mm, 5 deg (AM Ti-6Al-4V ELI): reconstruction

Placed in the disc space from behind (posterior or transforaminal lumbar interbody fusion), it restores disc height and lordosis and holds bone graft while the vertebrae fuse; pedicle screws and rods carry most of the load.

Catalog row `medtronic-artic-3d-ti-tionic-and-adaptix` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; process not named), material Ti-6Al-4V ELI. **Fidelity B**: width, length, height and lordosis are one GUDID record's stated size (S6); nose, windows and teeth are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `medtronic-artic-3d-ti-tionic-and-adaptix.step`, `medtronic-artic-3d-ti-tionic-and-adaptix.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [ARTiC-L/XL 3D Ti with TiONIC 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K171689.pdf) (US FDA, 2017-10-05) | US-gov public record | ARTiC-L 3D Ti with TiONIC: AM Ti-6Al-4V ELI per ASTM F3001 |
| S2 | [ARTiC 3D Ti 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K190959.pdf) (US FDA, 2019-07-03) | US-gov public record | 510(k) summary |
| S3 | [Adaptix Interbody System with Titan nanoLOCK 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K201267.pdf) (US FDA, 2020-08-26) | US-gov public record | 510(k) summary |
| S4 | [GUDID device descriptions, ARTiC (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22ARTiC%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | the ARTiC size list (brand search) |
| S5 | [openFDA 510(k) database record for K171689 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K171689%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |
| S6 | [GUDID record 56301105: ARTiC-L 3D Ti Spinal System with TiONIC Technology, SPACER 56301105 12W 30MM X 11MM 5 DG TI](https://api.fda.gov/device/udi.json?search=version_or_model_number:%2256301105%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | width, length, height and lordosis of the modeled size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Bullet outline extruded and cut by the lordotic wedge; central window and teeth cut from it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 30 mm | S6 GUDID 56301105 (stated 30 mm length) | exact |
| `W` | 12 mm | S6 GUDID 56301105 (stated 12W) | exact |
| `H` | 11 mm | S6 GUDID 56301105 (stated 11 mm height); taken as the tall end, est. | exact |
| `lordosis` | 5 deg | S6 GUDID 56301105 (stated 5 deg) | exact |
| `window_l` | 15 mm | est.: central graft window, about 50 % of the length | +-3 |
| `window_w` | 6 mm | est.: about 50 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 12 mm wide, 30 mm long, 11 mm, 5 deg (S6, GUDID 56301105)

## Still guessed

- whether 11 mm is the tall end
- nose shape
- window sizes
- porous endplate structure
- **Plausible, not from evidence:** bullet nose
- **Plausible, not from evidence:** central graft window
- **Plausible, not from evidence:** endplate teeth
- **Plausible, not from evidence:** inserter hole

## Model and FT-1

- Bounding box 30.0 × 12.0 × 11.0 mm, volume 2.1 cm³ (9.4 g in Ti-6Al-4V ELI by handbook density; 5.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1 (up axis z, height 11.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.14 (up axis z, height 11.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.663 (up axis z, height 11.0 mm)
- Fine features: none flagged

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Print the whole cage lying on one endplate.

## Regulatory route

- Regulator: FDA 510(k) K171689 (2017-10); K201267 (2020-08)
