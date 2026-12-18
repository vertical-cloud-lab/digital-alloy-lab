# Vallourec WAAM pipeline anchor flange, X65, 2,500 x 470 mm, 330 kg: reconstruction

Pipeline anchor flange: a collar on a length of linepipe that is cast into or clamped to an anchor block so the pipeline's thrust forces (from pressure and temperature) are carried into the ground or seabed (S1 describes it as anchoring the pipeline against thrust forces). Made by wire-arc AM in X65 by Vallourec (S1).

Catalog row `vallourec-waam-pipeline-anchor-flange` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), machined, material Steel X65. **Fidelity C**: The length (2,500 mm), the collar diameter (470 mm), the mass (330 kg) and the grade (X65) are stated (S1). The pipe diameter is read from S1's photo against the collar at the same depth and set to the nearest linepipe size (NPS 10); the collar's position and the hub are read from the photo with a correction for the view angle. The wall (Sch 40) and the collar length are set so the model weighs the stated 330 kg; which parts are printed and which are linepipe is not stated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`vallourec-waam-pipeline-anchor-flange.step`](vallourec-waam-pipeline-anchor-flange.step), [`vallourec-waam-pipeline-anchor-flange.stl`](vallourec-waam-pipeline-anchor-flange.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing solutions (WAAM part examples: anchor flange)](https://solutions.vallourec.com/oil-gas/octg/products/additive-manufacturing-solutions) (Vallourec, c. 2024) | copyrighted, cited only | 'Component used to anchor the pipeline in order to contrast thrust forces', dimensions 2500 x 470 mm, weight 330 kg, grade X65, made by WAAM; one studio photo (1536 x 1152 px) of the part: a linepipe with a machined collar near one end and a conical hub on the long side, stenciled 'PIPE ANCHOR - WAAM - VALLOUREC', 'WAAM BY VALLOUREC', 'LINEPIPE' and a line, upside down in the photo, citing DNVGL-ST-F101 (edition year not legible). The pipe recedes toward the collar end, so diameters are compared at the same depth and lengths are corrected for the view (about 26 deg) |
| S2 | [Vallourec WAAM brochure and success stories (material families and part examples)](https://www.vallourec.com/app/uploads/sites/2/2024/07/Vallourec_Additive_Manufacturing_Brochure.pdf) (Vallourec, 2023-2024) | copyrighted, cited only | WAAM low-yield and high-yield carbon steels for pipes, accessories and valves; context only |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states 2,500 x 470 mm, 330 kg and X65. Its photo shows a linepipe with a machined collar near one end: a flat face
   on the short side and a conical hub on the long side ending at a girth weld; a stencil cites DNVGL-ST-F101.
2. The pipe recedes from the camera toward the collar end, so its diameter was compared with the collar's at the same
   depth: 0.57 of 470 mm, 268 mm, set to NPS 10 (273.1 mm). The short end (136 px) was corrected for the view angle
   (about 26 deg, from the collar's outline) to put the collar face 420 mm from that end.
3. A Sch 40 wall (9.27 mm) and a 127 mm collar put the model's mass in steel at the stated 330 kg; a 160 mm conical hub
   and 37.5 deg weld bevels finish it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 2500 mm | S1 (stated: 2500 x 470 mm) | +-10 |
| `collar_od` | 470 mm | S1 (stated: 2500 x 470 mm, taken as the collar, the largest diameter) | +-5 |
| `pipe_od` | 273.1 mm | S1 photo: the pipe is 0.57 of the collar at the same depth (137 of 240 px), 268 mm; NPS 10 linepipe (273.1 mm) is the nearest size | +-5 % |
| `pipe_wall` | 9.27 mm | plausible: NPS 10 Sch 40; with the collar length it gives the stated 330 kg | +-3 |
| `collar_z0` | 420 mm | S1 photo: the short end, 136 px at the far end of the pipe, corrected for the view angle and for the collar face's oblique outline | +-25 % |
| `collar_len` | 127 mm | est.: set so the model's mass in steel is the stated 330 kg; consistent with the photo's collar outline (470 sin 26 deg + 127 cos 26 deg = 320 mm, measured 317 mm) | +-20 |
| `hub_len` | 160 mm | S1 photo: conical hub from the collar down to the pipe on the long side, ending at a girth weld | +-30 % |
| `bevel_angle` | 37.5 deg | plausible: standard pipeline weld bevel at both ends | +-2.5 |
| `mass_kg` | 330 kg | S1 (stated) | +-5 |

## What the evidence pins down

- a pipeline anchor that resists thrust forces, 2,500 x 470 mm, 330 kg, grade X65, made by WAAM (S1)
- the shape: a collar near one end with a flat face on the short side and a conical hub on the long side, on a linepipe (S1 photo)
- a stencil on the part citing DNVGL-ST-F101, DNV's submarine pipeline standard (S1 photo)

## Still guessed

- the pipe size and wall
- the collar's length and position to within about 20%
- which parts were printed (collar only, or the whole piece)
- whether it was installed
- **Plausible, not from evidence:** NPS 10 Sch 40 pipe (273.1 x 9.27 mm) and a uniform, piggable bore
- **Plausible, not from evidence:** the collar length (127 mm), set to the stated mass
- **Plausible, not from evidence:** 37.5 deg weld bevels at both ends
- **Plausible, not from evidence:** a straight conical hub (the photo shows a curved one)
- **Plausible, not from evidence:** no weld beads or WAAM texture

## Model and FT-1

- Bounding box 2500.0 × 468.7 × 470.0 mm, volume 42099.5 cm³ (330481.5 g in Steel X65 by handbook density; 112405.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0235x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0235 (up axis y, height 468.69 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0142 (up axis z, height 470.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0083 (up axis z, height 470.0 mm)
- Fine features: smallest wall 0.218 mm at 0.0235 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: print/collar-slab-0p35x, an axial slab 11 mm thick through the collar and hub wall (the 470 mm collar stepping down to the 9.3 mm pipe wall), at 0.35x on T3 (about 100 x 38 mm)

## Printing it on FT-1

The anchor is 2.5 m long and 470 mm across, a WAAM part. FT-1 can only take a scale model or a slab through the collar;
the collar-to-pipe step is the one feature of interest, and it has no fine detail, so it is not a useful FT-1 print.
