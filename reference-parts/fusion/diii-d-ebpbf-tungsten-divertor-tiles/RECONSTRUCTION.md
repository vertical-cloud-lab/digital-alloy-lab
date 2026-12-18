# DIII-D lower-divertor tungsten tile pair printed by EB-PBF (JEOL JAM-5200EBM), NC State / ORNL (grade C): reconstruction

Plasma-facing tungsten armor tile of DIII-D's lower divertor, the first full-size printed W tiles run in a tokamak.

Catalog row `diii-d-ebpbf-tungsten-divertor-tiles` in [`../catalog.md`](../catalog.md). Process EB-PBF (JEOL JAM-5200EBM), material W. **Fidelity C**: the pair's size and thickness are stated (S1, S3); S1's photo of the finished tiles shows the plate, the rail on the underside and the tunnel through it, scaled here against those dimensions.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `diii-d-ebpbf-tungsten-divertor-tiles.step` and `diii-d-ebpbf-tungsten-divertor-tiles.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D-printed tungsten tiles tested at DIII-D](https://www.ans.org/news/2026-11-05/article-8560/3dprinted-tungsten-tiles-tested-at-diiid/) (American Nuclear Society, Nuclear News, 2026-11-05) | copyrighted, cited only (photos viewed, not redistributed) | tile about 140 x 130 mm; shelf photos before and after exposure; photo of the finished flat and domed tiles (credited to NC State) showing the rail and tunnel on the underside; JAM-5200EBM |
| S3 | [JEOL, NC State and ORNL test PBF-EB tungsten tiles in fusion device](https://www.metal-am.com/jeol-nc-state-and-ornl-test-pbf-eb-tungsten-tiles-in-fusion-device/) (Metal AM magazine, 2026-11) | copyrighted, cited only (page refused the runner; via search summary) | tile pair about 136 x 143 mm and 20 mm thick; 250 um ground off the plasma-facing surface |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Two halves side by side with a 1 mm split, each 67.5 x 143 mm: an 11 mm plate with chamfered plasma-facing edges, and under it a centered 34 mm rail, 9 mm tall, along the full length. A tunnel 22 mm wide under the plate, narrowing to 14 mm over 5.5 mm, runs through the rail, as the end faces in S1's tile photo show. The plasma face has no holes: the tiles slide onto their pedestals.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pair_w` | 136 mm | S3 (search summary): tile pair about 136 by 143 mm | +-5 |
| `pair_l` | 143 mm | S3 (search summary): tile pair about 136 by 143 mm; S1 says about 140 x 130 mm | +-5 |
| `thk` | 20 mm | S3 (search summary): 20 mm thick, taken as plate plus rail | +-2 |
| `split_gap` | 1 mm | S1 shelf photo: the pair's two halves meet along a narrow split (est.) | +-0.5 |
| `plate_t` | 11 mm | S1 tile photo, scaled: the plate is a little over half the 20 mm thickness | +-2 |
| `rail_w` | 34 mm | S1 tile photo, scaled: the rail is half the width of a half tile, centered | +-4 |
| `tunnel_w` | 22 mm | S1 tile photo, scaled: tunnel width under the plate, about a third of the half tile | +-4 |
| `tunnel_b` | 14 mm | S1 tile photo: the tunnel narrows downward (est.) | +-4 |
| `tunnel_h` | 5.5 mm | S1 tile photo, scaled: tunnel height, with about 3.5 mm of rail under it | +-1.5 |
| `edge_chamfer` | 1 mm | est.: small chamfer on the plasma-facing edges (the domed variant has larger bevels) | +-0.5 |

## What the evidence pins down

- a flat split tile pair about 136 x 143 mm and 20 mm thick, printed in W by EB-PBF (S1, S3)
- each half a plate with a centered rail along its underside and a tunnel through the rail; no holes in the plasma face (S1 photos)
- mounted on copper-alloy pedestals in DIII-D's lower divertor; 74 H-mode discharges in July 2026 (S1)

## Still guessed

- how the rail locks to the pedestal
- rail and tunnel sizes to +-4 mm
- the real outline (neighboring DIII-D tiles follow the toroidal curvature)
- **Plausible, not from evidence:** the 1 mm split
- **Plausible, not from evidence:** the tunnel's taper
- **Plausible, not from evidence:** the small edge chamfer

## Model and FT-1

- Bounding box 136.0 × 143.0 × 20.0 mm, volume 271.1 cm³ (5233.0 g in W by handbook density; 723.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.346x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.346 (up axis z, height 20.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.181 (up axis z, height 20.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.11 (up axis x, height 136.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slice across one half, showing the plate, rail and tunnel, full size

## Printing it on FT-1

Far larger than FT-1's beds whole. Two full-size pieces: an 11 mm slice across one half, laid flat, which prints the plate, the rail and the tunnel as a vertical through-hole; and a 40 x 40 x 11 mm corner of the plate with its chamfered edges (tungsten itself needs a heated EB-PBF bed; FT-1 prints a steel or aluminum surrogate).
