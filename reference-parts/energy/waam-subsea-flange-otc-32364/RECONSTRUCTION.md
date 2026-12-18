# First-of-a-kind WAAM subsea flange (OTC 32364), modeled as a B16.5 Class 900 NPS 6 weld-neck flange: reconstruction

Pressure-containing flange connection on subsea hardware, qualified as the first WAAM-built subsea flange (S1).

Catalog row `waam-subsea-flange-otc-32364` in [`../catalog.md`](../catalog.md). Process WAAM (wire arc additive manufacturing), material Steel (grade not stated). **Fidelity D**: Only the paper's title and abstract are public here (S1): WAAM, a subsea flange, the first of a kind. No size, alloy or drawing was read, so the model is a standard weld-neck flange (ASME B16.5 Class 900, NPS 6 values recalled from the standard) and stands only for the class of part.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`waam-subsea-flange-otc-32364.step`](waam-subsea-flange-otc-32364.step), [`waam-subsea-flange-otc-32364.stl`](waam-subsea-flange-otc-32364.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Wire arc additive manufacturing for subsea components: the first of a kind 3D printed subsea flange](https://doi.org/10.4043/32364-MS) (Offshore Technology Conference, OTC-32364-MS, 2022) | copyrighted, cited only | title and abstract: WAAM subsea flange qualification (the flange size, alloy and standard are not read for this model) |
| S2 | [Edison literature search: oil and gas](../edison/oil-gas/answer.md) (this repository, edison/oil-gas/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's abstract names the part and process only; no dimensions are read.
2. A standard weld-neck flange is drawn from a revolved profile: 381 mm flange, 64 mm thick, raised face, tapered hub to
   a 168 mm weld end, 146 mm bore, 12 holes on a 292 mm circle, a seal groove and a weld bevel.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_od` | 381 mm | est.: ASME B16.5 Class 900 NPS 6 weld-neck flange outside diameter (standard value recalled, paper's size not read) | +-60 |
| `flange_t` | 64 mm | est.: B16.5 Class 900 NPS 6 flange thickness, approximate | +-12 |
| `bolt_circle` | 292.1 mm | est.: B16.5 Class 900 NPS 6 | +-10 |
| `bolt_holes` | 12 count | est.: B16.5 Class 900 NPS 6 | 0 |
| `bolt_hole_dia` | 39 mm | est.: for 1-3/8 in studs | +-3 |
| `hub_od_base` | 222 mm | est. | +-25 |
| `hub_od_neck` | 168 mm | est.: weld end OD of NPS 6 pipe | +-5 |
| `bore` | 146.3 mm | est.: NPS 6 schedule 80 ID | +-5 |
| `length` | 178 mm | est.: overall length through the hub | +-30 |
| `raised_face_od` | 250 mm | est.: B16.5 raised face; ring groove assumed | +-15 |

## What the evidence pins down

- a flange for subsea hardware made by WAAM, the first of its kind in a qualification program (S1)

## Still guessed

- every dimension and the standard (API 6A, B16.5 or DNV)
- alloy and size
- machining allowances
- **Plausible, not from evidence:** the whole shape: a 381 mm B16.5-style weld-neck flange, 178 mm long, 12 bolt holes
- **Plausible, not from evidence:** seal groove and weld bevel
- **Plausible, not from evidence:** alloy (not stated)
- **Plausible, not from evidence:** no WAAM machining allowance or bead texture

## Model and FT-1

- Bounding box 381.0 × 379.9 × 178.0 mm, volume 6416.6 cm³ (50370.3 g in Steel (grade not stated) by handbook density; 17132.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0843x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0618 (up axis z, height 178.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0843 (up axis z, height 178.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0546 (up axis z, height 178.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 35.8 mm circle, 15 mm tall coupon from the flange body, full size on D40; the flange is a WAAM-class part, not an FT-1 geometry

## Printing it on FT-1

The flange (381 mm) is far beyond FT-1; its only use here is as a coupon of the flange wall. There are no fine features.
