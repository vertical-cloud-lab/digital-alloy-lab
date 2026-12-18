# Lancaster University SLM 316L PEM fuel-cell bipolar plate, single serpentine and air channels, 5 cm2: reconstruction

Bipolar plate between the two cells of a 5 cm2 PEM fuel-cell test stack: hydrogen runs through the serpentine on one face, air through straight channels on the other, and the plate carries current from cell to cell. The paper printed it by SLM to test plate designs without press tooling; it matched or slightly beat milled plates of the same design (S2).

Catalog row `lancaster-slm-316l-pemfc-bipolar-plate` in [`../catalog.md`](../catalog.md). Process LPBF (Realizer SLM 100), material 316L. **Fidelity C**: S2 states the 5 mm thickness, the 5 cm2 active area, the 1 mm square serpentine channel and the air side's 1 mm ribs at 1 mm spacing. The plate outline, the passes, the manifold and pin holes and the gasket rebate are measured from the paper's CAD figure (Fig. 3), scaled so the field is the stated 5 cm2; the 2 mm pass pitch read off the same figure agrees within 1 %. No dimensioned drawing.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`lancaster-slm-316l-pemfc-bipolar-plate.step`](lancaster-slm-316l-pemfc-bipolar-plate.step), [`lancaster-slm-316l-pemfc-bipolar-plate.stl`](lancaster-slm-316l-pemfc-bipolar-plate.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [An investigation into the use of additive manufacture for the production of metallic bipolar plates for polymer electrolyte fuel cell stacks](https://doi.org/10.1007/s10800-015-0832-1) (Journal of Applied Electrochemistry (Lancaster University), 2015) | copyrighted, cited only | the published paper |
| S2 | [Same paper, submitted version in Lancaster EPrints (eprint 73705)](https://eprints.lancs.ac.uk/id/eprint/73705/) (Lancaster University, 2015) | CC BY (repository copy); figures measured, not copied | plate thickness 5 mm; 5 cm2 active area on a 25 cm2 MEA; single serpentine, channel section 1 mm square; air side 1 mm ribs at 1 mm spacing; gasket rebates for 0.5 mm EPDM; nylon locating pins; two-cell stack clamped by four M5 studs; Realizer SLM 100, 316L, about 50 um layers; Fig. 3 CAD of the serpentine flow domain with manifolds, location features and gasket rebates; Fig. 5 photos of both faces of the SLM plate |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 states the plate thickness (5 mm, set by the milled version that shares the CAD), the 5 cm2 active area, the
   single serpentine with a 1 mm square channel, the air side's 1 mm ribs at 1 mm spacing, and gasket rebates for
   0.5 mm EPDM.
2. S2 Fig. 3 is the CAD of the serpentine flow domain with its manifolds, location features and gasket rebates. Its
   square flow field is 90 px each way, so 0.2485 mm/px makes it the stated 5 cm2; at that scale the plate is about
   46 mm square, the passes repeat every 1.99 mm (11 passes), the manifold holes are 5.65 mm at opposite corners of
   the field, the locating-pin holes 4.8 mm on the center line, and the rebate a 29.8 mm square with a 7.4 mm lobe
   around each manifold.
3. S2 Fig. 5 photographs both faces of the SLM plate: the same serpentine and holes on the fuel side and 11 straight
   grooves on the air side. The model cuts the channels 1 mm below a 0.4 mm rebate floor (plausible) and the air
   grooves 1 mm deep (plausible) through the full width. Its mass is in the dimension table.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_w` | 46 mm | S2 Fig. 3 (plate outline 184-186 px square at 0.2485 mm/px, the scale that makes the 90 px field the stated 5 cm2; Fig. 5 photos agree) | +-1 |
| `plate_t` | 5 mm | S2 (stated: milling set the overall plate thickness of 5 mm; the SLM plates share the CAD) | 0 |
| `active_area` | 5 cm2 | S2 (stated: 5 cm2 active area cell) | 0 |
| `field` | 22.4 mm | S2 (the stated 5 cm2 as a square; Fig. 3 shows a square field, 90 px each way) | +-0.5 |
| `chan_w` | 1 mm | S2 (stated: single serpentine with channel section 1 mm square) | 0 |
| `chan_d` | 1 mm | S2 (stated, as chan_w) | 0 |
| `n_pass` | 11 count | S2 Fig. 3 (11 passes, walls every 4 px; Fig. 5 photo shows the same) | +-1 |
| `pitch` | 2 mm | S2 Fig. 3 (8 px = 1.99 mm); the caption's 2.41 cm2 rib contact area over the 5 cm2 field also implies ribs of about 1 mm | +-0.1 |
| `air_rib` | 1 mm | S2 (stated: 1 mm width rib current collection at a spacing of 1 mm on the air side) | 0 |
| `n_air` | 11 count | S2 Fig. 5 (11 straight grooves on the air side, about 7.1 px apart, centered on the plate) | +-1 |
| `air_d` | 1 mm | plausible: the air channels' depth is not stated (taken equal to the fuel side's) | unknown |
| `man_d` | 5.65 mm | S2 Fig. 3 (manifold holes 22.5-23 px across) | +-0.3 |
| `man_x` | 9.8 mm | S2 Fig. 3 (manifold centers 39.5 px left and right of the plate center, at opposite corners of the field) | +-0.3 |
| `man_y` | 15.2 mm | S2 Fig. 3 (manifold centers 61 px above and below the plate center) | +-0.3 |
| `pin_d` | 4.8 mm | S2 Fig. 3 (locating-pin holes 18-20 px across) | +-0.4 |
| `pin_y` | 17.4 mm | S2 Fig. 3 (pin holes on the vertical center line, 70 px above and below the center) | +-0.3 |
| `rebate_sq` | 29.8 mm | S2 Fig. 3 (gasket-rebate outline 120 px square around the field) | +-0.5 |
| `rebate_lobe_r` | 7.4 mm | S2 Fig. 3 (lobes of 30.5 px radius around each manifold; the lobe almost meets the pin hole and the plate edge) | +-0.3 |
| `rebate_d` | 0.4 mm | plausible: S2 says only that the rebates' depth lets the 0.5 mm EPDM gaskets compress | unknown |
| `model_mass` | 71.7 g | computed: the model in 316L at 7.99 g/cm3 (the paper states no mass) | - |

## What the evidence pins down

- plate 5 mm thick; 5 cm2 active area on a 25 cm2 MEA; single serpentine with a 1 mm square channel; air side ribs 1 mm wide at 1 mm spacing; rebates for 0.5 mm EPDM gaskets (S2)
- about 46 mm square with 11 passes at 2 mm pitch, two 5.65 mm manifold holes at opposite corners of the field, two 4.8 mm locating-pin holes and a lobed gasket rebate (S2 Fig. 3, scaled to the 5 cm2 field)
- 316L on a Realizer SLM 100 with about 50 um layers; in a two-cell stack the SLM plates matched or slightly beat milled 316L plates of the same design in contact resistance and performance (S2)

## Still guessed

- the rebate and air-channel depths
- the air-side manifold rebates
- corner radii
- **Plausible, not from evidence:** 0.4 mm gasket-rebate depth (the paper says only that the rebate lets 0.5 mm EPDM compress)
- **Plausible, not from evidence:** 1 mm deep air channels with square corners (the photos show rounded grooves)
- **Plausible, not from evidence:** the air-side rebates around the manifold holes, seen in the Fig. 5 photo, are not modeled
- **Plausible, not from evidence:** square field, passes and U-turns with sharp corners

## Model and FT-1

- Bounding box 46.0 × 46.0 × 5.0 mm, volume 9.0 cm³ (71.3 g in 316L by handbook density; 24.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.02 (up axis z, height 5.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.55 (up axis z, height 5.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.326 (up axis x, height 46.0 mm)
- Fine features: none flagged
- Full-size section that fits: print/whole-plate-46mm: the whole plate, full size on T3 (46 x 46 x 5 mm)

## Printing it on FT-1

The plate is 46 x 46 x 5 mm, inside T3's usable 108 x 47 mm, so print it whole at full size, fuel face up. 1 mm
channels and ribs on both faces and a 0.4 mm rebate are within FT-1's resolution, and 316L is the original's alloy and
an FT-1 powder. Printed flat, the air grooves face the bed as 1 mm bridges; on edge, which the paper finds easiest for
thin plates, it would stand 46 mm tall, beyond T3's 11 mm.
