# COMAC C919 central wing spar flange (3.07 m titanium spar cap, laser additive manufacturing, NPU/BLT, 2012): reconstruction

A flange (cap, or chord) of a spar in the C919's center wing box, the structure that carries wing bending through the fuselage; its cross-shaped section joins a plate to the spar web and adjoining structure. It was printed in titanium by Northwestern Polytechnical University's laser solid forming team and BLT, the company spun out for the job, because no domestic forging of that size was available; it passed COMAC's tests in 2012 and flew on the first design-verification aircraft in 2013 (S1).

Catalog row `comac-c919-ti-central-wing-spar-flange` in [`../catalog.md`](../catalog.md). Process DED-powder (laser solid forming), material Ti-6Al-4V. **Fidelity C**: the cross-section (a plate crossed by four legs at two junctions) is measured from one layer's scan path in NPU's own paper on the C919 center-wing chords (S4 Fig. 2) and scaled from the 430 mm overall width stated there; the stepped base is scaled from S4's photo of the printed chord (Fig. 6); the length (3,070 mm) and mass (196 kg) are stated in S1. Leg and plate thicknesses are read from the figure (+-25 %), and the model's mass (145 kg) misses S1's 196 kg by about a quarter, so S1's part may carry thicker legs than the S4 chord drawn here (S4's 2.9 m blank was ~100 kg).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`comac-c919-ti-central-wing-spar-flange.step`](comac-c919-ti-central-wing-spar-flange.step), [`comac-c919-ti-central-wing-spar-flange.stl`](comac-c919-ti-central-wing-spar-flange.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D printing a 3.07 m C919 central wing spar flange (in Chinese)](https://m.huanqiu.com/article/9CaKrnKhf7P) (Huanqiu (Global Times Chinese edition), 2019-01-21) | copyrighted, cited only | length 3.07 m, mass 196 kg, titanium alloy, printed 22 January 2012, COMAC tests 2012, verification aircraft 2013; its photo shows the part standing upright in BLT's showroom beside a person |
| S2 | [Going large on 3D printed aerospace parts](https://3dprintingindustry.com/news/going-large-on-3d-printed-aerospace-parts-4791/) (3D Printing Industry, 2013-01-24) | copyrighted, cited only | about 3 m titanium central wing spar from NPU's in-house laser additive manufacturing systems |
| S3 | [Printed Airplane Parts](https://avweb.com/news/printed-airplane-parts/) (AVweb, 2013) | copyrighted, cited only | reports 5 m (conflicts with S1 and S2; not used) |
| S4 | [Scanning path optimization of laser solid forming based on style (in Chinese), Laser & Optoelectronics Progress 50(3): 031405, doi:10.3788/LOP50.031405](http://www.researching.cn/ArticlePdf/m00002/2013/50/3/031405.pdf) (Northwestern Polytechnical University, State Key Laboratory of Solidification Processing, 2013-02-27) | copyrighted, cited only | the C919 center-wing upper and lower chords: Fig. 1 part model (a long plate with ribs, curved along its height), Fig. 2 one layer's scan path (the cross-section drawn here), Fig. 6 the printed chord standing upright (stepped wider base); text: built upright on NPU's LSF-V machine (1500 x 1500 x 3000 mm, Rofin 8000 CO2 laser, Fagor 8070 CNC), 1 mm layers (~3000), part size 430 x 250 x 2900 mm, blank ~100 kg |
| S5 | [BLT: from making aircraft parts to 3D printing (in Chinese; from China Industry & Commerce Times)](https://finance.sina.cn/2022-09-21/detail-imqqsmrn9872452.d.html) (Sina Finance, 2022-09-21) | copyrighted, cited only | a cross-shaped central wing flange about 3 m tall stands in BLT's showroom (the section is a cross) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Length 3,070 mm and mass 196 kg are stated in S1 (S2 rounds the length to 3 m; S3's 5 m is treated as an error).
2. S4, NPU's 2013 paper on scan paths for the C919 center-wing upper and lower chords, gives the part size
   (430 x 250 x 2900 mm, blank about 100 kg) and shows one layer's scan path (Fig. 2): a plate crossed at two
   junctions, each with a perpendicular leg on one face and a leg leaning about 12 deg on the other. The figure
   (1913 px) was measured by pixel: the plate is 1832 px long, so 430 mm sets 0.235 mm/px, used in both directions.
   That gives a 10.6 mm plate, 18.8 mm legs, a 164 mm and a 64 mm perpendicular leg, and 133 mm and 61 mm inclined
   legs. At that scale the layer spans 297 mm across the legs where S4's text says 250 mm; the 430 mm width was
   kept as the more reliable number.
3. S4 Fig. 6 (the printed chord standing upright) shows the plate widening in two steps near the base: the
   silhouette is 230 px wide above a step at 0.33 of the length, 361 px between the steps and 408 px below one at
   0.076 of the length. Scaled to the 430 mm base: 242, 380 and 430 mm, with 45 deg transitions.
4. Mass check: the model weighs about 145 kg in Ti-6Al-4V (4.43 g/cm3), 26 % under S1's 196 kg; cut to S4's
   2.9 m it would weigh about 137 kg, 37 % over S4's 100 kg blank. The thicknesses read from the figure are the weak link; S1's part may be a
   heavier sibling chord. The model keeps the figure's proportions rather than forcing the mass.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 3070 mm | S1 (stated, 3.07 m) — S4's sibling chord is 2900 mm; S2 rounds to 3 m | +-5 mm (rounded to 10 mm in S1) |
| `mass` | 196 kg | S1 (stated) | +-0.5 kg |
| `width` | 430 mm | S4 text (stated part size 430 x 250 x 2900 mm); the plate in S4 Fig. 2 (1832 px) — sets the figure scale, 0.235 mm/px, uniform in both directions | +-10 mm |
| `plate_t` | 10.6 mm | S4 Fig. 2, 45 px (outer scan contour) — the horizontal plate of the section: skin or fitting flange (est. role) | +-25 % |
| `leg_w` | 18.8 mm | S4 Fig. 2, 80 px across each leg | +-25 % |
| `r_junction` | 37.1 mm | S4 Fig. 2, right junction 158 px right of the plate center | +-5 mm |
| `l_junction` | -45.7 mm | S4 Fig. 2, left junction 195 px left of the plate center | +-5 mm |
| `r_down` | 163.8 mm | S4 Fig. 2, right perpendicular leg 698 px below the plate center — the long leg (spar web attachment, est. role) | +-10 % |
| `r_up` | 133.3 mm | S4 Fig. 2, right inclined leg 568 px above the plate center | +-10 % |
| `l_down` | 64.3 mm | S4 Fig. 2, left perpendicular leg 274 px below the plate center | +-10 % |
| `l_up` | 61 mm | S4 Fig. 2, left inclined leg 260 px above the plate center | +-10 % |
| `lean` | 0.21 mm/mm | S4 Fig. 2, both inclined legs lean 0.21 px sideways per px up (about 12 deg) | +-0.02 |
| `w_mid` | 380 mm | S4 Fig. 6, the silhouette narrows from 408 to 361 px at the lower step, scaled to the 430 mm base | +-30 mm |
| `w_top` | 242 mm | S4 Fig. 6, 230 px above the upper step, scaled to the 430 mm base | +-30 mm |
| `z_step1` | 233 mm | S4 Fig. 6, lower step 220 of 2890 px up from the base (0.076 L) | +-50 mm |
| `z_step2` | 1013 mm | S4 Fig. 6, upper step 950 of 2890 px up from the base (0.33 L) | +-80 mm |
| `model_mass` | 144.8 kg | model volume x 4.43 g/cm3 (Ti-6Al-4V) — -26 % vs S1's 196 kg; S4's 2.9 m sibling blank is ~100 kg | +-35 % (leg thickness) |

## What the evidence pins down

- the section topology: a 430 mm plate crossed at two junctions by a perpendicular leg on one face and a leg leaning about 12 deg on the other (S4 Fig. 2; S5 calls it cross-shaped)
- relative leg lengths and positions (S4 Fig. 2, +-10 %)
- a stepped base: the plate widens near the bottom end in two steps (S4 Fig. 6)
- build orientation: upright along the length, chosen by NPU for least distortion and thermal stress (S4), on a dedicated LSF machine with a 3,000 mm build height

## Still guessed

- leg and plate thicknesses (the figure's scan contours, +-25 %) and so the mass
- whether S1's 3.07 m, 196 kg part has the same section as S4's 2.9 m chord (it is from the same program, team and year; S4's text says 250 mm across the legs where its Fig. 2 layer spans 297 mm at the 430 mm scale)
- the curvature along the length and the end shapes
- machining stock: the drawn section is the as-deposited blank
- **Plausible, not from evidence:** constant section above and below the steps: S4 says the chord's curvature changes along its height (a spatially bent plate) and the legs' lengths vary; the model is straight
- **Plausible, not from evidence:** the end cuts (S4 Fig. 1 shows a V-shaped top end; drawn square)
- **Plausible, not from evidence:** Ti-6Al-4V: S1 and S4 say titanium alloy only (NPU's LSF work of the period is TC4)

## Model and FT-1

- Bounding box 3070.0 × 297.1 × 430.0 mm, volume 32693.2 cm³ (144831.0 g in Ti-6Al-4V by handbook density; 87290.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0357x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0357 (up axis y, height 297.1 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0116 (up axis z, height 430.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0067 (up axis z, height 430.0 mm)
- Fine features: smallest wall 0.378 mm at 0.0357 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 0.25x slice of the cross section (108 x 74 mm footprint at 0.25x, 11 mm thick) on the T3 plate, or a full-size 40 x 11 mm piece of one leg-to-plate junction

## Printing it on FT-1

At 3.07 m the part is about 28x longer than the T3 plate, so only a scale model or a slice fits. A 0.25x slice of
the cross section (about 108 x 74 mm, 11 mm tall) lies flat on the T3 plate and shows the plate and its four legs;
the inclined legs build at 12 deg from vertical when the chord stands upright as NPU built it. The real part is
laser-DED titanium with 1 mm layers, so an AlSi10Mg print is a shape check only.
