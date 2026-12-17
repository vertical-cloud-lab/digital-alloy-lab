# restor3d TiDAL lumbar interbody cage, typical curved TLIF size 28 x 10 x 10 mm (AM Ti-6Al-4V, K220523 / K234087): reconstruction

Inserted from a posterolateral (transforaminal) approach and turned to lie across the front of the lumbar disc space, it restores disc height and holds bone graft while the vertebrae fuse; pedicle screws and rods provide the supplemental fixation.

Catalog row `restor3d-tidal-lumbar-interbody-fusion-system` in [`../catalog.md`](../catalog.md). Process powder bed fusion (S1, S2: additive, ASTM F2924 material; laser or electron beam not named), material Ti-6Al-4V. **Fidelity D**: the summaries give the features (windows, endplate lattices, teeth) but no sizes; the curved TLIF envelope is a typical part of its class

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`restor3d-tidal-lumbar-interbody-fusion-system.step`](restor3d-tidal-lumbar-interbody-fusion-system.step), [`restor3d-tidal-lumbar-interbody-fusion-system.stl`](restor3d-tidal-lumbar-interbody-fusion-system.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [restor3d TiDAL Lumbar Interbody Fusion Device 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K220523.pdf) (US FDA, 2022-06-17) | US-gov public record | lumbar interbody cage L2-S1, Ti-6Al-4V per ASTM F2924, additive; large central windows, endplate lattices and teeth (text only) |
| S2 | [restor3d TiDAL Lumbar Interbody Fusion System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K234087.pdf) (US FDA, 2024-01-22) | US-gov public record | the system's footprints by approach (PLIF, ALIF, TLIF, OLIF, LLIF), no sizes; cleaning and sterilization testing |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Banana outline (medlib.banana_solid) extruded 10 mm, two windows placed on the center arc, a lateral window at the apex and transverse teeth cut (medlib.interbody_cage).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `chord` | 28 mm | est.: typical TLIF cage length (outer chord); no sizes in S1 or S2 | +-6 |
| `W` | 10 mm | est.: typical TLIF cage width | +-2 |
| `H` | 10 mm | est.: typical lumbar cage height (heights not in S1 or S2) | +-3 |
| `lordosis` | 0 deg | est.: drawn without lordosis (TLIF cages are commonly 0-5 deg) | +-5 |
| `radius_ratio` | 0.75 ratio | est.: radius of the cage's center arc as a fraction of the chord (medlib default) | +-0.2 |
| `window_l` | 7.5 mm | est.: two graft windows along the curve ('large central windows', S1) | +-2 |
| `window_w` | 4.6 mm | est.: window width, leaving 2.7 mm walls | +-1 |
| `window_x` | 5.2 mm | est.: window centers either side of the apex | +-2 |
| `side_window_l` | 4.5 mm | est.: lateral window through the walls at the apex | +-1.5 |
| `side_window_h` | 4 mm | est. | +-1 |
| `tooth_pitch` | 1.6 mm | est.: transverse endplate teeth (S1 mentions teeth) | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- lumbar cage with large central graft windows, endplate lattices and teeth (S1)
- Ti-6Al-4V per ASTM F2924, additive (S1, S2)

## Still guessed

- which footprint and size to show (PLIF, TLIF, ALIF, OLIF and LLIF versions exist)
- window layout
- teeth
- endplate lattice (cell, pore size, depth)
- inserter interface
- **Plausible, not from evidence:** curved TLIF footprint and all sizes
- **Plausible, not from evidence:** two graft windows and a lateral window
- **Plausible, not from evidence:** transverse teeth
- **Plausible, not from evidence:** endplate lattices drawn solid
- **Plausible, not from evidence:** the ends of the curve are trimmed flat by the cage-height slab (a simplification of medlib's banana family)

## Model and FT-1

- Bounding box 30.0 × 13.3 × 10.0 mm, volume 2.1 cm³ (9.4 g in Ti-6Al-4V by handbook density; 5.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis z, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.16 (up axis z, height 10.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.677 (up axis z, height 10.0 mm)
- Fine features: none flagged

## Printing it on FT-1

Fits FT-1 at full size (T3, lying flat; or D40). Print the whole cage.

## Regulatory route

- Regulator: FDA 510(k) K220523 (2022-06), K234087 (2024-01)
