# Perseverance PIXL printed titanium shell (two halves), mounting frame and two struts (JPL, Carpenter Additive): reconstruction

Housing and mounting structure of PIXL, the X-ray fluorescence spectrometer on the turret of Perseverance's robotic arm, which maps rock chemistry at sub-millimeter scale. JPL designed the shell, frame and struts hollow and extremely thin for mass; printed in titanium by Carpenter Additive they weigh 3-4x less than conventional parts; on Mars since February 2021 (S1).

Catalog row `perseverance-pixl-titanium-shell-frame-struts` in [`../catalog.md`](../catalog.md). Process LPBF (Carpenter Additive), material Ti-6Al-4V. **Fidelity C**: stated: the sensor head's size, 8.5 x 10.5 x 9 in (S4). Scaled: the shell's front outline, X-ray aperture ring, window and upper boss, read off a JPL photo (S3) with the 9 in side as the face width (the photo's aspect ratio picks this pairing; +-5 %). Estimated: the shell's depth and split, its wall, and the mounting frame and two struts, which no public picture shows; together they fill the stated 10.5 in depth.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`perseverance-pixl-titanium-shell-frame-struts.step`](perseverance-pixl-titanium-shell-frame-struts.step), [`perseverance-pixl-titanium-shell-frame-struts.stl`](perseverance-pixl-titanium-shell-frame-struts.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NASA's Perseverance Rover Bringing 3D-Printed Metal Parts to Mars](https://www.jpl.nasa.gov/news/nasas-perseverance-rover-bringing-3d-printed-metal-parts-to-mars/) (NASA JPL, 2020-10) | Caltech/JPL web text (cited only) | five of the rover's 11 printed parts are in PIXL: a two-piece titanium shell, a mounting frame and two support struts, designed hollow and extremely thin; printed by Carpenter Additive; 3-4x less mass than conventional; PIXL is lunchbox-size, in the 40 kg turret on the 2 m arm |
| S3 | [PIXL sensor head with the 3D-printed titanium shell; inset: front half of the shell](https://d2pn8kiwq2w21t.cloudfront.net/original_images/imagesmars2020202010172-PIXL-3D-print-front-cover-16.jpg) (NASA/JPL-Caltech, 2020-10) | NASA/JPL-Caltech image (cited only) | front face outline, aperture ring, upper boss, flange screws and hexapod legs (outline and features read in px; scale from S4) |
| S4 | [Mars 2020 Perseverance science instruments: PIXL tech specs](https://science.nasa.gov/mission/mars-2020-perseverance/science-instruments/) (NASA Science, 2024) | US-gov public domain (text) | arm-mounted sensor head approximately 8.5 by 10.5 by 9 inches (21.5 by 27 by 23 cm), nearly 4.3 kg; body electronics 2.6 kg; about 25 W |
| S5 | [The PIXL instrument on the Mars 2020 Perseverance rover (Allwood et al., LPSC 52 abstract)](https://arxiv.org/abs/2103.07001) (arXiv:2103.07001, 2021) | arXiv preprint (cited only) | the sensor assembly is connected to the arm turret by six actuated struts in three pairs (hexapod) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S4 (NASA) states the arm-mounted sensor head is approximately 8.5 x 10.5 x 9 in (21.5 x 27 x 23 cm).
2. S3 (JPL photo) shows the shell face-on: 745 x 712 px in the 1600 px image (aspect 1.05). Of the stated pairs
   only 9 x 8.5 in (1.06) matches, so the face is taken as 9 in wide, giving 0.307 mm/px; the face height then
   comes out 218 mm against the stated 8.5 in (216 mm). The old scale from the optical breadboard's 25 mm hole
   grid (0.357 mm/px) was 16 % larger, as expected for holes lying farther from the camera.
3. Read off S3: corner radius, the lamp ring (256 px) and window (80 px) of the X-ray aperture, and the round boss
   above it.
4. The stated 10.5 in (267 mm) depth is filled by an estimated 140 mm shell, a 6 mm frame ring and two tubular
   struts (est.); wall, split line, frame and struts are plausible shapes only.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `face_w` | 228.6 mm | S4 (stated 9 in side of the sensor head; assigned to the face width from the S3 photo's aspect ratio) | +-5 % |
| `face_h` | 218.474 mm | S3, front face 712 px tall, scaled from S4 (S4 states 8.5 in = 216 mm for this side) | +-5 % |
| `head_depth` | 266.7 mm | S4 (stated 10.5 in sensor-head depth, taken as shell + frame + struts) | +-5 % |
| `depth` | 140 mm | est.: shell depth within the stated 267 mm head depth; the inset's front half is a shallow dish about 0.15 x its width | +-30 mm |
| `front_depth` | 35 mm | S3 inset, front half about 0.15 x its width deep (est.) | +-10 mm |
| `corner_r` | 18.1653 mm | S3, corner radius about 37 px in the 1000 px preview | +-25 % |
| `wall` | 1 mm | plausible: S1 says 'hollow and extremely thin'; thickness not published | unknown |
| `flange_w` | 7 mm | S3 inset, a flange lip with screw holes round the split line (est.) | +-3 mm |
| `aperture_ring_od` | 78.5525 mm | S3, ring of lamps round the X-ray aperture, 256 px, scaled from S4 | +-8 % |
| `aperture_dia` | 24.5477 mm | S3, central window about 80 px, scaled from S4 | +-15 % |
| `upper_boss_dia` | 36.8215 mm | S3, round boss above the aperture, 120 px, scaled from S4 | +-15 % |
| `frame_t` | 6 mm | plausible: mounting-frame ring thickness | unknown |
| `strut_dia` | 22 mm | plausible, not published | unknown |
| `strut_len` | 114.7 mm | derived: stated head depth (S4) minus shell depth, frame and the 6 mm aperture ring (est.) | +-30 mm |

## What the evidence pins down

- the parts: a two-piece hollow, very thin titanium shell, a mounting frame and two support struts (S1)
- sensor head about 8.5 x 10.5 x 9 in (21.5 x 27 x 23 cm), 4.3 kg (S4)
- front face about 229 x 218 mm with a lamp ring round the X-ray aperture and a round boss above it (S3 scaled from S4, +-5 %)
- the sensor assembly hangs from the arm turret on six actuated struts in three pairs (S5); these hexapod legs are not among the printed parts

## Still guessed

- depth, wall and internal ribs of the shell
- frame and strut geometry
- which of NASA's three sizes is which (inferred from the photo's aspect ratio)
- **Plausible, not from evidence:** shell depth (140 mm) and the split position (35 mm front half)
- **Plausible, not from evidence:** a uniform 1.0 mm wall
- **Plausible, not from evidence:** the mounting frame (rectangular ring) and two tubular struts: S1 names them but no picture shows them
- **Plausible, not from evidence:** Ti-6Al-4V (S1 says titanium)

## Model and FT-1

- Bounding box 228.6 × 266.7 × 218.5 mm, volume 311.6 cm³ (1380.4 g in Ti-6Al-4V by handbook density; 832.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0687x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0503 (up axis z, height 218.47 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0687 (up axis z, height 218.47 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0656 (up axis x, height 228.6 mm)
- Fine features: smallest wall 0.0687 mm at 0.0687 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.22 mm at 0.0687 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 11 mm-tall corner of the shell (1 mm wall, flange lip with screw holes), about 100 x 45 mm, on the T3 plate

## Printing it on FT-1

The shell is about 229 x 267 x 219 mm with the struts, far beyond FT-1. A full-size corner coupon of the thin
shell wall with its flange lip and screw holes (11 mm tall) fits the T3 plate and tests the feature JPL relied on:
very thin, hollow titanium walls. Titanium is not an FT-1 alloy yet; 316L stands in.
