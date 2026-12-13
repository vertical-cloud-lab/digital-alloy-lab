# PolarCube 118.75 GHz corrugated feed horn with bent WR-8 transition: reconstruction

Feed of the 118.75 GHz oxygen-line temperature-sounding radiometer on a 3U CubeSat (PolarCube); illuminates an 8 cm offset scanning reflector. Printed in AlSi10Mg, then measured at NIST's robotic antenna range.

Catalog row `polarcube-corrugated-feed-horn-118ghz` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity C**: overall length, aperture and the 17.3 deg bend are stated (S1, S2); WR-8 section and flange are standards (assumed); corrugation depth, pitch and count are quarter-wave design rules, not the paper's optimized values (D).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`polarcube-corrugated-feed-horn-118ghz.step`](polarcube-corrugated-feed-horn-118ghz.step), [`polarcube-corrugated-feed-horn-118ghz.stl`](polarcube-corrugated-feed-horn-118ghz.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Prelaunch Performance of the 118.75 GHz PolarCube 3U Temperature Sounding Radiometer (URSI GASS 2017)](https://www.ursi.org/proceedings/procGA17/papers/Paper_F26-3(2512).pdf) (University of Colorado Boulder, 2017) | copyrighted, cited only (no images used) | horn length about 32 mm, aperture 5.5 wavelengths, 17.3 deg bent transition, 110-127 GHz, 3D printed aluminum |
| S2 | [An All-Metal, 3-D-Printed CubeSat Feed Horn: assessment at 118.7503 GHz on a robotic antenna range](https://www.nist.gov/publications/assessment-3d-printed-aluminum-corrugated-feed-horn-1187503-ghz) (NIST (IEEE Antennas & Propagation Magazine), 2017-04) | NIST page; full text not retrievable here (cited only) | AlSi10Mg powder-bed fusion; measured aperture diameter 13.98 mm and gain 20.32 dB (via search summary of the paper) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Stated: length about 32 mm, aperture 5.5 lambda (13.9 mm; measured 13.98 mm), 17.3 deg bent rectangular-to-circular
   transition, 110-127 GHz, AlSi10Mg by powder-bed fusion (S1, S2).
2. Waveguide: WR-8 inner size 2.032 x 1.016 mm (standard); flange assumed UG-387/U-style, 19.05 mm round.
3. Corrugations: quarter-wave slots. Depth tapers from lambda/2 = 1.26 mm at the throat to lambda/4 = 0.63 mm
   at the aperture; slot 0.5 mm wide, tooth 0.3 mm, pitch 0.8 mm; 29 slots on a straight cone from a 3.0 mm throat
   to the 13.98 mm aperture. None of this is the paper's optimized geometry.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wavelength` | 2.52456 mm | derived: c / 118.7503 GHz — free-space | exact |
| `horn_length_total` | 32 mm | S1 (stated, 'about 32 mm') | +-1 |
| `aperture_dia` | 13.98 mm | S2 (measured 13.98 mm; S1 gives 5.5 lambda = 13.9 mm) | +-0.1 |
| `throat_dia` | 3 mm | est.: circular guide above TE11 cutoff (about 59 GHz-mm / r) with margin | +-0.5 |
| `wr8_a` | 2.032 mm | WR-8 inner width (standard, 0.080 in) | +-0.01 |
| `wr8_b` | 1.016 mm | WR-8 inner height (standard, 0.040 in) | +-0.01 |
| `bend_angle` | 17.3 deg | S1 (stated, bent rectangular-to-circular transition) | +-0.5 |
| `slot_depth_aperture` | 0.631139 mm | quarter-wave design rule at the aperture end — plausible: the paper's HFSS-optimized depths are not retrievable | +-0.1 |
| `slot_depth_throat` | 1.26228 mm | half-wave rule at the throat end (mode converter), plausible | +-0.2 |
| `pitch` | 0.8 mm | plausible, about lambda/3 | +-0.15 |
| `slot_width` | 0.5 mm | plausible, tooth 0.30 mm | +-0.1 |
| `outer_skin` | 0.9 mm | est.: wall behind the slot bottoms | +-0.3 |
| `body_len` | 6 mm | est.: block carrying the transition | +-3 |
| `flange_dia` | 19.05 mm | assumed UG-387/U-style round flange (0.75 in), 4 holes | assumed |
| `flange_thk` | 2.5 mm | assumed | +-0.5 |

## What the evidence pins down

- wavelength 2.525 mm at 118.7503 GHz; aperture 13.98 mm = 5.54 lambda (stated 5.5)
- overall length about 32 mm; 17.3 deg bend; WR-8 input is 2.032 x 1.016 mm

## Still guessed

- actual slot depths and pitch (HFSS-optimized in the paper), throat diameter, outer envelope
- which WR-8 flange the real part has
- **Plausible, not from evidence:** 29 corrugation slots, depth tapering from lambda/2 (throat) to lambda/4 (aperture), 0.5 mm wide on a 0.8 mm pitch
- **Plausible, not from evidence:** the transition from WR-8 to the circular throat (a straight tilted stub and a circular bore, not a smooth taper)
- **Plausible, not from evidence:** the outer body shape and the UG-387-style flange (the real horn's mounting is not shown in what was retrieved)

## Model and FT-1

- Bounding box 19.1 × 18.9 × 35.3 mm, volume 2.3 cm³ (6.2 g in AlSi10Mg by handbook density; 6.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.793x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.581 (up axis y, height 18.93 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.793 (up axis y, height 18.93 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.551 (up axis y, height 18.93 mm)
- Fine features: smallest wall 0.3 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest wall 0.238 mm at 0.793 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the aperture-end 14 mm of the cone (the finest, quarter-wave corrugations) at full size standing on the Ø25 sleeve

## Printing it on FT-1

The horn is about 19 mm across the flange and 35 mm long including the flange stub (32 mm horn and body), longer than the 15 mm builds of the D40 and D25 beds, so
FT-1 can print it only lying down on the T3 plate (11 mm builds: it fits flat at full size) or at a smaller scale.
At 118.75 GHz the corrugations sit right at FT-1's resolution: 0.3 mm teeth and 0.5 mm slots against a 76 um spot
and 30 um layers, and the WR-8 guide (2.03 x 1.02 mm) is a channel FT-1 can only just clear of powder. Lying down,
the slots face sideways and the cone's inner surface is built on overhangs, which will roughen it far beyond the
~1-2 um the RF design wants. Use as a test for corrugation resolution and surface finish, not as RF hardware; a
scaled-up copy (design frequency divided by the scale) would be an RF-testable stand-in, e.g. a horn for 24 GHz at
5x.

## Notes

Images from the papers are copyrighted and are not included.
