# restor3d pin implant, OsseoREBAR nail 1140-0370TR, 3.0 x 70 mm, trocar tip (AM Ti-6Al-4V, porous surface): reconstruction

Pressed across a small-bone fracture, osteotomy or fusion (for example in the toes or midfoot) to hold the alignment, with bone growing into its porous surface.

Catalog row `restor3d-pin-implants` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V. **Fidelity B**: the modeled pin's diameter and length are stated in its GUDID record (S2, 1140-0370TR: 3.0 x 70 mm, trocar tip); the tip's size, the chamfer and the porous surface are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `restor3d-pin-implants.step`, `restor3d-pin-implants.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K211789, restor3d Pin Implants](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K211789.pdf) (US FDA (510(k) summary), 2022-01-04) | US-gov public record | 510(k) summary: printed titanium alloy pins with a porous surface, a range of diameters, no dimensions |
| S2 | [GUDID record 1140-0370TR: restor3d OsseoREBAR Nail, Ti-6Al-4V Nail, 3.0 x 70mm, Trocar Tip (sterile; filed under K211789)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%221140-0370TR%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | diameter (3.0 mm), length (70 mm), trocar tip and Ti-6Al-4V of the modeled pin; the record is filed under K211789, the restor3d Pin Implants 510(k) (S1) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Revolved profile: cylinder with a chamfered trailing end; three half-space cuts at 120 deg make the trocar point.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `dia` | 3 mm | S2 GUDID 1140-0370TR (stated: 3.0 x 70mm) | exact |
| `L` | 70 mm | S2 GUDID 1140-0370TR (stated: 3.0 x 70mm) | exact |
| `tip_len` | 4 mm | est.: trocar tip length, where the three facets' centers meet the shaft (S2 states a trocar tip, not its size) | +-1.5 |
| `chamfer` | 0.4 mm | est.: trailing-end chamfer | +-0.2 |

## What the evidence pins down

- straight printed titanium alloy pins with a porous surface in a range of diameters (S1)
- 3.0 mm diameter, 70 mm length, trocar tip, Ti-6Al-4V (S2 GUDID 1140-0370TR)

## Still guessed

- the trocar tip's length and facet angle
- the trailing end's shape
- the porous surface's depth, cell and pore size
- **Plausible, not from evidence:** trocar tip length and chamfer
- **Plausible, not from evidence:** the porous surface layer is drawn solid in the envelope

## Model and FT-1

- Bounding box 3.0 × 3.0 × 70.0 mm, volume 0.5 cm³ (2.1 g in Ti-6Al-4V by handbook density; 1.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.65 (up axis y, height 3.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.511 (up axis y, height 3.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.297 (up axis y, height 3.0 mm)
- Fine features: none flagged
- Full-size section that fits: The whole pin, lying flat.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall). Print the whole pin lying flat, several at a time.

## Regulatory route

- Regulator: FDA 510(k) K211789 (2022-01-04)
