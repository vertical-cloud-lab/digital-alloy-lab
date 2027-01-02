# Vallourec WAAM sealing ring for a hydroelectric valve, 13Cr-4Ni, 900 mm: reconstruction

Sealing ring for a valve in a hydroelectric plant (for example a penstock or turbine inlet valve, our reading; S1 names only a hydroelectric valve). Made by wire-arc AM in 13Cr-4Ni, the soft martensitic stainless steel of hydro turbines and valves (S1).

Catalog row `vallourec-waam-hydro-valve-sealing-ring` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), machined, material 13Cr-4Ni (CA6NM). **Fidelity C**: The 900 mm diameter and the alloy are stated (S1); the bore (791 mm) and the axial width (68 mm) are read from S1's photo of the machined ring, scaled to the stated diameter, with the ring's turn (59 deg) solved from its outer and bore outlines. The groove is as seen; its depth and the chamfers are plausible. The stated 180 kg does not match: the measured ring weighs about 74 kg, so the 180 kg may be the as-printed blank or another ring of the series.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`vallourec-waam-hydro-valve-sealing-ring.step`](vallourec-waam-hydro-valve-sealing-ring.step), [`vallourec-waam-hydro-valve-sealing-ring.stl`](vallourec-waam-hydro-valve-sealing-ring.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing solutions (WAAM part examples: sealing ring)](https://solutions.vallourec.com/oil-gas/octg/products/additive-manufacturing-solutions) (Vallourec, c. 2024) | copyrighted, cited only | 'Sealing ring for hydroelectric valve', dimensions 900 mm diameter, weight 180 kg, grade 13Cr-4Ni, made by WAAM; one studio photo (1536 x 1152 px) of the machined ring standing on edge and turned about 59 deg from the camera: outer extent 836 px tall and 485 px wide, the bore 735 px tall and 325 px wide, a groove about 13 px wide around the outer face, a chamfer or step at the inner edge and a few small holes on the outer face |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states a 900 mm diameter and 13Cr-4Ni. Its photo shows the machined ring on edge, turned away from the camera, so
   its vertical extent (836 px) is the diameter: 1.077 mm per px.
2. The bore is 735 px tall (791 mm). The outer and bore outlines are 485 and 325 px wide; for a ring of width w turned by
   t, (OD + ID) cos t and (OD - ID) cos t + 2 w sin t give t = 59 deg and w = 68 mm.
3. A rectangular section with a 14 mm groove around the outer face, a 6 mm inner chamfer and 2 mm edge chamfers.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 900 mm | S1 (stated: 900 mm diameter; 836 px tall in the photo) | +-3 |
| `id` | 791 mm | S1 photo: the bore is 735 px tall (top and bottom bands 47 to 57 px) | +-3 % |
| `width` | 68 mm | S1 photo: from the outer and bore widths (485 and 325 px) of a ring turned 59 deg: (OD + ID) cos t = 872 mm and (OD - ID) cos t + 2 w sin t = 172 mm | +-15 % |
| `groove_w` | 14 mm | S1 photo: about 13 px across the outer face | +-4 |
| `groove_z` | 26 mm | S1 photo: the groove sits a little off center, about 0.4 of the width from one face | +-8 |
| `groove_d` | 5 mm | plausible: depth not visible | +-3 |
| `inner_chamfer` | 6 mm | S1 photo shows a chamfer or step at the inner edge; size plausible | +-3 |
| `edge_chamfer` | 2 mm | plausible | +-1 |
| `mass_kg` | 180 kg | S1 (stated); the measured ring weighs about 74 kg in 13Cr-4Ni, so this may be the as-printed weight or a different ring | unknown |

## What the evidence pins down

- a sealing ring for a hydroelectric valve, 900 mm diameter, 13Cr-4Ni, made by WAAM (S1)
- a narrow machined ring: bore about 791 mm, about 68 mm wide, with a groove around the outer face (S1 photo)

## Still guessed

- the seal-face profile and any seal seats
- the groove depth
- the holes
- why the stated mass is 2.4 times the measured ring's
- **Plausible, not from evidence:** a plain rectangular section with one outer groove 5 mm deep (the seal face profile is not visible)
- **Plausible, not from evidence:** a 6 mm inner chamfer and 2 mm edge chamfers
- **Plausible, not from evidence:** no holes (the photo shows a few small ones on the outer face)

## Model and FT-1

- Bounding box 899.4 × 899.7 × 68.0 mm, volume 9585.9 cm³ (73811.4 g in 13Cr-4Ni (CA6NM) by handbook density; 25594.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0523x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0523 (up axis z, height 68.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0398 (up axis z, height 68.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0231 (up axis z, height 68.0 mm)
- Fine features: none flagged
- Full-size section that fits: print/section-slice-0p65x, an 11 mm thick radial slice of the 55 x 68 mm section at 0.65x on T3 (36 x 44 mm)

## Printing it on FT-1

The ring is 900 mm across with a 55 x 68 mm section. FT-1 can print its section as a slice (0.65x on T3) or a scale
model; it has no fine features, so it is not a useful FT-1 resolution piece. 13Cr-4Ni (CA6NM-type) is a hydro alloy
worth noting for powder qualification.
