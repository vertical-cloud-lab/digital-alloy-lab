# Hollow honeycomb handle for Hartmann pliers (ENT grasping forceps), binder-jet 17-4PH: reconstruction

One finger-ring handle of a manual ENT grasping forceps. Making it hollow with a honeycomb core cuts its weight so the surgeon holds a lighter instrument, while the skin and webs keep it stiff.

Catalog row `max-power-hartmann-pliers-honeycomb-handle` in [`../catalog.md`](../catalog.md). Process binder jet, material 17-4PH. **Fidelity D**: Only S1's text and one unscaled photo are known: a 17-4PH binder-jet handle with a honeycomb interior, about 40 % lighter than a solid one, shaped as a finger ring on a straight arm. Every dimension (the finger-ring and arm outline, the thickness, the skin, the cell size and web) is estimated from a conventional Hartmann forceps, since the photo has no scale. The cell size is chosen to come near the stated 40 % saving (this model reaches about 33 %), not measured.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`max-power-hartmann-pliers-honeycomb-handle.step`](max-power-hartmann-pliers-honeycomb-handle.step), [`max-power-hartmann-pliers-honeycomb-handle.stl`](max-power-hartmann-pliers-honeycomb-handle.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Max Power Life Sciences uses Binder Jetting for Hartmann pliers](https://www.metal-am.com/max-power-life-sciences-uses-binder-jetting-for-hartmann-pliers/) (Metal AM magazine, 2026-05-08) | copyrighted, cited only | text and photo read on 2026-12-18 in the Wayback copy of 2026-05-18 (the live page blocks the runner): handles in 17-4PH (tensile strength over 1,200 N/mm2) made by metal binder jetting, hollow with a honeycomb interior, about 40 % lighter; the photo shows one handle, a closed finger ring on a straight arm that ends in a thin tang with a small hole, with no scale |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 names the material, process, hollow handle with honeycomb and the 40 % saving, and its photo (no scale) shows a
   closed finger ring on a straight arm, so the outline is a typical Hartmann forceps handle: a 34 x 28 mm finger ring with a 24 x 18 mm opening and a 60 mm tapered arm.
2. The handle is extruded 7 mm. The inside, eroded by a 1.2 mm skin in plan and 1.2 mm top and bottom, is cut into
   hexagonal cells 4 mm across flats, leaving 0.8 mm webs.
3. The 40 % lighter claim is a check on the cell size: the model is about 33 % lighter than a solid handle of the same outline.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ring_od_x` | 34 mm | est.: finger-ring outer width of a Hartmann forceps handle (conventional instrument) | +-4 mm |
| `ring_od_y` | 28 mm | est.: finger-ring outer height | +-4 mm |
| `ring_id_x` | 24 mm | est.: finger opening width | +-3 mm |
| `ring_id_y` | 18 mm | est.: finger opening height | +-3 mm |
| `arm_len` | 60 mm | est.: arm length from the ring to the box joint; forceps about 130 mm overall | +-10 mm |
| `arm_w_ring` | 10 mm | est.: arm width at the ring | +-2 mm |
| `arm_w_joint` | 8 mm | est.: arm width at the joint end | +-2 mm |
| `thick` | 7 mm | est.: handle thickness | +-1.5 mm |
| `skin` | 1.2 mm | est.: outer skin over the honeycomb (a hollow binder-jet handle needs 1 mm or more of skin for powder removal and sintering) | +-0.3 mm |
| `cell` | 4 mm | est.: honeycomb cell across flats, sized to give about 40 % less mass than solid (S1) | +-1 mm |
| `web` | 0.8 mm | est.: honeycomb web thickness (binder-jet resolution, 0.8 mm) | +-0.2 mm |

## What the evidence pins down

- a hollow handle with a honeycomb interior in 17-4PH, made by binder jetting (S1)
- the mass is about 40 % under a solid handle's (S1): this model is about a third under a solid handle of the same outline (about 4.6 cm3 against 6.8 cm3, est.), so its cells are a little heavy

## Still guessed

- all dimensions
- how the handle joins the jaw half
- the cell pattern and any powder-escape holes
- the build orientation
- **Plausible, not from evidence:** the whole outline and its proportions
- **Plausible, not from evidence:** the 7 mm handle thickness
- **Plausible, not from evidence:** closed 1.2 mm skin and a flat-sided hexagonal honeycomb through the thickness
- **Plausible, not from evidence:** the arm ends square: the thin tang with a small hole that S1's photo shows at the jaw end is left out

## Model and FT-1

- Bounding box 91.0 × 28.0 × 7.0 mm, volume 4.6 cm³ (35.7 g in 17-4PH by handbook density; 12.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.21 (up axis z, height 7.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.393 (up axis z, height 7.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.228 (up axis z, height 7.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole handle at full size: about 91 x 28 x 7 mm on the T3 plate

## Printing it on FT-1

The handle is about 91 x 28 x 7 mm and fits FT-1 whole at full size on the T3 plate (108 x 47 mm, 11 mm tall). The 0.8 mm
honeycomb webs are above FT-1's 0.40 mm 'near the limit' line, and the 1.2 mm skin well above it. The closed cells trap
powder, so a print needs powder-escape holes (est.): the real binder-jet part would have them too. 17-4PH is the
real material.
