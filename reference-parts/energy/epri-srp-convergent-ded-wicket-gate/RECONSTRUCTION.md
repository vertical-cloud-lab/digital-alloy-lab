# EPRI/SRP wicket gate: wire-arc DED leaf printed onto a forged bar (CF3M stainless): reconstruction

Wicket gate of a hydropower turbine: one of the movable vanes ringing the runner that meter the water flow. Convergent printed the leaf by wire-arc DED onto a forged bar, cutting the lead time of a cast CF3M part, and SRP installed it in 2025 (S1).

Catalog row `epri-srp-convergent-ded-wicket-gate` in [`../catalog.md`](../catalog.md). Process wire arc DED (Convergent), leaf on forged bar, material 316L. **Fidelity D**: S1 gives the material (CF3M, close to 316L), masses (casting about 550 lb, about 250 lb of wire) and the install date, with photos but no dimension. The gate is sized from the casting mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`epri-srp-convergent-ded-wicket-gate.step`](epri-srp-convergent-ded-wicket-gate.step), [`epri-srp-convergent-ded-wicket-gate.stl`](epri-srp-convergent-ded-wicket-gate.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [How EPRI's convergent approach proves the potential of large-area DED 3D printing](https://3dprint.com/324049/how-epris-convergent-approach-proves-the-potential-of-large-area-ded-3d-printing/) (3DPrint.com, 2025) | copyrighted, cited only | wicket gate leaf printed by wire arc DED onto a forged bar; CF3M stainless (close to 316L); casting about 550 lb before machining; about 250 lb of wire per AM gate; installation 2025 (catalog row; photos only, no dimensions) |
| S2 | [Edison literature search: geothermal, hydro and plant spares]() (this repository, edison/geothermal-hydro-plant-spares/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the alloy, the casting mass (550 lb = 250 kg) and the wire mass per AM gate (250 lb = 113 kg), not
   dimensions.
2. A 780 mm hydrofoil leaf (430 mm chord, 20 % thick) with a forged-bar spine and two 150 mm trunnions, 1 m overall, is
   sized so the gate is near the casting mass. The leaf is solid, as printed; features are plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `height` | 1000 mm | est.: sized from the 550 lb (250 kg) casting; Salt River Project's units are mid-size | +-30 % |
| `leaf_len` | 780 mm | est.: leaf (hydrofoil) height between the trunnions | +-30 % |
| `chord` | 430 mm | est. | +-30 % |
| `tmax` | 0.2 - | est.: max thickness / chord | +-0.05 |
| `camber` | 10 deg | est.: turning of the mean line | +-5 |
| `bar_w` | 70 mm | plausible: forged bar the leaf is printed on | +-30 % |
| `trunnion_od` | 150 mm | est. | +-30 % |
| `trunnion_len` | 110 mm | est. | +-30 % |
| `bolt_bore` | 30 mm | plausible: axial bore in the upper trunnion | unknown |

## What the evidence pins down

- wicket gate leaf printed by wire arc DED onto a forged bar, CF3M stainless (S1)
- casting about 550 lb before machining; about 250 lb of wire per AM gate (S1)
- installed 2025 at a hydro plant (S1)

## Still guessed

- all dimensions
- the bar's cross-section
- how the leaf is divided in layers
- trunnion detail
- **Plausible, not from evidence:** 1,000 mm overall, 780 mm leaf, 430 mm chord, 20 % thick, 10 deg camber
- **Plausible, not from evidence:** a rectangular forged bar through the leaf and two 150 mm trunnions
- **Plausible, not from evidence:** 30 mm axial bores in the trunnions
- **Plausible, not from evidence:** solid leaf; the AM gate is machined after printing
- **Plausible, not from evidence:** density of 316L stands for CF3M (S1: close to 316L)

## Model and FT-1

- Bounding box 428.7 × 149.9 × 1000.0 mm, volume 24085.6 cm³ (191480.6 g in 316L by handbook density; 64308.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0734x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0734 (up axis y, height 149.89 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0354 (up axis y, height 149.89 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0206 (up axis x, height 428.68 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slab of the leaf at mid-height, near the trailing edge (about 100 x 40 mm of the section), full size on the T3 plate

## Printing it on FT-1

The gate is 1 m tall, 430 mm in chord: far beyond FT-1. A full-size 11 mm slab of the trailing edge (the thin end,
about 100 mm of chord) fits the T3 plate; the whole airfoil section goes at 0.25x on the T3 plate.
