# ExxonMobil / AML3D WAAM high-pressure piping vessel (about 8 m, about 8 t): outer form at true size: reconstruction

High-pressure piping vessel for an ExxonMobil Asia Pacific site, ordered from AML3D as the largest 3D printed pressure vessel: the case is printed steel for pressure containment, with the first version certified by LRQA (S1).

Catalog row `exxonmobil-aml3d-waam-pressure-vessel` in [`../catalog.md`](../catalog.md). Process WAAM (AML3D Arcemy), material Steel (grade not stated). **Fidelity D**: S1 states the length (about 8 m), the mass (about 8 t), the process and machine (WAAM on an Arcemy) and the certifier (LRQA); it gives no diameter, wall, head type, nozzle layout or alloy and no drawing. The model is a typical horizontal vessel at the stated length and mass: shell, 2:1 heads, three nozzles, a head manway and two saddles, outer form and wall only.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`exxonmobil-aml3d-waam-pressure-vessel.step`](exxonmobil-aml3d-waam-pressure-vessel.step), [`exxonmobil-aml3d-waam-pressure-vessel.stl`](exxonmobil-aml3d-waam-pressure-vessel.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [ExxonMobil Orders World's Largest 3D Printed Pressure Vessel From AML3D](https://3dprint.com/292418/exxonmobil-orders-worlds-largest-3d-printed-pressure-vessel-from-aml3d/) (3DPrint.com, 2022-07-01) | copyrighted, cited only | ExxonMobil Asia Pacific order to AML3D (Adelaide) for a high-pressure piping vessel about 8 m long and about 8 t by wire arc AM on an Arcemy system; first version certified by LRQA; material and diameter not stated |
| S2 | [ASME Boiler and Pressure Vessel Code, Section VIII Division 1 (2:1 elliptical heads, UG-32)](https://www.asme.org/codes-standards/find-codes-standards/bpvc-viii-1-bpvc-section-viii-rules-construction-pressure-vessels-division-1) (ASME, 2023) | copyrighted, cited only | 2:1 elliptical head proportion used for the heads |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives about 8 m and about 8 t, WAAM on an Arcemy, certified by LRQA.
2. A horizontal vessel at that length: 1,220 mm OD shell, 2:1 elliptical heads (S2), two 10 in nozzles on top, a 4 in bottom drain, a 24 in manway on one head, two saddles.
3. The wall (30 mm) was tuned so the model's mass in steel lands near 8 t.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 8000 mm | S1 (stated: about 8 m long, overall) | +-300 |
| `mass_kg` | 8000 kg | S1 (stated: about 8 t) | +-800 |
| `od` | 1220 mm | est.: 48 in shell for a high-pressure piping vessel; not stated | +-250 |
| `wall` | 30 mm | est.: tuned so the model mass lands near the stated 8 t | +-8 |
| `head_depth` | 305 mm | S2 (2:1 elliptical head: depth = OD/4) | +-5 |
| `nozzle_od` | 273.1 mm | est.: two 10 in top nozzles | +-30 |
| `nozzle_flange_od` | 420 mm | est.: Class 900 10 in flange | +-30 |
| `manway_od` | 610 mm | est.: 24 in head manway | +-60 |
| `drain_od` | 114.3 mm | est.: 4 in bottom drain | +-15 |
| `saddle_w` | 300 mm | est. | +-80 |

## What the evidence pins down

- about 8 m long, about 8 t, by wire arc AM on an AML3D Arcemy (S1)
- ExxonMobil Asia Pacific order, called the largest 3D printed pressure vessel; first version certified by LRQA (S1)

## Still guessed

- diameter, wall and head type
- nozzle count, sizes and positions
- material (steel is assumed)
- whether the vessel is one piece or welded from printed sections
- **Plausible, not from evidence:** 1,220 mm OD and 30 mm wall (tuned to the stated 8 t)
- **Plausible, not from evidence:** 2:1 elliptical heads
- **Plausible, not from evidence:** two 10 in top nozzles, one 4 in drain, one 24 in head manway
- **Plausible, not from evidence:** two saddles under the shell
- **Plausible, not from evidence:** no internals, no weld-bead texture, material not stated

## Model and FT-1

- Bounding box 8160.0 × 1280.0 × 1900.0 mm, volume 1000686.2 cm³ (7855386.8 g in Steel (grade not stated) by handbook density; 2671832.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0086x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0086 (up axis y, height 1280.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0044 (up axis y, height 1280.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0025 (up axis y, height 1280.0 mm)
- Fine features: smallest wall 0.258 mm at 0.0086 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.691 mm at 0.0086 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 108 x 47 mm full-size axial slab (11 mm thick) through the shell wall at a nozzle neck and its weld transition on T3

## Printing it on FT-1

The vessel is 8 m long and does not scale to FT-1 (0.01x on T3). What is printable at full size is a slab through the
shell wall and one nozzle neck, 30 mm wall by 108 mm, which shows the thick-wall form but is far from FT-1's resolution
limits; WAAM beads are about 5 to 8 mm wide, so LPBF is a different process from the real one.
