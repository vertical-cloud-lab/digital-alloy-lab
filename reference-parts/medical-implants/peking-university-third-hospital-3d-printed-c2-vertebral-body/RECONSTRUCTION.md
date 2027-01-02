# Customized C2 vertebral body, typical size (EBM Ti-6Al-4V): reconstruction

Replaces the C2 vertebral body removed for a tumor, sitting between C1 and C3 and restoring the load path of the upper cervical spine; posterior fixation is added.

Catalog row `peking-university-third-hospital-3d-printed-c2-vertebral-body` in [`../catalog.md`](../catalog.md). Process EBM (S1), material Ti-6Al-4V. **Fidelity D**: no dimension is published; patient specific

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `peking-university-third-hospital-3d-printed-c2-vertebral-body.step`, `peking-university-third-hospital-3d-printed-c2-vertebral-body.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Upper cervical spine reconstruction using customized 3D-printed vertebral body in 9 patients with primary tumors involving C2](https://doi.org/10.21037/atm.2020.03.32) (Wei F et al., Ann Transl Med, 2020) | CC BY-NC-ND 4.0 | 9 patients, July 2014 to Nov 2018, EBM |
| S2 | [In vivo study of a self-stabilizing artificial vertebral body fabricated by electron beam melting (sheep)](https://doi.org/10.1097/brs.0000000000000211) (Yang J et al., Spine, 2014) | copyrighted, cited only | porous Ti6Al4V EBM vertebral body in sheep C4 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A kidney outline extruded to the vertebral-body height, with a central channel and a side window cut through it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 22 mm | est.: typical axis-vertebra body width; none stated (S1) | +-3 |
| `AP` | 17 mm | est.: typical C2 body depth | +-3 |
| `height` | 24 mm | est.: typical C2 body-to-odontoid-base height after tumor resection | +-6 |
| `channel_d` | 8 mm | est.: central graft channel | +-2 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |

## What the evidence pins down

- EBM Ti-6Al-4V (S1, S2)
- shape matches the contact surfaces (S1)

## Still guessed

- every dimension
- the true shape follows the patient's anatomy and the adjacent endplates
- **Plausible, not from evidence:** kidney-shaped prism
- **Plausible, not from evidence:** central graft channel
- **Plausible, not from evidence:** side windows
- **Plausible, not from evidence:** chamfered endplates

## Model and FT-1

- Bounding box 22.0 × 16.7 × 24.0 mm, volume 5.0 cm³ (22.0 g in Ti-6Al-4V by handbook density; 13.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.896x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.657 (up axis y, height 16.74 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.896 (up axis y, height 16.74 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.682 (up axis x, height 22.0 mm)
- Fine features: none flagged

## Printing it on FT-1

Too tall for FT-1 whole (0.896x on D40); print a 11 mm tall section. Dimensions are guesses.

## Regulatory route

- Regulator: custom device in a study; NMPA status not found

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-15mm.stl` ([preview](print/lower-15mm.png)) | 22 x 16.7 x 14.8 | D40 | the lower 14.9 mm of the vertebral body at full size: its endplate and central channel |
