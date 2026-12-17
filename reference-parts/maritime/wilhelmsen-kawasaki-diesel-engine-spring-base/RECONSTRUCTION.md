# Spring base for Kawasaki diesel engines (Wilhelmsen printed spare, Ti-6Al-4V): reconstruction

Seat for the spring of a diesel engine valve or governor spring; a spare printed in titanium on demand (S1).

Catalog row `wilhelmsen-kawasaki-diesel-engine-spring-base` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: only the envelope is stated (S1: 65 x 35 mm, Ti64, LPBF); the round form with a spring pocket, a tapered body and a base flange is a typical part of its class, not read from a photo or drawing, so grade D under the aerospace rules (a stated envelope and a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `wilhelmsen-kawasaki-diesel-engine-spring-base.step` and `wilhelmsen-kawasaki-diesel-engine-spring-base.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Wilhelmsen, On-demand manufacturing of spare parts (NAMC 2023 slides)](https://www.sintef.no/contentassets/2b8ec8146d3c4de2a6b0ad8143aa6444/namc-2023---wilhelmsen---on-demand-manufacturing-of-spare-parts.pdf) (Wilhelmsen / SINTEF, 2023) | copyrighted, cited only | slide 8: spring base for diesel engines, Kawasaki, LPBF, Ti64, 65 x 35 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 65 mm base flange (8 mm), a lofted body to a 35 mm height, a 46 mm spring pocket and an 18 mm through hole, plain CadQuery.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 65 mm | S1 slide 8 (stated): 65 x 35 mm; read as the diameter (a round seat is assumed) | stated |
| `H` | 35 mm | S1 slide 8 (stated) | stated |
| `base_t` | 8 mm | est.: base flange thickness | +-30 % |
| `pocket_d` | 46 mm | est.: spring seat pocket, for a spring about 44 mm OD | +-30 % |
| `pocket_h` | 22 mm | est.: pocket depth | +-30 % |
| `hole_d` | 18 mm | est.: central through hole for the valve stem or rod | +-30 % |
| `stem_od` | 40 mm | est.: waist (outer diameter of the tapered body above the base flange) | +-30 % |

## What the evidence pins down

- 65 x 35 mm, LPBF, Ti64, spring base for Kawasaki diesel engines (S1)

## Still guessed

- shape (round seat assumed)
- pocket and hole sizes
- **Plausible, not from evidence:** 65 mm as the diameter and 35 mm as the height
- **Plausible, not from evidence:** a base flange, tapered body, 46 mm spring pocket and 18 mm center hole

## Model and FT-1

- Bounding box 65.0 × 65.0 × 35.0 mm, volume 49.0 cm³ (217.0 g in Ti-6Al-4V by handbook density; 130.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.429x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.314 (up axis z, height 35.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.429 (up axis z, height 35.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.32 (up axis z, height 35.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole part at 0.42x fits D40; a full-size 11 mm slice of the base flange and waist (65 mm wide) fits T3

## Printing it on FT-1

At full size 65 mm wide and 35 mm tall, it fits neither D40 (39.8 x 15) nor T3's 11 mm height. Print at 0.42x on D40 (27 x 15 mm), or the bottom 11 mm (flange and waist) on T3 at full size.

## Notes

The 65 x 35 mm reading as diameter and height is the catalog row's estimate.
