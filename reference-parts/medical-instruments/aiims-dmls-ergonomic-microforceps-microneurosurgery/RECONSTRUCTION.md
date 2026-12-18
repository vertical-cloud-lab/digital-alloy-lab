# DMLS ergonomically modified bayonet microforceps for microneurosurgery (AIIMS New Delhi): reconstruction

A spring-arm tweezer-type instrument for holding tissue under the operating microscope; the study printed a version with a reshaped grip that cut the finger force needed to close it.

Catalog row `aiims-dmls-ergonomic-microforceps-microneurosurgery` in [`../catalog.md`](../catalog.md). Process DMLS (LPBF), material 316L. **Fidelity D**: Only the abstract was read: it says the modified and original forceps were CAD-modeled and printed by DMLS and the ergonomic change cut the applied force by 47.5 percent. No dimension, alloy or drawing was available, so the shape is a typical 190 mm bayonet microforceps with a widened grip pad, all estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`aiims-dmls-ergonomic-microforceps-microneurosurgery.step`](aiims-dmls-ergonomic-microforceps-microneurosurgery.step), [`aiims-dmls-ergonomic-microforceps-microneurosurgery.stl`](aiims-dmls-ergonomic-microforceps-microneurosurgery.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Three-Dimensional Printed Ergonomically Improved Microforceps for Microneurosurgery](https://doi.org/10.1016/j.wneu.2020.05.105) (Singh R, Suri A (AIIMS New Delhi), World Neurosurgery 141:e271-e277, 2020-09) | copyrighted, cited only | abstract only: computer models of existing and modified microforceps, fabricated by direct metal laser sintering; the ergonomic modification cut the applied force by 47.5 percent |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's abstract gives no dimensions, so a standard bayonet microforceps is drawn: two flat spring arms 1.2 mm thick joined at
   a bridge, spreading to 8 mm at rest, a wider grip pad (the ergonomic modification), and tapered tips 0.4 mm apart.
2. The distal 30 mm is offset 4 mm out of the arm plane (bayonet) by a stepped ramp.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 190 mm | est.: standard bayonet microforceps for microneurosurgery are about 190 mm | +-20 mm |
| `arm_t` | 1.2 mm | est.: spring arm thickness (typical flat-spring forceps) | +-0.4 mm |
| `arm_w_base` | 7 mm | est.: arm width at the proximal bridge | +-2 mm |
| `arm_w_grip` | 10 mm | est.: widened finger-grip pad of the ergonomic modification (S1 gives no numbers) | +-3 mm |
| `arm_w_tip` | 1 mm | est.: tip width before the 0.5 mm jaw pad | +-0.3 mm |
| `tip_gap` | 0.4 mm | est.: open gap between closed tips (spring-open arms) | +-0.2 mm |
| `open_spread` | 8 mm | est.: arm separation at the grip end, resting | +-3 mm |
| `bayonet_len` | 30 mm | est.: bayonet offset section near the tip | +-10 mm |
| `bayonet_off` | 4 mm | est.: lateral bayonet offset in z | +-2 mm |

## What the evidence pins down

- a DMLS microneurosurgery forceps with an ergonomic redesign that needs 47.5 percent less applied force (S1)

## Still guessed

- every dimension
- alloy
- what the ergonomic modification changes (grip width, spring rate, arm length)
- **Plausible, not from evidence:** the 190 mm length
- **Plausible, not from evidence:** arm thickness and widths
- **Plausible, not from evidence:** the widened grip pad as the ergonomic change
- **Plausible, not from evidence:** bayonet offset
- **Plausible, not from evidence:** 316L as the alloy (the abstract does not name it)

## Model and FT-1

- Bounding box 190.0 × 28.0 × 5.2 mm, volume 3.7 cm³ (29.4 g in 316L by handbook density; 9.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.598x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.598 (up axis z, height 5.2 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.188 (up axis y, height 28.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.109 (up axis y, height 28.0 mm)
- Fine features: none flagged
- Full-size section that fits: the distal 100 mm: grip pad, taper and tips (about 100 x 15 x 6 mm), or the whole at 0.55x on T3

## Printing it on FT-1

At 190 mm the forceps is longer than the T3 plate (108 mm usable). Print its distal 100 mm (tip, taper and grip pad) full
size on T3, or the whole at 0.55x; at 0.55x the 1.2 mm arms are 0.66 mm, above FT-1's 0.40 mm line, and the 1 mm tips 0.55 mm.
Lay it flat (11 mm tall is enough) with a few supports under the bayonet.
