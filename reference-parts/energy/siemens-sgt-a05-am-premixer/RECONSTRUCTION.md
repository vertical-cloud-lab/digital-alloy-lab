# Siemens SGT-A05 aeroderivative gas turbine premixer, made by AM: reconstruction

Premixer of the dry-low-emission combustor of Siemens' SGT-A05 (aeroderivative, power generation and mechanical drive): fuel is injected into swirling air in a short mixing tube ahead of the flame. Siemens made the premixer by AM and called it the first AM combustion part certified for the engine (S2).

Catalog row `siemens-sgt-a05-am-premixer` in [`../catalog.md`](../catalog.md). Process LPBF, material Ni-based (alloy not stated). **Fidelity D**: Siemens states only that the premixer is the first AM combustion part certified for the SGT-A05 (S2) and a photo without scale exists (S1); no dimension is public.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`siemens-sgt-a05-am-premixer.step`](siemens-sgt-a05-am-premixer.step), [`siemens-sgt-a05-am-premixer.stl`](siemens-sgt-a05-am-premixer.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Improving efficiency of micro gas turbine systems by integration of combustor and recuperator using additive manufacturing](https://doi.org/10.1007/s00170-023-11396-z) (Int. J. Adv. Manuf. Technol. (Springer), 2023) | copyrighted, cited only | Fig. 7 photo of the SGT-A05 AM premixer (catalog row; photo has no scale and was not scaled) |
| S2 | [Siemens achieves breakthrough with 3D printed combustion component for SGT-A05 (press release)](https://www.powermag.com/press-releases/siemens-achieves-breakthrough-with-3d-printed-combustion-component-for-sgt-a05/) (Siemens, mirrored by POWER magazine, 2018-08-08) | copyrighted, cited only | first AM combustion part certified for the SGT-A05 (catalog row) |
| S3 | [Edison literature search: industrial and power-generation gas turbines](../edison/gas-turbines-power/answer.md) (this repository, edison/gas-turbines-power/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 and S1 give only the function and the AM process, plus a photo without scale; no dimension is public.
2. A swirl premixer is drawn at a plausible 72 mm x 115 mm: 12 tangential slots, an annular fuel plenum with
   1 mm holes into the slots, a mixing tube and a pilot centerbody.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 72 mm | est.: premixer of a 5 MW class aeroderivative can/annular DLE combustor | +-35 % |
| `length` | 115 mm | est. | +-35 % |
| `bore` | 36 mm | plausible: mixing-tube bore | +-12 |
| `tube_wall` | 2 mm | plausible | +-0.8 |
| `slots` | 12 count | plausible: tangential air slots | +-4 |
| `slot_w` | 4 mm | plausible | +-1.5 |
| `swirler_h` | 20 mm | plausible | +-6 |
| `fuel_hole` | 1 mm | plausible: fuel holes into the slots | unknown |
| `centerbody` | 14 mm | plausible: pilot centerbody OD | +-5 |
| `pilot_bore` | 4 mm | plausible | unknown |

## What the evidence pins down

- premixer of the SGT-A05 dry-low-emission combustor, made by metal AM (S1, S2)
- first AM combustion component certified for the SGT-A05 (S2)

## Still guessed

- all dimensions
- internal layout
- alloy
- **Plausible, not from evidence:** 72 mm OD, 115 mm long
- **Plausible, not from evidence:** 12 tangential slots of 4 mm, 20 mm tall, fed by 1 mm holes from an annular plenum
- **Plausible, not from evidence:** pilot centerbody with a 4 mm bore and 8 nose holes
- **Plausible, not from evidence:** alloy (not named in the sources)

## Model and FT-1

- Bounding box 80.0 × 72.0 × 115.0 mm, volume 123.1 cm³ (1009.4 g in Ni-based (alloy not stated) by handbook density; 328.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.208x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.153 (up axis y, height 72.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.208 (up axis y, height 72.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.161 (up axis y, height 72.0 mm)
- Fine features: smallest channel/hole 0.167 mm at 0.208 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm slice through the slots (z 8-19, 72 mm OD) at full size on the T3 plate

## Printing it on FT-1

At 72 x 115 mm it does not fit as one piece; the full-size 11 mm slice through the swirler slots fits the T3 plate.
