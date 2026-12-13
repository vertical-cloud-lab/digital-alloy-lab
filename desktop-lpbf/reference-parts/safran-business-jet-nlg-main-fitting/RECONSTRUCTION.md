# Business-jet nose landing gear main fitting (455 x 295 x 805 mm envelope, hollow tube with trunnions and lugs): reconstruction

Main structural fitting of a business jet's nose landing gear: carries wheel loads into the airframe and retracts after takeoff; a test article printed in 2021 on an SLM 800.

Catalog row `safran-business-jet-nlg-main-fitting` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: S1 states the overall bounding box 455 x 295 x 805 mm; the internal form is a plausible hollow tubular fitting with trunnion arms and lugs, redesigned (15 % lighter than the forged aluminum part) by Safran.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`safran-business-jet-nlg-main-fitting.step`](safran-business-jet-nlg-main-fitting.step), [`safran-business-jet-nlg-main-fitting.stl`](safran-business-jet-nlg-main-fitting.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Safran 3D prints a titanium nose landing gear component for a business jet](https://www.3dnatives.com/en/safran-3d-prints-a-titanium-nose-landing-gear-component-070420216/amp/) (3Dnatives, 2021-04-07) | copyrighted, cited only | context and stated facts only; no image committed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Only the bounding box (455 x 295 x 805 mm) is stated. A hollow 190 mm tube (the strut housing), a 455 mm trunnion cross tube at 560 mm height, a rear pair of actuator lugs reaching the stated 295 mm depth, a top cap and gusset webs are drawn to reproduce the envelope exactly.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `env_x` | 455 mm | S1 (stated, 455 mm) | +-1 mm |
| `env_y` | 295 mm | S1 (stated, 295 mm) | +-1 mm |
| `env_z` | 805 mm | S1 (stated, 805 mm) | +-1 mm |
| `tube_od` | 190 mm | est.: plausible, no published value | +-20 % |
| `tube_wall` | 9 mm | est.: plausible, no published value | +-50 % |
| `trunnion_od` | 90 mm | est.: plausible, no published value | +-25 % |
| `trunnion_wall` | 8 mm | est.: plausible, no published value | +-50 % |
| `trunnion_z` | 560 mm | est.: plausible, no published value | +-15 % |
| `lug_t` | 24 mm | est.: plausible, no published value | +-40 % |
| `lug_gap` | 50 mm | est.: plausible, no published value | +-40 % |
| `lug_od` | 80 mm | est.: plausible, no published value | +-30 % |
| `lug_bore` | 36 mm | est.: plausible, no published value | +-40 % |
| `web_t` | 10 mm | est.: plausible, no published value | +-50 % |

## What the evidence pins down

- overall envelope 455 x 295 x 805 mm (S1); built on an SLM Solutions SLM 800 (S1); about 15 % lighter than the forged part and printed in a few days against months for a forging

## Still guessed

- wall thicknesses, the lug and trunnion layout, internal bores, ribbing
- **Plausible, not from evidence:** tube diameter and wall, trunnion size and position, lug pair, webs: all drawn from the stated envelope and the function of a nose gear main fitting

## Model and FT-1

- Bounding box 455.3 × 295.2 × 805.9 mm, volume 6898.5 cm³ (30560.3 g in Ti-6Al-4V by handbook density; 18419.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0433x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0373 (up axis y, height 294.62 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0433 (up axis y, height 294.62 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0252 (up axis x, height 455.0 mm)
- Fine features: smallest wall 0.346 mm at 0.0433 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 100 x 50 mm, 11 mm-high window of the 9 mm tube wall with a gusset web, at full size on T3, to test large-diameter thin-wall build

## Printing it on FT-1

At 805 mm tall the fitting needs about 0.04 scale on D40, too small for 9 mm walls. The useful FT-1 print is a window of the main tube wall, a trunnion arm segment (90 mm OD, 8 mm wall), or a lug pair (24 mm leaves, 36 mm bore) at full size on T3, to test wall and large-bore behavior in titanium. Titanium is not an FT-1 alloy yet.
