# restor3d TiDAL osteotomy wedge, Evans medium 1101-20181018, 20 x 18 x 10 mm (round window, strike plate, AM Ti-6Al-4V): reconstruction

Opened into a cut in the foot (an Evans calcaneal lengthening) and struck home by the plate on its thick end, it holds the correction while graft in the window and the porous body integrate.

Catalog row `restor3d-tidal-osteotomy-wedge` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V. **Fidelity B**: the GUDID record 1101-20181018 (S2) states the 10 mm thickness and the medium footprint, and its catalog number codes the footprint as 20 x 18 mm; the thin end, window and strike plate are est.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `restor3d-tidal-osteotomy-wedge.step`, `restor3d-tidal-osteotomy-wedge.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K191047 ADI TiDAL Osteotomy Wedge](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K191047.pdf) (FDA, 2019-11-05) | US-gov public record | 510(k) summary: Ti-6Al-4V additive, circular graft window, varied footprints and heights |
| S2 | [GUDID record 1101-20181018: Titanium (Ti-6AI-4V) Wedge, Evans, Medium Footprint, 10mm Thickness (restor3d Osteotomy Wedge, K191047)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%221101-20181018%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | 10 mm thickness (stated) and the 20 x 18 mm medium footprint (the catalog number's size code) of the modeled Evans wedge |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Trapezoidal wedge from medlib.wedge, a round vertical bore for graft, and a small strike plate added on the thick end.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 20 mm | S2 GUDID 1101-20181018: medium footprint, read from the size code 2018 in the catalog number (20 x 18 mm); taken along the taper | +-1 |
| `W` | 18 mm | S2 GUDID 1101-20181018: medium footprint, read from the size code 2018 in the catalog number; the width across | +-1 |
| `t_big` | 10 mm | S2 GUDID 1101-20181018 (stated: 10mm Thickness), taken at the thick end | exact |
| `t_small` | 3 mm | est.: thin edge (not in S1 or S2) | +-1 |
| `win_d` | 8 mm | est.: round graft window diameter (S1: circular window) | +-2 |
| `plate_t` | 1.5 mm | est.: strike plate thickness on the thick end | +-0.5 |

## What the evidence pins down

- single continuous additively manufactured Ti-6Al-4V piece with a circular graft window (S1)
- Evans wedges in small, medium and large footprints, 8-12 mm thick; this one medium, 10 mm (S2)

## Still guessed

- the thin-end height
- the footprint decoding (from the catalog number, not stated in words)
- window and strike plate
- **Plausible, not from evidence:** thin-end height (wedge angle)
- **Plausible, not from evidence:** strike plate size
- **Plausible, not from evidence:** window position and size
- **Plausible, not from evidence:** porous body drawn solid

## Model and FT-1

- Bounding box 21.3 × 18.0 × 10.0 mm, volume 2.1 cm³ (9.3 g in Ti-6Al-4V by handbook density; 5.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis z, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.42 (up axis z, height 10.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.833 (up axis y, height 18.0 mm)
- Fine features: none flagged
- Full-size section that fits: The whole wedge, lying flat.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Lay it flat on its long face.

## Regulatory route

- Regulator: FDA 510(k) K191047 (2019-11-05)
