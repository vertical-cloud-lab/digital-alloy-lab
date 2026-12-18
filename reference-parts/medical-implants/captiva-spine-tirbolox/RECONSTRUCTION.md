# Captiva Spine TirboLOX-L 3D lordotic cage 19169-3011, 30 x 9.5 mm, 11 mm, 6 deg (3D-printed Ti-6Al-4V ELI): reconstruction

Placed in the disc space from behind (PLIF), usually in pairs, it restores disc height and holds bone graft while the vertebrae fuse.

Catalog row `captiva-spine-tirbolox` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; 3D printing, process not named), material Ti-6Al-4V ELI. **Fidelity B**: length, width, height and lordosis are one GUDID record's stated size (S5; number order read from the size list, S3); nose, window and teeth are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `captiva-spine-tirbolox.step`, `captiva-spine-tirbolox.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [TirboLOX-L Lumbar IBFD 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K180990.pdf) (US FDA, 2018-08-13) | US-gov public record | 3D-printed Ti-6Al-4V ELI; 3, 6 and 15 deg lordotic options |
| S2 | [TirboLOX-C Cervical IBFD 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K181229.pdf) (US FDA, 2018-09-19) | US-gov public record | 510(k) summary |
| S3 | [GUDID device descriptions, TirboLOX (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22TirboLOX%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | the TirboLOX size list (brand search), used to read the number order |
| S4 | [openFDA 510(k) database record for K180990 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K180990%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |
| S5 | [GUDID record 19169-3011: TirboLOX-L Lumbar IBFD, 3D Lordotic 6° Cage 30mm x 9.5mm x 11mm](https://api.fda.gov/device/udi.json?search=version_or_model_number:%2219169-3011%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | length, width, height and lordosis of the modeled size |
| S6 | [FDA GUDID device records, brand Stronghold 3D Titanium Interbody Device System, Spine Wave (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22Stronghold%22+AND+company_name:%22Spine%20Wave%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | same 510(k)s under the Spine Wave brand |
| S5 | [GUDID record 19169-3011: TirboLOX-L Lumbar IBFD, 3D Lordotic 6° Cage 30mm x 9.5mm x 11mm](https://api.fda.gov/device/udi.json?search=version_or_model_number:%2219169-3011%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | length, width, height and lordosis of the modeled size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Bullet outline extruded and cut by the lordotic wedge; window and teeth cut from it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 30 mm | S5 GUDID 19169-3011 (stated 30 mm length) | exact |
| `W` | 9.5 mm | S5 GUDID 19169-3011 (stated 9.5 mm width; order read from S3's list) | exact |
| `H` | 11 mm | S5 GUDID 19169-3011 (stated 11 mm height); taken as the tall end, est. | exact |
| `lordosis` | 6 deg | S5 GUDID 19169-3011 (stated 6 deg) | exact |
| `window_l` | 15 mm | est.: central graft window, about 50 % of the length | +-3 |
| `window_w` | 4.8 mm | est.: about 50 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 30 x 9.5 mm, 11 mm, 6 deg (S5, GUDID 19169-3011)
- lordosis offered in 3, 6 and 15 deg (S1)

## Still guessed

- nose
- windows
- teeth
- whether 11 mm is the tall end or the mean height
- **Plausible, not from evidence:** bullet nose
- **Plausible, not from evidence:** central window
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** inserter hole

## Model and FT-1

- Bounding box 30.0 × 9.5 × 11.0 mm, volume 1.6 cm³ (7.1 g in Ti-6Al-4V ELI by handbook density; 4.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.16 (up axis y, height 9.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.16 (up axis z, height 11.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.674 (up axis z, height 11.0 mm)
- Fine features: none flagged

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Print the whole cage lying on its side.

## Regulatory route

- Regulator: FDA 510(k) K180990 (2018-08); K181229 (2018-09)
