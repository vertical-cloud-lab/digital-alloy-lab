# Choice Spine Hawkeye VBR, titanium, 55 mm tall (AM Ti-6Al-4V ELI, K171686): reconstruction

Replaces a vertebral body removed for tumor, trauma or collapse in the thoracic or lumbar spine (T1-L5): it spans the gap between the two neighboring endplates, holds bone graft in its channel, and relies on supplemental fixation (pedicle screws and rods or a plate).

Catalog row `choicespine-hawkeye-vbr-titanium` in [`../catalog.md`](../catalog.md). Process powder bed fusion (S1: additive manufacturing per ASTM F3001; laser or electron beam not named), material Ti-6Al-4V ELI. **Fidelity D**: only the height range (51-60 mm) and the shape in words (trapezoidal, window cutouts) are stated (S1); the footprint is a typical size

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `choicespine-hawkeye-vbr-titanium.step`, `choicespine-hawkeye-vbr-titanium.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Choice Spine Hawkeye VBR System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K171686.pdf) (US FDA, 2017-09-15) | US-gov public record | taller heights 51-60 mm added for the additive titanium version, multiple lordosis angles, trapezoidal shape with window cutouts, Ti-6Al-4V ELI (ASTM F136 or F3001), T1-L5 |
| S2 | [Choice Spine Hawkeye VBR System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K183588.pdf) (US FDA, 2019-03-06) | US-gov public record | later clearance of the same system (no new dimensions used) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Trapezoidal prism with rounded vertical edges, cut by a 6 deg lordotic wedge, hollowed by the inset outline, with three rows of windows and serrated end faces (plain CadQuery and medlib.add_teeth).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `H` | 55 mm | S1 (stated: heights up to 51-60 mm added in K171686); 55 mm taken mid-range, as the anterior height | +-5 |
| `depth` | 25 mm | est.: anteroposterior depth of a thoracolumbar VBR footprint | +-5 |
| `w_front` | 20 mm | est.: anterior width of the trapezoidal footprint (S1 says trapezoidal) | +-4 |
| `w_back` | 15 mm | est.: posterior width | +-4 |
| `lordosis` | 6 deg | est.: one of S1's 'multiple lordosis angles' | +-4 |
| `wall` | 2.5 mm | est.: column wall | +-0.8 |
| `corner_r` | 2 mm | est.: rounded vertical edges | +-1 |
| `win_h` | 9 mm | est.: window cutouts (S1 mentions windows; sizes not stated) | +-3 |
| `win_side_l` | 12 mm | est.: lateral window length | +-3 |
| `win_front_w` | 8 mm | est.: anterior and posterior window width | +-3 |
| `win_pitch` | 14 mm | est.: vertical pitch of the three window rows | +-3 |
| `tooth_pitch` | 2 mm | est.: serrations on both end faces | +-0.5 |
| `tooth_depth` | 0.8 mm | est. | +-0.3 |

## What the evidence pins down

- heights 51-60 mm for the additive titanium version (S1)
- trapezoidal with window cutouts (S1)

## Still guessed

- footprint and wall
- window layout
- end-face teeth
- which lordosis angles are offered
- **Plausible, not from evidence:** 25 mm deep trapezoidal footprint, 20/15 mm wide
- **Plausible, not from evidence:** 2.5 mm wall and central graft channel
- **Plausible, not from evidence:** three rows of windows
- **Plausible, not from evidence:** serrated end faces
- **Plausible, not from evidence:** 6 deg lordosis

## Model and FT-1

- Bounding box 25.0 × 19.6 × 54.9 mm, volume 7.2 cm³ (31.9 g in Ti-6Al-4V ELI by handbook density; 19.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.604x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.562 (up axis y, height 19.58 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.604 (up axis y, height 19.58 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.358 (up axis x, height 25.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 14.9 mm tall end slice (serrated face and one window row) fits D40 at full size

## Printing it on FT-1

The spacer does not fit FT-1 at full size (55 mm tall). Print a full-size slice: one serrated end with the first window row, 14.9 mm tall (its 25 x 20 mm footprint fits D40).

## Regulatory route

- Regulator: FDA 510(k) K171686 (2017-09-15); K183588 (2019-03-06)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/end-slice-15mm.stl` ([preview](print/end-slice-15mm.png)) | 25 x 19.6 x 14.9 | D40 | a 14.9 mm end slice of the vertebral body replacement at full size: the serrated end face and one row of windows |
