# Welded copper-nickel flange, USS Washington (SSN 787): typical NPS 4 Class 150 weld-neck flange (size est.): reconstruction

Pipe flange welded into a non-nuclear shipboard piping run of a Virginia-class submarine (system not stated); the first AM copper-nickel flange welded at a public shipyard (S1).

Catalog row `pnsy-ssn787-cuni-welded-flange` in [`../catalog.md`](../catalog.md). Process Metal AM (process not stated; the maritime base's center of excellence supplied it, S1), material CuNi 90/10 (C70600). **Fidelity D**: S1 names the part, the alloy family and the weld qualification but publishes no photo, size, pressure class or system; the model is a standard B16.5 Class 150 NPS 4 weld-neck flange, a typical class size.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `pnsy-ssn787-cuni-welded-flange.step` and `pnsy-ssn787-cuni-welded-flange.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [PNSY welds first-ever metal 3D-printed submarine component](https://www.dvidshub.net/news/560961/pnsy-welds-first-ever-metal-3d-printed-submarine-component) (Portsmouth Naval Shipyard via DVIDS, 2026-03-19) | US-gov public domain | the part (additively manufactured copper-nickel flange), the weld qualification, installation date; DVIDS image 9574668 shows only the submarine in dry dock |
| S2 | [Navy removes bureaucratic barriers to accelerate 3D printing and sub production](https://www.navy.mil/Press-Office/Press-Releases/display-pressreleases/Article/4580193/navy-removes-bureaucratic-barriers-to-accelerate-3d-printing-and-accelerate-sub/) (US Navy (navy.mil), 2026-08-21) | US-gov public domain | printed metal parts in service aboard USS Washington; no geometry |
| S3 | [ASME B16.5 Class 150 flange table and ASME B36.10 pipe OD (standard tables, as coded in _lib/marine_shapes.py)](https://www.asme.org/codes-standards/find-codes-standards/b16-5-pipe-flanges-flanged-fittings-nps-1-2-through-nps-24-metric-inch-standard) (ASME, n/a) | copyrighted, cited only | flange OD, thickness, bolt circle, bolts and holes for NPS 4; pipe OD 114.3 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No geometry is published. A standard ASME B16.5 Class 150 NPS 4 weld-neck flange stands in (flange OD 228.6, 8 bolts on a 190.5 mm circle, raised face, tapered hub to a 114.3 mm pipe neck). The hub and bore are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `nps` | 4 in | est.: typical seawater branch size; S1 gives no size | NPS 2-8 |
| `od` | 228.6 mm | S3 ASME B16.5 Cl 150, NPS 4 (a standard, not S1) | +-0 if the part follows B16.5 |
| `thick` | 23.9 mm | S3 ASME B16.5 Cl 150, NPS 4 | +-0 if B16.5 |
| `bc` | 190.5 mm | S3 ASME B16.5 Cl 150, NPS 4 | +-0 if B16.5 |
| `n_bolts` | 8 - | S3 ASME B16.5 Cl 150, NPS 4 | exact for the standard (the flange class is assumed) |
| `hole` | 19.1 mm | S3 ASME B16.5 Cl 150, NPS 4 | +-0 if B16.5 |
| `neck_od` | 114.3 mm | S3 ASME B36.10 pipe OD, NPS 4 | +-0 |
| `bore` | 101.6 mm | est.: neck OD less two 6.35 mm walls (Sch 40-ish copper-nickel pipe) | +-3 mm |
| `hub_base` | 134 mm | est.: B16.5 weld-neck hub diameter at the flange for NPS 4 is about 135 mm | +-4 mm |
| `hub_len` | 46 mm | est.: B16.5 weld-neck length through hub for NPS 4 is about 70 mm overall (flange plus hub) | +-6 mm |
| `rf_d` | 157.2 mm | S3 ASME B16.5 raised face OD for NPS 4 | +-0 |

## What the evidence pins down

- a flange, welded into a piping run aboard USS Washington, installed 18 March 2026 (S1)
- copper-nickel, made by metal AM, with a full weld qualification on the AM material (S1)

## Still guessed

- size, pressure class, bolt pattern and hub form
- alloy grade
- AM process and the system it serves
- **Plausible, not from evidence:** NPS 4 Class 150 (typical seawater branch; the real size is not given)
- **Plausible, not from evidence:** weld-neck form because the part was welded in (S1)
- **Plausible, not from evidence:** 90/10 copper-nickel (S1 says only 'copper-nickel'; 90/10 is the usual seawater piping grade)
- **Plausible, not from evidence:** hub and bore sizes

## Model and FT-1

- Bounding box 228.6 × 228.0 × 71.5 mm, volume 935.6 cm³ (8363.9 g in CuNi 90/10 (C70600) by handbook density; 2497.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.157x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.154 (up axis z, height 71.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.157 (up axis z, height 71.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.091 (up axis z, height 71.5 mm)
- Fine features: none flagged
- Full-size section that fits: the whole flange (228.6 mm) is too wide for FT-1; a full-size 100 x 50 mm sector slice through the flange, one bolt hole and the hub, 11 mm of its height, fits T3

## Printing it on FT-1

228.6 x 228.6 x 72 mm: far wider than T3. Print a full-size sector of the flange and hub (bolt hole, hub taper, bore wall) in CuNi, or the whole flange at 0.157x on D40. The point of the part is its welded joint, so a coupon with a weld bevel would test the same thing.

## Notes

A placeholder until a photo or drawing appears. Pressure class and size must come from the PNSY engineering package, which is not public.
