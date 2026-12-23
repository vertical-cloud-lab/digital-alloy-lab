# Siemens SGT5/6-8000H burner swirler, printed 16 to a build: reconstruction

Swirler of the can burner of the Siemens SGT5-8000H / SGT6-8000H heavy-duty gas turbines: it spins the air that carries fuel into the flame for stable lean combustion. Siemens prints them 16 to a plate by LPBF (S1).

Catalog row `siemens-sgt-8000h-am-burner-swirler` in [`../catalog.md`](../catalog.md). Process LPBF, material Ni-based (alloy not stated). **Fidelity D**: S1 shows 16 swirlers in one build but no scale and no dimension; the part is drawn as a typical axial swirler sized to fit 16 on a 400 mm class plate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`siemens-sgt-8000h-am-burner-swirler.step`](siemens-sgt-8000h-am-burner-swirler.step), [`siemens-sgt-8000h-am-burner-swirler.stl`](siemens-sgt-8000h-am-burner-swirler.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Improving efficiency of micro gas turbine systems by integration of combustor and recuperator using additive manufacturing](https://doi.org/10.1007/s00170-023-11396-z) (Int. J. Adv. Manuf. Technol., 2023) | copyrighted, cited only | 16-part LPBF build of SGT-8000H swirlers/burners; photo not scaled (catalog row; not re-read) |
| S2 | [Edison literature search: industrial and power-generation gas turbines](../edison/gas-turbines-power/answer.md) (this repository, edison/gas-turbines-power/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the process and that 16 swirlers are printed together, with a photo but no dimension.
2. 16 parts on a 400 mm class plate bounds the OD near 90-100 mm; hollow vanes, hub gallery and holes are plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `per_build` | 16 count | S1: 16 swirlers per build plate | stated |
| `od` | 92 mm | est.: 16 swirlers with supports on a 400 mm class plate (4 x 4 at about 100 mm pitch) | +-30 % |
| `length` | 70 mm | est. | +-30 % |
| `hub_od` | 32 mm | plausible | +-10 |
| `shroud_wall` | 2.5 mm | plausible | +-1 |
| `vanes` | 14 count | plausible | +-4 |
| `vane_t` | 4.2 mm | plausible: hollow vane | +-1.5 |
| `vane_wall` | 1.4 mm | plausible | +-0.5 |
| `vane_angle` | 38 deg | plausible | +-10 |
| `fuel_hole` | 0.8 mm | plausible: trailing-edge fuel holes | unknown |

## What the evidence pins down

- SGT5/6-8000H burner swirlers are printed 16 to a build by LPBF (S1)

## Still guessed

- all dimensions
- swirler type (axial vs radial)
- internal fuel passages
- alloy
- **Plausible, not from evidence:** 92 mm OD, 70 mm long
- **Plausible, not from evidence:** 14 hollow vanes of 4.2 mm at 38 deg with a hub gallery and 0.8 mm trailing holes
- **Plausible, not from evidence:** central 8 mm pilot bore
- **Plausible, not from evidence:** alloy

## Model and FT-1

- Bounding box 91.9 × 92.0 × 70.0 mm, volume 134.7 cm³ (1104.6 g in Ni-based (alloy not stated) by handbook density; 359.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.214x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.157 (up axis z, height 70.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.214 (up axis z, height 70.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.214 (up axis z, height 70.0 mm)
- Fine features: smallest wall 0.3 mm at 0.214 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.171 mm at 0.214 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm axial slab through the vane ring (z 18-29) of 92 mm OD fits only the T3 plate (92 x 47 mm cut half)

## Printing it on FT-1

92 mm OD x 70 mm tall: too tall for FT-1. A full-size 11 mm slice through the vanes shows the hollow vanes (1.4 mm
walls) and the hub gallery; it fits the T3 plate if cut in half (92 x 46 mm).
