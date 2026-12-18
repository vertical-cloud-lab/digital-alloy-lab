# Propeller shaft (Ø539 x 17,529 mm), damaged piston surface rebuilt with two layers of Inconel 625 by laser cladding (LR-approved repair plan): reconstruction

Propeller shaft of a ship (not named), carrying thrust and torque to the propeller; its damaged piston surface was rebuilt by laser cladding (S1).

Catalog row `marineshaft-lr-propeller-shaft-piston-surface-in625` in [`../catalog.md`](../catalog.md). Process Powder laser cladding (DED) of Inconel 625, two layers, on the shaft's piston surface; machined to the original size, material HSLA steel. **Fidelity D**: S1 states only the envelope (Ø539 x 17,529 mm) and the cladding; where the piston surface is, the shaft's ends and its bore are not described, so a plain shaft with typical flanges is drawn (the stated envelope and a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `marineshaft-lr-propeller-shaft-piston-surface-in625.step` and `marineshaft-lr-propeller-shaft-piston-surface-in625.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [MarineShaft repaired propeller shaft, replaced yoke (MarineShaft press release)](https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/marineshaft-repaired-propeller-shaft-replaced-yoke/) (Ship Technology (GlobalData), undated (page seen 2026-12-18)) | copyrighted, cited only | 'a ship propeller shaft (Ø539 x 17529mm) with damages to the piston surface'; repair plan approved by LR; two layers of Inconel 625 by laser cladding, machined to the original size; penetrant inspection before machining; independent NDT by FORCE Technology; new yoke in S355 from the customer's drawings; under 20 working days. Read with a fetch tool because the page refuses the runner |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A plain shaft at the stated diameter and length (S1), with an integral forward coupling flange, an aft flange for a bolted hub and a central bore, all estimated. The clad layers (two of Inconel 625, about 1.6 mm) were machined back to the original diameter, so they lie inside the drawn surface; where the piston surface is along the shaft is not stated and is not marked.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 539 mm | S1 stated: Ø539 mm | +-0 (stated) |
| `L` | 17529 mm | S1 stated: 17,529 mm long | +-0 (stated) |
| `n_layers` | 2 count | S1 stated: two layers of Inconel 625 | stated |
| `layer_t` | 0.8 mm | est.: 0.8 mm per layer, the figure MarineShaft gives for its laser cladding in other case notes | +-0.3 mm |
| `fwd_flange_od` | 900 mm | est.: integral forward coupling flange, about 1.7 shaft diameters | +-15 % |
| `fwd_flange_t` | 110 mm | est.: flange thickness, about 0.2 shaft diameters | +-20 % |
| `aft_flange_od` | 1000 mm | est.: aft flange for a bolted hub (the replaced yoke suggests a controllable-pitch propeller; our reading) | +-20 % |
| `aft_flange_t` | 120 mm | est. | +-20 % |
| `bore` | 150 mm | est.: central bore for a pitch-control oil tube (a controllable-pitch shaft is hollow; not stated) | +-50 % |

## What the evidence pins down

- the shaft is Ø539 mm and 17,529 mm long (S1)
- two layers of Inconel 625 by laser cladding on the damaged piston surface, machined to the original size (S1)
- Lloyd's Register approved the repair plan; FORCE Technology did the independent NDT; under 20 working days (S1)

## Still guessed

- where along the shaft the piston surface is, and its length
- the shaft's ends, flanges and bore
- the vessel (not named)
- **Plausible, not from evidence:** integral forward and aft flanges (a bolted controllable-pitch hub at the aft end is our reading of the replaced yoke)
- **Plausible, not from evidence:** a 150 mm central bore for the pitch-control oil tube
- **Plausible, not from evidence:** no journals, liners or keyways drawn
- **Plausible, not from evidence:** shaft steel drawn as HSLA steel (7.85 g/cm3); the grade is not stated

## Model and FT-1

- Bounding box 17529.0 × 1000.0 × 997.2 mm, volume 3801263.3 cm³ (29839917.0 g in HSLA steel by handbook density; 10149373.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0065x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0065 (up axis y, height 1000.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.002 (up axis y, height 1000.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0012 (up axis y, height 1000.0 mm)
- Fine features: none flagged
- Full-size section that fits: the shaft is 0.54 m across and 17.5 m long; a full-size 11 mm radial slab through the outer few millimeters (Inconel 625 over steel, about 100 x 20 x 11 mm) fits T3

## Printing it on FT-1

Far above FT-1 at any scale. A full-size coupon of the clad zone (two Inconel 625 layers over a few millimeters of steel, up to 110 x 20 x 11 mm) fits T3; the part itself is a laser-cladding repair, not powder bed.

## Notes

The yoke that was replaced at the same time was machined new in S355 from the customer's drawings (S1); it is not a printed part and is not modeled. The same press release describes a second shaft (Ø340 x 15,166 mm, BV-approved) that was cold straightened and given a new coupling, with no cladding, so it is not cataloged.
