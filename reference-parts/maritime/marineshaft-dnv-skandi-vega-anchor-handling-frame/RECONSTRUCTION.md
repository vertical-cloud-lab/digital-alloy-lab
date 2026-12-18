# Anchor handling frame (about 55 t) of the anchor-handling vessel Skandi Vega, arms and bearing boss repaired by laser cladding (DNV, 2025): reconstruction

Stern frame of an anchor-handling vessel, hinged at its feet, used to lift and guide anchors and their chains over the stern (S1 names the part; its use is inferred).

Catalog row `marineshaft-dnv-skandi-vega-anchor-handling-frame` in [`../catalog.md`](../catalog.md). Process Laser cladding (DED) of damage on the starboard and port arms and the bearing boss; machined to original dimensions, material HSLA steel. **Fidelity D**: S1 states the mass and which parts were clad but no size or shape, so a typical portal frame is drawn with its plate thickness solved from the stated 55 t (a stated mass and a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `marineshaft-dnv-skandi-vega-anchor-handling-frame.step` and `marineshaft-dnv-skandi-vega-anchor-handling-frame.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Precision Engineering: MarineShaft's expertise in heavy equipment repairs](https://cyprusshippingnews.com/2025/04/09/precision-engineering-marineshafts-expertise-in-heavy-equipment-repairs/) (Cyprus Shipping News (MarineShaft's case note), 2025-04-09) | copyrighted, cited only | DOF vessel Skandi Vega, 'designed for deep-water anchor handling', docked at a Danish shipyard; 'In-house repair of 55-tonne heavy Anchor Handling Frame'; delivered to the Hirtshals workshop in three truckloads; laser cladding used 'for the repair and welding of damages to the STB and PS arms and for the repair of the bearing boss'; machined back to original dimensions; 'the equipment was fully assembled, inspected, and class-approved by DNV'. The same job machined three shark jaw cylinders (Ø1035 x about 2,580 mm) and six towing pin cylinders (Ø530 x about 2,450 mm) on board (not additive) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Two hollow box arms rising from hinge bosses, joined at the top by a hollow box crossbeam; every size is an estimate, and the wall thickness is solved so the frame weighs 55 t (S1). The clad areas on the arms and the boss were machined back to original dimensions and are not marked.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `mass` | 55000 kg | S1 stated: 55-tonne anchor handling frame | +-5 % |
| `W` | 9000 mm | est.: distance between the arms' centerlines, for a large anchor handler's stern | +-30 % |
| `H` | 9000 mm | est.: arm length from the hinge to the crossbeam's top | +-30 % |
| `arm_w` | 900 mm | est.: box arm, across the hinge axis | +-30 % |
| `arm_d` | 1000 mm | est.: box arm, along the hinge axis | +-30 % |
| `beam_h` | 900 mm | est.: box crossbeam height | +-30 % |
| `beam_d` | 800 mm | est.: box crossbeam depth | +-30 % |
| `boss_d` | 1000 mm | est.: hinge boss at each arm's foot | +-30 % |
| `boss_len` | 1200 mm | est.: boss length along the hinge axis | +-30 % |
| `bore` | 450 mm | est.: hinge pin bore | +-30 % |
| `t` | 51 mm | S1 mass: plate thickness of the box sections solved so the frame weighs 55 t; it stands for the plating and internal stiffeners, which are not drawn — filled in at build time | +-40 % |

## What the evidence pins down

- a 55-tonne anchor handling frame of DOF's Skandi Vega (S1)
- laser cladding of damage to the starboard and port arms and the bearing boss, machined to original dimensions (S1)
- assembled, inspected and class-approved by DNV (S1)

## Still guessed

- every size and the frame's layout
- the cladding alloy and layers
- where the damage was
- **Plausible, not from evidence:** a portal of two 9 m box arms 9 m apart and a box crossbeam (not stated)
- **Plausible, not from evidence:** a 1,000 mm hinge boss with a 450 mm bore at each arm's foot
- **Plausible, not from evidence:** one plate thickness for every box wall, solved from the mass, standing for plating and stiffeners
- **Plausible, not from evidence:** the frame drawn in one piece; it came in three truckloads, so it is built in parts (S1)
- **Plausible, not from evidence:** steel drawn as HSLA steel (7.85 g/cm3); not stated

## Model and FT-1

- Bounding box 10200.0 × 1000.0 × 9150.0 mm, volume 6976710.1 cm³ (54767174.6 g in HSLA steel by handbook density; 18627816.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0051x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0051 (up axis y, height 1000.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0026 (up axis y, height 1000.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0016 (up axis z, height 9150.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slab through the bearing boss's clad bore (cladding over the boss steel, about 100 x 49 x 11 mm) fits T3

## Printing it on FT-1

Far above FT-1 at any scale. A full-size coupon of a clad area (up to 110 x 49 x 11 mm) fits T3; the part itself is a laser-cladding repair.

## Notes

The arms (above their solid feet) and the crossbeam are hollow, so the model has three internal voids. The same visit machined the vessel's shark jaw and towing pin cylinders on board, which is not additive.
