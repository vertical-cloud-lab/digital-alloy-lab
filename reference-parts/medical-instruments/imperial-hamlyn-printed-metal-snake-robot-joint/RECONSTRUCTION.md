# Notched-tube flexible joint for a snake-like surgical robot, printed in metal (Imperial College): reconstruction

The bending element of a section of a snake-like surgical robot: a compliant tube that bends under tendon pull and carries a central working channel.

Catalog row `imperial-hamlyn-printed-metal-snake-robot-joint` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity D**: Only the abstract page was read (metal powder-bed printed flexible joint, variations tested, one survived 100,000 cycles). The joint's actual cut pattern, sizes and alloy were not available; the notched tube with lumen and tendon holes is a typical flexible-joint form with every size estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`imperial-hamlyn-printed-metal-snake-robot-joint.step`](imperial-hamlyn-printed-metal-snake-robot-joint.step), [`imperial-hamlyn-printed-metal-snake-robot-joint.stl`](imperial-hamlyn-printed-metal-snake-robot-joint.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design and fabrication of a 3D printed metallic flexible joint for snake-like surgical robot](https://doi.org/10.1109/LRA.2019.2896475) (Hu Y, Zhang L, Li W, Yang G-Z, IEEE Robotics and Automation Letters 4(2):1557-1563, 2019) | copyrighted, cited only | abstract page only: a metal powder-bed printed flexible joint for a multisection flexible endoscope, design variations compared, an example surviving 100,000 full loading cycles |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's abstract page says only that the metal flexible joint was printed and cycled, so a notched tube is drawn (est.): 8 mm OD,
   3.5 mm lumen, 30 mm long, eight 1.6 mm notches 5 mm deep alternating in two planes and sides (single-sided, leaving a 3 mm backbone, so each notch opens into the lumen).
2. Four 0.8 mm tendon holes at 3.1 mm radius run the full length.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 8 mm | est.: snake-robot section for a flexible endoscope, 6-10 mm | +-2 mm |
| `lumen_d` | 3.5 mm | est.: central working channel | +-1 mm |
| `length` | 30 mm | est.: one flexible joint, about 4 diameters | +-8 mm |
| `n_notches` | 8 count | est.: notch pairs along the joint | +-3 |
| `notch_w` | 1.6 mm | est.: notch width (axial) | +-0.4 mm |
| `notch_depth` | 5 mm | est.: notch depth from the outside, leaves a 3 mm backbone | +-1 mm |
| `tendon_d` | 0.8 mm | est.: tendon hole diameter | +-0.2 mm |
| `tendon_r` | 3.1 mm | est.: tendon hole radius from the axis (0.9 mm from the outside) | +-0.3 mm |
| `end_ring` | 3 mm | est.: solid end rings for the mounting | +-1 mm |

## What the evidence pins down

- a metal powder-bed printed flexure joint for a snake-like multisection endoscope that survives 100,000 loading cycles (S1)

## Still guessed

- cut pattern
- dimensions
- alloy
- tendon routing
- **Plausible, not from evidence:** notched-tube form (the paper's joint may use another compliant pattern)
- **Plausible, not from evidence:** all dimensions
- **Plausible, not from evidence:** 316L
- **Plausible, not from evidence:** tendon holes

## Model and FT-1

- Bounding box 8.0 × 8.0 × 30.0 mm, volume 0.9 cm³ (6.8 g in 316L by handbook density; 2.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.38 (up axis y, height 8.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.15 (up axis x, height 8.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.67 (up axis x, height 8.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole joint at full size (8 x 8 x 30 mm), standing on the D25 sleeve or lying on T3

## Printing it on FT-1

The joint is 8 mm across and 30 mm long: it fits D25 and D40 as a tilted or 15 mm tall section, or lies flat on T3. The 0.8 mm
tendon holes are at FT-1's hole line, and the 1.6 mm notches are well above it, so this is a fair test of fine flexure
geometry. Print upright (notches become overhang bridges of 8 mm; supports inside the lumen) or tilted.
