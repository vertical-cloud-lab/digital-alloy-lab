# 50 mm Type C camlock hose fitting (RAN Armidale-class patrol boat), cold spray 6061 aluminum (SPEE3D): reconstruction

Quick-connect coupling on a hose to a pump aboard a patrol boat; the cam arms lock the male adapter in the socket against a gasket (S1).

Catalog row `ran-armidale-hmas-broome-camlock-fitting` in [`../catalog.md`](../catalog.md). Process Cold spray (SPEE3D supersonic deposition) of 6061 aluminum, machined to the thread-free cam-and-groove form, material Al 6061. **Fidelity C**: a photo of this printed fitting (S3, held in a hand) is scaled from the standard 2 in Type C hose-shank OD (S2: 52.4 mm = 292 px) and cross-checked against the standard across-closed-arms width (S2: 100.0 mm; photo 100.5 mm); body, cone, neck, grooved shank, ears and arms follow the photo. Not B: the dimension table is for the standard cast coupler, not a drawing of this part, and the printed body differs in form (rib gussets, separate machined shank). Socket, bore and wall are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `ran-armidale-hmas-broome-camlock-fitting.step` and `ran-armidale-hmas-broome-camlock-fitting.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Camlock fitting (RAN Armidale-class patrol boat)](https://www.spee3d.com/case_study/camlock-fitting/) (SPEE3D, 2021) | copyrighted, cited only | 50 mm Type C camlock, 6061 aluminum, cold spray, 660 g, installed on a pump of the patrol boat; photos of the part held, on hoses and installed |
| S2 | [Cam & groove couplings and accessories, Dixon Type C couplers, 3576T6 aluminum dimensions (catalog page 10)](https://global-uploads.webflow.com/5e0625ffed2a278ec0661d3c/5e8f71b85d76ac5adc7ea4c1_Cam%20&%20Groove%20Couplings%20and%20Accessories.pdf) (Dixon Valve, 2020) | copyrighted, cited only | 2 in Type C female coupler x hose shank, aluminum: overall length 5-19/32 in (142.1 mm), coupler length 2-7/32 in (56.4 mm), across closed cam arms 3-15/16 in (100.0 mm), across open cam arms 8-1/32 in (204 mm), hose shank OD 2-1/16 in (52.4 mm) |
| S3 | [Photo 'holding-camlock.jpg' on the SPEE3D case-study page (1280 x 947 px)](https://www.spee3d.com/wp-content/uploads/2024/03/holding-camlock.jpg) (SPEE3D, 2021) | copyrighted, cited only | the printed fitting held in a hand: gray cold-sprayed body with two pinned ears and rib gussets, machined cone and grooved shank, brass-colored cam arms with a ring |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Photo S3 (1280 x 947 px) scaled from the 2 in hose-shank OD of S2 (52.4 mm = 292 px, 5.57 px/mm): a revolved profile of a 76 mm gray body (48.5 mm), 19 mm machined cone, 48.5 mm neck and 52.4 mm grooved shank; two pinned ears 74.5 mm between pins, four rib gussets, and two folded cam arms reaching 100 mm across (S2 and photo agree).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `nominal` | 50 mm | S1: 50 mm Type C camlock (hose and bore size, 2 inch) | stated |
| `shank_od` | 52.4 mm | S2: 2 in Type C hose shank OD 2-1/16 in = 52.4 mm; in S3 the lower shank spans 292 px (x 598 to 890) so the scale is 5.57 px/mm | +-1 mm |
| `arms_across` | 100 mm | S2: 3-15/16 in across the closed cam arms; cross-check in S3: arm outer edges 560 px (x 440 to 1000) / 5.57 = 100.5 mm | +-3 mm |
| `body_od` | 76 mm | S3, scaled: body 420 px wide at the cone junction / 5.57 px/mm | +-4 mm |
| `body_len` | 48.5 mm | S3, scaled: gray body from the mouth (y 65) to the cone (y 335) = 270 px / 5.57 | +-3 mm |
| `cone_len` | 19 mm | S3, scaled: machined cone from y 335 to 440 = 105 px / 5.57 | +-2 mm |
| `neck_od` | 48.5 mm | S3, scaled: narrower upper shank 270 px (x 600 to 870) / 5.57 | +-2 mm |
| `neck_len` | 20 mm | S3, scaled: narrow upper shank from y 440 to 560 = 120 px / 5.57 | +-3 mm |
| `shank_len` | 63.5 mm | S3, scaled: wider lower shank from y 560 to 905 = 345 px / 5.57 (overall length then 151 mm against S2's 142.1 mm, 6 % more: the photo is slightly tilted) | +-6 mm |
| `shank_id` | 45 mm | est.: through bore of the shank (a little under 50 mm; not visible) | +-4 mm |
| `mouth_id` | 63 mm | est.: socket that takes the 2 inch male adapter's nose (about 60 mm) | +-5 mm |
| `mouth_depth` | 32 mm | est.: socket depth to the gasket seat | +-5 mm |
| `ear_span` | 94 mm | S3, scaled: ear tips about 94 mm apart (outer corners x 460 and 985 / 5.57) | +-5 mm |
| `pin_span` | 74.5 mm | S3, scaled: the two pins 415 px apart (x 510 and 925) / 5.57 | +-3 mm |
| `pin_x` | 30 mm | S3, scaled: pin axis (y 232) 167 px below the mouth rim / 5.57 | +-3 mm |
| `ear_len` | 34 mm | S3, scaled: ear height along the axis, 190 px / 5.57 | +-4 mm |
| `ear_t` | 16 mm | est.: ear thickness | +-4 mm |
| `n_grooves` | 4 count | S3: four circumferential grooves on the wide shank (about two more on the neck) | +-1 |
| `arm_w` | 12 mm | S3, scaled: brass cam arm 65 px wide / 5.57 | +-3 mm |
| `arm_t` | 5 mm | est.: cam arm thickness | +-2 mm |
| `arm_len` | 58 mm | S3, scaled: arm from pin to its eye, 320 px / 5.57 | +-6 mm |

## What the evidence pins down

- a 50 mm Type C camlock: a female cam-and-groove coupler with a hose shank (S1)
- 6061 aluminum, cold spray, 660 g (S1)
- installed on a pump of an Armidale-class patrol boat (S1)

## Still guessed

- socket, gasket groove and bore (interior)
- rib and ear details
- arm shape
- **Plausible, not from evidence:** socket and bore diameters and depths (not visible)
- **Plausible, not from evidence:** arm shape beyond its outline (the brass-colored arms are standard parts, not printed)
- **Plausible, not from evidence:** rib gusset count and size

## Model and FT-1

- Bounding box 151.0 × 76.0 × 95.0 mm, volume 181.6 cm³ (490.2 g in Al 6061 by handbook density; 484.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.197x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.145 (up axis y, height 75.98 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.197 (up axis y, height 75.98 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.126 (up axis y, height 75.98 mm)
- Fine features: smallest channel/hole 0.632 mm at 0.197 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 11 mm slice through the axis (151 x 76 mm) exceeds T3's 112 x 51 mm; the body and cone (68 x 76 mm) slice fits

## Printing it on FT-1

About 151 x 76 x 95 mm: over T3's 11 mm height and long for D40 (39.8 x 15 mm). The whole fitting fits D40 at about 0.2x. A cold-spray part is dense metal with machined faces; LPBF would replace the machined barbs and groove.

## Notes

Mass: see part.yaml against the stated 660 g (the model includes the arms, which are brass-colored in the photo, as 6061); sizes are not tuned to the mass. Overall length 151 mm in the photo against 142 mm in the Dixon table for the standard coupler.
