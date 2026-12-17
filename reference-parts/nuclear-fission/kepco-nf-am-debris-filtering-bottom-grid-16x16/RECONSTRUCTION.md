# 3D-printed debris filtering bottom grid (DFBG), full-size 16x16 prototype, Alloy 718 (KEPCO Nuclear Fuel): reconstruction

Lowest grid of a 16x16 PWR fuel assembly: supports the rods laterally just above the bottom nozzle and, with its cones, traps debris before it reaches the rod bundle (S1).

Catalog row `kepco-nf-am-debris-filtering-bottom-grid-16x16` in [`../catalog.md`](../catalog.md). Process PBF (powder bed fusion; laser or electron beam not stated, LPBF likely, est.) [S1], material Alloy 718. **Fidelity D**: Only the 16 x 16 array and the design ideas are stated (S1): diamond cells whose walls act as springs, mixed large and small cells, and conical mesh filters on the small cells. The pitch, envelope, height, wall thickness and guide-tube layout are estimates for a Korean 16x16 lattice, not from an opened source.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`kepco-nf-am-debris-filtering-bottom-grid-16x16.step`](kepco-nf-am-debris-filtering-bottom-grid-16x16.step), [`kepco-nf-am-debris-filtering-bottom-grid-16x16.stl`](kepco-nf-am-debris-filtering-bottom-grid-16x16.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Pressure Drop Performances of 3D Printed Debris Filtering Bottom Grid (Transactions of the Korean Nuclear Society Virtual Autumn Meeting, Oct 21-22, 2021)](https://www.kns.org/files/pre_paper/46/21A-045-류주영.pdf) (KEPCO Nuclear Fuel, 2021-10-21) | copyrighted, cited only | design features, PBF Inc-718 prototype photo, dimensional and roughness results, pressure drop |
| S2 | [Dynamic Impact Characteristic of an Additively Manufactured Debris Filtering Bottom Grid (Transactions of the KNS Virtual Autumn Meeting, Oct 21-22, 2021)](https://www.kns.org/files/pre_paper/46/21A-201-우한길.pdf) (KEPCO Nuclear Fuel, 2021-10-21) | copyrighted, cited only | dynamic impact test at 600 F vs HIPER16 top grid |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The rods sit on a square lattice (16 x 16 at an estimated 12.85 mm pitch). The walls run on the diagonals x +- y = (m + 1/2) p, so each rod sits in a diamond whose 8.6 mm inscribed circle is smaller than the rod (the walls flex: the springs of S1), and the diamonds between rods are flow cells. The grid is one box with one boolean cut of all diamond prisms, plus an outer strap. Each flow cell carries a slotted cone (one cone built once and copied, one union). Guide tubes are sleeves at the center and the quadrant centers (est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `rod_array` | 16 rods per side | S1 (16x16, stated) — rod array | +-0 |
| `cell_size_tolerance_band` | 0.25 mm | S1 Fig. 3 (histogram limits -0.25/+0.25) — cell size tolerance band (measured on the printed prototype; not used in the geometry) | +-0 |
| `cell_pitch_tolerance_band` | 0.17 mm | S1 Fig. 3 (histogram limits -0.17/+0.17) — cell pitch tolerance band (measured; not used in the geometry) | +-0 |
| `fuel_rod_pitch` | 12.85 mm | est.: typical Korean 16x16 (PLUS7-type) lattice, not from an opened source — fuel rod pitch | +-0.1 |
| `grid_outer_width` | 206 mm | est.: 16 x 12.85 mm minus edge clearance — grid outer width | +-3 |
| `grid_height` | 35 mm | est.: typical bottom grid height; [S1] says AM allows a lower height — grid height (walls) | +-10 |
| `wall_t` | 0.5 mm | est.: thin enough for the walls to act as springs (S1); not stated — diamond cell wall thickness | +-0.2 |
| `strap_t` | 0.8 mm | est.: continuous outer strap, a little thicker than the inner walls — outer strap thickness | +-0.3 |
| `rod_od` | 9.5 mm | est.: typical 16x16 PWR rod (not from an opened source); larger than the 8.6 mm drawn diamond, so the walls flex on the rods — fuel rod diameter (context) | +-0.1 |
| `n_guide_tubes` | 5 count | est.: large guide tubes, each replacing 2 x 2 rods, in the standard Korean 16x16 lattice (row note; not from an opened source) — guide tubes | +-0 |
| `gt_od` | 24.9 mm | est.: a large guide tube fills a 2 x 2-rod space (about 2 pitches less clearance) — guide tube outer diameter | +-1 |
| `gt_offset` | 4 pitches | est.: guide tubes at the center and at the center of each quadrant (pitches from the center along x and y); not from an opened source — guide tube offset | +-1 |
| `sleeve_t` | 0.8 mm | est. — guide tube sleeve wall | +-0.3 |
| `cone_r` | 4.6 mm | est.: cone base just wider than the 4.3 mm inscribed radius of a flow cell, so it sits on the cell walls — conical filter base radius | +-0.5 |
| `cone_h` | 8 mm | est.: S1 shows conical mesh filters on top of the small cells; height not stated — conical filter height | +-3 |
| `cone_t` | 0.4 mm | est. — conical filter shell thickness | +-0.15 |
| `slot_w` | 1 mm | est.: drawn slots stand in for the filter mesh — filter slot width | +-0.5 |

## What the evidence pins down

- a full-size 16 x 16 monolithic grid printed in Alloy 718 by powder bed fusion (S1)
- diamond (rhombus) cells whose walls act as springs on the rods; conical mesh filters on the small cells (S1)
- measured cell size within +-0.25 mm and cell pitch within +-0.17 mm of design (S1 Fig. 3)
- dynamic impact tested at 600 F against the HIPER16 top grid (S2)

## Still guessed

- pitch (+-0.1 mm), envelope (+-3 mm) and height (+-10 mm)
- wall thickness and the cell mix
- cone size and mesh
- guide-tube positions
- **Plausible, not from evidence:** rod and flow cells drawn as equal diamonds of a 45-degree mesh (the walls run on the diagonals between rods); the paper mixes large and small cells
- **Plausible, not from evidence:** one slotted cone (8 mm tall, 0.4 mm shell, two crossed slots) on every flow cell stands in for the conical mesh filters
- **Plausible, not from evidence:** five large guide tubes at the center and the quadrant centers, each a sleeve in place of a 2 x 2 rod group

## Model and FT-1

- Bounding box 206.0 × 206.0 × 42.5 mm, volume 188.3 cm³ (1542.0 g in Alloy 718 by handbook density; 502.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.228x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.228 (up axis z, height 42.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.123 (up axis z, height 42.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0728 (up axis x, height 206.0 mm)
- Fine features: smallest wall 0.0913 mm at 0.228 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.228 mm at 0.228 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 3 x 3-rod corner with its strap and four cones (about 40 x 40 mm, cut to 15 mm tall) on D40, or a 8 x 3-rod strip on T3 at 11 mm tall

## Printing it on FT-1

The grid is 206 mm square, beyond FT-1. A full-size 3 x 3-rod corner patch (about 40 x 40 mm) shows what makes the part: 0.5 mm diagonal spring walls and 0.4 mm slotted cones in Alloy 718. Both are at FT-1's resolution limit; print the cells vertical, cut the grid to 15 mm (D40) or 11 mm (T3) tall, and check the cone slots for powder.
