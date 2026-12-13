# Perseverance PIXL printed titanium shell (two halves), mounting frame and two struts (JPL, Carpenter Additive): reconstruction

Housing and mounting structure of PIXL, the X-ray fluorescence spectrometer on the turret of Perseverance's robotic arm, which maps rock chemistry at sub-millimeter scale. JPL designed the shell, frame and struts hollow and extremely thin for mass; printed in titanium by Carpenter Additive they weigh 3-4x less than conventional parts; on Mars since February 2021 (S1).

Catalog row `perseverance-pixl-titanium-shell-frame-struts` in [`../catalog.md`](../catalog.md). Process LPBF (Carpenter Additive), material Ti-6Al-4V. **Fidelity D**: the shell's front outline, aperture ring and bosses are scaled from a JPL photo using the optical breadboard's hole grid (+-15 %), but its depth, wall and the frame and struts have no evidence; drawn as an envelope with plausible parts.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`perseverance-pixl-titanium-shell-frame-struts.step`](perseverance-pixl-titanium-shell-frame-struts.step), [`perseverance-pixl-titanium-shell-frame-struts.stl`](perseverance-pixl-titanium-shell-frame-struts.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NASA's Perseverance Rover Bringing 3D-Printed Metal Parts to Mars](https://www.jpl.nasa.gov/news/nasas-perseverance-rover-bringing-3d-printed-metal-parts-to-mars/) (NASA JPL, 2020-10) | Caltech/JPL web text (cited only) | five of the rover's 11 printed parts are in PIXL: a two-piece titanium shell, a mounting frame and two support struts, designed hollow and extremely thin; printed by Carpenter Additive; 3-4x less mass than conventional; PIXL is lunchbox-size, in the 40 kg turret on the 2 m arm |
| S3 | [PIXL sensor head with the 3D-printed titanium shell; inset: front half of the shell](https://d2pn8kiwq2w21t.cloudfront.net/original_images/imagesmars2020202010172-PIXL-3D-print-front-cover-16.jpg) (NASA/JPL-Caltech, 2020-10) | NASA/JPL-Caltech image (cited only) | front face outline, aperture ring, upper boss, flange screws and hexapod legs; scale from the optical breadboard's hole grid (taken as 25 mm) just below the shell |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S3 (JPL photo) shows the sensor head face-on on an optical breadboard. The holes just below the shell are
   70 px apart in the 1600 px image; taken as a 25 mm grid this gives 0.357 mm/px (+-15 %, the holes and the
   shell face are not quite at the same depth).
2. Read off S3: face 745 x 712 px, corner radius, the lamp ring (256 px) and window (80 px) of the X-ray aperture,
   and the round boss above it.
3. Depth, wall, split line, frame and struts are estimates or plausible shapes only.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `face_w` | 266.071 mm | S3, front face 745 px wide | +-15 % |
| `face_h` | 254.286 mm | S3, front face 712 px tall | +-15 % |
| `depth` | 130 mm | est.: 'lunchbox-size' (S1); the inset's front half is a shallow dish about 0.15 x its width | +-30 mm |
| `front_depth` | 40 mm | S3 inset, front half about 0.15 x its width deep (est.) | +-10 mm |
| `corner_r` | 21.1429 mm | S3, corner radius about 37 px in the 1000 px preview | +-25 % |
| `wall` | 1 mm | plausible: S1 says 'hollow and extremely thin'; thickness not published | unknown |
| `flange_w` | 8 mm | S3 inset, a flange lip with screw holes round the split line (est.) | +-3 mm |
| `aperture_ring_od` | 91.4286 mm | S3, ring of lamps round the X-ray aperture, 256 px | +-15 % |
| `aperture_dia` | 28.5714 mm | S3, central window about 80 px | +-20 % |
| `upper_boss_dia` | 42.8571 mm | S3, round boss above the aperture, 120 px | +-20 % |
| `strut_dia` | 25 mm | plausible, not published | unknown |
| `strut_len` | 120 mm | plausible, not published | unknown |

## What the evidence pins down

- the parts: a two-piece hollow, very thin titanium shell, a mounting frame and two support struts (S1)
- front face about 266 x 254 mm with a lamp ring round the X-ray aperture and a round boss above it (S3, +-15 %)

## Still guessed

- depth, wall and internal ribs of the shell
- frame and strut geometry
- the absolute scale (hinges on the breadboard's 25 mm pitch and the shell sitting at the same depth as those holes)
- **Plausible, not from evidence:** shell depth (130 mm) and the split position (40 mm front half)
- **Plausible, not from evidence:** a uniform 1.0 mm wall
- **Plausible, not from evidence:** the mounting frame (rectangular ring) and two tubular struts: S1 names them but no picture shows them
- **Plausible, not from evidence:** Ti-6Al-4V (S1 says titanium)

## Model and FT-1

- Bounding box 282.2 × 262.1 × 270.4 mm, volume 410.9 cm³ (1820.2 g in Ti-6Al-4V by handbook density; 1097.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0573x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.042 (up axis y, height 262.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0573 (up axis y, height 262.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0568 (up axis y, height 262.0 mm)
- Fine features: smallest wall 0.0573 mm at 0.0573 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.183 mm at 0.0573 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 11 mm-tall corner of the shell (1 mm wall, flange lip with screw holes), about 100 x 45 mm, on the T3 plate

## Printing it on FT-1

The shell is about 270 x 260 x 260 mm with the struts, far beyond FT-1. A full-size corner coupon of the thin
shell wall with its flange lip and screw holes (11 mm tall) fits the T3 plate and tests the feature JPL relied on:
very thin, hollow titanium walls. Titanium is not an FT-1 alloy yet; 316L stands in.
