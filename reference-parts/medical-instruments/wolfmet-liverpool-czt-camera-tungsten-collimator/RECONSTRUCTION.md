# SLM tungsten parallel-hole collimator for a CZT camera (585 round 0.6 mm holes; Wolfmet / Liverpool DEPICT): reconstruction

The collimator in front of a pixelated CZT detector in a gamma imager for dosimetry after radioiodine therapy: the tungsten septa pass only photons traveling along a hole, so each detector pixel sees a small patch of the patient. Tungsten stops the high-energy I-131 photons that lead collimators cannot.

Catalog row `wolfmet-liverpool-czt-camera-tungsten-collimator` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material W. **Fidelity D**: the one stated dimension is the 0.6 mm hole size (S1). The septum, hole length, active area, rim and hole layout are estimated; the JINST paper was not reachable in full text.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`wolfmet-liverpool-czt-camera-tungsten-collimator.step`](wolfmet-liverpool-czt-camera-tungsten-collimator.step), [`wolfmet-liverpool-czt-camera-tungsten-collimator.stl`](wolfmet-liverpool-czt-camera-tungsten-collimator.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Development of tungsten collimators may advance medical imaging](https://www.itnonline.com/article/development-tungsten-collimators-may-advance-medical-imaging) (Imaging Technology News, 2019-09-04) | copyrighted, cited only | text: parallel-hole collimator for a CZT detector 'with an active area comprising an array of 0.6 mm holes'; Wolfmet SLM, alloy 90-97 % tungsten; for the DEPICT molecular-radiotherapy dosimetry imager. Photo (not copied) shows a small square block |
| S2 | [Characterisation of a CZT detector for dosimetry of molecular radiotherapy (JINST 12 P03001)](https://doi.org/10.1088/1748-0221/12/03/P03001) (University of Liverpool, 2017-03-01) | copyrighted, cited only | context: the CZT detector the collimator serves (abstract only; not read in full) |
| S3 | [21 CFR 892.1100 Scintillation (gamma) camera](https://www.ecfr.gov/current/title-21/section-892.1100) (eCFR / US FDA, 2025) | US-gov public domain | classification (Class I) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states only the 0.6 mm holes in an array over the detector's active area.
2. A 20 x 20 mm active area, 0.3 mm septa (hexagonal pitch 0.9 mm), 20 mm length and a 3 mm rim are estimated.
3. The block is drawn hole for hole: round through-holes on a hexagonal lattice in a 26 x 26 x 20 mm block.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `hole_d` | 0.6 mm | S1 text (stated): array of 0.6 mm holes | +-0.05 mm |
| `septum` | 0.3 mm | est.: a septum about half the hole size, as in the Wolfmet / ICR SLM collimator (0.2 mm on 1.3 mm holes) and enough to stop I-131 and Tc-99m photons at oblique angles | +-0.1 mm |
| `thickness` | 20 mm | est.: hole length-to-diameter of about 30 for a high-resolution collimator | +-40 % |
| `active` | 20 mm | est.: active area of a small pixelated CZT detector (20 x 20 mm class) | +-30 % |
| `rim` | 3 mm | est.: solid rim around the hole field | +-2 mm |

## What the evidence pins down

- round 0.6 mm parallel holes in an SLM tungsten-alloy block for a CZT detector (S1)

## Still guessed

- septum, length and outer size
- hole pattern and count
- mounting features
- alloy grade (90-97 % W)
- **Plausible, not from evidence:** a hexagonal hole array (S1 says an array)
- **Plausible, not from evidence:** the 0.3 mm septum
- **Plausible, not from evidence:** 20 mm length
- **Plausible, not from evidence:** square 20 mm active area, 26 mm block
- **Plausible, not from evidence:** no mounting holes or chamfers

## Model and FT-1

- Bounding box 26.0 × 26.0 × 20.0 mm, volume 10.2 cm³ (197.1 g in W by handbook density; 27.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.75x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.55 (up axis z, height 20.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.75 (up axis z, height 20.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.577 (up axis x, height 26.0 mm)
- Fine features: smallest wall 0.3 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest wall 0.225 mm at 0.75 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.6 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.45 mm at 0.75 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the full 26 x 26 mm footprint at 11 mm height on the T3 plate

## Printing it on FT-1

At 26 x 26 mm the block's 36.8 mm diagonal just exceeds the D40 plate's 35.8 mm circle, so print it on the T3
plate at 11 mm tall (holes vertical), or trim it to 24 x 24 mm for the D40 plate. The 0.6 mm holes are below FT-1's
0.8 mm 'near the limit' hole line (and above its 0.4 mm floor): expect partly closed holes. Tungsten is the real alloy; 316L is a stand-in.
