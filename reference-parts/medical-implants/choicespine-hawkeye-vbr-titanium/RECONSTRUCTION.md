# Choice Spine Hawkeye VBR, titanium, WT10-14160856, 14 x 16 mm, 56 mm, 8 deg (AM Ti-6Al-4V ELI, K171686): reconstruction

Replaces a vertebral body removed for tumor, trauma or collapse in the thoracic or lumbar spine (T1-L5): it spans the gap between the two neighboring endplates, holds bone graft in its channel, and relies on supplemental fixation (pedicle screws and rods or a plate).

Catalog row `choicespine-hawkeye-vbr-titanium` in [`../catalog.md`](../catalog.md). Process powder bed fusion (S1: additive manufacturing per ASTM F3001; laser or electron beam not named), material Ti-6Al-4V ELI. **Fidelity B**: width, length, height and lordosis are one GUDID record's stated size (S3); the trapezoid's posterior width, the wall, the windows and the serrations are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `choicespine-hawkeye-vbr-titanium.step`, `choicespine-hawkeye-vbr-titanium.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Choice Spine Hawkeye VBR System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K171686.pdf) (US FDA, 2017-09-15) | US-gov public record | taller heights 51-60 mm added for the additive titanium version, multiple lordosis angles, trapezoidal shape with window cutouts, Ti-6Al-4V ELI (ASTM F136 or F3001), T1-L5 |
| S2 | [Choice Spine Hawkeye VBR System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K183588.pdf) (US FDA, 2019-03-06) | US-gov public record | later clearance of the same system (no new dimensions used) |
| S3 | [GUDID record WT10-14160856: HAWKEYE,Ti,SPACER,14X16X56, 8DEG (structured sizes: width 14 mm, length 16 mm, height 56 mm)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22WT10-14160856%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | footprint, height and lordosis of the modeled size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Trapezoidal prism with rounded vertical edges, cut by an 8 deg lordotic wedge, hollowed by the inset outline, with four rows of windows and serrated end faces (plain CadQuery and medlib.add_teeth).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `H` | 56 mm | S3 GUDID WT10-14160856 (stated height); taken as the anterior (tall) height, est. | exact |
| `depth` | 16 mm | S3 GUDID WT10-14160856 (stated length); taken as the anteroposterior depth, est. | exact |
| `w_front` | 14 mm | S3 GUDID WT10-14160856 (stated width); the wide (anterior) side of the trapezoid | exact |
| `w_back` | 11 mm | est.: posterior width of the trapezoidal footprint (S1 says trapezoidal; not stated) | +-2 |
| `lordosis` | 8 deg | S3 GUDID WT10-14160856 (stated 8 deg) | exact |
| `wall` | 2 mm | est.: column wall | +-0.6 |
| `corner_r` | 1.5 mm | est.: rounded vertical edges | +-0.8 |
| `win_h` | 7 mm | est.: window cutouts (S1 mentions windows; sizes not stated) | +-2 |
| `win_side_l` | 8 mm | est.: lateral window length | +-2 |
| `win_front_w` | 5 mm | est.: anterior and posterior window width | +-1.5 |
| `win_pitch` | 11 mm | est.: vertical pitch of the four window rows | +-3 |
| `tooth_pitch` | 1.5 mm | est.: serrations on both end faces | +-0.5 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 14 x 16 mm, 56 mm, 8 deg (S3, GUDID WT10-14160856)
- heights 51-60 mm for the additive titanium version (S1)
- trapezoidal with window cutouts (S1)

## Still guessed

- which of 14 and 16 mm is the AP depth
- posterior width and wall
- window layout
- end-face teeth
- **Plausible, not from evidence:** trapezoidal footprint, 14 mm wide in front and 11 mm behind
- **Plausible, not from evidence:** 2 mm wall and central graft channel
- **Plausible, not from evidence:** four rows of windows
- **Plausible, not from evidence:** serrated end faces

## Model and FT-1

- Bounding box 16.0 × 14.0 × 56.0 mm, volume 4.1 cm³ (18.2 g in Ti-6Al-4V ELI by handbook density; 11.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.786x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.786 (up axis y, height 14.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.625 (up axis y, height 14.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.363 (up axis y, height 14.0 mm)
- Fine features: none flagged
- Full-size section that fits: an end slice under 15 mm tall (serrated face and one window row) fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.78x, on T3 (112 x 51 mm, 11 mm tall). Print the end-slice piece (print/end-slice-15mm.stl, recut for this size): one serrated end with the first window row, standing on its cut face.

## Regulatory route

- Regulator: FDA 510(k) K171686 (2017-09-15); K183588 (2019-03-06)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/end-slice-15mm.stl` ([preview](print/end-slice-15mm.png)) | 16 x 14 x 14.8 | D40 | a 14.9 mm end slice of the vertebral body replacement at full size: the serrated end face and one row of windows |
