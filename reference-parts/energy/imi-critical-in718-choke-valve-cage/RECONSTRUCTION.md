# IMI Critical Engineering LPBF Inconel 718 choke-valve cage with a DRAG multi-stage flow path (API 20S AMSL 3): reconstruction

Trim cage of a choke valve in oil and gas production: its DRAG multi-stage ports cut the pressure drop in steps so erosion and noise stay low. Printed in Inconel 718 to API 20S AMSL 3 for an operator field trial (S1).

Catalog row `imi-critical-in718-choke-valve-cage` in [`../catalog.md`](../catalog.md). Process LPBF (Velo3D Sapphire), material IN718. **Fidelity D**: S1 shows the cage only in photos and states no dimension; the 4 in-class size, the wall and every port are plausible. The model is a representative DRAG trim: a thick cage with eight stages of staggered radial ports joined by mid-wall annular galleries, so the flow path is tortuous. What is pinned is the alloy, the process, the machine, the class (API 20S AMSL 3) and the existence of a DRAG path.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`imi-critical-in718-choke-valve-cage.step`](imi-critical-in718-choke-valve-cage.step), [`imi-critical-in718-choke-valve-cage.stl`](imi-critical-in718-choke-valve-cage.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Laying the groundwork for industrial 3D-printed parts](https://www.laserfocusworld.com/industrial-laser-solutions/article/14213498/laying-the-groundwork-for-industrial-3d-printed-parts) (Laser Focus World, 2021-12-21) | copyrighted, cited only | IMI Critical choke-valve cage with a DRAG flow path, Inconel 718, Velo3D Sapphire at Knust-Godwin, API 20S AMSL 3, two first articles in an operator field trial (December 2021); photos only, no dimensions |
| S2 | [API Specification 20S, Additively Manufactured Metallic Components for Use in the Petroleum and Natural Gas Industries](https://www.api.org/products-and-services/standards/important-standards-announcements/api-20s) (American Petroleum Institute, 2021) | copyrighted, cited only | AMSL 3 is the highest specification level |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the alloy, machine, class (API 20S AMSL 3) and DRAG flow path, and only photos; the size is a typical 4 in choke trim.
2. A 150 mm tube (96 mm OD, 64 mm bore) with a top lip; eight rows of staggered radial ports run through annular galleries inside the wall: 16 inner ports of 3.5 mm to a gallery, then 8 outer ports of 6 mm offset by half a pitch.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 150 mm | est.: typical 4 in choke trim cage of its class | +-40 |
| `od` | 96 mm | est. | +-20 |
| `bore` | 64 mm | est.: plug diameter | +-12 |
| `flange_od` | 112 mm | est.: seating lip at the top | +-15 |
| `flange_t` | 10 mm | est. | +-3 |
| `stages` | 8 count | plausible: rows of labyrinth stages along the cage (DRAG, S1) | +-4 |
| `row_pitch` | 14 mm | plausible | +-4 |
| `gallery_r0` | 38 mm | plausible: inner radius of each mid-wall annular gallery | +-3 |
| `gallery_r1` | 42 mm | plausible | +-3 |
| `gallery_h` | 8 mm | plausible | +-2 |
| `in_dia` | 3.5 mm | plausible: inner (throttling) ports | +-1 |
| `in_n` | 16 count | plausible | +-6 |
| `out_dia` | 6 mm | plausible: outer ports | +-2 |
| `out_n` | 8 count | plausible | +-3 |

## What the evidence pins down

- Inconel 718, LPBF on a Velo3D Sapphire at Knust-Godwin, two first articles in a December 2021 field trial (S1)
- built to API 20S at AMSL 3, the highest criticality; flow-tested at IMI Critical (S1)
- the cage has a DRAG flow path (S1)

## Still guessed

- every dimension
- the port count, size and routing
- whether stages are galleries or discs
- wall thickness
- **Plausible, not from evidence:** 150 mm long, 96 mm OD, 64 mm bore
- **Plausible, not from evidence:** 8 stages of 16 inner ports (3.5 mm) and 8 outer ports (6 mm) offset by half a pitch, joined by 4 mm x 8 mm annular galleries
- **Plausible, not from evidence:** a seating lip 112 mm across at the top
- **Plausible, not from evidence:** no fine labyrinth discs or flow-straightening rings

## Model and FT-1

- Bounding box 111.9 × 112.0 × 150.0 mm, volume 546.4 cm³ (4474.7 g in IN718 by handbook density; 1458.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.134x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0983 (up axis x, height 111.93 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.134 (up axis x, height 111.93 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.114 (up axis y, height 111.97 mm)
- Fine features: smallest channel/hole 0.469 mm at 0.134 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: an axial slab 11 mm thick, 108 mm long (7 stages) by 47 mm across the wall on T3, or the D40 circle around one stage with its ports

## Printing it on FT-1

The cage is 150 mm tall and 96 mm across: the whole stack of eight stages does not fit FT-1, but a full-size axial slab
through the wall (11 mm x 108 mm) carries seven stages. The 3.5 mm inner ports and 4 mm galleries are above FT-1's hole
threshold; print with the cage axis along the plate so the ports run horizontal-equivalent, as the real part's would.
