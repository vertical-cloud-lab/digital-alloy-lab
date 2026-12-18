# 316L AM pipe fitting (concentric reducer, NPS 4 x 3), Newport News Shipbuilding's NAVSEA-approved family: reconstruction

Butt-weld pipe fitting for shipboard 316L piping on carriers, submarines and other NAVSEA ships; a part-family approval rather than one installed part (S1).

Catalog row `hii-nns-316l-am-pipefittings` in [`../catalog.md`](../catalog.md). Process Metal AM, likely LPBF (process not stated), NAVSEA-approved, material 316L. **Fidelity C**: the end sizes are standard pipe ODs matched to the photo's ratio (S1); the length and transition are scaled from the photo; walls follow Sch 40S.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `hii-nns-316l-am-pipefittings.step` and `hii-nns-316l-am-pipefittings.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [HII Receives Additive Manufacturing Approval from Naval Sea Systems Command](https://hii.com/news/hii-receives-additive-manufacturing-approval-from-naval-sea-systems-command) (HII, 2023-03-07) | copyrighted, cited only | NAVSEA approval for 316/316L AM pipefittings for carriers, submarines and other platforms; lead photo DCS_23_22_15 (1000 x 563 px): five printed concentric reducers with an embossed logo, used for the proportions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

HII's lead photo (S1) shows five printed concentric reducers. The largest is 250 px across its large end and 192 px across its small end; the ratio (0.77) matches NPS 4 x 3 (0.78), so the ends are drawn at the standard pipe ODs and the photo reads 0.457 mm/px. Its length (370 px, 169 mm), the straight end bands (60 and 92 px) and the S-shaped transition are scaled from it; the reducer on the left then reads NPS 3 x 2-1/2, which agrees. Walls are Sch 40S.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od_large` | 114.3 mm | standard: ASME B36.10 NPS 4 OD; S1 photo large end 250 px | exact if NPS 4 |
| `od_small` | 88.9 mm | standard: ASME B36.10 NPS 3 OD; S1 photo small end 192 px | exact if NPS 3 |
| `length` | 169 mm | S1 photo: 370 px end to end at 0.457 mm/px (longer than an ASME B16.9 NPS 4 x 3 reducer's 102 mm) | +-10 % |
| `l_large` | 27 mm | S1 photo: straight large-end band about 60 px | +-6 mm |
| `l_small` | 42 mm | S1 photo: straight small-end band about 92 px | +-6 mm |
| `t_large` | 6.02 mm | standard: ASME B36.19 Sch 40S wall for NPS 4 (est. schedule) | Sch 10S would be 3.05 |
| `t_small` | 5.49 mm | standard: Sch 40S wall for NPS 3 (est. schedule) | Sch 10S would be 3.05 |
| `bevel` | 37.5 deg | standard: ASME B16.25 butt-weld bevel (est.: the photo's ends look square, so it is not drawn) | standard value; not drawn |

## What the evidence pins down

- NAVSEA approval for 316/316L AM pipefittings, 2023 (S1)
- the fittings shown are concentric reducers, longer than ASME B16.9 reducers, with an S-shaped cone (S1 photo)

## Still guessed

- which sizes are approved and used; ships and systems are not named
- wall schedule
- **Plausible, not from evidence:** Sch 40S walls (schedule not stated)
- **Plausible, not from evidence:** square ends (a weld bevel would be machined)
- **Plausible, not from evidence:** the embossed logo on the cone is not drawn

## Model and FT-1

- Bounding box 114.2 × 114.3 × 169.0 mm, volume 291.6 cm³ (2318.2 g in 316L by handbook density; 778.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.131x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0963 (up axis x, height 114.23 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.131 (up axis x, height 114.23 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.105 (up axis y, height 114.26 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slab through the axis, trimmed to 108 x 47 mm across the cone, fits T3 at full size; the smaller reducers in the family (NPS 1 and below) fit D40 laid on their side only if under 15 mm

## Printing it on FT-1

114 x 114 x 169 mm: too big for FT-1. The whole reducer fits at about 0.13x on D40; better tests are a full-size slab through the cone wall (5.5-6 mm, 316L) or one of the family's small reducers at full size.

## Notes

NNS's first metal AM part (a piping assembly for USS Harry S. Truman, 2019) is a steam-plant part and is screened out of this catalog; this fitting family is not tied to any plant in S1.
