# DIII-D lower-divertor tungsten tile pair printed by EB-PBF (JEOL JAM-5200EBM), NC State / ORNL: reconstruction

Plasma-facing tungsten armor tile of DIII-D's lower divertor, the first full-size printed W tiles run in a tokamak.

Catalog row `diii-d-ebpbf-tungsten-divertor-tiles` in [`../catalog.md`](../catalog.md). Process EB-PBF (JEOL JAM-5200EBM), material W. **Fidelity D**: only the envelope (about 136 x 143 mm per pair, 20 mm thick) and the split-pair layout are published; bevels, holes and the pedestal interface are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `diii-d-ebpbf-tungsten-divertor-tiles.step` and `diii-d-ebpbf-tungsten-divertor-tiles.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D-printed tungsten tiles tested at DIII-D](https://www.ans.org/news/2026-11-05/article-8560/3dprinted-tungsten-tiles-tested-at-diiid/) (American Nuclear Society, Nuclear News, 2026-11-05) | copyrighted, cited only | tile about 140 x 130 mm; photo of a printed flat split tile pair; JAM-5200EBM |
| S3 | [JEOL, NC State and ORNL test PBF-EB tungsten tiles in fusion device](https://www.metal-am.com/jeol-nc-state-and-ornl-test-pbf-eb-tungsten-tiles-in-fusion-device/) (Metal AM magazine, 2026-11) | copyrighted, cited only (page refused the runner; via search summary) | tile pair about 136 x 143 mm and 20 mm thick; 250 um ground off the plasma-facing surface |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Two flat W tiles side by side with a narrow split, chamfered plasma-facing edges and counterbored holes. The envelope is the published one; nothing else about the shape is.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pair_w` | 136 mm | S3 (search summary): tile pair about 136 by 143 mm | +-5 |
| `pair_l` | 143 mm | S3 (search summary): tile pair about 136 by 143 mm; S1 says about 140 x 130 mm | +-5 |
| `thk` | 20 mm | S3 (search summary): 20 mm thick | +-2 |
| `split_gap` | 1 mm | S1 photo: flat 'split' tile pair, two halves with a narrow gap (est.) | +-0.5 |
| `edge_bevel` | 1.5 mm | est.: leading-edge bevel/chamfer usual on divertor tiles to shadow exposed edges | +-1 |
| `bolt_hole` | 8.5 mm | est.: counterbored M8 clearance holes to the copper-alloy pedestal (S1 says pedestal-mounted) | +-2 |
| `cbore` | 14 mm | est.: counterbore for the bolt head | +-3 |
| `cbore_depth` | 8 mm | est. | +-3 |

## What the evidence pins down

- a flat split tile pair about 136 x 143 mm and 20 mm thick, printed in W by EB-PBF (S1, S3)
- mounted on copper-alloy pedestals in DIII-D's lower divertor; 74 H-mode discharges in July 2026 (S1)

## Still guessed

- the real tile outline (DIII-D divertor tiles follow the toroidal curvature)
- the attachment
- whether the flat or the domed variant was installed
- **Plausible, not from evidence:** the 1 mm split between the halves
- **Plausible, not from evidence:** 1.5 mm chamfers on the plasma-facing edges
- **Plausible, not from evidence:** two counterbored bolt holes per half to the copper-alloy pedestal

## Model and FT-1

- Bounding box 136.0 × 143.0 × 20.0 mm, volume 377.5 cm³ (7286.0 g in W by handbook density; 1008.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.346x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.346 (up axis z, height 20.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.181 (up axis z, height 20.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.11 (up axis x, height 136.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 40 x 40 x 11 mm corner of one half, with its chamfer and a counterbore

## Printing it on FT-1

Far larger than FT-1's beds (best about 0.33x on T3, with the 20 mm thickness the limit). Print a full-size corner coupon, 40 x 40 x 11 mm, with the chamfered edge and one counterbore, to test edge quality on a dense block (tungsten itself needs a heated EB-PBF bed; FT-1 would print a steel or aluminum surrogate).
