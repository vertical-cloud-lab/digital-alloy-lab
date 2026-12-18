# 50 mm Type C camlock hose fitting (RAN Armidale-class patrol boat), cold spray 6061 aluminum (SPEE3D): reconstruction

Quick-connect coupling on a hose to a pump aboard a patrol boat; the cam arms lock the male adapter in the socket against a gasket (S1).

Catalog row `ran-armidale-hmas-broome-camlock-fitting` in [`../catalog.md`](../catalog.md). Process Cold spray (SPEE3D supersonic deposition) of 6061 aluminum, machined to the thread-free cam-and-groove form, material Al 6061. **Fidelity D**: S1 states the type (Type C camlock), the nominal size (50 mm), the alloy and the mass (660 g); the shape follows the standard cam-and-groove coupler with a barbed hose shank, but no dimension is read from the photos.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `ran-armidale-hmas-broome-camlock-fitting.step` and `ran-armidale-hmas-broome-camlock-fitting.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Camlock fitting (RAN Armidale-class patrol boat)](https://www.spee3d.com/case_study/camlock-fitting/) (SPEE3D, 2021) | copyrighted, cited only | 50 mm Type C camlock, 6061 aluminum, cold spray, 660 g, installed on a pump of the patrol boat; photos of the part held, on hoses and installed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Plain CadQuery: an 85 mm cylindrical coupler body with a 63 mm socket and gasket groove, a 53 mm hose shank with three barbs, and two lever ears at the body's sides carrying the cam arms drawn folded along the shank. Dimensions follow the standard 2 inch Type C coupler; the mass check (S1: 660 g) is compared in the notes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `nominal` | 50 mm | S1: 50 mm Type C camlock (hose and bore size, 2 inch) | stated |
| `body_od` | 85 mm | est.: standard 2 inch cam-and-groove female coupler outside diameter about 85 mm | +-8 mm |
| `body_len` | 52 mm | est.: coupler body length | +-8 mm |
| `mouth_id` | 63 mm | est.: socket that takes the 2 inch male adapter's nose (about 60 mm) | +-5 mm |
| `mouth_depth` | 32 mm | est.: socket depth to the gasket seat | +-5 mm |
| `shank_od` | 53 mm | est.: hose shank OD for a 2 inch hose, about 53 mm over the barbs | +-4 mm |
| `shank_id` | 46 mm | est.: through bore of the shank, a little under 50 mm | +-4 mm |
| `shank_len` | 62 mm | est.: hose shank length with three barbs | +-10 mm |
| `n_barbs` | 3 count | est.: barbs on the shank | +-1 |
| `arm_len` | 62 mm | est.: cam arm length when folded along the body | +-8 mm |
| `arm_w` | 11 mm | est.: cam arm width | +-3 mm |
| `arm_t` | 7 mm | est.: cam arm thickness | +-2 mm |

## What the evidence pins down

- a 50 mm Type C camlock: a female cam-and-groove coupler with a hose shank (S1)
- 6061 aluminum, cold spray, 660 g (S1)
- installed on a pump of an Armidale-class patrol boat (S1)

## Still guessed

- every dimension (the mass tells the volume: about 244 cm3 at 2.70 g/cm3)
- arm shape
- the exact barb form
- **Plausible, not from evidence:** body, socket and shank diameters and lengths, read from the standard 2 inch coupler form
- **Plausible, not from evidence:** three barbs on the shank
- **Plausible, not from evidence:** cam arms drawn folded as simple bars with a pin hole
- **Plausible, not from evidence:** gasket groove in the socket

## Model and FT-1

- Bounding box 114.0 × 84.9 × 115.0 mm, volume 198.1 cm³ (535.0 g in Al 6061 by handbook density; 529.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.177x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.13 (up axis y, height 84.95 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.177 (up axis y, height 84.95 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.155 (up axis y, height 84.95 mm)
- Fine features: smallest channel/hole 0.565 mm at 0.177 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 11 mm slice through the socket and shank (about 110 x 85 mm) is cut to T3 size: the 62 mm hose shank with barbs fits T3 at full size on its side

## Printing it on FT-1

About 115 x 110 x 90 mm: just over T3 in width and over its 11 mm height. The whole fitting fits D40 at about 0.18x. A cold-spray part is dense metal with machined faces; LPBF would replace the machined barbs and groove.

## Notes

The model weighs about 535 g in 6061 against the stated 660 g (about 19 % low), so the real fitting is somewhat heavier than drawn (thicker walls or a longer body); sizes are not tuned to the mass.
