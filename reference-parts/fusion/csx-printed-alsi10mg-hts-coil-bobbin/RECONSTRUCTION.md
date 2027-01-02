# Columbia Stellarator eXperiment (CSX) prototype P2: printed AlSi10Mg bobbin of a non-planar no-insulation HTS coil (four sections, double-pancake channels; tested at 77 K and 20 K): reconstruction

Coil frame for a university stellarator's non-planar HTS magnets: the printed bobbin holds the tape's path and takes heat from the coil.

Catalog row `csx-printed-alsi10mg-hts-coil-bobbin` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity D**: the channel section (two 5 mm channels, 10 mm deep, 3 mm apart) is labeled in S1 fig. 4; the coil's size and its non-planar path are not published and are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `csx-printed-alsi10mg-hts-coil-bobbin.step` and `csx-printed-alsi10mg-hts-coil-bobbin.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Experimental Results from Early Non-Planar NI-HTS Magnet Prototypes for the Columbia Stellarator eXperiment (CSX) (arXiv:2510.07042)](https://arxiv.org/abs/2510.07042) (Columbia University, Pomona College, 2025-10) | arXiv preprint, cited only | sec. II: 3D-printed AlSi10Mg bobbins with HTS wound in channels and solder potted; P1 planar elliptical, printed in two sections (dovetails, welded), 22 turns; P2 non-planar high-strain, printed in four sections (dovetails, spring pins), two channels, 42 of 100 planned turns; P3 two double pancakes, channels 25 mm deep, 5 mm wide, 2 mm separators, bolted with indium; fig. 1 P2 in the test stand; fig. 4 P2 and P3 section ends (P2 labels 10 mm, 5 mm, 3 mm); sec. III-IV: 77 K tests, 20 K test stand (Sumitomo cold head, 800 A feedthroughs), P2 to 110 A, 4.5 mT at about 0.2 m, 1.67 uOhm, quench at 120 A |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A closed, non-planar loop (an ellipse 350 x 210 mm with a dent on one side and two +-35 mm vertical waves per turn, all est.) swept with the bobbin section: a 5 mm web and two outward-opening 5 x 10 mm channels separated by 3 mm, with 2 mm outer flanges. The section stays square to the path, with its axis as close to vertical as the path allows (ruled loft through 120 sections).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ch_w` | 5 mm | S1 fig. 4 (P2 section end): channel width 5 mm (4 mm HTS tape, S1 sec. III) | +-0.5 |
| `ch_d` | 10 mm | S1 fig. 4 (P2 section end): channel depth 10 mm | +-1 |
| `sep` | 3 mm | S1 fig. 4 (P2 section end): 3 mm between the two channels | +-0.5 |
| `side` | 2 mm | est.: outer flange beside each channel | +-1 |
| `base` | 5 mm | est.: bobbin web under the channels | +-2 |
| `loop_a` | 175 mm | est.: half-length of the loop (S1 fig. 1: the coil spans most of the test-stand vessel; the measured 4.5 mT at 110 A x 42 turns at about 0.2 m fits a loop of about 0.17 m radius) | +-50 |
| `loop_b` | 105 mm | est.: half-width of the loop (S1 fig. 2 and fig. 4 show an elongated, bean-like loop) | +-40 |
| `loop_h` | 35 mm | est.: out-of-plane excursion of the non-planar loop (saddle, two waves per turn) | +-20 |
| `n_sec` | 4 count | S1 sec. II: P2 printed in four sections | +-0 |

## What the evidence pins down

- AlSi10Mg printed bobbin, HTS wound into its channels under tension and solder potted (S1)
- P2: four printed sections, two channels (double pancake), 42 turns; 77 K and 20 K tests to 110 A; quench at 120 A (S1)
- P2 section labels 10 mm, 5 mm and 3 mm (S1 fig. 4)

## Still guessed

- coil size and winding path
- where the four sections join
- **Plausible, not from evidence:** the loop: a bean-shaped saddle about 350 x 210 mm with +-35 mm out of plane
- **Plausible, not from evidence:** web and flange thicknesses
- **Plausible, not from evidence:** one continuous bobbin (the real one is four sections with dovetails and spring pins)

## Model and FT-1

- Bounding box 365.4 × 225.0 × 87.0 mm, volume 144.6 cm³ (386.2 g in AlSi10Mg by handbook density; 386.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.126x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.126 (up axis z, height 87.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.098 (up axis z, height 87.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0569 (up axis z, height 87.0 mm)
- Fine features: smallest wall 0.253 mm at 0.126 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.632 mm at 0.126 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 20 mm arc of the bobbin with both channels (17 x 15 mm section)

## Printing it on FT-1

Does not fit FT-1 whole (about 365 mm across). A 20 mm arc is cut (print/), 15 x 17 mm in section with both channels; laid on its inner face it is 15.2 mm tall, just over the D40 plate's 15 mm build, so it prints at 0.99x (or full size on a taller build). It tests the 3 mm separator and the 10 mm deep, 5 mm wide channels, in AlSi10Mg as the original.
