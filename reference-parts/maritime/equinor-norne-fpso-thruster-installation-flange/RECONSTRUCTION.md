# Equinor Norne FPSO thruster installation flange, about 3 m and 3 t (printed in Larvik, steel and Inconel): reconstruction

Mounting flange that seats a replacement side (tunnel) thruster on the Norne FPSO; replaced together with the thruster. Equinor calls it the largest steel object printed in its industry.

Catalog row `equinor-norne-fpso-thruster-installation-flange` in [`../catalog.md`](../catalog.md). Process large-scale arc DED (process not stated; S3 mentions a converted concrete printer), machined, material HSLA steel. **Fidelity D**: the diameter (about 3 m) and mass (about 3 t) are stated (S1); the section, bolt pattern and neck are plausible, with the flange thickness solved from the mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `equinor-norne-fpso-thruster-installation-flange.step` and `equinor-norne-fpso-thruster-installation-flange.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D printing and metal additive manufacturing (AM)](https://www.equinor.com/energy/3d-printing) (Equinor, n.d. (read 2026-12)) | copyrighted, cited only | flange used when installing a thruster on the Norne ship; about 3 m diameter and 3 t; printed in Larvik; steel and Inconel; lead time 40 -> 10 weeks; Equinor, Welmax, DNV and Kongsberg Maritime |
| S2 | [3D-printing (Norwegian version)](https://www.equinor.com/no/energi/3d-printing) (Equinor, n.d. (read 2026-12)) | copyrighted, cited only | same figures in Norwegian: a flange used when installing a side thruster ('sidepropell') |
| S3 | [Printet tre tonn stor reservedel ferdig på ti uker](https://www.tu.no/artikler/printet-tre-tonn-stor-reservedel-ferdig-pa-ti-uker/526709) (Teknisk Ukeblad (tu.no), 2023-02-22) | copyrighted, cited only | teaser: a converted concrete printer saved Equinor 30 weeks on a new mounting flange ('monteringsflens') for a thruster on Norne; photo (credit Kongsberg Maritime) not retrievable from the runner |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Grade D. S1 gives about 3 m diameter and about 3 t. A ring flange with a 2,500 mm opening and a 2,600 mm OD, 50 mm wall, 300 mm neck is drawn; with 48 M39 holes on a 2,780 mm circle, the flange thickness that makes the steel solid weigh 3 t is solved in `build.py` (see `t` in part.yaml).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 3000 mm | S1 (stated: approximately three meters in diameter) | +-150 mm |
| `mass` | 3000 kg | S1 (stated: weighing three tonnes) — the flange thickness is solved so the steel solid weighs this | +-10 % |
| `id` | 2500 mm | est.: thruster tunnel/can opening inside the bolt ring | +-200 mm |
| `bc` | 2780 mm | est.: bolt circle midway in the flange land | +-100 mm |
| `n_bolts` | 48 bolts | est.: about 180 mm bolt pitch for a heavy foundation flange | +-16 |
| `hole_d` | 42 mm | est.: M39 clearance holes | +-8 mm |
| `neck_od` | 2600 mm | est.: spigot/neck that locates in the hull or thruster seat | +-150 mm |
| `neck_wall` | 50 mm | est. | +-20 mm |
| `neck_len` | 300 mm | est. | +-150 mm |
| `t` | 125.2 mm | S1 mass: flange thickness solved so the solid weighs 3 t with the estimated neck — filled in at build time | +-30 % |

## What the evidence pins down

- about 3 m in diameter and 3 t, steel and Inconel, printed in Larvik in 10 weeks instead of a 40-week conventional lead time (S1, S2)
- mounting flange for a side thruster on the Norne FPSO, changed together with the thruster (S1, S3)

## Still guessed

- cross-section, inner diameter and neck
- bolt count and size
- where the Inconel is
- **Plausible, not from evidence:** flat ring flange with a short cylindrical neck (spigot)
- **Plausible, not from evidence:** 48 M39 bolt holes on a 2,780 mm circle
- **Plausible, not from evidence:** Inconel drawn nowhere: it is probably a corrosion-resistant overlay on the sealing faces (not stated)

## Model and FT-1

- Bounding box 2998.1 × 2999.1 × 425.2 mm, volume 382252.6 cm³ (3000682.5 g in HSLA steel by handbook density; 1020614.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0157x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0157 (up axis z, height 425.2 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0119 (up axis z, height 425.2 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0069 (up axis z, height 425.2 mm)
- Fine features: smallest channel/hole 0.659 mm at 0.0157 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 11 mm slice across the flange land with two bolt holes (about 108 x 47 mm) fits T3; the whole ring only at 0.015x

## Printing it on FT-1

On FT-1 the useful print is a full-size coupon from the flange land (11 mm slab with one or two 42 mm bolt holes, trimmed to T3), or a steel-on-Inconel bimetal coupon if the Inconel turns out to be an overlay; the whole ring is only a 0.015x model.

## Notes

S3's teaser says a converted concrete printer was used (body text paywalled); Welmax as the printing partner is inferred from S1's list of collaborators.
