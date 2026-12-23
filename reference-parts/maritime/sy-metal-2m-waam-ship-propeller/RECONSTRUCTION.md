# Two-meter wire-arc printed ship propeller with a DNV verification statement (SY Metal, South Korea): reconstruction

Prototype replacement propeller, aimed at replacing a propeller lost at sea at short notice (S1).

Catalog row `sy-metal-2m-waam-ship-propeller` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), hub machined (blades as printed in S1's photo), material 316L. **Fidelity D**: the 2 m diameter is stated (S1) and the photo gives the blade count, hub-to-bore ratio and blade outline, but the tips are out of frame, so hub size, pitch and sections are typical values for the class.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `sy-metal-2m-waam-ship-propeller.step` and `sy-metal-2m-waam-ship-propeller.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing enters the maritime mainstream](https://www.dnv.com/expert-story/maritime-impact/Additive-Manufacturing-enters-the-maritime-mainstream/) (DNV, 2022-03-24) | copyrighted, cited only | DNV verification statement for 'a ship propeller with a two-metre diameter' made by WAAM at SY Metal; fatigue test not yet done; photo 'ship propeller produced by additive manufacturing': four as-printed blades on a machined hub with its bore |
| S2 | [The Wageningen Propeller Series (G. Kuiper)](https://search.worldcat.org/search?q=ti%3AThe+Wageningen+propeller+series+au%3AKuiper) (MARIN, 1992) | copyrighted, cited only | chord distribution and section conventions (shape of its class) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The propeller generator in `_lib/marine_shapes.py`: blade sections at 11 radii (B-series chords, skew growing with the square of the radius, constant pitch) on a hub tapering to 0.85 of its diameter (a straighter hub gave an invalid solid), with a bore. S1 states the diameter; its photo shows four blades, a machined hub about 255 px across with a 125 px bore, about 1.3 diameters long, and blades whose chord near 0.4 R is about 1.57 hub diameters. The blade tips are out of frame, so the hub is set at 0.19 D, which makes the blade area ratio about 0.6.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 2000 mm | S1 (stated: two-metre diameter) | +-50 mm |
| `Z` | 4 blades | S1 photo (four blades) | exact |
| `hub_d` | 380 mm | est.: 0.19 D, a typical fixed-pitch hub (the photo's tips are out of frame, so it cannot be scaled) | +-60 mm |
| `bore_d` | 185 mm | S1 photo: bore about 0.49 of the hub diameter (125 px against 255 px) | +-30 mm |
| `hub_len` | 495 mm | S1 photo: hub about 1.3 of its diameter long | +-80 mm |
| `bar` | 0.62  | S1 photo: chord near 0.4 R about 1.57 hub diameters, which with a 0.19 D hub gives BAR about 0.6 | +-0.1 |
| `pitch_ratio` | 0.9  | est.: typical P/D of a 2 m merchant or fishing-vessel propeller (not published) | +-0.2 |
| `skew` | 22 deg | S1 photo: strongly curved leading edges (moderate skew) | +-10 |
| `t_root` | 90 mm | est.: 0.045 D at the root | +-20 mm |
| `t_tip` | 10 mm | est.: 0.005 D at the tip | +-4 mm |

## What the evidence pins down

- 2 m, WAAM, DNV verification statement, prototype awaiting fatigue tests (S1)
- four wide skewed blades on a straight cylindrical hub with a bore about half its diameter (S1 photo)

## Still guessed

- hub size, pitch, rake and section thickness
- alloy
- **Plausible, not from evidence:** 316L as the alloy (S1 names none; the as-printed surface is steel-gray rather than bronze)
- **Plausible, not from evidence:** B-series chords with flat-face, circular-arc sections, constant pitch P/D 0.9
- **Plausible, not from evidence:** hub at 0.19 D

## Model and FT-1

- Bounding box 495.0 × 1964.8 × 1964.8 mm, volume 103481.9 cm³ (822681.4 g in 316L by handbook density; 276296.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0222x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0222 (up axis x, height 495.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0167 (up axis x, height 495.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0097 (up axis x, height 495.0 mm)
- Fine features: smallest wall 0.222 mm at 0.0222 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 108 x 47 x 11 mm slab across the outer blade (about 0.85 R, 12-25 mm thick) fits T3 at full size

## Printing it on FT-1

At 2 m the propeller fits FT-1 only at about 0.02x. The useful full-size piece is a T3 slab across the outer blade, which compares a machined LPBF edge with the as-printed WAAM surface in S1's photo.
