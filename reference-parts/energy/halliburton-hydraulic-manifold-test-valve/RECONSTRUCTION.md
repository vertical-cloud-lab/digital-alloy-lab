# Halliburton printed hydraulic manifold for downhole test valves (25,000 psi, no O-rings): reconstruction

Hydraulic routing block in a drill-stem test string: it carries control pressure to open and close the downhole test valves. Printing its internal passages removed every cross-drilled plug and O-ring that could leak at 25,000 psi (S1).

Catalog row `halliburton-hydraulic-manifold-test-valve` in [`../catalog.md`](../catalog.md). Process Metal AM (type not stated; LPBF, est.), material Steel (grade not stated). **Fidelity D**: S1 gives the function, the 25,000 psi rating, the leak paths avoided and the shape in words (a round end and a rectangular end), with no dimensions, alloy or picture. Every size and the four passages are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`halliburton-hydraulic-manifold-test-valve.step`](halliburton-hydraulic-manifold-test-valve.step), [`halliburton-hydraulic-manifold-test-valve.stl`](halliburton-hydraulic-manifold-test-valve.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D Printing in the Oil Field Kicks Into Production Mode](https://jpt.spe.org/3d-printing-oil-field-kicks-production-mode) (Journal of Petroleum Technology (SPE), 2016-07-31) | copyrighted, cited only | Halliburton manifold that opens and closes downhole test valves through an internal network of flow paths; rated to 25,000 psi; a conventional design could have had up to 20 leak paths, the printed one has zero O-rings; 'a cylinder on one end and a rectangular end on the other'; machining would have cost more with a higher scrap rate |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the function, rating, leak-path count and the shape in words; no dimension, picture or alloy is public.
2. A 50 mm round end blends through a short loft into a 44 x 32 mm rectangular block, 84 mm overall.
3. Four 2.5 mm passages are swept along smooth splines from ports on the round end face to ports on the block (two on its end face, one on a side, one on top), so no passage needs a cross-drilling or a plug.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `cyl_d` | 50 mm | est.: round end, inside a downhole tester string (S1 gives the shape, not the size) | +-15 |
| `cyl_len` | 38 mm | est. | +-15 |
| `blk_w` | 44 mm | est.: rectangular end | +-12 |
| `blk_h` | 32 mm | est. | +-10 |
| `blk_len` | 46 mm | est. | +-15 |
| `n_paths` | 4 count | est.: S1 says an internal network of flow paths (up to 20 leak paths avoided) | +-2 |
| `path_d` | 2.5 mm | est.: hydraulic passage | +-1 |
| `port_d` | 6 mm | est.: port counterbores (fittings) | +-2 |
| `port_depth` | 6 mm | est. | +-2 |
| `bolt_d` | 5.5 mm | est.: M5 mounting holes through the block | +-1 |

## What the evidence pins down

- a manifold that routes hydraulic fluid to open and close downhole test valves (S1)
- rated to 25,000 psi; zero O-rings where a machined design could have had up to 20 leak paths (S1)
- a cylinder on one end and a rectangular end on the other (S1)

## Still guessed

- every dimension
- the number and routing of the passages
- the alloy
- the connections
- **Plausible, not from evidence:** 50 mm round end, 38 mm long, blending into a 44 x 32 x 46 mm block
- **Plausible, not from evidence:** four 2.5 mm curved passages from the round end face to the block's end face, side and top, with 6 mm port counterbores
- **Plausible, not from evidence:** two M5 mounting holes

## Model and FT-1

- Bounding box 84.0 × 50.0 × 50.0 mm, volume 135.2 cm³ (1061.7 g in Steel (grade not stated) by handbook density; 361.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.3x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.22 (up axis y, height 50.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.3 (up axis y, height 50.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.221 (up axis y, height 50.0 mm)
- Fine features: smallest channel/hole 0.75 mm at 0.3 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole manifold lying down is 84 x 50 x 50 mm, too tall for FT-1; a full-size 11 mm slab through the passages' mid-plane fits T3

## Printing it on FT-1

The manifold is about 84 x 50 x 50 mm. A full-size 11 mm slab through its mid-plane (on T3) opens the curved 2.5 mm passages
along their length, which shows whether the passages print round and clean of powder. A pressure test needs the whole
part, on a larger machine.
