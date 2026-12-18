# restor3d pin implant (typical 3.0 x 20 mm; AM titanium alloy, porous surface): reconstruction

Pressed across a small-bone fracture, osteotomy or fusion (for example in the toes or midfoot) to hold the alignment, with bone growing into its porous surface.

Catalog row `restor3d-pin-implants` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V. **Fidelity D**: S1 gives no dimensions; the envelope is a typical small-bone pin and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `restor3d-pin-implants.step`, `restor3d-pin-implants.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K211789, restor3d Pin Implants](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K211789.pdf) (US FDA (510(k) summary), 2022-01-04) | US-gov public record | 510(k) summary: printed titanium alloy pins with a porous surface, a range of diameters, no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Revolved profile: cylinder with a conical tip and a chamfered trailing end.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `dia` | 3 mm | est.: typical small-bone fixation pin (research hints) | +-1 |
| `L` | 20 mm | est.: typical length (research hints) | +-8 |
| `tip_len` | 3 mm | est.: conical tip | +-1 |
| `tip_d` | 0.6 mm | est.: blunted point | +-0.3 |
| `chamfer` | 0.4 mm | est.: trailing-end chamfer | +-0.2 |

## What the evidence pins down

- straight printed titanium alloy pins with a porous surface in a range of diameters (S1)

## Still guessed

- every dimension
- the porous surface's depth, cell and pore size
- titanium alloy grade (Ti-6Al-4V assumed from restor3d's other filings)
- **Plausible, not from evidence:** 3.0 mm diameter and 20 mm length
- **Plausible, not from evidence:** conical tip and chamfer
- **Plausible, not from evidence:** the porous surface layer is drawn solid in the envelope

## Model and FT-1

- Bounding box 3.0 × 3.0 × 20.0 mm, volume 0.1 cm³ (0.6 g in Ti-6Al-4V by handbook density; 0.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 3.67 (up axis x, height 3.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.78 (up axis y, height 3.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.04 (up axis y, height 3.0 mm)
- Fine features: none flagged
- Full-size section that fits: The whole pin, lying flat.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall) and D25 (24.8 mm, 15 mm tall). Print the whole pin lying flat, several at a time.

## Regulatory route

- Regulator: FDA 510(k) K211789 (2022-01-04)
