# Propeller shaft of a large ferry, worn bearing and seal journal rebuilt by laser cladding (316L build-up, 410L top layer), 3 m length around the clad zone: reconstruction

Tail shaft carrying propeller thrust and torque from the gearbox through the stern tube; the clad zone restores the worn bearing and seal journal (S1).

Catalog row `roussakis-hoganas-ferry-propeller-shaft-laser-clad-repair` in [`../catalog.md`](../catalog.md). Process Powder-fed laser cladding (robot, shaft rotated), 316L then 410L on a Ck45 shaft, machined (2 mm surplus left), material Low-carbon steel. **Fidelity B**: S1 states the shaft's length and diameter, the damaged length, the layer build and the surplus, so the envelope and the clad zone are stated; the model shows 3 m of the 11.2 m, and the bore is inferred from the stated mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `roussakis-hoganas-ferry-propeller-shaft-laser-clad-repair.step` and `roussakis-hoganas-ferry-propeller-shaft-laser-clad-repair.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Laser cladding repair of a ferry propeller shaft (ICSOT 2010, Developments in Ship Design and Construction)](https://doi.org/10.3940/rina.icsoti.2010.15) (RINA / Roussakis S.A. and Hoganas, 2010-11) | copyrighted, cited only | shaft 11.2 m x 650 mm; damaged length about 2 m; wear 17 mm on diameter and cracks to 22.5 mm deep; 316L build-up, 410L top layer; beads about 6 mm x 2 mm, up to 10 layers; 2 mm surplus left; about 300 kg deposited; shaft about 26.2 t; ten days |
| S2 | [Edison literature summary, more parts (Asia, offshore, repair)](../edison/more-parts-asia-offshore-repair/answer.md) (Edison Scientific (this repo; edison/more-parts-asia-offshore-repair/answer.md), 2026-12-17) | search summary (this repo) | table row and paragraph on the ferry shaft |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A repair part: the deposited layer is part of the solid. Representative 3.0 m of the 11.2 m shaft (650 mm diameter) is drawn, with a 2.0 m zone (S1) turned down to 634 mm and rebuilt to 654 mm (650 plus the 2 mm machining surplus, S1) : a 10 mm radial layer of 316L and 410L, about 40 dm3 or 320 kg, which matches the stated 300 kg. A 200 mm bore makes the full shaft's mass come out near the stated 26.2 t. The zone's start and the 5 mm chamfers are our choice.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `shaft_od` | 650 mm | S1 text: shaft diameter 650 mm | +-0 (stated) |
| `shaft_len_full` | 11200 mm | S1 text: shaft 11.2 m long (the model shows only a 3 m length) | +-0 (stated) |
| `model_len` | 3000 mm | our choice: the clad zone with 0.5 m of shaft each side | n/a |
| `clad_len` | 2000 mm | S1 text: damaged length about 2 m, cladded | +-200 mm |
| `clad_t` | 10 mm | est.: radial build, 10 layers x 2 mm beads (S1) matches about 300 kg deposited over 2 m (our check: 318 kg) | +-2 mm |
| `surplus` | 2 mm | S1 text: 2 mm surplus left for final machining | +-0.5 mm |
| `bore` | 200 mm | est.: central bore that makes 11.2 m x 650 mm come to the stated 26.2 t (solid steel would be 29 t) | +-60 mm |

## What the evidence pins down

- shaft 650 mm in diameter, 11.2 m long, about 26.2 t (S1)
- about 2 m damaged; wear 17 mm on diameter, cracks to 22.5 mm; 316L build-up under a 410L top layer, beads about 6 x 2 mm, up to 10 layers, 2 mm surplus (S1)
- about 300 kg deposited in ten days; RINA approved the repair as permanent (S1)

## Still guessed

- the shaft's other features (taper, flange, steps, keyway)
- the bore
- where along the 11.2 m the clad zone sits
- **Plausible, not from evidence:** central bore of 200 mm, from the stated 26.2 t (the text does not describe the shaft's inside)
- **Plausible, not from evidence:** uniform clad thickness along the 2 m zone (the real wear was uneven)
- **Plausible, not from evidence:** no keyway, flange or taper (not described)
- **Plausible, not from evidence:** Ck45 shaft drawn as Low-carbon steel (7.85 g/cm3)

## Model and FT-1

- Bounding box 3000.0 × 653.5 × 653.8 mm, volume 909292.7 cm³ (7137947.4 g in Low-carbon steel by handbook density; 2427811.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0168x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0168 (up axis y, height 653.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0117 (up axis z, height 653.75 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0068 (up axis z, height 653.75 mm)
- Fine features: none flagged
- Full-size section that fits: the shaft is 3 m long and 654 mm across; a full-size 11 mm radial slice through the clad layer (a 20 mm radial strip of 316L over the substrate, 110 x 20 mm) fits T3 and tests the cladding-to-substrate zone

## Printing it on FT-1

654 mm across and 3 m long: far above FT-1 at any useful scale. A full-size coupon of the clad layer and a few millimeters of the substrate (up to 110 x 20 x 11 mm) fits T3 and can test 316L over a steel base; the part itself is cladding, not powder bed.

## Notes

Only the 3 m around the clad zone is modeled; the real shaft is 11.2 m, so the model's mass is about a quarter of the stated 26.2 t. Deposited volume in the model: the 10 mm clad ring, 2 m long. S1's 316L and 410L layers are not separated in the solid.
