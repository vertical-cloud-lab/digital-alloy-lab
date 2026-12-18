# Additive Orthopaedics hammertoe implant AOHT303318i, 3.0 x 3.2 x 18 mm (AM Ti-6Al-4V): reconstruction

Fuses the proximal interphalangeal joint of a lesser toe: one half is pushed into the proximal phalanx and the other into the middle phalanx, and the barbs hold the two bones together while they fuse.

Catalog row `additive-orthopaedics-hammertoe-correction-system` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V. **Fidelity B**: length and section are one GUDID record's stated size (S2); the barbs, tips and section shape follow S1's description at estimated sizes

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `additive-orthopaedics-hammertoe-correction-system.step`, `additive-orthopaedics-hammertoe-correction-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K160264, Additive Orthopaedics Hammertoe Correction System](https://www.accessdata.fda.gov/cdrh_docs/pdf16/K160264.pdf) (US FDA (510(k) summary), 2016-06-01) | US-gov public record | 510(k) summary: AM Ti-6Al-4V, one-piece implant with a non-circular barbed shaft, 0 and 10 deg, cannulated and non-cannulated |
| S2 | [GUDID records for Additive Orthopaedics (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=company_name:"Additive+Orthopaedics") (US FDA / NLM GUDID, 2026-12) | US-gov public record | GUDID AOHT303318i 'Hammertoe Implant - 3.0x3.2x18mm, Non-Cannulated': the modeled size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Two barbed outlines (side and plan) extruded and intersected, then rounded by a 3.9 mm cylinder along the axis, so the barbs run round all four sides of a non-circular section.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 18 mm | S2 GUDID AOHT303318i (stated 18 mm) | exact |
| `Wy` | 3 mm | S2 GUDID AOHT303318i (stated 3.0 mm), read as the section width | exact |
| `Wz` | 3.2 mm | S2 GUDID AOHT303318i (stated 3.2 mm), read as the section depth | exact |
| `barb_h` | 0.4 mm | est.: barb height (research hints) | +-0.2 |
| `barb_pitch` | 1.5 mm | est.: barb spacing | +-0.5 |
| `tip_len` | 2 mm | est.: tapered tip at each end | +-1 |
| `tip_r` | 0.6 mm | est.: half-width of the blunt tip | +-0.3 |
| `corner_r` | 1.95 mm | est.: the section's corners are rounded by a 3.9 mm circle (non-circular section) | +-0.2 |

## What the evidence pins down

- 3.0 x 3.2 x 18 mm, non-cannulated (S2)
- one piece, non-circular barbed shaft, AM Ti-6Al-4V (S1)

## Still guessed

- barb geometry
- whether 3.0 and 3.2 mm are the section's two sides or the two ends' sizes (the system's other implants are listed as 3.0/3.9)
- **Plausible, not from evidence:** barb height, spacing and direction
- **Plausible, not from evidence:** rounded-square section
- **Plausible, not from evidence:** tapered tips

## Model and FT-1

- Bounding box 18.0 × 3.0 × 3.2 mm, volume 0.1 cm³ (0.5 g in Ti-6Al-4V by handbook density; 0.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 3.67 (up axis y, height 3.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.98 (up axis y, height 3.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.15 (up axis y, height 3.0 mm)
- Fine features: none flagged
- Full-size section that fits: The whole implant, lying flat.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall) and D25 (24.8 mm, 15 mm tall). Print the whole implant lying flat on its side, or several at once; the barbs are near the smallest feature FT-1 can resolve, so check them under a loupe.

## Regulatory route

- Regulator: FDA 510(k) K160264 (2016-06-01)
