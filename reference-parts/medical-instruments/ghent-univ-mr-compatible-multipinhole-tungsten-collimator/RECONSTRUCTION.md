# Ghent University MR-compatible 20-pinhole SPECT collimator, SLM pure tungsten (70 x 52 x 16 mm): reconstruction

Placed in front of a small SPECT detector inside a 7 T MRI, the 20 oblique pinholes project the activity of a small animal onto the detector at several angles at once; tungsten is nonmagnetic enough that the MR image is hardly distorted.

Catalog row `ghent-univ-mr-compatible-multipinhole-tungsten-collimator` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material W. **Fidelity D**: S1's abstract and a search snippet state the block (about 70 x 52 x 16 mm), the 20 pinholes and the 500 um aperture; the full text with the layout and channel profile is paywalled and was not read. The pinhole layout (5 x 4), pitch, channel shape (a double cone opening to 4 mm on each face), channel tilt and the common focus are estimates, so most of the geometry is estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ghent-univ-mr-compatible-multipinhole-tungsten-collimator.step`](ghent-univ-mr-compatible-multipinhole-tungsten-collimator.step), [`ghent-univ-mr-compatible-multipinhole-tungsten-collimator.stl`](ghent-univ-mr-compatible-multipinhole-tungsten-collimator.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Rapid additive manufacturing of MR compatible multipinhole collimators with selective laser melting of tungsten powder (Deprez, Vandenberghe, Van Audenhaege, Van Vaerenbergh, Van Holen), Med Phys 40(1)](https://doi.org/10.1118/1.4769122) (Ghent University, 2013-01-15) | copyrighted, cited only | abstract (via https://www.osti.gov/biblio/22099187): 20 pinholes (loftholes) of 500 um opening, about 16 mm thick, density 17.31 g/cm3, tested in a 7 T MRI; 70 x 52 mm from a search snippet of the paper |
| S2 | [Accuracy and density of pure tungsten collimators (JNM 2013 supplement abstract)](https://jnm.snmjournals.org/content/54/supplement_2/2165) (J Nucl Med 54 suppl 2:2165, 2013) | copyrighted, cited only | refined version: mean aperture 509 um (range 457-542 um), 96.4 % density |
| S3 | [21 CFR 892.1100 Scintillation (gamma) camera](https://www.ecfr.gov/current/title-21/section-892.1100) (eCFR / US FDA, 2025) | US-gov public domain | classification |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives about 70 x 52 mm, about 16 mm thick, 20 pinholes with a 0.5 mm aperture.
2. A block of that size is cut by 20 double cones (aperture at mid-thickness, opening to 4 mm on each face), laid out
   5 x 4 at 12 x 11 mm and all aimed at a point 60 mm beyond one face (all three estimated).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 70 mm | S1 (search snippet of the paper): 70 x 52 mm | +-5 % |
| `width` | 52 mm | S1 (search snippet of the paper): 70 x 52 mm | +-5 % |
| `thick` | 16 mm | S1 abstract (stated, approximate): about 16 mm thick | +-5 % |
| `n_holes` | 20 pinholes | S1 abstract (stated) | exact |
| `aperture` | 0.5 mm | S1 abstract (stated): 500 um opening (measured 0.464 +- 0.019 mm in S1; 0.509 mm in S2) | +-0.03 mm |
| `face_dia` | 4 mm | est.: double-cone channel opening to 4 mm on each face (about 25 degrees full angle); the 'lofthole' profile is not given in the abstract | +-50 % |
| `cols` | 5 holes | est.: 5 columns x 4 rows for the 20 pinholes | est. |
| `rows` | 4 holes | est.: 5 columns x 4 rows for the 20 pinholes | est. |
| `pitch_x` | 12 mm | est.: spreads 5 columns over the 70 mm length | +-30 % |
| `pitch_y` | 11 mm | est.: spreads 4 rows over the 52 mm width | +-30 % |
| `focus` | 60 mm | est.: every channel aimed at one point 60 mm beyond the object-side face (a common field of view for small-animal imaging) | +-50 % |

## What the evidence pins down

- pure tungsten SLM block, about 70 x 52 x 16 mm, 20 pinholes of 0.5 mm aperture, 17.31 g/cm3 (S1)

## Still guessed

- the layout, the channel profile (the 'lofthole'), the tilt angles, the mounting features
- **Plausible, not from evidence:** the 5 x 4 pinhole layout and its pitch
- **Plausible, not from evidence:** the double-cone channel with a 4 mm face opening
- **Plausible, not from evidence:** axes all converging on one point 60 mm from the face
- **Plausible, not from evidence:** a plain rectangular block with no mounting features, chamfers or labels

## Model and FT-1

- Bounding box 70.0 × 52.0 × 16.0 mm, volume 56.5 cm³ (1090.5 g in W by handbook density; 150.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.688x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.688 (up axis z, height 16.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.41 (up axis z, height 16.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.288 (up axis y, height 52.0 mm)
- Fine features: smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.344 mm at 0.688 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole collimator at full size (70 x 52 mm needs the T3 plate's 108 x 47 mm: it does not fit the 47 mm depth; print a 70 x 40 mm strip, 11 mm tall)

## Printing it on FT-1

At 70 x 52 x 16 mm the collimator is deeper than the T3 plate (47 mm usable) and taller than its 11 mm build. Print
a 70 x 40 mm strip (three rows of channels) at 11 mm height, or the full block on the D40 plate scaled to 0.6x. The
0.5 mm aperture is above FT-1's hole limit (0.4 mm) but the knife edge is thinner than 0.2 mm, near resolution.
