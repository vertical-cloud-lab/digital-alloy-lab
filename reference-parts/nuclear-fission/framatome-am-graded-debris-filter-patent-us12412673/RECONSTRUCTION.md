# Graded debris filter in a BWR fuel assembly bottom end part, at least partly additively manufactured (Framatome patent US 12,412,673 B2, FIG. 2 embodiment): reconstruction

Debris filter inside the bottom nozzle (bottom end part) of a BWR fuel assembly, graded so coarse debris is caught at the inlet and fine debris near the outlet, spreading the pressure drop and the trapped debris over the filter depth (S1).

Catalog row `framatome-am-graded-debris-filter-patent-us12412673` in [`../catalog.md`](../catalog.md). Process AM, unspecified: the claims cover powder bed fusion or sintering, powder or wire deposition, material jetting and binder jetting; fully or partly printed [S1], material metal, not stated (316L density used). **Fidelity D**: Patent figures without dimensions (S1): the layout (upper section of constant cross-section, downward-tapering lower section, three stacked filter layers growing finer toward the outlet) is from FIG. 2; the nozzle size is a typical BWR envelope (S2) and every filter size is an estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`framatome-am-graded-debris-filter-patent-us12412673.step`](framatome-am-graded-debris-filter-patent-us12412673.step), [`framatome-am-graded-debris-filter-patent-us12412673.stl`](framatome-am-graded-debris-filter-patent-us12412673.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [US 12,412,673 B2, Debris filter for a nuclear fuel assembly bottom end part and method of manufacturing such a debris filter](https://patents.google.com/patent/US12412673B2/en) (Framatome, 2025-09-09) | US patent (public domain drawings) | FIGS. 1-8, description of graded layers and AM methods |
| S2 | [US 5,519,746 A, Large BWR fuel channel design (background)](https://patents.google.com/patent/US5519746A/en) (General Electric Co., 1996-05-21) | US patent (public domain drawings) | background: typical BWR fuel assembly (channel) size 5.518 x 5.518 in square by 166.9 in long |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The nozzle body follows S1 FIG. 2: a square upper section of constant cross-section (120 mm inside, est. from a typical BWR channel, S2) above a tapering lower section (drawn as a square frustum to an 80 mm inlet; a square-to-round loft cut by the filter cells ran past the build limits). The filter is three stacked square-cell layers, each one grid extruded once and clipped to the cavity by one boolean, with pitch and wall falling from 10 / 1.2 mm at the inlet to 7 / 0.9 and 5 / 0.6 mm at the outlet, so the openings fall from 8.8 to 6.1 to 4.4 mm (coarse enough to keep the build within its limits; the real filter is likely finer). All sizes are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `number_of_filtering_layers` | 3 count | S1 (inlet, one intermediate, outlet layer; stated) — number of filtering layers (FIG. 2 embodiment) | +-0 |
| `bwr_nozzle_part_inner_width` | 120 mm | est.: typical BWR lower nozzle under a ~134.5 mm channel (est. from [S2]) — BWR nozzle part inner width (upper section) | +-20 |
| `typical_bwr_assembly_channel_outer_width` | 140.16 mm | S2 (5.518 in, stated as typical for BWR assemblies; not specific to this plant's fuel) — typical BWR assembly / channel outer width | +-1 |
| `channel_inner_width` | 134.5 mm | est.: 140.16 mm outer [S2] minus two walls of ~2.5-3 mm — channel inner width (est.) | +-2 |
| `wall` | 3 mm | est.: nozzle wall — nozzle wall thickness | +-1.5 |
| `upper_h` | 45 mm | est.: upper section of constant cross-section (S1 FIG. 2); height not stated — upper section height | +-15 |
| `taper_h` | 70 mm | est.: downward-tapering lower section (S1 FIG. 2); height not stated — tapering section height | +-20 |
| `inlet_d` | 80 mm | est.: inlet at the bottom of the tapering section (drawn square) — inlet inner width | +-15 |
| `inlet_ring_h` | 12 mm | est. — inlet ring height | +-5 |
| `pitch_in` | 10 mm | est.: coarsest cells at the inlet (S1: retention capacity grows from inlet to outlet); sizes not stated — inlet layer cell pitch | +-3 |
| `wall_in` | 1.2 mm | est.: thicker walls at the inlet (S1) — inlet layer wall | +-0.4 |
| `pitch_mid` | 7 mm | est. — intermediate layer cell pitch | +-2 |
| `wall_mid` | 0.9 mm | est. — intermediate layer wall | +-0.3 |
| `pitch_out` | 5 mm | est.: finest cells at the outlet, under the lower tie plate (S1) — outlet layer cell pitch | +-1.5 |
| `wall_out` | 0.6 mm | est.: thinnest walls at the outlet (S1) — outlet layer wall | +-0.2 |
| `z_in` | 8 mm | est.: inlet layer from 8 mm above the inlet face — inlet layer bottom | +-5 |
| `z_mid` | 40 mm | est.: layers stacked from inlet to outlet, filling the nozzle (S1 FIG. 2) — intermediate layer bottom | +-10 |
| `z_out` | 70 mm | est.: outlet layer in the constant section — outlet layer bottom | +-10 |
| `top_gap` | 5 mm | est.: space under the lower tie plate — gap from the outlet layer to the top face | +-3 |

## What the evidence pins down

- debris filter filling the internal space of a BWR bottom end part from the inlet to the lower tie plate (S1 FIG. 2)
- three layers (inlet 40, intermediate 42, outlet 44) whose retention capacity grows toward the outlet: smaller openings and thinner walls (S1)
- upper section of constant cross-section and a downward-tapering lower section that the filter follows (S1)

## Still guessed

- every dimension: nozzle width (+-20 mm), heights, cell pitches and walls
- the cell form of each layer
- whether any such filter was printed
- **Plausible, not from evidence:** the three layers drawn as square-cell grids (10 / 7 / 5 mm pitch, 1.2 / 0.9 / 0.6 mm walls) clipped to the nozzle cavity; the patent does not fix the cell form
- **Plausible, not from evidence:** tapering section drawn as a square frustum to an 80 mm square inlet with a collar (a BWR inlet is round); heights of the two sections
- **Plausible, not from evidence:** layers stacked edge to edge with no gaps; the FIG. 3 variant grades continuously instead

## Model and FT-1

- Bounding box 126.0 × 126.0 × 127.0 mm, volume 448.2 cm³ (3563.4 g in metal, not stated (316L density used) by handbook density; 1196.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.119x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0873 (up axis x, height 126.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.119 (up axis x, height 126.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.119 (up axis x, height 126.0 mm)
- Fine features: smallest wall 0.0714 mm at 0.119 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.524 mm at 0.119 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size column through all three layers at the wall (about 30 x 30 mm, cut to 15 mm tall for each layer; or 25 x 25 x 15 mm on D40 per layer)

## Printing it on FT-1

The part is about 126 mm square and 127 mm tall, beyond FT-1. Print the grading itself: a full-size 30 x 30 mm column of each layer (or one D40 coupon per layer, 15 mm tall) at 1.2, 0.9 and 0.6 mm walls. The outlet layer's 0.6 mm walls are near FT-1's resolution and are the best test of the grading.
