# Huisman 350 t SWL WAAM double crane hook, about 170 x 130 cm and 1,700 kg (four certified by Lloyd's Register): reconstruction

Main hook of a Huisman offshore heavy-lift crane (vessel not named); one of four 350 t hooks printed in Sviadnov, Czech Republic, and certified by Lloyd's Register against its AM guidance notes (2021).

Catalog row `huisman-350t-waam-crane-hooks-lloyds-register` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), about 90 km of wire per hook; machined, material HSLA steel. **Fidelity C**: outline, pin hole and tip holes scaled from a face-on photo (S2) using the stated 170 cm width (S1); thickness solved from the stated 1,700 kg (S1).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `huisman-350t-waam-crane-hooks-lloyds-register.step` and `huisman-350t-waam-crane-hooks-lloyds-register.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Hooked on additive manufacturing](https://www.lr.org/en/knowledge/press-room/press-listing/press-release/2021/hooked-on-additive-manufacturing/) (Lloyd's Register, 2021-09-18) | copyrighted, cited only | four 350 t hooks, about 170 x 130 cm and 1,700 kg each, about 90 km of wire per hook, LR certification, Sviadnov facility |
| S2 | [Huisman Scales Up 3D Printing](https://marinelink.com/news/huisman-scales-d-printing-489145) (MarineLink, 2021-07-13) | copyrighted, cited only | photo (credit Huisman, 800 x 519 px) of a printed double hook face-on: outline, pin hole and tip holes scaled from it |
| S3 | [Huisman Manufactures 3D Printed Crane Hooks With 350-Ton Lifting Capacity](https://www.3dnatives.com/en/huisman-crane-190720215/) (3Dnatives, 2021-07-19) | copyrighted, cited only | cover photo of a printed hook; 350 t, 1,700 kg |
| S4 | [Huisman goes large with 3D printed hooks](https://www.khl.com/news/huisman-goes-large-with-3d-printed-hooks/8013616.article) (KHL / International Cranes and Specialized Transport, 2021-07-15) | copyrighted, cited only | 350 t capacity, 1,700 kg |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S2's photo (downscaled to 700 x 454 px) shows the hook face-on. Its outer width across the horns is about 600 px; with S1's 170 cm that gives 2.83 mm/px. The outline was traced as 41 points (horn tips 340 px above the bottom, seats 168 px up and 93 px either side, each a U about 125 px wide, shank 107 px wide, pin hole 96 px across with its center 95 px up) and drawn as a spline with a straight shank; it is extruded as a flat plate (edges left sharp), and the thickness is solved so the steel solid weighs 1,700 kg (see `t` in part.yaml).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 1700 mm | S1 (stated: approx. 170 cm), read as the outer width across the two horns | +-5 % |
| `height` | 1300 mm | S1 (stated: approx. 130 cm), read as the height including the shank stub — the S2 photo's width-to-body-height ratio (1.68) fits 170 cm wide; the other reading would need a 93 cm shank | +-5 % |
| `mass` | 1700 kg | S1 (stated: 1,700 kg each) | +-3 % |
| `scale` | 2.833 mm/px | S2 photo: traced outer width 600 px = 1,700 mm | +-5 % |
| `shank_w` | 303 mm | S2 photo: shank 107 px wide | +-10 % |
| `hole_d` | 272 mm | S2 photo: pin hole about 96 px across | +-10 % |
| `hole_z` | 269 mm | S2 photo: pin hole center 95 px above the bottom | +-10 % |
| `seat_x` | 264 mm | S2 photo: seat bottoms 93 px either side of the load line; each seat a U about 125 px wide | +-10 % |
| `seat_z` | 476 mm | S2 photo: seat bottoms 168 px above the bottom | +-10 % |
| `tip_z` | 963 mm | S2 photo: horn tips 340 px above the bottom | +-5 % |
| `tip_hole` | 45 mm | S2 photo: small hole at each horn tip (latch or tag line), about 15 px | +-15 mm |
| `t` | 179 mm | S1 mass: plate thickness solved so the solid weighs 1,700 kg — filled in at build time | +-15 % |
| `edge_r` | 60 mm | S2 photo: well-rounded edges (radius est.; not drawn, OCC fails to fillet the spline outline) | +-30 mm |

## What the evidence pins down

- 350 t SWL, about 170 x 130 cm, 1,700 kg, about 90 km of wire, four hooks certified by LR in 2021 (S1, S4)
- double (ramshorn) hook with a pin hole below the shank and small holes at the horn tips (S2 photo)

## Still guessed

- which stated dimension is width and which height (see notes)
- thickness (solved from the mass)
- shank length and top connection
- edge radius
- **Plausible, not from evidence:** flat plate hook of constant thickness (the photo shows flat faces); its rounded edges are drawn sharp
- **Plausible, not from evidence:** shank stub ending at the 130 cm height (the photo crops the shank; the crosshead or nut is not drawn)

## Model and FT-1

- Bounding box 1700.0 × 179.0 × 1300.0 mm, volume 215983.8 cm³ (1695472.8 g in HSLA steel by handbook density; 576676.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0362x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0362 (up axis y, height 179.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.021 (up axis y, height 179.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0122 (up axis y, height 179.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size slice of a horn tip (11 mm slab, about 108 x 47 mm of the tip with its hole) fits T3; the whole hook at 0.03x

## Printing it on FT-1

At full size a 1.7 t WAAM part. On FT-1 print the whole hook at about 0.03x lying flat (about 50 x 38 mm, 9 mm thick) on T3, or a full-size 11 mm coupon cut through a horn tip to test steel deposition.

## Notes

S1 gives 'approx. 170 x 130 cm' without saying which is the width. In S2 the width is 1.68 times the height from the bottom to the horn tips, which fits a 170 cm width (horns about 100 cm tall, plus a 30 cm shank stub); reading 130 cm as the width would need a shank about 93 cm long above the horns.
