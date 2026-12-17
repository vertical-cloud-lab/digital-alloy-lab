# IPP / Fraunhofer IGCV PFC mock-up: PBF-LB tungsten honeycomb preform on castellated W armor (before Cu infiltration): reconstruction

Printed tungsten preform for a W-Cu composite heat sink under flat W armor tiles, tested at 20 MW/m2 for 500 cycles.

Catalog row `ipp-igcv-w-cu-lattice-composite-heat-sink-mockups` in [`../catalog.md`](../catalog.md). Process LPBF (PBF-LB, AconityONE), material W. **Fidelity B**: the block length, heights, honeycomb cell size and wall gradient are stated in S1 (fig. 10 and sec. 2); the block width and tile pitch are read from the drawing (est.).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `ipp-igcv-w-cu-lattice-composite-heat-sink-mockups.step` and `ipp-igcv-w-cu-lattice-composite-heat-sink-mockups.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [High heat flux testing of plasma-facing component mock-ups with tailored tungsten-copper composite heat sinks (J. Nucl. Mater. 618, 156233)](https://doi.org/10.1016/j.jnucmat.2025.156233) (TU Munich, IPP Garching, Fraunhofer IGCV, 2025) | CC BY 4.0 (cited only) | fig. 10 mock-up dimensions (200 mm pipe, 60 mm block, 22 and 17 mm heights, 15/12 mm pipe); sec. 2 lattice (2.5 mm cells, 8 mm graded 1.0 to 0.3 mm walls, 9 mm at 0.3 mm); fig. 12 two tiles plus gap = 8.25 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The model is the printed tungsten part only: castellated armor tiles on top and the honeycomb lattice that S1's Fraunhofer IGCV builds directly on them (the tiles sit in recesses of the build substrate, rolling direction along the heat flux). The copper matrix, the cooling channel and the pipe come after printing (vacuum melt infiltration, machining, brazing/turning) and are not part of the solid. The 22 x 60 mm drawn block matches the GLADIS mock-up of S1 fig. 10.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `block_len` | 60 mm | S1 fig. 10: 130 mm (block start to pipe end) minus 70 mm (block end to pipe end) | +-0.8 |
| `block_h` | 22 mm | S1 fig. 10: overall height 22 (+0.40/-0.00) | +0.4/-0 |
| `comp_h` | 17 mm | S1 fig. 10: 17 (+0.40/-0.00); equals the 8 mm graded plus 9 mm constant lattice of sec. 2 | +0.4/-0 |
| `block_w` | 22 mm | S1 fig. 10 end view: drawn square, as wide as it is tall (est.) | +-2 |
| `cell` | 2.5 mm | S1 sec. 2: unit cell size of the honeycomb 2.5 mm (taken as the flat-to-flat pitch) | +-0 |
| `wall_top` | 1 mm | S1 sec. 2: graded section starts at 1 mm wall thickness (next to the armor) | +-0 |
| `wall_min` | 0.3 mm | S1 sec. 2: graded to 0.3 mm, then 9 mm at a constant 0.3 mm | +-0 |
| `graded_h` | 8 mm | S1 sec. 2: linear graded section 8 mm high | +-0 |
| `layer_h` | 1 mm | S1 sec. 2: volume fractions constant in 1 mm layers (used here for the gradient steps) | +-0 |
| `tile_w` | 4 mm | S1 fig. 12: simulated width 8.25 mm = two armor tiles and one castellation gap (est. split) | +-0.2 |
| `gap` | 0.25 mm | S1 fig. 12: 8.25 mm minus two 4 mm tiles (est.) | +-0.1 |
| `pipe_od` | 15 mm | S1 fig. 10: pipe 15 +-0.10 (copper heat sink pipe, not printed) | +-0.1 |
| `pipe_id` | 12 mm | S1 fig. 10: 12 +0.20/-0.20 (11 mm after the galvanic repair) | +-0.2 |
| `armor_h` | 5 mm | derived: 22 mm overall minus 17 mm composite (S1 also fixes the top 5 mm as pure W) | +-0.4 |

## What the evidence pins down

- a 60 mm long block, 22 mm tall: 5 mm of W armor over a 17 mm composite (S1 fig. 10)
- 2.5 mm honeycomb cells with walls graded from 1.0 to 0.3 mm over 8 mm, then 9 mm at 0.3 mm (S1 sec. 2)
- the mock-up sits on a 200 mm long copper cooling pipe, 15 mm OD and 12 mm ID (S1 fig. 10)

## Still guessed

- the block width (drawn square)
- where the cooling channel runs through the composite (not modeled: it is machined after Cu infiltration)
- the optimized (non-heuristic) preform's layer-by-layer wall map (S1 fig. 4)
- **Plausible, not from evidence:** a closed 0.3 mm skin round the lattice at the block faces
- **Plausible, not from evidence:** the hexagon orientation (flat sides along y)
- **Plausible, not from evidence:** the gradient drawn as eight 1 mm steps rather than a continuous taper

## Model and FT-1

- Bounding box 60.0 × 22.0 × 22.0 mm, volume 14.2 cm³ (274.9 g in W by handbook density; 38.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.56x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.5 (up axis y, height 22.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.56 (up axis y, height 22.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.326 (up axis y, height 22.0 mm)
- Fine features: smallest wall 0.3 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest wall 0.168 mm at 0.56 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: the top 11 mm (armor plus graded lattice) of the full 60 x 22 mm block, built armor-down

## Printing it on FT-1

The whole preform is 60 x 22 x 22 mm, too tall for FT-1's 11 mm T3 builds, so print a full-size slice of the graded lattice: the top 11 mm (5 mm armor plus 6 mm of graded honeycomb with 1.0 to 0.48 mm walls), built armor-down as Fraunhofer did. In AlSi10Mg or 316L it tests how FT-1 holds a 0.3-1.0 mm graded honeycomb wall; the 0.3 mm walls are near FT-1's resolution.
