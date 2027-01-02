# WAAM tee branch with integrated substrate for a subsea pipeline (Saipem, printed by Vallourec): reconstruction

Branch connection in a subsea pipeline: the tee joins a branch line to the run pipe (S1).

Catalog row `saipem-vallourec-waam-subsea-tee-branch-integrated-substrate` in [`../catalog.md`](../catalog.md). Process WAAM (wire arc DED) onto a seamless base pipe, then machined, material HSLA steel. **Fidelity D**: the abstract (S1) describes the component in words only: no size, alloy or image is published there, so a typical subsea tee is drawn, with the square WAAM base it names.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `saipem-vallourec-waam-subsea-tee-branch-integrated-substrate.step` and `saipem-vallourec-waam-subsea-tee-branch-integrated-substrate.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Wire Arc Additive Manufacturing (WAAM) Component with Integrated Substrate for Subsea Tee Branch Application (Caron et al., Saipem and Vallourec, OTC-35610-MS)](https://doi.org/10.4043/35610-MS) (Offshore Technology Conference, 2025-04-28) | abstract read through OpenAlex (W4409856024); paper not read | text: WAAM branch on a seamless base pipe used as the substrate, a novel square base design, machining for LPI and UT, destructive tests (chemistry, tensile, hardness, Charpy, macro and micro, porosity, bend), qualified to the contractor's requirements under DNV-ST-B203 |
| S2 | [Wire Arc Additive Manufacturing for Subsea Components - The First of a Kind 3D Printed Subsea Flange (OTC-32364-MS)](https://doi.org/10.4043/32364-MS) (Offshore Technology Conference, 2023-04-24) | abstract read through OpenAlex (W4366777536) | the same program's first part, in an ASTM A694 F65-equivalent grade |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 12 in run pipe with a square block on its crown and an 8 in branch rising from it, bored through to the run. The square base stands for S1's 'novel square base design'; every size is an estimate.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `run_od` | 323.9 mm | est.: 12 in run pipe (no size published, S1) | +-40 % |
| `run_wt` | 25 mm | est.: run pipe wall | +-40 % |
| `run_l` | 700 mm | est.: run length | +-40 % |
| `base_w` | 300 mm | est.: side of the square WAAM base on the pipe (S1 names a square base design; size not published) | +-40 % |
| `base_h` | 60 mm | est.: height of the square base above the pipe crown | +-40 % |
| `br_od` | 219.1 mm | est.: 8 in branch outlet | +-40 % |
| `br_wt` | 25 mm | est.: branch wall | +-40 % |
| `br_h` | 220 mm | est.: branch height above the pipe crown | +-40 % |

## What the evidence pins down

- a WAAM branch deposited on a seamless base pipe that serves as the substrate, with a square base so the interface between the pipe and the deposit can be inspected (S1)
- machined for LPI and UT, which found no defect, then destructively tested in the WAAM region and across the interface; it globally met the contractor's specification and was qualified to it under DNV-ST-B203 (S1)

## Still guessed

- every dimension
- the alloy
- the branch's shape above the base
- **Plausible, not from evidence:** a 12 in run pipe with an 8 in branch
- **Plausible, not from evidence:** the square base's size and height
- **Plausible, not from evidence:** pipeline steel as the alloy (S2's grade)

## Model and FT-1

- Bounding box 700.0 × 323.9 × 543.8 mm, volume 24602.4 cm³ (193129.0 g in HSLA steel by handbook density; 65688.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.046x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.034 (up axis y, height 323.9 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.046 (up axis y, height 323.9 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.027 (up axis z, height 543.8 mm)
- Fine features: none flagged
- Full-size section that fits: far larger than FT-1; an 11 mm slab across the square base and branch wall at full size would show the deposit-to-pipe interface the qualification inspected

## Printing it on FT-1

Not a candidate for FT-1 at full size; its value is the qualification route: a WAAM deposit on a wrought substrate qualified under DNV-ST-B203, with the interface inspected and tested.

## Notes

Second part of Saipem's WAAM program after the 11 in API 6A flange (cataloged separately).
