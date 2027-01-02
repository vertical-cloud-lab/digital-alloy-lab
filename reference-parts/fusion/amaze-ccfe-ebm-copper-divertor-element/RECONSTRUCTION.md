# AMAZE / UKAEA HIVE prototype divertor element: EBM copper heat-sink block (Arcam): reconstruction

EBM copper heat sink of a small divertor test element, compared against a machined twin in HIVE.

Catalog row `amaze-ccfe-ebm-copper-divertor-element` in [`../catalog.md`](../catalog.md). Process EBM (Arcam), material Cu. **Fidelity B**: block size, pipe bore and armor size are stated in S1 (sec. 3, fig. 5); only the pipe height and tube wall are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `amaze-ccfe-ebm-copper-divertor-element.step` and `amaze-ccfe-ebm-copper-divertor-element.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Testing advanced divertor concepts for fusion power plants using a small high heat flux facility (UKAEA-CCFE-PR(23)183)](https://scientific-publications.ukaea.uk/wp-content/uploads/UKAEA-CCFE-PR23183.PDF) (UKAEA and University of Sheffield, 2023) | copyrighted (UKAEA), cited only | sec. 3 and fig. 5: 30 x 20 x 50 mm copper block, 10 mm ID feed pipes, 30 x 30 x 5 mm W armor; EBM on Arcam |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Box block with a through-bore for the brazed feed tube, read from S1's text and the fig. 5 cutaway: the pipe runs the length of the block, the 30 mm armor tile sits on the middle of the top.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `block_w` | 30 mm | S1 sec. 3: 30 mm x 20 mm x 50 mm copper block (30 taken across the pipe, as fig. 5 shows) | +-0 |
| `block_h` | 20 mm | S1 sec. 3: block 20 mm (height under the armor, fig. 5) | +-0 |
| `block_l` | 50 mm | S1 sec. 3: block 50 mm (along the pipe; the 30 mm armor sits on its middle in fig. 5) | +-0 |
| `pipe_id` | 10 mm | S1 sec. 3: 10 mm internal-diameter copper feed pipes | +-0 |
| `pipe_wall` | 1 mm | est.: brazed copper tube wall; the bore takes the tube's outside diameter | +-0.5 |
| `pipe_z` | 9 mm | S1 fig. 5: pipe axis a little below the block's mid-height (est.) | +-2 |
| `armor` | 30 mm | S1 sec. 3: 30 mm x 30 mm x 5 mm tungsten armor (not modeled) | +-0 |

## What the evidence pins down

- a 30 x 20 x 50 mm copper block printed by EBM on an Arcam system (S1)
- brazed to 10 mm ID copper feed pipes in one brazing cycle with a 30 x 30 x 5 mm W tile (S1)
- helium leak tested to 1e-9 mbar l/s and pressure tested to 40 bar before HIVE (S1)

## Still guessed

- the pipe's height in the block and the tube wall
- which block face carries the armor (top, per fig. 5)
- **Plausible, not from evidence:** 0.5 mm edge fillets
- **Plausible, not from evidence:** a 0.2 mm braze seat under the armor tile

## Model and FT-1

- Bounding box 50.0 × 30.0 × 20.0 mm, volume 24.2 cm³ (216.0 g in Cu by handbook density; 64.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.614x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.55 (up axis z, height 20.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.614 (up axis z, height 20.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.386 (up axis y, height 30.0 mm)
- Fine features: none flagged
- Full-size section that fits: the top 11 mm of the block (armor side) at full size

## Printing it on FT-1

50 x 30 x 20 mm is too tall for T3's 11 mm builds; print the top 11 mm half (armor face down) at full size, which keeps the 5 mm ligament over the bore, or the whole block at 0.55x.
