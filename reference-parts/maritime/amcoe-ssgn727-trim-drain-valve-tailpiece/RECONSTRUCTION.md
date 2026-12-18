# Trim and drain valve tailpiece, USS Michigan (SSGN 727): typical NPS 2 flanged union-end tailpiece (size est.): reconstruction

End connection (tailpiece) of a trim and drain valve in the non-nuclear trim and drain system of an Ohio-class guided missile submarine (S1).

Catalog row `amcoe-ssgn727-trim-drain-valve-tailpiece` in [`../catalog.md`](../catalog.md). Process Laser powder bed fusion and wire arc additive manufacturing (S1), material CuNi 70/30 (C71500). **Fidelity D**: S1 and S2 name the part (tail piece of a trim and drain valve) and the processes but publish no photo, dimension or alloy; the model is a typical NPS 2 flange-and-union tailpiece.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `amcoe-ssgn727-trim-drain-valve-tailpiece.step` and `amcoe-ssgn727-trim-drain-valve-tailpiece.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Interview: why 3D printing is poised to accelerate US Navy shipbuilding](https://3dprintingindustry.com/news/interview-why-3d-printing-is-poised-to-accelerate-u-s-navy-shipbuilding-240965/) (3D Printing Industry, 2025-06-19) | copyrighted, cited only | USS Michigan's corroded trim and drain valves; the tail piece made by LPBF and WAM; digital design files created; no geometry |
| S2 | [AML3D lands US Navy contract for obsolete submarine components](https://3dprintingindustry.com/news/aml3d-lands-us-navy-contract-for-obsolete-submarine-components-250387/) (3D Printing Industry, 2026-03-31) | copyrighted, cited only | repeats the USS Michigan trim and drain valve story |
| S3 | [ASME B16.5 Class 150 flange table and ASME B36.10 pipe OD (standard tables, as coded in _lib/marine_shapes.py)](https://www.asme.org/codes-standards/find-codes-standards/b16-5-pipe-flanges-flanged-fittings-nps-1-2-through-nps-24-metric-inch-standard) (ASME, n/a) | copyrighted, cited only | NPS 2 flange and pipe dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Nothing about the shape is published. A typical tailpiece stands in: a Class 150 NPS 2 flange with a raised face, a neck, a union shoulder and thread land on the valve side, a full-port bore and a seal groove on the union face.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_od` | 152.4 mm | S3 ASME B16.5 Cl 150, NPS 2 (est. class size; S1 gives none) | typical |
| `flange_t` | 19.1 mm | S3 ASME B16.5 Cl 150, NPS 2 | typical |
| `bc` | 120.7 mm | S3 ASME B16.5 Cl 150, NPS 2 | typical |
| `n_bolts` | 4 - | S3 ASME B16.5 Cl 150, NPS 2 | exact for the standard (the flange class is assumed) |
| `hole` | 19.1 mm | S3 ASME B16.5 Cl 150, NPS 2 | typical |
| `pipe_od` | 60.3 mm | S3 ASME B36.10, NPS 2 | typical |
| `bore` | 48 mm | est.: full-port bore of a 2 in valve | +-4 mm |
| `tail_len` | 70 mm | est.: neck between flange and union shoulder | +-25 mm |
| `shoulder_od` | 82 mm | est.: union shoulder where the valve's union nut bears | +-10 mm |
| `shoulder_t` | 14 mm | est. | +-4 mm |
| `thread_od` | 70 mm | est.: union thread land on the valve side | +-8 mm |
| `thread_len` | 22 mm | est. | +-6 mm |

## What the evidence pins down

- a tail piece of a trim and drain valve of USS Michigan, whose corroded valves had no original manufacturer left (S1)
- made by LPBF and WAM, with digital design files created (S1)

## Still guessed

- every dimension
- alloy and which process made which piece
- the end connections
- **Plausible, not from evidence:** NPS 2 Class 150 flange end, union shoulder and thread land on the valve end
- **Plausible, not from evidence:** seal groove on the union face
- **Plausible, not from evidence:** copper-nickel as the alloy (S1 gives none; chosen as the usual seawater alloy)

## Model and FT-1

- Bounding box 152.4 × 152.0 × 125.1 mm, volume 504.6 cm³ (4511.3 g in CuNi 70/30 (C71500) by handbook density; 1347.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.12x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0879 (up axis z, height 125.1 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.12 (up axis z, height 125.1 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.12 (up axis z, height 125.1 mm)
- Fine features: none flagged
- Full-size section that fits: the whole tailpiece (152 x 152 x 125 mm) is too wide for T3; a full-size 90 x 45 mm half-wall slice through flange, neck and union shoulder, 11 mm thick, fits T3

## Printing it on FT-1

152 x 152 x 125 mm: too big for FT-1 at full size. Print a full-size wall slice (flange, neck, shoulder, seal groove) in copper-nickel or 316L, or the whole part at about 0.12x on D40.

## Notes

A placeholder until the Navy publishes the design files' drawing. Individuals named in the interview are omitted.
