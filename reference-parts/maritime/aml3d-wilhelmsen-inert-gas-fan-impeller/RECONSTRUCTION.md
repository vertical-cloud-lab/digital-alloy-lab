# Inert gas blower fan impeller, wire-arc printed in marine-grade stainless steel (AML3D for Wilhelmsen and thyssenkrupp): reconstruction

Fan impeller of the inert gas blower on a tanker, which pushes scrubbed flue gas into the cargo tanks to keep them below the flammable oxygen level; a made-to-order spare with a 6-8 week lead time (S3).

Catalog row `aml3d-wilhelmsen-inert-gas-fan-impeller` in [`../catalog.md`](../catalog.md). Process WAAM (AML3D WAM): vanes deposited on a back disc, as printed (machining and any front shroud not shown), material 316L. **Fidelity D**: no dimension is published; vane count, curvature, boss and proportions come from S1's photo, and the 560 mm size is scaled from a printed vane wall assumed to be one WAAM bead wide.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `aml3d-wilhelmsen-inert-gas-fan-impeller.step` and `aml3d-wilhelmsen-inert-gas-fan-impeller.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D Printing: Offering A Stronger and More Resilient Supply Chain for Spare Parts](https://www.wilhelmsen.com/marine-products/digital-ventures-mp/3d-printing-Offering-A-Stronger-and-More-Resilient-Supply-Chain-for-Spare-Parts/) (Wilhelmsen, 2021-04-22) | copyrighted, cited only | photo captioned 'Inert Gas Fan Impeller Manufactured by AML3D': the as-printed impeller on a positioner (vane count, curvature, boss, disc and vane proportions) |
| S2 | [AML3D to additively manufacture marine-grade steel impeller for thyssenkrupp and Wilhelmsen](https://www.metal-am.com/aml3d-to-additively-manufacture-marine-grade-steel-impeller-for-thyssenkrupp-and-wilhelmsen/) (Metal AM magazine, 2021-01-13) | copyrighted, cited only | the order: a marine-grade stainless steel impeller made with AML3D's WAM process |
| S3 | [On-demand manufacturing of spare parts (NAMC 2023)](https://www.sintef.no/contentassets/2b8ec8146d3c4de2a6b0ad8143aa6444/namc-2023---wilhelmsen---on-demand-manufacturing-of-spare-parts.pdf) (Wilhelmsen (slides hosted by SINTEF), 2023) | copyrighted, cited only | IG fan impeller as a made-to-order part with a 6-8 week lead time |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A flat back disc with a raised boss, and twelve vanes extruded from backward-curved centerlines (radius from 0.3 R2 to the rim, turning 65 deg) offset by half the wall on each side. In S1's photo the disc spans about 615 px and its edge is about 1.7 vane walls thick; vanes stand about 2.5-3 walls high and the boss is about 0.15 of the disc. Taking the vane wall (about 12 px) as one WAAM bead of about 11 mm gives about 0.9 mm/px and a 560 mm disc. The model shows the part as photographed, before machining.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D2` | 560 mm | est.: S1 photo, disc about 615 px across; a vane wall about 12 px thick taken as one WAAM bead (about 11 mm), so about 0.9 mm/px | +-25 % |
| `Z` | 12 vanes | S1 photo (about twelve vanes) | +-1 |
| `back_t` | 20 mm | S1 photo: disc edge about 1.7 vane thicknesses | +-6 mm |
| `vane_t` | 11 mm | est.: one WAAM bead wide (the scale reference) | +-3 mm |
| `vane_h` | 32 mm | S1 photo: vanes stand about 2.5-3 wall thicknesses above the disc | +-10 mm |
| `r1` | 84 mm | S1 photo: the long vanes start about 0.3 R2 from the axis | +-20 mm |
| `wrap` | 65 deg | S1 photo: each vane turns about 60-70 deg from its inner end to the rim (backward-curved) | +-15 |
| `boss_d` | 85 mm | S1 photo: raised boss about 0.15 D2 across | +-15 mm |
| `boss_h` | 12 mm | S1 photo: low boss | +-5 mm |
| `bore_d` | 55 mm | S1 photo: bore about 0.1 D2 | +-12 mm |

## What the evidence pins down

- about twelve backward-curved printed vanes on a flat back disc with a low central boss and bore (S1 photo)
- marine-grade stainless steel, AML3D WAM process, ordered January 2021 by thyssenkrupp and Wilhelmsen (S2)

## Still guessed

- diameter
- vane height and inner radius
- final machined shape
- **Plausible, not from evidence:** diameter 560 mm (scales every length)
- **Plausible, not from evidence:** 316L as the 'marine-grade stainless steel' (S2 gives no grade)
- **Plausible, not from evidence:** all twelve vanes the same length (the photo may show splitter vanes)
- **Plausible, not from evidence:** open impeller as photographed; a front shroud may be added later

## Model and FT-1

- Bounding box 560.0 × 559.8 × 52.0 mm, volume 6056.6 cm³ (48150.2 g in 316L by handbook density; 16171.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.084x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.084 (up axis z, height 52.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0639 (up axis z, height 52.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0371 (up axis z, height 52.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 108 x 47 x 11 mm slab of the disc edge with one vane root (vane cut to 11 mm) fits T3; or the whole impeller at 0.08x on T3

## Printing it on FT-1

At about 0.56 m across the impeller fits FT-1 only at about 0.08x. The useful full-size piece is a T3 slab of the back disc with a vane root, testing the vane-to-disc joint where a fabricated impeller's weld would crack.
