# Additive Orthopaedics Bunion System plate (the one size, typical shape; AM Ti-6Al-4V ELI): reconstruction

Fixes the first-metatarsal osteotomy of a bunion (hallux valgus) correction: two screws on each side of the cut hold the corrected fragment to the shaft while it heals.

Catalog row `additive-orthopaedics-bunion-system` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V ELI. **Fidelity D**: S1 gives no dimensions or drawing; the envelope is a typical first-metatarsal osteotomy plate and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `additive-orthopaedics-bunion-system.step`, `additive-orthopaedics-bunion-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K163593, Additive Orthopaedics Bunion System](https://www.accessdata.fda.gov/cdrh_docs/pdf16/K163593.pdf) (US FDA (510(k) summary), 2017-06-20) | US-gov public record | 510(k) summary: AM Ti-6Al-4V ELI plate in one size; locking and non-locking screws in four lengths |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Lobed outline (circles at the holes, joined by a waist) intersected with a cylindrical shell so the plate curves across its width; through holes with countersinks.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 35 mm | est.: typical first-metatarsal osteotomy plate length (research hints) | +-8 |
| `W` | 10 mm | est.: lobe width (research hints) | +-3 |
| `t` | 1.6 mm | est.: low-profile foot plate thickness (research hints) | +-0.5 |
| `waist` | 6 mm | est.: width between the lobes | +-2 |
| `n_holes` | 4 count | est.: two screws each side of the osteotomy (research hints) | +-1 |
| `hole_d` | 2.8 mm | est.: hole for a 2.5-2.7 mm screw | +-0.3 |
| `csk_d` | 4.6 mm | est.: countersink for the screw head | +-0.5 |
| `gap` | 10 mm | est.: spacing of the two middle holes, which straddle the osteotomy | +-3 |
| `R` | 12 mm | est.: radius the plate is curved to across its width (medial first-metatarsal surface) | +-4 |

## What the evidence pins down

- one plate size, locking and non-locking screws in four lengths, AM Ti-6Al-4V ELI plate (S1)

## Still guessed

- the plate's outline, length, thickness, hole count and layout
- **Plausible, not from evidence:** four-hole lobed outline
- **Plausible, not from evidence:** curvature across the width
- **Plausible, not from evidence:** hole and countersink sizes
- **Plausible, not from evidence:** all dimensions

## Model and FT-1

- Bounding box 35.0 × 10.0 × 2.9 mm, volume 0.4 cm³ (1.9 g in Ti-6Al-4V ELI by handbook density; 1.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 3.13 (up axis z, height 2.88 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.02 (up axis z, height 2.88 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.594 (up axis z, height 2.88 mm)
- Fine features: none flagged
- Full-size section that fits: The whole plate.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Print the whole plate on its convex outer face with light supports under the curved underside, or bow-up on the build plate.

## Regulatory route

- Regulator: FDA 510(k) K163593 (2017-06-20)
