# StrongHold AM fully 3D-printed BWR bottom filter (bottom nozzle with debris filter), Westinghouse, Olkiluoto 2 and Oskarshamn 3: reconstruction

Bottom nozzle (bottom piece) of a BWR fuel assembly: takes the coolant from the fuel support into the bundle and, with its printed cell filter, stops debris that could fret the fuel rod cladding (S1, S3).

Catalog row `westinghouse-stronghold-am-debris-filter-olkiluoto-2-oskarshamn-3` in [`../catalog.md`](../catalog.md). Process AM, process not stated (S1, S3); Westinghouse prints on an EOS M 290 LPBF machine (S3), material not stated (stainless steel assumed; 316L density used). **Fidelity D**: No dimension of the filter is public. The cell count is from one end-on photo with no scale object (S1), the width is set to fit inside a typical BWR channel (S4), and only the 5 mm 100% capture threshold is stated (S3). The internal tortuous path and the nozzle body below the filter are not shown anywhere and are drawn as plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`westinghouse-stronghold-am-debris-filter-olkiluoto-2-oskarshamn-3.step`](westinghouse-stronghold-am-debris-filter-olkiluoto-2-oskarshamn-3.step), [`westinghouse-stronghold-am-debris-filter-olkiluoto-2-oskarshamn-3.stl`](westinghouse-stronghold-am-debris-filter-olkiluoto-2-oskarshamn-3.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Westinghouse Creates and Installs Industry's First 3D-Printed Fuel Debris Filter for Nuclear Power Plants](https://info.westinghousenuclear.com/news/westinghouse-creates-and-installs-industrys-first-3d-printed-fuel-debris-filter-for-nuclear-power-plants) (Westinghouse Electric Company, 2022-06-13) | copyrighted, cited only | installation at OL2 and O3; fully printed; photo of the filter |
| S2 | [Fuel assemblies with 3D-printed bottom nozzles tested](https://world-nuclear-news.org/articles/fuel-assemblies-with-3d-printed-bottom-nozzles-tes) (World Nuclear News, 2024-06-27) | copyrighted, cited only | restates the StrongHold AM installation |
| S3 | [Additive Manufacturing at Westinghouse (2023 NRC Workshop on AMTs for Nuclear Applications), ADAMS ML23324A243](https://www.nrc.gov/docs/ML2332/ML23324A243.pdf) (Westinghouse Electric Company / US NRC, 2023-10) | copyrighted, cited only | EOS M 290 (250 x 250 x 325 mm build volume; 718, 316L, 304, 17-4PH, MS-1); TPD installed Byron 1 March 2020, outage 25 inspection, removal expected after Cycle 27; StrongHold AM thresholds; VVER-440 AM top flow plate; AM PWR bottom nozzle (Spire) tests |
| S4 | [US 5,519,746 A, Large BWR fuel channel design (background)](https://patents.google.com/patent/US5519746A/en) (General Electric Co., 1996-05-21) | US patent (public domain drawings) | background: typical BWR fuel assembly (channel) size 5.518 x 5.518 in square by 166.9 in long |
| S5 | [First use of 3D-printed nuclear fuel debris filters](https://world-nuclear-news.org/articles/first-use-of-3d-printed-nuclear-fuel-debris-filter) (World Nuclear News, 2022-06-14) | copyrighted, cited only | filters made by Westinghouse Electric Sweden AB and fully 3D-printed; two fuel assemblies with them loaded at Olkiluoto 2 in a refueling outage; also installed at Oskarshamn 3 (read through the lab's network on 2026-12-18) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The photo released with S1 (not committed) shows the inlet face end-on: a square block of thin square cells with a thin rim. The block is drawn 120 mm square to fit inside a BWR channel (S4) with 18 x 18 cells of 6.5 mm pitch and 0.6 mm walls. S3 describes internal capture features and a tortuous path; the model has three 10 mm cell layers with the middle one shifted half a pitch, so no straight line through the filter is wider than 2.65 mm (below the 5 mm threshold of S3). Each layer is one extruded grid (one boolean of the cell array). Below the block, a square-to-round loft and a round nose stand in for the nozzle body, which no source shows.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `cell_count_across` | 17 count | est.: counted on the photo released with S1 — cell count across (photo) | +-1 |
| `cell_count_other_direction` | 19 count | est.: counted on the photo released with S1 — cell count in the other direction (photo) | +-1 |
| `n_cells` | 18 count | est.: mean of the 17 x 19 photo count; the block is drawn square because a BWR channel is square (S4) — cells per side, drawn | +-1 |
| `filter_width` | 120 mm | est.: must pass inside a BWR channel (inner width ~134.5 mm, est. from S4) — filter block outer width | +-20 |
| `cell_pitch` | 6.5 mm | est.: (filter width - rims) / 18 cells — cell pitch | +-1.5 |
| `wall_thickness` | 0.6 mm | est.: photo wall/cell ratio ~0.1 — cell wall thickness | +-0.3 |
| `rim` | 1.5 mm | est.: photo shows a thin solid rim, a little thicker than the cell walls — outer rim wall thickness | +-1 |
| `layer_h` | 10 mm | est.: depth is not visible in the photo; three 10 mm layers drawn — height of one cell layer | +-6 |
| `n_layers` | 3 count | est.: S3 says the flow follows a tortuous pathway past internal capture features; drawn as three cell layers, the middle one offset half a pitch — cell layers | +-1 |
| `100_capture_threshold` | 5 mm | S3 (stated: 100% capture threshold of the additive StrongHold) — 100% capture threshold (max debris passing); the drawn straight-through window must stay below it | +-0 |
| `typical_bwr_assembly_channel_outer_width` | 140.16 mm | S4 (5.518 in, stated as typical for BWR assemblies; not specific to this plant's fuel) — typical BWR assembly / channel outer width | +-1 |
| `channel_inner_width` | 134.5 mm | est.: 140.16 mm outer [S4] minus two walls of ~2.5-3 mm — channel inner width (est.) | +-2 |
| `transition_h` | 60 mm | est.: plausible square-to-round transition of a BWR bottom piece (S3 calls the part a fully printed bottom nozzle); not in any source — square-to-round transition height | +-30 |
| `nose_od` | 85 mm | est.: plausible inlet (nose) diameter of a BWR bottom piece seated in the fuel support; not in any source — nose outer diameter | +-15 |
| `nose_h` | 35 mm | est.: plausible nose length; not in any source — nose length | +-15 |
| `shell_t` | 3 mm | est.: typical cast bottom-piece wall — transition and nose wall thickness | +-1.5 |

## What the evidence pins down

- a square block of thin-walled square through-cells with a thin solid rim, about 17 x 19 cells (photo, S1)
- the whole bottom nozzle is printed, with internal debris-capturing features and a tortuous flow path (S3)
- 100% capture of debris 5 mm and larger (S3), versus about 7 mm for the conventional StrongHold and over 10 mm for TripleWave+ (S3)
- fits inside a BWR fuel channel, about 134.5 mm inside (S4, est.)

## Still guessed

- filter width (+-20 mm), cell pitch (+-1.5 mm) and wall thickness (+-0.3 mm)
- filter depth and the number and offset of the internal layers
- everything below the filter block: transition, nose, seat
- **Plausible, not from evidence:** three 10 mm cell layers with the middle layer offset half a pitch in both directions, standing in for the "tortuous pathway" and internal capture features of S3 (straight-through window 2.65 mm, below the stated 5 mm threshold)
- **Plausible, not from evidence:** square-to-round transition and round nose below the filter block (S3 calls the part a fully printed bottom nozzle; its body is not shown)
- **Plausible, not from evidence:** block drawn square with 18 x 18 cells (the photo count is about 17 x 19)

## Model and FT-1

- Bounding box 120.0 × 120.0 × 125.0 mm, volume 184.4 cm³ (1465.8 g in not stated (stainless steel assumed; 316L density used) by handbook density; 492.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.125x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0917 (up axis x, height 120.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.125 (up axis x, height 120.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.125 (up axis x, height 120.0 mm)
- Fine features: smallest wall 0.075 mm at 0.125 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.331 mm at 0.125 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 6 x 6-cell corner of the filter block with its rim, all three layers (41 x 41 x 30 mm; on D40 cut to 25 x 25 x 15 mm)

## Printing it on FT-1

The nozzle is about 120 mm square and 125 mm tall, beyond FT-1. The feature worth printing is the filter block itself: a full-size corner patch of 6 x 6 cells with the offset middle layer (41 x 41 mm, cut to 15 mm tall for D40, or 2 layers on T3 at 11 mm). The 0.6 mm walls are close to FT-1's resolution (76 um spot) but printable; the offset layer makes overhang-free bridges only if the walls cross, so print with the cells vertical and check that the 2.65 mm windows clear of powder.
