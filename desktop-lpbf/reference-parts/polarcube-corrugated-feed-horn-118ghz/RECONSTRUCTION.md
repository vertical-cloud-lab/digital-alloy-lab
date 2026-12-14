# PolarCube 118.75 GHz corrugated feed horn with tilted WR-08 transition: reconstruction

Feed of the 118.75 GHz oxygen-line temperature-sounding radiometer on the 3U CubeSat PolarCube; it illuminates the spinning offset reflector (8 cm projected aperture, 38.03 dB feed-plus-reflector gain). Printed in AlSi10Mg by powder bed fusion, then measured at NIST's robotic antenna range (gain 20.32 dB +-0.5 dB).

Catalog row `polarcube-corrugated-feed-horn-118ghz` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity B**: the conical section follows S1's dimensioned drawing (13.91 mm aperture, 24.5 deg flare, 32 mm to the apex) and its stated corrugation depth (0.28 lambda) and spacing (lambda/3); the slot-to-tooth ratio, throat diameter, transition block, outer collar and flange are estimates or standards.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`polarcube-corrugated-feed-horn-118ghz.step`](polarcube-corrugated-feed-horn-118ghz.step), [`polarcube-corrugated-feed-horn-118ghz.stl`](polarcube-corrugated-feed-horn-118ghz.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [An All-Metal, 3-D-Printed CubeSat Feed Horn: an assessment of performance conducted at 118.7503 GHz using a robotic antenna range (IEEE Antennas & Propagation Magazine 59(2), April 2017, doi:10.1109/MAP.2017.2655574)](https://www.nist.gov/publications/assessment-3d-printed-aluminum-corrugated-feed-horn-1187503-ghz) (NIST and University of Colorado Boulder, 2017-04) | copyrighted (IEEE), cited only; full text read from NIST's publication link on 2026-12-13 | Fig. 2b dimensioned drawing (13.91 mm aperture, 24.5 deg cone angle, 32 mm aperture to apex), corrugation depth about 0.28 lambda and spacing about lambda/3 with a 30 deg chamfer, WR-08 feed with a 17 deg tilt, AlSi10Mg PBF built cone axis vertical with no supports, bead blast Ra 300 to 125 microinch, tapped flange holes, measured aperture 13.98 mm, gain 20.32 dB +-0.5 dB; Fig. 2a photo |
| S2 | [Prelaunch Performance of the 118.75 GHz PolarCube 3U Temperature Sounding Radiometer (URSI GASS 2017)](https://www.ursi.org/proceedings/procGA17/papers/Paper_F26-3(2512).pdf) (University of Colorado Boulder, 2017) | copyrighted, cited only (no images used) | horn length about 32 mm, aperture 5.5 wavelengths, 17.3 deg bent transition, 110-127 GHz, 3D printed aluminum |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 (the IEEE AP Magazine article, read from NIST's publication link) gives the conical section as a dimensioned
   drawing (Fig. 2b): aperture 13.91 mm, cone angle 24.5 deg, aperture to cone apex 32 mm. The three agree: a 12.25 deg
   half angle and a 6.955 mm aperture radius put the apex 32.03 mm behind the aperture.
2. Corrugations from S1's text: depth about 0.28 lambda = 0.707 mm and spacing about lambda/3 = 0.842 mm at
   118.7503 GHz; 31 slots fill the flare from a 2.2 mm throat (est.) to the aperture. The slot width (0.56 mm) is
   an estimate; S1's 30 deg chamfer for mode conversion is not modeled.
3. Feed: WR-08 (2.032 x 1.016 mm, standard) entering 17 deg off the horn axis (S1; S2 says 17.3 deg) through a short
   circular guide; UG-387 bolt circle with 4-40 tapped holes (S1 says the holes were tapped). Outer body, collar and
   flange block are estimates from S1's Fig. 2a photo.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wavelength` | 2.52456 mm | derived: c / 118.7503 GHz — free-space | exact |
| `aperture_dia` | 13.91 mm | S1 Fig. 2b (dimensioned; measured 13.98 mm after printing) | +-0.07 |
| `cone_angle` | 24.5 deg | S1 Fig. 2b (full cone angle; with the 13.91 mm aperture it puts the apex 32.0 mm behind the aperture, matching the drawing's 32 mm) | +-0.5 |
| `apex_length` | 32 mm | S1 Fig. 2b 'length (aperture-to-cone apex) L = 32 mm' (stated) | +-0.5 |
| `slot_depth` | 0.706876 mm | S1 'corrugations were optimized to a depth of ~0.28 lambda' (stated) | +-0.05 |
| `pitch` | 0.841519 mm | S1 'with a spacing of ~lambda/3' (stated) | +-0.03 |
| `slot_width` | 0.56 mm | est.: two thirds of the pitch (tooth 0.28 mm); not stated | +-0.1 |
| `throat_dia` | 2.2 mm | est.: circular guide feeding the cone, TE11 cutoff about 80 GHz, below the 110 GHz band edge (S2) | +-0.3 |
| `wr8_a` | 2.032 mm | WR-08 inner width (standard, 0.080 in; S1 names WR-08) | +-0.01 |
| `wr8_b` | 1.016 mm | WR-08 inner height (standard, 0.040 in) | +-0.01 |
| `tilt` | 17 deg | S1 'tilt angle of 17 deg' (S2 gives 17.3 deg) | +-0.5 |
| `skin` | 0.9 mm | est.: wall behind the slot bottoms | +-0.3 |
| `collar_len` | 12 mm | S1 Fig. 2a photo: the top part of the horn is a plain cylinder (scaled roughly) | +-4 |
| `transition_len` | 5 mm | est.: tilted rectangular guide between the circular throat guide and the flange | +-2 |
| `flange_w` | 19.05 mm | est.: Fig. 2a shows a small square flange block with four screws; UG-387 size (0.75 in) | +-2 |
| `flange_thk` | 3.5 mm | est. | +-1 |
| `bolt_circle` | 14.29 mm | UG-387 bolt circle (0.5625 in, standard; S1 says the screw holes were tapped) | +-0.1 |
| `tap_drill` | 2.26 mm | 4-40 UNC tap drill (standard for UG-387; assumed) | +-0.1 |

## What the evidence pins down

- wavelength 2.525 mm at 118.7503 GHz; aperture 13.91 mm design, 13.98 mm measured = 5.54 lambda; full cone angle 24.5 deg; apex 32 mm behind the aperture (computed 32.0 mm)
- 31 corrugations, 0.71 mm deep on a 0.842 mm pitch (0.28 lambda and lambda/3, S1)
- WR-08 input (2.032 x 1.016 mm) tilted 17 deg to the horn axis; built cone-axis vertical, no supports; bead blasted from Ra 7.6 um to 3.2 um (300 to 125 microinch); flange holes tapped (S1)

## Still guessed

- slot width and the chamfered mode-converter teeth
- throat diameter and the transition's real shape
- outer envelope, flange shape and the side boss seen in S1's photo
- **Plausible, not from evidence:** slot width 0.56 mm and tooth 0.28 mm (ratio not stated); the 30 deg chamfer S1 mentions for mode conversion is not modeled (rectangular slots)
- **Plausible, not from evidence:** the transition: a straight 2.2 mm circular guide, then the WR-08 guide tilted 17 deg (a mitered junction, not the real smooth transition)
- **Plausible, not from evidence:** the outer body (cone-following skin with a 12 mm plain collar) and the square UG-387-size flange

## Model and FT-1

- Bounding box 19.1 × 20.2 × 40.9 mm, volume 3.2 cm³ (8.6 g in AlSi10Mg by handbook density; 8.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.787x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.577 (up axis x, height 19.05 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.787 (up axis x, height 19.05 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.476 (up axis x, height 19.05 mm)
- Fine features: smallest wall 0.282 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest wall 0.222 mm at 0.787 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.8 mm at 0.787 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the aperture-end 14 mm of the horn (the plain collar and the last 16 corrugations) at full size, standing on the D40 plate

## Printing it on FT-1

The whole horn is about 40 mm long with a 19 mm flange, taller than FT-1's 15 mm D40 builds standing up and wider
than the 11 mm T3 builds lying down, so print the aperture end: the top 14 mm (collar plus about 16 corrugations) at
full size, standing aperture-up on the D40 plate as S1's horn was built (cone axis vertical, no supports). The
0.28 mm teeth are near FT-1's 0.2-0.4 mm wall thresholds and the 0.56 mm slots are near its 0.4-0.8 mm channel
thresholds, against a 76 um spot and 30 um layers, so this is a direct test of corrugation resolution; S1's own
print needed bead blasting to bring the surface to Ra 3.2 um. A 5x scale-up (a horn for about 24 GHz) would be an
RF-testable stand-in.

## Notes

Images from the papers are copyrighted and are not included.
