# AK Medical cervical artificial vertebral body, typical size (EBM porous Ti-6Al-4V): reconstruction

Replaces a cervical vertebral body removed in a corpectomy, held between the vertebrae above and below with an anterior plate, and filled with bone graft.

Catalog row `ak-medical-3d-printed-artificial-vertebral-body` in [`../catalog.md`](../catalog.md). Process EBM (S1), material Ti-6Al-4V. **Fidelity D**: no dimension is published

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ak-medical-3d-printed-artificial-vertebral-body.step`](ak-medical-3d-printed-artificial-vertebral-body.step), [`ak-medical-3d-printed-artificial-vertebral-body.stl`](ak-medical-3d-printed-artificial-vertebral-body.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A prospective randomized cohort study on 3D-printed artificial vertebral body in single-level anterior cervical corpectomy for CSM](https://doi.org/10.21037/atm-19-4719) (Wei F et al., Ann Transl Med, 2020) | copyrighted, cited only | 40 patients, EBM-AVB versus titanium mesh cage |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A kidney outline extruded to the vertebral-body height, with a central channel and a side window cut through it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 18 mm | est.: typical cervical body width; none stated (S1) | +-3 |
| `AP` | 14 mm | est.: typical cervical body depth | +-3 |
| `height` | 28 mm | est.: typical one-level corpectomy height | +-6 |
| `channel_d` | 8 mm | est.: central graft channel | +-2 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |

## What the evidence pins down

- porous Ti-6Al-4V made by EBM (S1)

## Still guessed

- every dimension
- the true shape follows the patient's anatomy and the adjacent endplates
- **Plausible, not from evidence:** kidney-shaped prism
- **Plausible, not from evidence:** central graft channel
- **Plausible, not from evidence:** side windows
- **Plausible, not from evidence:** chamfered endplates

## Model and FT-1

- Bounding box 18.0 × 13.8 × 28.0 mm, volume 3.4 cm³ (15.2 g in Ti-6Al-4V by handbook density; 9.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.798 (up axis y, height 13.78 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.09 (up axis y, height 13.78 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.681 (up axis x, height 18.0 mm)
- Fine features: none flagged

## Printing it on FT-1

Fits FT-1 at full size (about 18.0 x 14.0 x 28.0 mm); the dimensions are guesses.

## Regulatory route

- Regulator: NMPA (Class III); number not verified
