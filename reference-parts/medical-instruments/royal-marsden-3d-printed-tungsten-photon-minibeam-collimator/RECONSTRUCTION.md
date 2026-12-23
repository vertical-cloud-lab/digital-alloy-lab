# 3D-printed tungsten photon minibeam collimator (33 slits of 0.5 mm, Royal Marsden / ICR; typical-design model): reconstruction

A spatially fractionating collimator: it cuts a clinical beam into thin parallel minibeams so the dose in the skin or normal tissue alternates between peaks and valleys, which tissue tolerates better. Printed in tungsten, it can be made quickly for a research beam line.

Catalog row `royal-marsden-3d-printed-tungsten-photon-minibeam-collimator` in [`../catalog.md`](../catalog.md). Process LPBF, material W. **Fidelity D**: S1's abstract names the device (a 3D printed tungsten minibeam collimator, PVDR design target 7-10) but gives no dimensions; the full text is paywalled. Slit width, pitch, thickness, field and frame are estimated from typical minibeam designs.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`royal-marsden-3d-printed-tungsten-photon-minibeam-collimator.step`](royal-marsden-3d-printed-tungsten-photon-minibeam-collimator.step), [`royal-marsden-3d-printed-tungsten-photon-minibeam-collimator.stl`](royal-marsden-3d-printed-tungsten-photon-minibeam-collimator.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design and characterisation of a minibeam collimator utilising Monte Carlo simulation and a clinical linear accelerator](https://doi.org/10.1088/1361-6560/ad4d52) (Carver A, Baker C, Dumbill J, Horton J, Green S (Phys Med Biol), 2024) | copyrighted, cited only | abstract only: a 3D printed tungsten minibeam collimator for peak-to-valley dose ratios of 7-10 with a 1 MV bremsstrahlung photon beam; measured on an Elekta VersaHD (6 MV unflattened) and an orthovoltage unit; design from a Monte Carlo study of slit designs. No dimensions in the abstract |
| S2 | [21 CFR 892.5710 Radiation therapy beam-shaping block](https://www.ecfr.gov/current/title-21/section-892.5710) (eCFR / US FDA, 2025) | US-gov public domain | classification (Class II) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's abstract gives the device type only.
2. A 66 x 60 x 40 mm tungsten block is drawn with 33 parallel 0.5 mm through-slits at 1.5 mm pitch inside an 8 mm solid
   frame (so the 1.0 mm lamellae stay joined), with four mounting holes. All sizes are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `slit_w` | 0.5 mm | est.: minibeam widths are 0.3-0.7 mm; 0.5 mm is typical of minibeam collimators | +-0.2 mm |
| `pitch` | 1.5 mm | est.: a center-to-center spacing of 3 slit widths is typical of minibeam designs | +-0.5 mm |
| `thickness` | 40 mm | est.: enough tungsten to attenuate a 1-6 MV beam in the valleys; a Monte Carlo PVDR design would use 3-5 cm | +-30 % |
| `field` | 50 mm | est.: slit field width, a small-animal / 5 cm field | +-40 % |
| `frame_w` | 8 mm | est.: solid frame carrying the lamellae and the mounting holes | +-50 % |
| `block_y` | 60 mm | est.: slit length, lamella depth along the slit | +-40 % |
| `mount_d` | 4 mm | est.: mounting hole diameter in the frame | +-50 % |

## What the evidence pins down

- tungsten, 3D printed, a minibeam collimator for a clinical linac and orthovoltage unit (S1)

## Still guessed

- slit width, pitch, count, thickness and outer size
- whether slits or holes
- mounting features
- **Plausible, not from evidence:** parallel slits (not focused or pinholes) in a rectangular frame
- **Plausible, not from evidence:** 0.5 mm slits at 1.5 mm pitch
- **Plausible, not from evidence:** 40 mm thickness
- **Plausible, not from evidence:** four mounting holes (none known)
- **Plausible, not from evidence:** 33 slits

## Model and FT-1

- Bounding box 66.0 × 60.0 × 40.0 mm, volume 127.3 cm³ (2457.8 g in W by handbook density; 340.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.375x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.275 (up axis z, height 40.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.375 (up axis z, height 40.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.25 (up axis y, height 60.0 mm)
- Fine features: smallest wall 0.375 mm at 0.375 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.188 mm at 0.375 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole collimator reduced to 11 mm thickness (66 x 60 x 11 mm), slits vertical, on the T3 plate

## Printing it on FT-1

At 66 x 60 x 40 mm it exceeds the T3 plate's 47 mm depth and 11 mm height. Print a 66 x 40 x 11 mm cut with slits
vertical: the 1.0 mm lamellae stand 11 mm tall, and the 0.5 mm slits are narrower than FT-1's 0.8 mm 'near the
limit' hole line, so powder may sinter into them. Treat it as a hard test. 316L stands in for tungsten.
