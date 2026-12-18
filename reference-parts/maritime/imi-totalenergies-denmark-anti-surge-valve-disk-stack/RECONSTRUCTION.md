# IMI Retrofit3D DRAG disk stack for TotalEnergies EP Denmark anti-surge valves (LPBF nickel alloy, sour gas): reconstruction

Pressure-reducing trim of a gas compressor's anti-surge valve: the gas flows from the bore outward through many small passages, each turning repeatedly to break the pressure down in stages and keep velocity low.

Catalog row `imi-totalenergies-denmark-anti-surge-valve-disk-stack` in [`../catalog.md`](../catalog.md). Process LPBF, proprietary sour-service heat treatment, material Nickel alloy (grade not named). **Fidelity D**: no dimension or photo of the part is published (S1's photos are test specimens); a typical DRAG multi-stage, multi-path disk stack of a 6 in anti-surge valve is drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `imi-totalenergies-denmark-anti-surge-valve-disk-stack.step` and `imi-totalenergies-denmark-anti-surge-valve-disk-stack.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [IMI and TotalEnergies qualify printed nickel alloy trims for sour gas](https://3dprintingindustry.com/news/imi-and-totalenergies-qualify-printed-nickel-alloy-trims-for-sour-gas-256076/) (3D Printing Industry, 2026-10-30) | copyrighted, cited only | IMI Retrofit3D, multi-stage DRAG trim, LPBF nickel alloy, seven anti-surge valves; photos show test specimens only |
| S2 | [IMI and TotalEnergies Successfully Deploy 3D-Printed Anti-Surge Valve Components for Sour-Gas Applications](https://themachinemaker.com/news/imi-and-totalenergies-successfully-deploy-3d-printed-anti-surge-valve-components-for-sour-gas-applications/) (The Machine Maker, 2026-10-30) | copyrighted, cited only | 'nickel-based alloy disk stacks', DNV-ST-B203 AMC level 3, H2S partial pressure up to 3.3 kPa |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Grade D. A DRAG trim is a stack of disks with labyrinth passages; here it is one annular solid (200 mm OD, 120 mm bore, 136 mm tall) with 12 levels on a 10 mm pitch between 8 mm end rings. Each level has 20 passages 3 x 3 mm that run from the bore to the OD in radial steps joined by 6 deg tangential jogs (five jogs, ten right-angle turns), mitered at the corners; alternate levels are turned half a pitch.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 200 mm | est.: disk stack of a 6 in anti-surge globe valve (anti-surge valves run about 4-24 in; size not stated) | +-80 mm |
| `id` | 120 mm | est.: plug bore about 0.6 of the stack OD | +-40 mm |
| `n_levels` | 12 levels | est.: number of disk levels in the active stroke | +-6 |
| `level_pitch` | 10 mm | est.: one 'disk' per 10 mm (wrought DRAG disks are thinner, but AM can merge them) | +-4 mm |
| `end_ring` | 8 mm | est.: solid ring above and below the active disks | +-4 mm |
| `n_paths` | 20 paths | est.: passages per level | +-8 |
| `n_turns` | 10 turns | est.: right-angle turns per passage (five jogs), each a pressure-drop stage | +-4 |
| `path_w` | 3 mm | est.: passage width | +-1 mm |
| `path_h` | 3 mm | est.: passage height within each level | +-1 mm |
| `jog_deg` | 6 deg | est.: tangential jog of each stage | +-2 |

## What the evidence pins down

- multi-stage, multi-path DRAG trim (disk stack) printed in a nickel alloy by LPBF (S1, S2)
- seven anti-surge valves in sour-gas compressor service, DNV-ST-B203 AMC level 3, H2S to 3.3 kPa (S2)
- only the trim is replaced; valve bodies and pipework stay (S1)

## Still guessed

- valve size and every dimension
- passage count, turn count and section
- the nickel alloy grade
- **Plausible, not from evidence:** monolithic annular stack (wrought DRAG stacks are brazed thin disks)
- **Plausible, not from evidence:** 20 passages per level, each with five tangential jogs (ten right-angle turns), staggered level to level
- **Plausible, not from evidence:** 200 mm OD, 120 mm bore, 12 active levels

## Model and FT-1

- Bounding box 199.9 × 199.9 × 136.0 mm, volume 2557.6 cm³ (None g in Nickel alloy (grade not named) by handbook density; 6828.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.11x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0809 (up axis z, height 136.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.11 (up axis z, height 136.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.104 (up axis z, height 136.0 mm)
- Fine features: smallest wall 0.331 mm at 0.11 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.331 mm at 0.11 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 11 mm slab containing one level of passages (a 108 x 47 mm sector of the ring) fits T3; or the whole stack at 0.08x

## Printing it on FT-1

The real part is an LPBF part with small internal passages, so a full-size sector of one or two levels (T3, 11 mm tall, 3 x 3 mm passages printed horizontally) is a meaningful FT-1 test of powder removal from tortuous channels; the whole stack only fits at about 0.08x, where the passages close up.

## Notes

Neither source names the installation; TotalEnergies EP Denmark operates in the Danish North Sea, so offshore service is likely but not stated. The nickel alloy is not named (sour service suggests 625 or 718); no density key is set, so part.yaml gives no mass in the original alloy.
