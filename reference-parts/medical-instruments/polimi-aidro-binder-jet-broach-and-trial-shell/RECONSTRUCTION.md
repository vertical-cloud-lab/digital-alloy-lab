# Binder-jet 17-4PH hip-instrument test articles: lightened acetabular trial shell and a femoral broach section: reconstruction

Test articles for binder-jet surgical instruments: an acetabular trial shell (it holds the acetabular trial during reaming and fit checks) and a femoral broach (it cuts the femoral canal to the stem shape). The study used them to learn how 17-4PH sinters, shrinks and sags.

Catalog row `polimi-aidro-binder-jet-broach-and-trial-shell` in [`../catalog.md`](../catalog.md). Process binder jet, material 17-4PH. **Fidelity C**: The trial shell's outer diameter (47.57), height (23.2), wall (3 mm), M6 hole and count of radial holes are stated on S1's Fig. 1 drawing and in S3's text; the broach section's 36 mm length, 3 mm tooth pitch and 60 deg flank are stated. Estimated: the oval hole size and height, the broach's cross-section (width, core thickness), the tooth depth and the M6 boss. The papers show the shapes only as drawings, so this is a drawn reconstruction of two sample types, not a measured instrument.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`polimi-aidro-binder-jet-broach-and-trial-shell.step`](polimi-aidro-binder-jet-broach-and-trial-shell.step), [`polimi-aidro-binder-jet-broach-and-trial-shell.stl`](polimi-aidro-binder-jet-broach-and-trial-shell.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design challenges in leveraging binder jetting technology to innovate the medical instrument field (Proc. Design Society, DESIGN 2024)](https://doi.org/10.1017/pds.2024.176) (Cocchi L, Mariani M, Graziosi S, Vigano R, Lecis N (Politecnico di Milano), 2024) | copyrighted, cited only | Fig. 1 dimensioned drawings: trial shell OD 47.57 mm, section height 23.2 mm, 5 radial holes and a central hole; femoral broach 185.3 mm long, extracted sample 36 mm, tooth pitch 3 mm, 60 deg flank |
| S3 | [Manufacturing of surgical instruments by Binder Jetting 3D printing: a feasibility study (Prog Addit Manuf)](https://doi.org/10.1007/s40964-025-01259-2) (Candidori S, Cocchi L, Mariani M, Bestetti M, Vigano R, Graziosi S, Lecis N, 2025) | copyrighted, cited only | trial cup: hollow hemisphere about 47.6 mm OD, 3 mm wall, flattened about 23 mm above the base, M6 hole for the positioning instrument, 5 lateral inspection holes in the lightened design (Fig. 4) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The shell is a hemisphere of 47.57 mm OD with a 3 mm wall, cut flat 23.2 mm above the open base (S1 Fig. 1C,
   S3), with an M6 bore at the center and five oval radial holes 72 deg apart at mid-height.
2. The broach section is a 36 mm long bar with sawtooth ridges at 3 mm pitch on its two broad faces (S1 Fig. 1D). The
   60 deg flank fixes the tooth shape; the depth is clipped to 1.5 mm so the ridges stay knife-like (est.).
3. The two are placed side by side on the plate, as the study printed them, shell open side down.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `shell_od` | 47.57 mm | S1 Fig. 1C (stated) | +-0.1 mm |
| `shell_h` | 23.2 mm | S1 Fig. 1C section A-A (stated); S3 says about 23 mm | +-0.2 mm |
| `shell_wall` | 3 mm | S3 text (stated): 3 mm thick | +-0.1 mm |
| `m6_hole` | 6 mm | S3 text (stated): M6 threaded hole at the flat top, drawn as a 6 mm bore | +-0.2 mm |
| `radial_n` | 5 count | S1 Fig. 1C and S3 (stated): 5 lateral holes |  |
| `radial_w` | 8 mm | est.: oval hole width read from the S3 Fig. 4b sketch against the 47.6 mm OD | +-2 mm |
| `radial_l` | 13 mm | est.: oval hole length (along the meridian), same sketch | +-3 mm |
| `radial_z` | 11 mm | est.: hole centers midway up the cup wall | +-3 mm |
| `broach_len` | 36 mm | S1 Fig. 1D (stated): extracted sample 36 mm | +-0.2 mm |
| `tooth_pitch` | 3 mm | S1 Fig. 1D (stated): tooth pitch 3 mm | +-0.1 mm |
| `tooth_flank` | 60 deg | S1 Fig. 1D (stated): 60 deg flank angle (included) | +-2 deg |
| `broach_w` | 16 mm | est.: mid-size femoral broach width (not on the cited sheet; the whole instrument is 185.3 mm long) | +-3 mm |
| `broach_t` | 7.5 mm | est.: core thickness between the two toothed faces | +-2 mm |

## What the evidence pins down

- shell: 47.57 mm OD, 23.2 mm high, 3 mm wall, M6 center hole, 5 radial holes (S1, S3)
- broach section: 36 mm long, teeth at 3 mm pitch, 60 deg flanks (S1)

## Still guessed

- oval hole outline
- the broach's real cross-section and tooth form
- sintering supports (printed separately in the study)
- as-sintered distortion: the real shell sintered +0.35 / -0.41 mm off CAD
- **Plausible, not from evidence:** oval radial hole size and height
- **Plausible, not from evidence:** the thickened ring around the M6 hole
- **Plausible, not from evidence:** the broach cross-section (16 x 7.5 mm core) and a tooth depth of 1.5 mm, with teeth on the two broad faces only

## Model and FT-1

- Bounding box 91.6 × 47.6 × 23.2 mm, volume 12.8 cm³ (100.2 g in 17-4PH by handbook density; 34.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.474x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.474 (up axis z, height 23.2 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.388 (up axis z, height 23.2 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.226 (up axis y, height 47.56 mm)
- Fine features: none flagged
- Full-size section that fits: the broach section at full size (36 x 16 x 10.5 mm) on the T3 plate; the 47.6 x 23 mm shell needs a scaled copy (0.6x, fits D40 at 15 mm tall)

## Printing it on FT-1

The broach section (36 x 16 x 10.5 mm) fits FT-1 at full size on the T3 plate (11 mm tall). The shell is 47.57 mm across
and 23.2 mm tall, wider than T3's 47 mm usable width and taller than any FT-1 stack, so print it at 0.6x (28.5 mm across,
14 mm tall, fits D40) or only a ring slice. At 0.6x its wall is 1.8 mm and the knife edges of the broach are near the
0.40 mm line. The study's own lesson applies: print the shell open side up. 17-4PH is the real material.
