# Dunlee (Philips) 3D-printed pure-tungsten 2D anti-scatter grid for CT detectors (module-size patch, 32 x 24 cells; real products up to 230 x 230 x 200 mm): reconstruction

Absorbs x-rays scattered in the patient so they do not reach the pixels of a CT detector module: thin tungsten septa, each aligned with the focal spot, sit above every scintillator pixel. Dunlee prints them in volume (over 100,000 a year, S1).

Catalog row `dunlee-philips-3d-printed-tungsten-2d-antiscatter-grid-ct` in [`../catalog.md`](../catalog.md). Process LPBF, material W. **Fidelity D**: Only the wall (0.1 mm), the maximum product size (230 x 230 x 200 mm), the aspect ratio (up to 1:300), and the process are stated (S1, S2). The pitch (1 mm), height (20 mm), focal distance (1040 mm), the module size and the focusing in both directions are estimates from CT practice and from Philips' own research grids (S3). Only a 32 x 24 mm patch of the septa is drawn; the full product is up to 230 x 230 mm, so the patch is representative, not the whole part.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`dunlee-philips-3d-printed-tungsten-2d-antiscatter-grid-ct.step`](dunlee-philips-3d-printed-tungsten-2d-antiscatter-grid-ct.step), [`dunlee-philips-3d-printed-tungsten-2d-antiscatter-grid-ct.stl`](dunlee-philips-3d-printed-tungsten-2d-antiscatter-grid-ct.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [When the journey into the unknown begins once again (Dunlee and EOS unlock the potential of 3D tungsten structures)](https://www.eos.info/content/blog/2024/dunlee-and-eos-unlock-the-potential-of-3D-tungsten-structures) (EOS GmbH, 2024) | copyrighted, cited only | walls as thin as 100 um; tolerances +-15 um; over 100,000 grids per year; EOS M 270/M 290 |
| S2 | [Anti-scatter grids for CT (3D metal printing offer)](https://www.dunlee.com/a-w/3d-metal-printing/our-offer/anti-scatter-grids-for-ct.html) (Dunlee / Philips, n.d.) | copyrighted, cited only | maximum product size 230 x 230 x 200 mm; aspect ratio 1:300; positional accuracy 25 um; 100 % tungsten |
| S3 | [Evaluation of scatter rejection and correction performance of 2D antiscatter grids in cone beam computed tomography (Park et al.)](https://arxiv.org/abs/2008.12861) (Park, Alexeev, Miller, Miften, Altunbas, 2020) | copyrighted, cited only | the closest dimensioned proxy: Philips-printed focused tungsten 2D grids, 0.1 mm septa, 2 mm pitch, air interspace |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The stated 0.1 mm wall (S1, S2) fixes the septum thickness. The pitch (1 mm, one cell per detector pixel), the
   height (20 mm) and the focal distance (1040 mm) are estimates (no drawing is public).
2. Each septum is a planar plate (thickness constant) leaning toward the focal point, two families crossing at right
   angles, built as plates in CadQuery and fused. The patch is 32 x 24 cells, placed 100 mm off the central ray.
3. The full 230 x 230 mm product would have over 50,000 cells; it is not drawn.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `septum` | 0.1 mm | S1, S2 (stated): walls as thin as 100 um | +-0.015 mm (S1: tolerance +-15 um) |
| `pitch` | 1 mm | est.: CT detector pixels are about 1 mm, and a 2D grid has one cell per pixel; S3's Philips research grids use 2 mm | +-0.3 mm |
| `height` | 20 mm | est.: typical CT anti-scatter grid 15-25 mm; S2's 1:300 aspect ratio allows up to 30 mm at 0.1 mm | +-30 % |
| `focal` | 1040 mm | est.: typical CT source-to-detector distance about 1 m | +-10 % |
| `ncx` | 32 cells | est.: a 32 mm module along the channel (fan) direction at 1 mm pitch | est. |
| `ncy` | 24 cells | est.: a 24 mm module along z at 1 mm pitch | est. |
| `offset` | 100 mm | est.: module 100 mm off the central ray, so its septa lean visibly | est. |
| `max_product` | 230 mm | S2 (stated): maximum product size 230 x 230 x 200 mm (the real products are built up to this size; a patch is drawn) | stated envelope |

## What the evidence pins down

- pure tungsten, LPBF, walls 0.1 mm, tolerance +-15 um, up to 230 x 230 x 200 mm (S1, S2)

## Still guessed

- pitch, height, focal distance, module size, frame, whether septa are focused in one or two directions
- **Plausible, not from evidence:** pitch, height and focal distance (see dims)
- **Plausible, not from evidence:** focusing in both directions (S3's Philips grids are focused 2D; CT grids are often focused in the fan direction only)
- **Plausible, not from evidence:** no frame, mounting rim or datum features (the module frame is not published)
- **Plausible, not from evidence:** a 32 x 24 cell patch stands for the module; a full grid has thousands of cells

## Model and FT-1

- Bounding box 34.0 × 24.1 × 20.0 mm, volume 3.0 cm³ (58.6 g in W by handbook density; 8.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.75x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.55 (up axis z, height 20.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.75 (up axis z, height 20.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.527 (up axis y, height 24.1 mm)
- Fine features: smallest wall 0.1 mm full size: BELOW FT-1's resolution (< 0.2 mm, est.); smallest wall 0.075 mm at 0.75 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.675 mm at 0.75 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole patch at full size (33 x 25 mm, 20 mm tall: too tall for D40's 15 mm, so print the lower 10 mm)

## Printing it on FT-1

The patch is 32 x 24 mm and 20 mm tall: it fits the T3 plate footprint but is taller than the 11 mm T3 build, so
print the lower 10 mm only. The 0.1 mm walls are below FT-1's resolution (0.20 mm, est., with a 76 um spot), so
a print is a coarse-wall test; use 0.2 mm walls on a 1 mm pitch for a first trial. Tungsten is the real material.
