# Norsk Titanium RPD Ti-6Al-4V 787 structural part, in-process preform as photographed (first FAA-approved, 2017): reconstruction

Structural Ti-6Al-4V fitting for the Boeing 787 airframe made by Norsk Titanium's Rapid Plasma Deposition (wire fed into a plasma arc, deposited onto a wrought titanium substrate, then machined); in 2017 the first 3D-printed structural titanium part FAA-approved for a commercial airplane (S1, S3). The photographed part is the near-net preform with part of its faces machined.

Catalog row `norsk-787-structural-titanium-fittings` in [`../catalog.md`](../catalog.md). Process DED-wire-plasma, material Ti-6Al-4V. **Fidelity C**: the outline in the photographed view (length, plate and block heights, the stiffener's stepped top, the end rib and the notch) is scaled from the two hands holding the part in Norsk's photo (S8, about +-25 %); the section depths (plate, block and stiffener thickness) cannot be seen and are estimated. S3 ties the photo to the first FAA-approved 3D-printed structural titanium 787 part; whether it is the access-door latch back-up fitting is not stated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`norsk-787-structural-titanium-fittings.step`](norsk-787-structural-titanium-fittings.step), [`norsk-787-structural-titanium-fittings.stl`](norsk-787-structural-titanium-fittings.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Norsk Titanium to deliver the world's first FAA-approved 3D-printed structural titanium components to Boeing](https://businesswire.com/news/home/20170410005330/en/Norsk-Titanium-Deliver-World%E2%80%99s-FAA-Approved-3D-Printed-Structural) (Norsk Titanium (Business Wire), 2017-04-10) | copyrighted, cited only | context and stated facts only; no image committed |
| S2 | [Norsk Titanium delivers 3D printed titanium components for Boeing 787 Dreamliner (Leonardo)](https://3dprint.com/277658/norsk-titanium-delivers-3d-printed-titanium-components-for-boeing-787-dreamliner/) (3DPrint.com, 2021-01-11) | copyrighted, cited only | context and stated facts only; no image committed |
| S3 | [Norsk Titanium starts qualification of 3D printed production at Spirit](https://3dprintingindustry.com/news/norsk-titanium-starts-qualification-of-3d-printed-production-at-spirit-136380/) (3D Printing Industry, 2018) | copyrighted, cited only | hosts the S8 photo with the caption naming it the first FAA-approved 3D-printed structural titanium part certified for flight on a 787 (2017) |
| S8 | [RPD In Process 787 Component (photo via Norsk Titanium, published with S3)](https://3dprintingindustry.com/app/uploads/2017/06/RPD-In-Process-787-Component.jpg) (Norsk Titanium, 2017-06) | copyrighted, cited only | the part in two hands: L-section on a wrought substrate, deposited stiffener with a stepped top, deposited end rib, machined faces; length and heights scaled from the hands (private copy, not committed) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Photo S8 (published with S3): the preform held in two hands, seen from the front and slightly above. 2. Scale from the hands at the part's two ends: a thumb about 22 mm wide spans about 26 px and a finger about 17 mm spans about 20 px, so 0.83 mm/px (+-25 %, hand size and perspective; the right end is a little nearer the camera). 3. Lengths along the part and heights in the view measured in pixels and scaled. 4. Depths into the photo (plate, block and stiffener thickness) are estimates. 5. Drawn as the in-process preform, not the finished fitting.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 404 mm | S8 photo, scaled from the hands holding the part (0.83 mm/px, +-25 %): 487 px end to end | +-25 % |
| `web_h` | 105 mm | S8 photo, scaled from the hands holding the part (0.83 mm/px, +-25 %): substrate plate top to the bottom edge, 126 px | +-25 % |
| `web_t` | 10 mm | est.: not visible in S8 (the view is from the front and slightly above); the top face of the plate reads about 10 px but is foreshortened | +-4 mm |
| `block_h` | 44 mm | S8 photo, scaled from the hands holding the part (0.83 mm/px, +-25 %): machined front face, 53 px tall at the left end | +-25 % |
| `block_d` | 50 mm | est.: not visible in S8 (the view is from the front and slightly above): depth of the machined front block | +-20 mm |
| `block_x0` | 22 mm | S8 photo, scaled from the hands holding the part (0.83 mm/px, +-25 %): the front block starts 27 px in from the left end | +-25 % |
| `block_x1` | 357 mm | S8 photo, scaled from the hands holding the part (0.83 mm/px, +-25 %): the front block ends 430 px from the left end, short of the end rib | +-25 % |
| `stiff_t` | 24 mm | est.: not visible in S8 (the view is from the front and slightly above): thickness of the deposited stiffener (several RPD beads) | +-10 mm |
| `stiff_hi` | 48 mm | S8 photo, scaled from the hands holding the part (0.83 mm/px, +-25 %): stiffener face height above the block, left and right segments (58 px) | +-25 % |
| `stiff_lo` | 25 mm | S8 photo, scaled from the hands holding the part (0.83 mm/px, +-25 %): stiffener height in the low middle segment (30 px) | +-30 % |
| `seg1_x1` | 124 mm | S8 photo, scaled from the hands holding the part (0.83 mm/px, +-25 %): end of the high left segment, 150 px from the left end | +-25 % |
| `seg2_x1` | 241 mm | S8 photo, scaled from the hands holding the part (0.83 mm/px, +-25 %): end of the low middle segment, 290 px | +-25 % |
| `seg3_x1` | 305 mm | S8 photo, scaled from the hands holding the part (0.83 mm/px, +-25 %): top of the ramp, 367 px | +-25 % |
| `rib_t` | 35 mm | S8 photo, scaled from the hands holding the part (0.83 mm/px, +-25 %): deposited end rib, about 42 px along the length | +-30 % |
| `rib_rise` | 16 mm | S8 photo, scaled from the hands holding the part (0.83 mm/px, +-25 %): end rib tip above the substrate plate top (19 px) | +-40 % |
| `notch_x` | 72 mm | S8 photo, scaled from the hands holding the part (0.83 mm/px, +-25 %): machined notch in the shelf, 87 to 117 px from the left end | +-25 % |
| `notch_w` | 25 mm | S8 photo, scaled from the hands holding the part (0.83 mm/px, +-25 %) | +-30 % |
| `notch_d` | 12 mm | est.: not visible in S8 (the view is from the front and slightly above): notch depth | +-6 mm |

## What the evidence pins down

- an L-section about 400 mm long and about 105 mm tall on a wrought substrate plate, with a deposited stiffener whose top steps high-low-ramp-high along the length and a deposited end rib rising above the plate (S8, scaled from the hands)
- first FAA-approved 3D-printed structural titanium part on a 787, 2017 (S3 caption, S1)

## Still guessed

- all depths into the photo
- the hand-based scale (+-25 %)
- which 787 part it is (the row's access-door latch back-up fitting is a later Spirit part, S5)
- **Plausible, not from evidence:** section depths: substrate plate thickness, front block depth and stiffener thickness
- **Plausible, not from evidence:** the far side and underside (not visible)
- **Plausible, not from evidence:** the end rib's lean and tip shape (drawn straight)
- **Plausible, not from evidence:** the finished, fully machined part (the photo shows a partly machined preform; machining stock not drawn)

## Model and FT-1

- Bounding box 404.0 × 64.0 × 121.0 mm, volume 1637.0 cm³ (7251.9 g in Ti-6Al-4V by handbook density; 4370.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.172x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.172 (up axis y, height 64.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0875 (up axis z, height 121.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0509 (up axis z, height 121.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 100 mm length of the left end cut to an 11 mm tall slice of the L-section (plate, block and stiffener foot), lying flat on T3

## Printing it on FT-1

About 400 x 60 x 120 mm as drawn: far beyond FT-1 at full size (the whole part fits at about 0.17x on T3). RPD is a wire-arc process with 3 to 5 mm beads, so an LPBF print is a geometry stand-in only; print a full-size slice of the L-section on T3 to compare wall and fillet sizes.
