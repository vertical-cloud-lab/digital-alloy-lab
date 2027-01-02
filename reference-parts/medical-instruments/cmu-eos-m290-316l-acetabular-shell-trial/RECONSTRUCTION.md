# 316L acetabular shell trial, 50 mm OD (EOS M290, Carnegie Mellon feasibility study): reconstruction

A try-in instrument the surgeon seats in the reamed socket to judge the size of the final acetabular cup. S1 printed it to show that LPBF 316L meets the +-125 um tolerance for custom instruments.

Catalog row `cmu-eos-m290-316l-acetabular-shell-trial` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity D**: Only the 50 mm nominal outer diameter (49.98 mm measured) and the process are stated. The hemispherical shell, 2.5 mm wall, apical hole, rim notches and trial holes are estimated from the typical trial form and the paper's photo; no wall thickness or height is published.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`cmu-eos-m290-316l-acetabular-shell-trial.step`](cmu-eos-m290-316l-acetabular-shell-trial.step), [`cmu-eos-m290-316l-acetabular-shell-trial.stl`](cmu-eos-m290-316l-acetabular-shell-trial.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Feasibility of Metal Additive Manufacturing for Fabricating Custom Surgical Instrumentation for Hip and Knee Implants (Procedia Manufacturing 34:..., NAMRC 47)](https://doi.org/10.1016/j.promfg.2019.06.207) (Nahata and Ozdoganlar (Carnegie Mellon University), 2019) | CC BY-NC-ND 3.0 (cited only; no figure reproduced) | sec. 4 and Fig. 9: acetabular shell trial, nominal OD 50 mm, caliper reading 49.98 mm, tolerance +-125 um; EOS M290, 316L, 20 um layers, 195 W; printed with supports and tumbled. Fig. 9 shows a hemispherical shell form |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the outer diameter (50 mm nominal, 49.98 mm caliper), so the outer sphere has R = 24.99 mm.
2. A 2.5 mm shell (est.) is cut as the upper half of that sphere, with an 8 mm apical hole, three rim notches and two rings of
   3 mm holes (est.), the usual look of a trial shell.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od_nominal` | 50 mm | S1 sec. 4 (stated): nominal outer diameter 50 mm | +-0.125 mm |
| `od_measured` | 49.98 mm | S1 sec. 4 (stated): caliper reading 49.98 mm | +-0.05 mm |
| `wall` | 2.5 mm | est.: shell wall of a metal trial (not published); 6x FT-1's 0.40 mm wall line | +-1 mm |
| `height_frac` | 1 x R | est.: hemisphere, height = outer radius (photo form, Fig. 9) | +-0.1 |
| `pole_hole_d` | 8 mm | est.: apical hole for the impactor or a screw dome | +-3 mm |
| `rim_notch_w` | 4 mm | est.: three rim notches for orientation | +-2 mm |
| `rim_notch_depth` | 4 mm | est.: rim notch depth | +-2 mm |
| `scallop_d` | 3 mm | est.: 12 trial holes through the dome | +-1 mm |

## What the evidence pins down

- outer diameter 50 mm (49.98 mm measured), printed in 316L on an EOS M290 with 20 um layers (S1)

## Still guessed

- wall, height, rim and hole features
- print orientation (S1 says supports were used)
- **Plausible, not from evidence:** 2.5 mm wall
- **Plausible, not from evidence:** hemisphere height
- **Plausible, not from evidence:** 8 mm apical hole
- **Plausible, not from evidence:** three rim notches
- **Plausible, not from evidence:** twelve 3 mm trial holes in two rings

## Model and FT-1

- Bounding box 49.9 × 50.0 × 24.7 mm, volume 8.4 cm³ (66.8 g in 316L by handbook density; 22.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.608x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.446 (up axis z, height 24.67 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.608 (up axis z, height 24.67 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.416 (up axis z, height 24.67 mm)
- Fine features: none flagged
- Full-size section that fits: a quarter of the dome (about 25 x 25 x 25 mm), or the whole shell at 0.6x on D40

## Printing it on FT-1

The shell is 50 mm across and 25 mm tall, larger than the D40 plate (35.8 mm usable) and taller than T3's 11 mm, so print
it at 0.6x on D40 (30 mm across, 15 mm tall) or a quarter sector at full size on T3 lying on its side.
At 0.6x the 2.5 mm wall becomes 1.5 mm and the 3 mm holes 1.8 mm, still above FT-1's lines. Print rim down, dome up.
