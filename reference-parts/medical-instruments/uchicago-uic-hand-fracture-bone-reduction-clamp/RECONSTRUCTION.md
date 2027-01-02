# Metal-printed novel bone reduction clamp for hand fractures (University of Illinois at Chicago): reconstruction

A hand-held clamp that holds two bone fragments in position while a plate or screw is placed; the point of the study was that a surgeon can design and print one for a specific case.

Catalog row `uchicago-uic-hand-fracture-bone-reduction-clamp` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material 316L. **Fidelity D**: Only the abstract and a citing sentence were read: a CAD-designed clamp, final prototype printed from the CAD file and used in the operating room, metal SLM per S2. No dimension, alloy or drawing was available, so a scissor-type pointed reduction clamp is drawn with estimated sizes.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`uchicago-uic-hand-fracture-bone-reduction-clamp.step`](uchicago-uic-hand-fracture-bone-reduction-clamp.step), [`uchicago-uic-hand-fracture-bone-reduction-clamp.stl`](uchicago-uic-hand-fracture-bone-reduction-clamp.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Application of 3-dimensional printing in hand surgery for production of a novel bone reduction clamp](https://doi.org/10.1016/j.jhsa.2014.06.009) (Fuller SM, Butz DR, Vevang CB, Makhlouf MV, J Hand Surg Am 39:1840-1845, 2014) | copyrighted, cited only | abstract only: a novel clamp designed in CAD, prototyped, and a final prototype printed from the CAD file was used in the operating room |
| S2 | [3D printer-driven design of a non-assembly titanium surgical instrument using compliant lattice flexures](https://doi.org/10.1016/j.matdes.2024.112845) (Lussenburg K et al., Materials & Design 240:112845, 2024) | CC BY 4.0 | introduction lists the clamp [11] among SLM surgical-instrument applications (metal) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's abstract gives no geometry, so the clamp is a standard pointed reduction clamp scaled down for hand bones (est.).
2. Two straight arms cross at a pivot (14 deg half angle), each 52 mm to a finger ring and 35 mm to an inward-turned
   pointed prong; one arm sits in the lower layer, the other in the upper.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `overall_len` | 120 mm | est.: hand-surgery pointed reduction clamps are 100-140 mm | +-20 mm |
| `pivot_to_tip` | 35 mm | est.: jaw length from the pivot to the point | +-10 mm |
| `pivot_to_ring` | 52 mm | est.: handle length from the pivot to the ring center | +-15 mm |
| `arm_w` | 5 mm | est.: arm bar width | +-1.5 mm |
| `arm_t` | 3 mm | est.: arm thickness (one layer of the crossing pair) | +-1 mm |
| `ring_od` | 16 mm | est.: finger ring outer diameter | +-4 mm |
| `ring_id` | 11 mm | est.: finger ring inner diameter | +-3 mm |
| `half_angle` | 14 deg | est.: half angle between the arms at the pivot, handles open | +-5 deg |
| `prong_len` | 10 mm | est.: inward-bent pointed prong at each jaw tip | +-3 mm |
| `pivot_pin_d` | 3 mm | est.: pivot pin diameter | +-0.5 mm |
| `tip_d` | 1 mm | est.: prong tip width | +-0.4 mm |

## What the evidence pins down

- a metal clamp printed straight from CAD for use on hand-fracture reduction (S1, S2)

## Still guessed

- all dimensions and the jaw form (S1's full text has step-by-step CAD figures)
- alloy
- locking mechanism
- **Plausible, not from evidence:** scissor geometry and every dimension
- **Plausible, not from evidence:** pointed inward prongs on each jaw
- **Plausible, not from evidence:** 316L as the alloy
- **Plausible, not from evidence:** the two arms drawn in two layers with a plain pivot collar (a real clamp has a box-lock or a pin)

## Model and FT-1

- Bounding box 101.3 × 43.8 × 6.0 mm, volume 3.4 cm³ (27.1 g in 316L by handbook density; 9.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.07 (up axis z, height 6.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.346 (up axis z, height 6.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.205 (up axis y, height 43.82 mm)
- Fine features: none flagged
- Full-size section that fits: the whole clamp at full size (about 100 x 45 x 6 mm) on the T3 plate

## Printing it on FT-1

The clamp is roughly 100 mm long and 6 mm tall as two 3 mm layers, so it lies flat on the T3 plate (108 mm usable). It is
too long for D40 and D25. In this model the pivot collar joins the two arms; to print a working clamp, print the arms apart. The 3 mm
thickness and the 1 mm prong tips are above FT-1's 0.40 mm line.
