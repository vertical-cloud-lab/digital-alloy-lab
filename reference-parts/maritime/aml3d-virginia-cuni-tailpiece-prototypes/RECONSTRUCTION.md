# Copper-nickel tailpiece prototypes (AML3D, wire arc AM), Virginia-class submarine: typical flanged valve tailpiece, NPS 3: reconstruction

Tailpiece (end fitting) of a seawater piping valve, read from the part name and the alloy; S2's 'rear of the submarine' reading is not used.

Catalog row `aml3d-virginia-cuni-tailpiece-prototypes` in [`../catalog.md`](../catalog.md). Process Wire arc additive manufacturing (AML3D ARCEMY), S1, material CuNi 70/30 (C71500). **Fidelity D**: S1 and S2 give the process, the alloy family, the lead time and the order but no photo, size or system; the model is a typical NPS 3 Class 150 flanged tailpiece, estimated throughout.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `aml3d-virginia-cuni-tailpiece-prototypes.step` and `aml3d-virginia-cuni-tailpiece-prototypes.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [AML3D delivers AM components for testing on US Virginia-class nuclear submarines](https://www.metal-am.com/aml3d-delivers-am-components-for-testing-on-us-virginia-class-nuclear-submarines/) (Metal AM magazine, 2025-01-06) | copyrighted, cited only | prototype copper-nickel tailpiece components, WAM, under five weeks against a 17-month conventional lead time; no size or photo |
| S2 | [AML3D is fast-tracking 3D printed parts for U.S. Navy submarines](https://3dprint.com/315514/aml3d-is-fast-tracking-3d-printed-parts-for-u-s-navy-submarines/) (3DPrint.com, 2025-01-08) | copyrighted, cited only | says the tailpiece is at the rear of the submarine and supports the propeller or rudder (doubtful; see notes) |
| S3 | [ASME B16.5 Class 150 flange table and ASME B36.10 pipe OD (standard tables, as coded in _lib/marine_shapes.py)](https://www.asme.org/codes-standards/find-codes-standards/b16-5-pipe-flanges-flanged-fittings-nps-1-2-through-nps-24-metric-inch-standard) (ASME, n/a) | copyrighted, cited only | NPS 3 flange and pipe dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Nothing about the shape is published. A flanged tailpiece stands in: ASME B16.5 Class 150 NPS 3 flange with a raised face, a short collar, a 7 mm wall tail with a weld bevel and a straight bore.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_od` | 190.5 mm | S3 ASME B16.5 Cl 150, NPS 3 (est. class size; S1 gives none) | typical |
| `flange_t` | 23.9 mm | S3 ASME B16.5 Cl 150, NPS 3 | typical |
| `bc` | 152.4 mm | S3 ASME B16.5 Cl 150, NPS 3 | typical |
| `n_bolts` | 4 - | S3 ASME B16.5 Cl 150, NPS 3 | exact for the standard (the flange class is assumed) |
| `hole` | 19.1 mm | S3 ASME B16.5 Cl 150, NPS 3 | typical |
| `pipe_od` | 88.9 mm | S3 ASME B36.10, NPS 3 | typical |
| `wall` | 7 mm | est.: heavy-wall copper-nickel tail for a valve end | +-2 mm |
| `tail_len` | 130 mm | est.: tailpiece long enough to weld to the piping run | +-40 mm |
| `bevel` | 30 deg | est.: standard 37.5 deg weld bevel, rounded | +-7 deg |
| `boss_od` | 110 mm | est.: thickened collar behind the flange where the valve end seats | +-15 mm |
| `boss_len` | 28 mm | est. | +-10 mm |

## What the evidence pins down

- copper-nickel tailpiece components, WAM, built in under five weeks instead of about 17 months (S1)
- prototypes for testing and in-service trials aboard a Virginia-class submarine, January 2025 (S1)

## Still guessed

- what the tailpiece is (valve end fitting here; S2 says rear of the boat, which seems doubtful)
- size, class and every dimension
- alloy grade
- **Plausible, not from evidence:** NPS 3 Class 150 flange and a 7 mm wall tail
- **Plausible, not from evidence:** a valve-end collar behind the flange
- **Plausible, not from evidence:** 70/30 copper-nickel (S1: 'copper-nickel')

## Model and FT-1

- Bounding box 190.5 × 190.0 × 181.9 mm, volume 898.5 cm³ (8032.6 g in CuNi 70/30 (C71500) by handbook density; 2399.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0825x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0605 (up axis z, height 181.9 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0825 (up axis z, height 181.9 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0825 (up axis z, height 181.9 mm)
- Fine features: none flagged
- Full-size section that fits: the whole tailpiece (190 x 190 x 180 mm) is too big for T3; a full-size 100 x 45 mm half-wall slice through the flange, collar and tail, 11 mm thick, fits T3

## Printing it on FT-1

190.5 x 190.5 x about 183 mm: too big for FT-1 at full size; it fits D40 only at about 0.08x. Print a full-size radial slice (flange, collar, tail wall, weld bevel) to test copper-nickel LPBF, or the whole tailpiece at about 0.08x on D40.

## Notes

Order value and delivery details are in S1; Austal's later order for three large CuNi fluid control components is a separate row.
