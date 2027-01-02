# Stryker Facial iD-type midface L-plate, two 20 mm bars, 4.0 mm wide, 1.2 mm thick (representative): reconstruction

Holds the upper jaw in its planned position after an orthognathic (Le Fort I) cut, or bridges a midface fracture: it is designed on the patient's CT and screwed to the bone on both sides.

Catalog row `stryker-facial-id-patient-specific-cmf-plates` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named in S1-S3), material CP Ti. **Fidelity C**: S1 states the plate shapes, the maximum bar length and the bar width and thickness ranges; the patient-specific layout, hole positions and curvature are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `stryker-facial-id-patient-specific-cmf-plates.step`, `stryker-facial-id-patient-specific-cmf-plates.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Stryker Facial iD Plating System 510(k) summary (K182305)](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K182305.pdf) (US FDA, 2019-01-07) | US-gov public record | AM statement; plate shapes, 20 mm maximum bar length, midface bar width 2.5-4.5 mm and profile height 0.8-1.5 mm, 1.7/2.0 mm screws |
| S2 | [Stryker Facial iD Plating System 510(k) summary (K193143)](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K193143.pdf) (US FDA, 2020-03-26) | US-gov public record | AM statement (software update, plates unchanged) |
| S3 | [Stryker Facial iD System 510(k) summary (K232350)](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K232350.pdf) (US FDA, 2024-01-13) | US-gov public record | AM statement for the orbital implants (not modeled) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Two stadium bars wrapped on a sphere shell (the medlib.curved_plate method, with a bar outline) and drilled with in-line screw holes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `bar_len` | 20 mm | S1 (stated): 20 mm maximum bar length; the maximum is drawn for both bars | range |
| `bar_w` | 4 mm | S1 (stated): midface bar widths 2.5-4.5 mm; value inside the range | range |
| `thick` | 1.2 mm | S1 (stated): midface plate profile height 0.8-1.5 mm; value inside the range | range |
| `hole_d` | 1.8 mm | est.: clearance for the stated 1.7 mm screw system (S1) | +-0.2 |
| `n_holes_bar` | 4 count | est.: four holes per bar, the corner hole shared | +-1 |
| `R` | 60 mm | est.: anterior maxilla curvature; patient specific | +-25 |

## What the evidence pins down

- 20 mm maximum bar length, midface bars 2.5-4.5 mm wide and 0.8-1.5 mm thick, 1.7/2.0 mm screws (S1)

## Still guessed

- plate layout (patient specific)
- hole count and positions
- curvature
- hole diameter
- **Plausible, not from evidence:** L-plate is one of the stated shapes (S1)
- **Plausible, not from evidence:** bars at the stated 20 mm maximum length
- **Plausible, not from evidence:** uniform bar width with in-line screw holes

## Model and FT-1

- Bounding box 24.0 × 24.0 × 5.5 mm, volume 0.2 cm³ (0.9 g in CP Ti by handbook density; 0.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 2.01 (up axis z, height 5.46 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.11 (up axis z, height 5.46 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.644 (up axis z, height 5.46 mm)
- Fine features: none flagged
- Full-size section that fits: the whole plate fits FT-1

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Print it convex side up; the 1.2 mm bars need light supports under the curved ends.

## Regulatory route

- Regulator: FDA 510(k) K182305 (2019-01); K193143 (2020-03); K232350 (2024-01)
