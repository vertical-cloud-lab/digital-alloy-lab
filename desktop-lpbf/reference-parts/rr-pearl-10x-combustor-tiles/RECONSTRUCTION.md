# Rolls-Royce Pearl 10X combustor tile (LPBF, cooling passages turning the air through 180 deg): reconstruction

Hot-side wall tile of the Pearl 10X's annular combustor (Dassault Falcon 10X): the tiles line the combustor's cold outer skin, studs hold them to it, and their rails seal the cavity between; air fed through the skin passes through the tile's passages and leaves as a cooling film on the hot side.

Catalog row `rr-pearl-10x-combustor-tiles` in [`../catalog.md`](../catalog.md). Process LPBF (multi-laser SLM 500), material Hastelloy X. **Fidelity D**: no image or dimension of a Pearl 10X tile is public; the topology (curved tile, cold-side rails and studs, cooling passages from the cold to the hot side that turn the air through 180 deg) comes from S2-S4 and every size is an estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`rr-pearl-10x-combustor-tiles.step`](rr-pearl-10x-combustor-tiles.step), [`rr-pearl-10x-combustor-tiles.stl`](rr-pearl-10x-combustor-tiles.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Rolls, Pratt Pushing Hard On Additive Manufacturing For Future](https://aviationweek.com/mro/rolls-pratt-pushing-hard-additive-manufacturing-future) (Aviation Week, 2021) | copyrighted, cited only | Rotherham facility prints Pearl 10X combustor tiles; complex perforated shapes; four lasers per machine, four sets of tiles at once; about 20 % better cooling than cast and laser-drilled tiles (RR estimate; via search summary) |
| S2 | [Rolls-Royce acquires two further multi-laser SLM Solutions machines](https://www.metal-am.com/rolls-royce-acquires-two-further-multi-laser-slm-solutions-machines/) (Metal AM, 2021) | copyrighted, cited only | SLM 500 machines for 'complex combustor tiles, with cooling holes that turn air through 180 degrees' (via search summary) |
| S3 | [US 12,359,811 B2, Tile for a gas turbine engine combustor](https://patents.google.com/patent/US12359811B2/en) (Rolls-Royce plc (USPTO), 2025-07-15) | US patent (public domain drawings) | tile layout: base with hot- and cold-side surfaces, cooling channels from cold to hot side, rail structures on the cold side sealing the cavity to the liner (cambered edge sections at up to +-80 deg), attachment studs; FIG. 3-8 (schematic, not to scale) |
| S4 | [US 8,661,826 B2, Combustion apparatus](https://patents.google.com/patent/US8661826B2/en) (Rolls-Royce plc (USPTO), 2014-03-04) | US patent (public domain drawings) | double-wall tiled combustor; tiles 'preferably formed by an additive manufacturing technique such as ... powder bed processing', with pedestals and effusion holes; TBC over 0.3 mm |
| S5 | [Pearl 10X](https://www.rolls-royce.com/products-and-services/civil-aerospace/business-aviation/pearl-10x.aspx) (Rolls-Royce, 2026) | copyrighted, cited only | 3D-printed combustor tiles by additive layer manufacturing, a first for a Rolls-Royce production engine (Advance2 programme) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The Pearl 10X tile has no published image or dimension. Rolls-Royce and trade press give only: printed tiles,
   four per build at Rotherham (S1), passages that turn the air through 180 deg (S2), about 20 % better cooling
   (S1, an estimate by RR).
2. Layout from RR's tile patents (S3, 2023 priority; S4): curved base, passages from cold to hot side, cold-side
   rails sealing the cavity to the liner, studs.
3. Sizes are estimates for a BR700-family-sized core: 280 mm hot radius, 18 deg arc (20 tiles a ring), 75 mm long,
   3 mm base, 5 mm rails, M6 studs.
4. A representative patch of 48 passages (0.8 mm): in normal to the cold side, a 3 mm upstream leg in the base,
   out downstream at 30 deg to the hot side.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `hot_radius` | 280 mm | est.: outer-liner hot-side radius for a Pearl-class (BR700-family) core combustor | +-60 |
| `arc_deg` | 18 deg | est.: 20 tiles per ring | +-6 deg |
| `axial_len` | 75 mm | est. | +-25 |
| `base_t` | 3 mm | est.: thick enough for a U-turn passage inside the base | +-1 |
| `rail_h` | 5 mm | est.: cavity height to the liner (S3: rails seal the cavity) | +-2 |
| `rail_w` | 2 mm | est. | +-0.5 |
| `stud_dia` | 6 mm | est.: M6 studs (S3: studs attach the tile to the liner) | +-1 |
| `stud_len` | 14 mm | est. | +-4 |
| `chan_dia` | 0.8 mm | est.: typical effusion passage | +-0.3 |
| `chan_leg` | 3 mm | est.: upstream leg inside the base before the 180 deg turn | +-1.5 |
| `exit_angle` | 30 deg | est.: film exit angle to the hot surface | +-10 deg |
| `patch_rows` | 8 count | representative patch; the real tile has many more passages |  |
| `patch_cols` | 6 count | representative patch |  |
| `pitch` | 5 mm | est. | +-2 |

## What the evidence pins down

- printed Pearl 10X combustor tiles, four tiles per build on four-laser machines at Rotherham (S1, S2)
- cooling passages that turn the air through 180 deg (S2), impossible by casting plus laser drilling (S1)
- tile layout per RR's patents: base with cold- and hot-side surfaces, passages through the base, rails on the cold side sealing a cavity to the liner, studs to the liner (S3, S4)

## Still guessed

- everything dimensional
- passage count, size and layout
- the coating (S4 mentions TBC over 0.3 mm)
- whether the edge rails are cambered (S3 allows +-80 deg)
- **Plausible, not from evidence:** all sizes (radius, 18 deg arc, 75 mm length, 3 mm base, 5 mm rails, M6 studs)
- **Plausible, not from evidence:** the passage shape: one reading of 'turn air through 180 degrees' (S2): in normal to the cold side, upstream inside the base, out downstream at 30 deg to the hot side
- **Plausible, not from evidence:** a representative 8 x 6 patch of passages instead of the full field
- **Plausible, not from evidence:** material Hastelloy X (not published)

## Model and FT-1

- Bounding box 19.6 × 90.1 × 75.0 mm, volume 24.5 cm³ (201.2 g in Hastelloy X by handbook density; 65.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.562x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.562 (up axis x, height 19.57 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.305 (up axis x, height 19.57 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.2 (up axis z, height 75.0 mm)
- Fine features: smallest wall 0.337 mm at 0.562 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.45 mm at 0.562 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 40 x 40 mm patch of the tile base with its passages and one rail, 11 mm tall, on the T3 plate

## Printing it on FT-1

The tile (88 x 75 mm, 22 mm with studs) does not fit the T3 plate's 11 mm height whole, but its essence does: a
40 x 40 mm patch of the 3 mm base with the U-turn passages, plus a rail, prints full size on the T3 plate, cold
side up. The 0.8 mm passages are at FT-1's limit for powder removal and their 3 mm internal legs need checking by
CT or flow test.
