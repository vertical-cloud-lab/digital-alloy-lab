# Three-vane 316L waterjet pump impeller for a 2 m personal jet boat (CMG Technologies, bound-metal filament, sintered): reconstruction

Axial-flow impeller of the waterjet pump on a 2 m personal boat, the owner's own design printed in 316L to replace a plastic print that was not strong enough (S1).

Catalog row `cmg-316l-waterjet-impeller-personal-boat` in [`../catalog.md`](../catalog.md). Process metal material extrusion (bound 316L filament, 0.5 mm nozzle, 80 % infill), debound and sintered, material 316L. **Fidelity D**: no dimension is published; the shape (three wrapped vanes, conical hub, front boss) is read from S1's photos, and the 85 mm size is a rough scale from a pen tip, typical of a small boat's jet unit.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `cmg-316l-waterjet-impeller-personal-boat.step` and `cmg-316l-waterjet-impeller-personal-boat.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Boat impeller (case study)](https://cmgtechnologies.co.uk/case_study/boat-impeller/) (CMG Technologies, 2023) | copyrighted, cited only | CMG Tech-X 316L filament on a 3DGence MP260x (0.5 mm nozzle, 80 % infill), debound and sintered; the owner's own design, replacing a PETG/nylon impeller; product photo of two impellers (three vanes, conical hub, front boss, a pen tip for scale) and the owner's photo of the impeller in the pump seen from the outlet (hub end, shaft, vane roots) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The hub is a revolved cone (outlet face 0.45 D, front boss 0.2 D, 0.75 D long). Each vane is a loft of nine radial rectangles in horizontal planes, turned through 130 deg over 50 mm (a lead of 138 mm, 27 deg at the tip), each starting just inside the cone so the vane meets the hub. The rectangles keep one circumferential width, so the vane is 2.5 mm thick at the tip and about 4.5 mm at the root. S1's product photo shows the vane count, the conical hub and the boss; the owner's photo, looking into the pump from the outlet, gives the hub end at about 0.45 of the pump bore. A pen tip in the product photo (cone base about 32 px, taken as 8.5 mm) against the impeller (about 280 px) suggests 75-100 mm; 85 mm is used.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 85 mm | est.: S1 product photo, impeller about 280 px across against a pen tip whose cone base (about 32 px) is taken as 8.5 mm; a typical small jet unit for a 2 m boat | +-25 % |
| `Z` | 3 vanes | S1 photos (three vanes) | exact |
| `hub_out` | 38 mm | S1 outlet photo: hub end face about 270 px against a 640 px pump bore, so about 0.45 D | +-15 % |
| `hub_in` | 19 mm | S1 product photo: front boss about 0.2 D across | +-20 % |
| `bore_d` | 10 mm | S1 product photo: bore about 0.1 D (the owner's photo shows a thicker shaft end, about 0.18 D) | +-4 mm |
| `hub_len` | 62 mm | S1 product photo: hub from boss to outlet face about 0.75 D | +-15 % |
| `vane_len` | 50 mm | S1 photos: vanes run from the outlet face to just behind the boss (about 0.6 D) | +-15 % |
| `wrap` | 130 deg | S1 photos: each vane wraps a little over a third of a turn; neighbors overlap in the axial view | +-25 |
| `t_tip` | 2.5 mm | est.: printed vane tip, about five 0.5 mm extrusion widths | +-1 mm |

## What the evidence pins down

- three overlapping helical vanes on a conical hub with a small front boss; vane roots flush with the flat outlet face (S1 photos)
- 316L bound-metal extrusion at 80 % infill, debound and sintered; replaced a PETG/nylon impeller that lacked strength (S1)

## Still guessed

- absolute size
- vane lead, thickness and leading-edge shape
- bore and drive
- **Plausible, not from evidence:** diameter 85 mm (scales every length)
- **Plausible, not from evidence:** helicoidal vanes of constant lead and constant circumferential width
- **Plausible, not from evidence:** plain round bore (the real drive, a spline, thread or key, is not visible)

## Model and FT-1

- Bounding box 85.2 × 85.2 × 62.0 mm, volume 55.5 cm³ (441.4 g in 316L by handbook density; 148.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.242x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.177 (up axis z, height 62.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.242 (up axis z, height 62.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.242 (up axis z, height 62.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole impeller at 0.24x fits D40 (15 mm tall); a full-size 47 x 47 x 11 mm slice through one vane tip and the hub fits T3

## Printing it on FT-1

At about 85 mm across and 62 mm long it does not fit FT-1 whole at full size; the whole impeller fits the D40 plate at about 0.24x (its 15 mm height is the limit). Printing it at 0.24x in 316L is a direct comparison with S1's sintered filament part, and a full-size slice through a vane tests a 2.5 mm overhanging helical wall.
