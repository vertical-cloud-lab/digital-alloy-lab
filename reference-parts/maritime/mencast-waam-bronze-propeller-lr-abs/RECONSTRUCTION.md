# Wire-arc printed bronze propeller certified by Lloyd's Register and ABS (Mencast Marine, A*STAR, NAMIC, SUTD): reconstruction

Ducted propeller for a tug or workboat, the propeller recognized as the first fully additively manufactured one to carry both Lloyd's Register and ABS certification (S1).

Catalog row `mencast-waam-bronze-propeller-lr-abs` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED, large-format robotic cell and SUTD's hybrid H-WAAM), machined, material NAB (C95800). **Fidelity D**: no diameter or blade count is published; the four-blade ducted Ka-type form follows S1's photo, and the size is set by the 200 kg of S1's carbon comparison.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `mencast-waam-bronze-propeller-lr-abs.step` and `mencast-waam-bronze-propeller-lr-abs.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Mencast Marine's WAAM propeller earns dual class certification](https://3dprintingindustry.com/news/mencast-marines-waam-propeller-earns-dual-class-certification-255241/) (3D Printing Industry, 2026-10-01) | copyrighted, cited only | LR and ABS certification; WAAM halves production time; carbon footprint of 'a 200 kg propeller' cut by 36 %; photo (Mencast Marine / EDB Singapore) of a four-blade ducted propeller in its nozzle, captioned as the 2023 printed propeller; photo of the robotic WAAM cell |
| S2 | [ABS Sets Sight on Ambitious Project to Class 3D-Printed Propeller](https://ww2.eagle.org/en/newsdetail.500d3be2.html) (ABS, 2023-10-24) | copyrighted, cited only | the 2023 project: Mencast, SUTD's hybrid WAAM platform (H-WAAM), NAMIC; support-free prints to ABS propeller rules |
| S3 | [The Wageningen Propeller Series (G. Kuiper)](https://search.worldcat.org/search?q=ti%3AThe+Wageningen+propeller+series+au%3AKuiper) (MARIN, 1992) | copyrighted, cited only | section conventions behind the blade (shape of its class) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The propeller generator in `_lib/marine_shapes.py` with the Ka-type chord option (wide blades with truncated tips for a nozzle), four blades on a tapered hub. S1 gives no diameter; the photo accompanying S1 shows a four-blade propeller in a nozzle with a hub about 0.2 of the tip circle. The diameter was then chosen so the model weighs about 200 kg in NAB (7.64 g/cm3), the mass S1 uses for its carbon comparison.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `mass` | 200 kg | S1 (the 200 kg propeller of the carbon comparison; taken as this propeller) | +-20 % |
| `D` | 1250 mm | est.: the diameter at which this four-blade ducted form weighs about 200 kg in NAB | +-15 % |
| `Z` | 4 blades | S1 photo 1 (four blades) | exact |
| `hub_d` | 250 mm | S1 photo 1: hub about 0.2 of the tip circle (hub cap about 55 px of about 325 px) | +-15 % |
| `hub_len` | 300 mm | est.: about 1.2 hub diameters | +-60 mm |
| `bore_d` | 100 mm | est.: shaft taper bore drawn straight | +-20 mm |
| `bar` | 0.7  | S1 photo 1: wide Kaplan-type blades that nearly close the disc in the nozzle | +-0.1 |
| `pitch_ratio` | 1  | est.: typical P/D of a ducted tug propeller | +-0.2 |
| `skew` | 10 deg | S1 photo 1: nearly symmetric blades, slight skew | +-8 |
| `t_root` | 55 mm | est.: about 0.044 D at the root (with t_tip, sets the 200 kg) | +-12 mm |
| `t_tip` | 9 mm | est.: truncated Ka-type tip working inside the nozzle | +-3 mm |

## What the evidence pins down

- fully WAAM-printed bronze propeller, certified by Lloyd's Register and ABS (S1); 2023 ABS project with SUTD's H-WAAM (S2)
- about 200 kg, the propeller of the carbon comparison (S1)
- four wide blades working in a nozzle (S1 photo 1)

## Still guessed

- diameter, hub and blade geometry
- whether S1's photo shows the certified propeller itself
- **Plausible, not from evidence:** NAB as the 'bronze alloy' (S1 names no grade)
- **Plausible, not from evidence:** diameter 1.25 m from the 200 kg mass
- **Plausible, not from evidence:** Ka-type chords, flat-face circular-arc sections, constant pitch P/D 1.0

## Model and FT-1

- Bounding box 306.7 × 1189.8 × 1189.8 mm, volume 27623.5 cm³ (211043.9 g in NAB (C95800) by handbook density; 73754.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0359x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0359 (up axis x, height 306.71 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0271 (up axis x, height 306.71 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0158 (up axis x, height 306.71 mm)
- Fine features: smallest wall 0.323 mm at 0.0359 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 108 x 47 x 11 mm slab across the outer blade (about 0.85 R, 10-20 mm thick) fits T3 at full size

## Printing it on FT-1

At about 1.25 m the propeller fits FT-1 only at about 0.03x. The useful full-size piece is a T3 slab across the outer blade's trailing edge, where the bronze is 9-20 mm thick.

## Notes

S1's propeller photo shows a worker in front of the propeller and its nozzle; scaled from him, the nozzle is nearly 3 m across, which would weigh far more than 200 kg. Either that photo shows a larger propeller than the certified one, or the 200 kg propeller is only S1's example for the carbon figures. The model follows the stated mass.
