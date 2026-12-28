# Business-jet nose landing gear main fitting (Safran Landing Systems / SLM Solutions, LPBF titanium, 455 x 295 x 805 mm): reconstruction

Main structural fitting of a business jet's nose landing gear: it holds the shock strut, carries wheel loads into the airframe through the yoke's pivot points and retracts after takeoff. Safran Landing Systems redesigned it for LPBF (15 % lighter than the forged part, patented design) and SLM Solutions printed it upright on an SLM 800 in 2021; tests were planned for 2022 (S1, S3).

Catalog row `safran-business-jet-nlg-main-fitting` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity C**: the overall size 455 x 295 x 805 mm is stated (S1, S3); the front-view layout (strut tube, collar, V-shaped yoke with a recessed web, upper tube, end boss and fork) is scaled from SLM Solutions' near-frontal photo of the printed part (S3) using the 805 mm height, and the stated 455 mm width comes out within 1 %. Depths normal to the photo (arms, web, lugs) are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`safran-business-jet-nlg-main-fitting.step`](safran-business-jet-nlg-main-fitting.step), [`safran-business-jet-nlg-main-fitting.stl`](safran-business-jet-nlg-main-fitting.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Safran 3D prints a titanium nose landing gear component for a business jet](https://www.3dnatives.com/en/safran-3d-prints-a-titanium-nose-landing-gear-component-070420216/amp/) (3Dnatives, 2021-04-07) | copyrighted, cited only | stated size 455 x 295 x 805 mm, SLM 800, titanium, 15 % lighter |
| S3 | [Tall AM build envelope cuts months of aerospace prototyping](https://mmsonline.com/articles/tall-am-build-envelope-cuts-months-of-aerospace-prototyping) (Modern Machine Shop, 2021-08-11) | copyrighted, cited only (photo credit SLM Solutions) | photo of the printed fitting standing upright in front of an SLM 800 (3395 x 2262 px, near-frontal): the front-view layout scaled here; text: 455 x 295 x 805 mm, patented design, SLM 800 500 x 280 x 850 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The size 455 x 295 x 805 mm is stated (S1, S3).
2. S3's photo (SLM Solutions) shows the printed fitting upright and nearly square to the camera. Its height, from
   the base of the strut tube to the fork tips, is 584 px in a 1200 px view, so 805 mm gives 1.38 mm/px; the yoke
   then spans 458 mm against the stated 455 mm, which checks the scale and the frontal view.
3. Read off the photo at that scale: strut tube 120 mm, collar 212 mm to 155 mm height, middle tube 105 mm, yoke
   vertex at 303 mm, arm tips at 640 mm, upper tube 94 mm to 744 mm, the fork's two 21 mm prongs 31 mm apart.
4. The yoke arms are drawn 80 mm deep with a 14 mm recessed web between them, and the collar lugs as blocks that
   reach the stated 295 mm depth; these depths are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `height` | 805 mm | S1, S3 (stated); 584 px in S3's photo, base to fork tips — sets the photo scale, 1.38 mm/px in the 1200 px view | +-1 mm |
| `width` | 455 mm | S1, S3 (stated); 458 mm scaled from the photo | +-1 mm |
| `depth` | 295 mm | S1, S3 (stated) — reached by the collar lugs (est.) | +-1 mm |
| `tube_od` | 120 mm | S3 photo, lower strut tube 140 px | +-8 mm |
| `tube_top` | 115.3 mm | S3 photo, collar starts 135 px above the base | +-10 mm |
| `collar_od` | 212 mm | S3 photo, collar flange 248 px across | +-12 mm |
| `collar_top` | 179.3 mm | S3 photo, collar top | +-10 mm |
| `mid_od` | 105 mm | S3 photo, tube between the collar and the yoke 120-125 px | +-8 mm |
| `v_bottom` | 303.2 mm | S3 photo, yoke vertex | +-10 mm |
| `v_top` | 640.5 mm | S3 photo, top corners of the yoke arms | +-10 mm |
| `v_left` | -227.2 mm | S3 photo, left arm tip | +-8 mm |
| `v_right` | 230.6 mm | S3 photo, right arm tip | +-8 mm |
| `web_top` | 606.3 mm | S3 photo, top edge of the web at the center | +-10 mm |
| `arm_w` | 45 mm | S3 photo, arm rims about 50 px wide in the plane of the yoke | +-10 mm |
| `upper_od` | 94 mm | S3 photo, upper tube 110 px | +-8 mm |
| `upper_top` | 743 mm | S3 photo, top of the crowned upper tube | +-10 mm |
| `fork_gap` | 31 mm | S3 photo, gap between the two prongs 36 px | +-6 mm |
| `prong_t` | 21 mm | S3 photo, each prong 25 px wide | +-5 mm |
| `prong_x` | 176.8 mm | S3 photo, fork center line | +-8 mm |
| `boss_x` | -190.4 mm | S3 photo, left end boss | +-8 mm |
| `boss_z` | 623.4 mm | S3 photo, left end boss | +-8 mm |
| `boss_d` | 40 mm | S3 photo, left end boss about 47 px | +-8 mm |
| `arm_depth` | 80 mm | est.: plausible, no published value (depth of the yoke arms normal to the photo) | +-25 mm |
| `web_t` | 14 mm | est.: plausible, no published value (recessed web between the arms) | +-6 mm |
| `tube_wall` | 14 mm | est.: plausible, no published value (wall of the middle and upper tubes; the strut bore is 77 mm) | +-6 mm |
| `pin_d` | 20 mm | est.: plausible, no published value (fork and boss pin holes) | +-6 mm |

## What the evidence pins down

- overall size 455 x 295 x 805 mm (stated)
- layout in the front view: a 120 mm strut tube with a 212 mm collar at the bottom, a V-shaped yoke from about 300 to 640 mm height spanning the full width, an upper tube to about 740 mm, a boss on the left arm and a two-prong fork on the right reaching the top (S3, +-5 %)

## Still guessed

- all depths normal to the photo
- wall thicknesses and bores
- the fittings on the collar and the yoke's lower edges
- pin sizes
- **Plausible, not from evidence:** depth of the yoke arms (80 mm) and the web (14 mm): the photo is a front view
- **Plausible, not from evidence:** the collar's front and back lugs, drawn as blocks that reach the stated 295 mm depth
- **Plausible, not from evidence:** tube bores and walls; the crown at the top of the upper tube and the small lugs on the yoke's lower edges are not drawn
- **Plausible, not from evidence:** Ti-6Al-4V: the sources say titanium alloy

## Model and FT-1

- Bounding box 457.8 × 295.0 × 805.0 mm, volume 8288.1 cm³ (36716.3 g in Ti-6Al-4V by handbook density; 22129.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0421x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0373 (up axis y, height 295.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0421 (up axis y, height 295.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0257 (up axis x, height 457.8 mm)
- Fine features: none flagged
- Full-size section that fits: the fork (two 21 mm prongs, 31 mm gap, about 160 mm tall) cut to 104 mm, lying flat on the T3 plate, or a 40 mm piece of the yoke's rim and web on the D40 plate

## Printing it on FT-1

At 805 mm tall the fitting needs about 0.06x on the T3 plate lying down, too small for its walls. Print pieces at full
size instead: the fork lying flat on the T3 plate (11 mm tall slices of the prongs), or a section through one yoke
arm with the web on the D40 plate. Titanium is not an FT-1 alloy yet; AlSi10Mg prints are shape checks only.
