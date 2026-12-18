# Woodside Goodwyn A monoflange double block and bleed valve body (stainless steel, redesigned for metal AM): reconstruction

Monoflange double block and bleed valve that isolates an instrument from process gas piping on the Goodwyn A platform; Woodside's first printed part in critical service on a producing asset (2022).

Catalog row `woodside-goodwyn-a-monoflange-dbb-valve` in [`../catalog.md`](../catalog.md). Process metal AM (process not stated; LPBF likely), machined sealing faces and threads, material 316L. **Fidelity D**: no dimension and no usable photo of the body are published (S1-S3); a typical monoflange of its class is drawn, with the flange from ASME B16.5 for an assumed NPS 1/2 Class 1500.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `woodside-goodwyn-a-monoflange-dbb-valve.step` and `woodside-goodwyn-a-monoflange-dbb-valve.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Woodside activates 3D printed valve on offshore Goodwyn A platform](https://offshore-mag.com/business-briefs/equipment-engineering/article/14234928/woodside-activates-3d-printed-valve-on-offshore-goodwyn-a-platform) (Offshore magazine, 2022-03-03) | copyrighted, cited only | stainless steel monoflange body; DBB valve to isolate instruments; critical pressure-containing service (its photo is a stock image) |
| S2 | [Woodside installs its first 3D-printed part on a gas platform](https://www.processonline.com.au/content/instrumentation/news/woodside-installs-its-first-3d-printed-part-on-a-gas-platform-978702837) (Process Online, 2022-04-11) | copyrighted, cited only | photo credited Woodside: the installed assembly with a pressure gauge on top, held by a gloved hand (no measurable scale); three years of testing |
| S3 | [First Metal 3D Printed Product, Up and Running](https://www.woodside.com/media-centre/news-stories/story/first-metal-3d-printed-product-up-and-running) (Woodside Energy, 2022-03-11) | copyrighted, cited only | redesign increases flow-through, avoids restrictive internal connections, reduces mass and size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Grade D. The S1 photo is a stock image and the S2 photo shows the installed assembly with a gauge but no measurable scale, so a typical monoflange is drawn: an ASME B16.5 Class 1500 NPS 1/2 flange (120.7 mm OD, 22.4 mm thick, four 3/4 in bolts on 82.6 mm) with a raised face, a 50 x 44 x 78 mm body (chamfered to clear the bolt holes) with two needle-valve bosses on opposite sides (block valves) and one between them on a third side (bleed), seat channels to a 10 mm through-bore, and a 1/2 in NPT instrument outlet at the end.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `fl_od` | 120.7 mm | standard: ASME B16.5 Class 1500 NPS 1/2 (est. that the monoflange is 1/2 in Class 1500) | size and class est. |
| `fl_t` | 22.4 mm | standard: ASME B16.5 Class 1500 NPS 1/2 | with the class |
| `fl_bc` | 82.6 mm | standard: ASME B16.5 Class 1500 NPS 1/2 | with the class |
| `fl_n` | 4 bolts | standard: ASME B16.5 Class 1500 NPS 1/2 | with the class |
| `fl_hole` | 22.4 mm | standard: ASME B16.5 Class 1500 NPS 1/2 (3/4 in bolts) | with the class |
| `rf_d` | 34.9 mm | standard: ASME B16.5 raised face for NPS 1/2 | with the class |
| `body_w` | 50 mm | est.: compact monoflange body width, clear of the bolt holes (S3: redesign reduced mass and size) | +-15 mm |
| `body_d` | 44 mm | est. | +-12 mm |
| `body_len` | 78 mm | est.: room for two block valves and a bleed along the axis | +-20 mm |
| `boss_d` | 28 mm | est.: needle-valve bonnet boss of an instrument valve | +-5 mm |
| `boss_len` | 16 mm | est. | +-6 mm |
| `bonnet_bore` | 18 mm | est.: bonnet thread about M20 / 1/2 in | +-3 mm |
| `bore` | 10 mm | est.: through-bore (S3 says the redesign increased flow-through) | +-3 mm |
| `seat_d` | 5 mm | est.: needle-valve orifice | +-1.5 mm |
| `outlet_bore` | 18.6 mm | standard: tap drill of a 1/2 in NPT female instrument connection (est. that the outlet is 1/2 in NPT) | +-1 mm |

## What the evidence pins down

- stainless steel monoflange DBB body for isolating instruments, in critical service on Goodwyn A since early 2022 (S1, S3)
- redesigned for AM: more flow-through, fewer restrictive internal connections, less mass and size (S3)

## Still guessed

- every dimension of the body
- flange size, class and facing (raised face drawn; RTJ is common at this class)
- the stainless grade (316L assumed)
- **Plausible, not from evidence:** NPS 1/2 Class 1500 raised-face flange (size and class assumed)
- **Plausible, not from evidence:** two block valves on opposite sides and a bleed between them, 1/2 in NPT instrument outlet
- **Plausible, not from evidence:** rectangular body with chamfered corners; straight through-bore

## Model and FT-1

- Bounding box 120.6 × 120.7 × 102.0 mm, volume 381.1 cm³ (3029.7 g in 316L by handbook density; 1017.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.147x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.108 (up axis z, height 102.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.147 (up axis z, height 102.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.147 (up axis z, height 102.0 mm)
- Fine features: smallest channel/hole 0.736 mm at 0.147 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole body (about 121 x 121 x 102 mm) does not fit; print a full-size 11 mm slice through the bore and the three valve bosses (about 90 x 47 mm, trimmed to T3)

## Printing it on FT-1

On FT-1 print a full-size 11 mm slice through the axis and the valve bosses (trimmed to about 105 x 47 mm on T3): it carries the 5 mm seat channels and the 10 mm through-bore that the redesign was about, or the whole body at about 0.35x.

## Notes

Woodside named an AM inducer for the Okha FPSO as its next part (S3); see woodside-okha-fpso-seawater-lift-pump-inducer.
