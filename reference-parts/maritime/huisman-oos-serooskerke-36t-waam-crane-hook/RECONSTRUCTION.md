# Huisman 36 t SWL WAAM crane hook, first class-certified printed crane hook installed on a vessel (OOS Serooskerke): reconstruction

Main hook of the crane on the semi-submersible crane vessel OOS Serooskerke (and sister OOS Walcheren); the first class-certified printed crane hook in service (ABS, 2019).

Catalog row `huisman-oos-serooskerke-36t-waam-crane-hook` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), machined, material HSLA steel. **Fidelity D**: no dimension is published; the envelope comes from LR's 'almost nine times larger' remark about the 170 x 130 cm, 1,700 kg hooks (S3, read as a mass ratio), and the proportions from one photo (S1) without a known scale.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `huisman-oos-serooskerke-36t-waam-crane-hook.step` and `huisman-oos-serooskerke-36t-waam-crane-hook.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Huisman installs first 3D printed crane hook on offshore vessel](https://3dprintingindustry.com/news/huisman-installs-first-3d-printed-crane-hook-on-offshore-vessel-155154/) (3D Printing Industry, 2019-05-09) | copyrighted, cited only | featured photo (via Huisman) of the 36 t hook as installed, a sling in its seat: proportions of seat, body and tip |
| S2 | [Video: World's First Installed 3D-Printed Crane Hook](https://maritime-executive.com/article/video-world-s-first-installed-3d-printed-crane-hook) (The Maritime Executive, 2019-05-07) | copyrighted, cited only | 36 t SWL, ABS certification, load test at more than double SWL, made in Huisman's Czech facility |
| S3 | [Hooked on additive manufacturing](https://www.lr.org/en/knowledge/press-room/press-listing/press-release/2021/hooked-on-additive-manufacturing/) (Lloyd's Register, 2021-09-18) | copyrighted, cited only | the 350 t hooks are about 170 x 130 cm and 1,700 kg, 'almost nine times larger than the first Huisman 3D printed crane hook': the envelope here |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The `crane_hook()` generator in `_lib/marine_shapes.py` lofts elliptical sections along a spline centerline from the shank down the back, round the seat and up to the tip, and adds a round shank (kept as a compound of two overlapping solids, since OCC's fuse of the two fails). No dimension of this hook is published. Lloyd's Register calls the 2021 350 t hooks (about 170 x 130 cm, 1,700 kg) 'almost nine times larger' than this one (S3); read as a mass ratio, that gives about 190 kg and a linear scale of 9^(1/3) = 2.08, so about 82 x 63 cm. In the S1 photo (643 x 361 px) the hook is about 264 px wide; the seat spans roughly 105 px (0.40 of the width) and the tip about half of the body section. Seat, section and shank were set to those proportions and adjusted so the extents and mass match the scaled envelope. The half section is cut on the tip side (x = shank radius + 25 mm), through the bowl and tip, because a cut through the shank fails on the two-solid compound.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `swl` | 36 t | S2 (stated: 36 tonne SWL) | exact |
| `mass_target` | 189 kg | S3: 1,700 kg / 9 (reading 'nine times larger' as mass) | +-30 % |
| `height` | 817 mm | S3: 1,700 mm / 9^(1/3) = 1,700 / 2.08 (same reading) — hook body plus the shank visible below the block | +-20 % |
| `width` | 625 mm | S3: 1,300 mm / 2.08 | +-20 % |
| `seat_d` | 270 mm | S1 photo: seat about 0.40 of the hook width; sets the width with h | +-40 mm |
| `h` | 195 mm | S1 photo: body section at the bottom of the seat about 0.75 of the seat; fitted to the width and the S3 mass | +-40 mm |
| `b` | 150 mm | est.: lateral thickness about 0.8 h, usual for forged single hooks (trapezoid-like section drawn as an ellipse) | +-40 mm |
| `tip_h` | 95 mm | S1 photo: the tip is about half the body section | +-30 mm |
| `shank_d` | 135 mm | est.: shank about 0.6 of the seat diameter, as on DIN 15401-type single hooks | +-30 mm |
| `shank_len` | 210 mm | est.: exposed shank to the block, set so the height matches S3's ratio | +-80 mm |

## What the evidence pins down

- 36 t SWL, single hook, high-strength steel, WAAM in Huisman's Czech facility, ABS certified, 2019 (S1, S2)
- load tested at more than twice SWL (S2)
- seat about 0.4 of the hook width, tip about half the body section (S1 photo, proportions only)

## Still guessed

- absolute size (scaled from S3's ratio)
- section shape (trapezoid on a real hook)
- shank length and thread
- **Plausible, not from evidence:** single (one-prong) hook with an elliptical body section on a smooth centerline
- **Plausible, not from evidence:** plain round shank; the thread, nut and swivel in the block are not drawn

## Model and FT-1

- Bounding box 628.1 × 150.1 × 830.4 mm, volume 27198.1 cm³ (213505.3 g in HSLA steel by handbook density; 72619.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0733x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0733 (up axis y, height 150.11 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0428 (up axis y, height 150.11 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0249 (up axis y, height 150.11 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size slice of the tip (about 100 x 90 mm section) exceeds T3's 47 mm depth; print the whole hook at 0.05x (about 41 x 31 mm) on T3 or D40

## Printing it on FT-1

At full size this is a WAAM part (about 0.8 m, some 190 kg of steel). On FT-1 print the whole hook at about 0.05x on T3 (lying flat, about 41 x 31 x 9 mm) as a shape demonstrator, or a full-size coupon cut from the body (11 mm slab through the section at the bottom of the seat) to test steel deposition properties.

## Notes

S1 calls it 'the 36,000 kg hook', but its own caption and S2 give 36 t as the safe working load, not the mass. The model's mass (see part.yaml) can be compared with the 190 kg implied by S3.
