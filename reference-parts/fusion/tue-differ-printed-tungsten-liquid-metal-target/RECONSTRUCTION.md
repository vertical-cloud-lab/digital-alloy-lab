# TU/e - DIFFER 3D-printed tungsten liquid-metal divertor target (tree-type, lithium-filled in Magnum-PSI): reconstruction

Printed tungsten capillary structure that holds liquid lithium or tin as a self-replenishing divertor surface.

Catalog row `tue-differ-printed-tungsten-liquid-metal-target` in [`../catalog.md`](../catalog.md). Process LPBF (3D-printed tungsten), material W. **Fidelity C**: outer size (24.5 mm square), 17 mm height and the 2/4 mm cavity and 0.1 mm channel widths are dimensioned in S1 fig. 1, but the slot count, branch layout and base are read from the photo.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `tue-differ-printed-tungsten-liquid-metal-target.step` and `tue-differ-printed-tungsten-liquid-metal-target.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Using 3D-printed tungsten to optimize liquid metal divertor targets for flow and thermal stresses (Nucl. Fusion 59, 054001; preprint WPEDU-PR(18)21367)](https://scipub.euro-fusion.org/wp-content/uploads/eurofusion/WPEDUPR18_21367_submitted.pdf) (TU Eindhoven, DIFFER, 2019) | copyrighted, cited only | fig. 1: quarter sections with 12.25 mm half width, 17 mm height, 2 and 4 mm cavities, 0.1 +- 0.01 mm channels at the plasma-facing surface |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Square W body on a stepped base; vertical slots cut as tapered profiles from a wide cavity at the bottom to a 0.1 mm channel at the top, plus narrower cross slots that make the branches. The 0.1 mm channels are drawn at their stated width.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `half_w` | 12.25 mm | S1 fig. 1: quarter section 12.25 mm wide (so the body is 24.5 mm square) | +-0.1 |
| `height` | 17 mm | S1 fig. 1: 17 mm from the base step to the plasma-facing surface | +-0.2 |
| `base_h` | 3 mm | S1 fig. 1 photo: stepped base under the slotted body (est. from the 17 mm dimension) | +-1 |
| `base_overhang` | 1.5 mm | S1 fig. 1 photo: base steps out about 1.5 mm (est.) | +-1 |
| `slot_top` | 0.1 mm | S1 fig. 1: channel width 0.1 +- 0.01 mm at the plasma-facing surface | +-0.01 |
| `cavity_w` | 2 mm | S1 fig. 1: 2 mm cavities (and 4 mm ones) at the bottom | +-0 |
| `cavity_w2` | 4 mm | S1 fig. 1: 4 mm cavities at the bottom | +-0 |
| `pitch` | 4.1 mm | S1 fig. 1 photo: six slotted fins across the 24.5 mm face (est.) | +-0.5 |
| `cavity_h` | 9 mm | S1 fig. 1 photo: the wide cavities reach a little over half the height (est.) | +-2 |

## What the evidence pins down

- a 24.5 mm square, 17 mm tall printed W body (S1 fig. 1)
- vertical cavities 2-4 mm wide at the bottom narrowing to 0.1 +- 0.01 mm channels at the plasma-facing surface (S1)
- filled with Li (tested in Magnum-PSI) to wick liquid metal to the surface and cut thermal stresses (S1)

## Still guessed

- the branch geometry of the 'tree' (S1 fig. 1 left)
- the base and mounting to the Magnum-PSI holder
- **Plausible, not from evidence:** six slotted fins across the face
- **Plausible, not from evidence:** cross slots splitting fins into posts
- **Plausible, not from evidence:** the stepped base

## Model and FT-1

- Bounding box 27.5 × 27.5 × 20.0 mm, volume 7.4 cm³ (143.0 g in W by handbook density; 19.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.75x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.55 (up axis z, height 20.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.75 (up axis z, height 20.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.545 (up axis x, height 27.5 mm)
- Fine features: smallest wall 0.3 mm at 0.75 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.1 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.075 mm at 0.75 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm slab through the middle, base included, laid on its cut face on T3

## Printing it on FT-1

27.5 x 27.5 x 20 mm. Above the base the slots split the body into fins and posts, so a slice of the top would come off the plate as loose posts. Instead print an 11 mm slab through the middle, base included, laid on its cut face on the T3 plate: every layer then holds the whole slot profile, from the 2-4 mm cavities to the 0.1 mm gap, so one print shows how narrow a slot FT-1 keeps open. The 0.1 mm gaps themselves are below FT-1's resolution (they need a ~25 um process).
