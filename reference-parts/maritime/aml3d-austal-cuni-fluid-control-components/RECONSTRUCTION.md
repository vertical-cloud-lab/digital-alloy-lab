# Large high-pressure copper-nickel fluid control component (one of three, Austal USA / AML3D): typical NPS 6 flanged globe valve body: reconstruction

High-pressure fluid control component (valve-type) in a submarine's copper-nickel piping; the system is not named (S1).

Catalog row `aml3d-austal-cuni-fluid-control-components` in [`../catalog.md`](../catalog.md). Process Wire arc additive manufacturing (AML3D WAM), S1, material CuNi 70/30 (C71500). **Fidelity D**: S1 gives the count, alloy family, process and 'high pressure' only; the model is a typical large flanged globe valve body. The class, size and function are guesses.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `aml3d-austal-cuni-fluid-control-components.step` and `aml3d-austal-cuni-fluid-control-components.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [AML3D secures AU$0.5M order for Navy nuclear submarine parts](https://3dprintingindustry.com/news/aml3d-secures-au0-5m-order-for-navy-nuclear-submarine-parts-255014/) (3D Printing Industry, 2026-09-24) | copyrighted, cited only | three large copper-nickel fluid control components, high pressure, WAM; parts and system not named |
| S2 | [ASME B16.5 Class 150 flange table (standard table, as coded in _lib/marine_shapes.py)](https://www.asme.org/codes-standards/find-codes-standards/b16-5-pipe-flanges-flanged-fittings-nps-1-2-through-nps-24-metric-inch-standard) (ASME, n/a) | copyrighted, cited only | NPS 6 flange dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Nothing about the shape is published. A flanged globe valve body stands in (spherical body, bonnet neck and flange, internal seat bridge with a port), NPS 6 with Class 150 flange dimensions and a heavy 14 mm wall.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `nps` | 6 in | est.: 'large' components; S1 gives no size | NPS 4-10 |
| `ftf` | 406 mm | est.: B16.10 globe valve face-to-face for 6 in Class 150 is about 406 mm | +-60 mm |
| `body_d` | 250 mm | est.: valve body sphere | +-30 mm |
| `wall` | 14 mm | est.: heavy wall for a high-pressure body | +-4 mm |
| `bonnet_h` | 190 mm | est.: neck height to the bonnet flange | +-30 mm |

## What the evidence pins down

- three large copper-nickel fluid control components for high-pressure service, by WAM (S1)

## Still guessed

- what the components are
- size, pressure class, every dimension
- which system (S1 does not say; no reactor-plant link is stated)
- **Plausible, not from evidence:** a globe valve body as the typical 'fluid control component' in copper-nickel
- **Plausible, not from evidence:** NPS 6 and Class 150 flanges (high pressure would mean a higher class)
- **Plausible, not from evidence:** 70/30 copper-nickel

## Model and FT-1

- Bounding box 406.0 × 278.6 × 329.7 mm, volume 7271.8 cm³ (65010.0 g in CuNi 70/30 (C71500) by handbook density; 19415.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0538x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0395 (up axis y, height 278.62 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0538 (up axis y, height 278.62 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0422 (up axis z, height 329.7 mm)
- Fine features: none flagged
- Full-size section that fits: the whole body (406 x 279 x 330 mm) is far too big for FT-1; a full-size 100 x 45 mm slice through the body wall, seat bridge and one flange, 11 mm thick, fits T3

## Printing it on FT-1

About 406 x 279 x 330 mm: only a full-size wall slice fits FT-1 (seat bridge and flange bolt boss), in CuNi, to test the wall and the thick-to-thin junctions of a heavy valve casting.

## Notes

Placeholder until the parts are named. Order about AU$0.5M in S1 (amount not used here).
