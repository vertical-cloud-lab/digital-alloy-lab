# OvertureTi knee resurfacing femoral implant, oblong 30 x 17.5 mm (AM Ti-6Al-4V ELI, TiN coated): reconstruction

A partial (unicompartmental) knee resurfacing implant: cemented into a shallow seat on one femoral condyle, its polished TiN-coated spherical surface rolls and slides on the polyethylene of a small tibial implant, replacing only the worn part of the joint.

Catalog row `overture-orthopaedics-overtureti-knee-resurfacing-system` in [`../catalog.md`](../catalog.md). Process additive manufacturing per ASTM F3001 (powder bed fusion; laser or electron beam not named), material Ti-6Al-4V ELI (TiN-coated articulating surface). **Fidelity B**: the implant's length and width are stated in its GUDID record (S3) and fall in the stated ranges of S1 and S2; the sphere radius, thickness and pegs are estimated

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `overture-orthopaedics-overtureti-knee-resurfacing-system.step`, `overture-orthopaedics-overtureti-knee-resurfacing-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [OvertureTi Knee Resurfacing System 510(k) summary (K242746)](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K242746.pdf) (US FDA, 2024-10-07) | US-gov public record | AM Ti-6Al-4V ELI per ASTM F3001, spherical polished TiN-coated articulating surface, porous back, cemented pegs, oblong and round size ranges |
| S2 | [Uni Knee Resurfacing System 510(k) summary (K221292)](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K221292.pdf) (US FDA, 2023-03-10) | US-gov public record | the predicate with the same material, process and size ranges |
| S3 | [FDA GUDID device record PKG-90-OVR-101730, OvertureTi unicondylar knee prosthesis, 30 x 17.5 mm (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22PKG-90-OVR-101730%22) (US FDA / NLM, 2026-12) | US-gov public record | the modeled implant: oblong, length 30 mm, width 17.5 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Stadium outline (slot2D, 30 x 17.5 mm) extruded and intersected with a 35 mm sphere for the articulating surface; two chamfered pegs added on the flat bone side.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 30 mm | S3 (stated): GUDID PKG-90-OVR-101730 length | exact |
| `W` | 17.5 mm | S3 (stated): GUDID PKG-90-OVR-101730 width (the implant diameter in S1) | exact |
| `R_sphere` | 35 mm | est.: radius of the spherical articulating surface, about that of a femoral condyle in the sagittal plane | +-10 |
| `t_center` | 5.5 mm | est.: thickness at the center, the porous back included | +-1.5 |
| `peg_d` | 4 mm | est.: cemented peg diameter | +-1 |
| `peg_len` | 5 mm | est.: peg length below the bone side | +-2 |
| `peg_dx` | 7.5 mm | est.: pegs on the long axis, half-way to each end | +-2 |

## What the evidence pins down

- oblong femoral implant 30 x 17.5 mm (S3)
- AM Ti-6Al-4V ELI per ASTM F3001 with a TiN-coated spherical surface, cemented pegs and porous back (S1, S2)

## Still guessed

- sphere radius and thickness
- peg number, size and layout
- porous layer (thickness, pore size, porosity)
- whether the bone side is flat or curved
- **Plausible, not from evidence:** stadium outline, convex spherical top of radius 35 mm, 2.1 mm thick at the ends of the long axis
- **Plausible, not from evidence:** flat porous bone side drawn solid
- **Plausible, not from evidence:** two cemented pegs

## Model and FT-1

- Bounding box 30.0 × 17.5 × 10.5 mm, volume 2.1 cm³ (None g in Ti-6Al-4V ELI (TiN-coated articulating surface) by handbook density; 5.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.05 (up axis z, height 10.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.19 (up axis z, height 10.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.693 (up axis z, height 10.5 mm)
- Fine features: none flagged
- Full-size section that fits: the whole implant fits D40 at full size

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Print it whole at full size on T3 or D40, pegs down, with supports under the flat bone side.

## Regulatory route

- Regulator: FDA 510(k) K242746 (2024-10); K221292 (2023-03)
