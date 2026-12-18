# Nvision Vortex5 Tailor's Bunion plate (30 mm, tapered end, two locking holes, AM titanium alloy): reconstruction

A small plate for the outer (5th) metatarsal: after the bone is cut to straighten a tailor's bunion, the tapered end goes into the bone and locking screws hold the shifted head.

Catalog row `nvision-biomedical-vortex5-tailors-bunion-correction-system` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material titanium alloy (grade not stated). **Fidelity D**: the sources give no dimensions for this plate; the length is the predicate's, and the shape a plausible one from the features the summary lists

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `nvision-biomedical-vortex5-tailors-bunion-correction-system.step`, `nvision-biomedical-vortex5-tailors-bunion-correction-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Vortex5 Tailor's Bunion Correction System 510(k) summary (K260291)](https://www.accessdata.fda.gov/cdrh_docs/pdf26/K260291.pdf) (US FDA (applicant Nvision Biomedical Technologies, Inc.), 2026-03-25) | US-gov public record | 510(k) summary: AM titanium alloy plate, tapered end, screw-receiving holes, locking screws |
| S2 | [openFDA GUDID: Javelin Tailor's Bunion Fixation System plates (predicate K202657), TB-30-4 and TB-40-4](https://api.fda.gov/device/udi.json?search=brand_name:Javelin+AND+company_name:Nvision+AND+device_description:%22Plate%22&limit=100) (US FDA / openFDA, 2021-02-02) | US-gov public record | predicate Javelin plate lengths (30, 40 mm) and screw diameters |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Tapered stem outline united with a rounded head, cut with two holes sized for 2.4 mm locking screws.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 30 mm | est.: the predicate Javelin plate TB-30-4 is 30 mm long (S2, stated there); S1 says the dimensions are similar | +-10 |
| `W_head` | 7 mm | est.: head width around the screw holes | +-2 |
| `W_stem` | 5 mm | est.: width of the tapered stem | +-1.5 |
| `W_tip` | 2 mm | est.: width at the tapered end | +-1 |
| `L_head` | 11 mm | est.: head length | +-3 |
| `L_taper` | 9 mm | est.: length of the tapered end | +-3 |
| `t` | 2.5 mm | est.: plate thickness | +-0.7 |
| `screw` | 2.4 mm | est.: the predicate's 2.4 mm locking screws (S2) | +-0.6 |
| `hole_clear` | 0.4 mm | est.: hole over the screw diameter | +-0.3 |

## What the evidence pins down

- additively manufactured titanium alloy plate with machined locking screws, for 5th metatarsal osteotomies (S1)
- dimensions similar to the predicate Javelin plates, 30 and 40 mm long (S1, S2)

## Still guessed

- width, thickness and the outline
- number and position of the holes
- any bend or offset between stem and head (drawn flat)
- **Plausible, not from evidence:** tapered end and screw-receiving holes, as S1 lists
- **Plausible, not from evidence:** 30 mm length, like the predicate's shorter plate

## Model and FT-1

- Bounding box 30.0 × 7.0 × 2.5 mm, volume 0.4 cm³ (None g in titanium alloy (grade not stated) by handbook density; 1.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 3.7 (up axis z, height 2.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.19 (up axis z, height 2.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.693 (up axis z, height 2.5 mm)
- Fine features: none flagged
- Full-size section that fits: The whole plate, flat.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Print it flat on T3; it is small, so several fit on one plate.

## Regulatory route

- Regulator: FDA 510(k) K260291 (2026-03)
