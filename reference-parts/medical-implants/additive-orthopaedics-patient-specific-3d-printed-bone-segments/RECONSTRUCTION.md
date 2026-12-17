# Additive Orthopaedics patient-specific bone segment (generic hollow shaft piece, est. titanium): reconstruction

Replaces a missing segment of bone, matched to the patient's CT, so the limb keeps its length; ends are fixed with screws or plates and bone grows through the fenestrations.

Catalog row `additive-orthopaedics-patient-specific-3d-printed-bone-segments` in [`../catalog.md`](../catalog.md). Process 3D printing (powder bed fusion assumed; not named), material Ti-6Al-4V ELI. **Fidelity D**: the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `additive-orthopaedics-patient-specific-3d-printed-bone-segments.step`, `additive-orthopaedics-patient-specific-3d-printed-bone-segments.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) K180239 Patient Specific 3D Printed Bone Segments](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K180239.pdf) (FDA, 2018-05-16) | US-gov public record | 510(k) title: patient-specific 3D-printed bone segments |
| S2 | [510(k) summary K183011 (refers to K180239 CT protocol)](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K183011.pdf) (FDA, 2019-01-10) | US-gov public record | supporting record |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Lofted tube with flared ends, a medullary bore and fenestrations cut through the shaft in four directions.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 35 mm | est.: segment length (a metatarsal-size piece) | +-15 |
| `OD` | 16 mm | est.: outer diameter | +-5 |
| `ID` | 8 mm | est.: medullary bore | +-3 |
| `flare` | 1.3 mm | est.: end flare factor of a long-bone segment | +-0.2 |
| `win` | 5 mm | est.: lattice fenestration size | +-2 |

## What the evidence pins down

- a patient-specific 3D-printed bone segment, cleared as K180239 (S1 title)

## Still guessed

- everything: shape, size, material, structure
- **Plausible, not from evidence:** the whole shape (the source gives none)
- **Plausible, not from evidence:** material (est.)
- **Plausible, not from evidence:** fenestrations

## Model and FT-1

- Bounding box 20.8 × 20.8 × 35.0 mm, volume 5.0 cm³ (22.2 g in Ti-6Al-4V ELI by handbook density; 13.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.722x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.529 (up axis x, height 20.79 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.722 (up axis x, height 20.79 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.511 (up axis y, height 20.79 mm)
- Fine features: none flagged
- Full-size section that fits: A 10 mm long ring slice of the shaft, flat.

## Printing it on FT-1

35 mm tall and 21 mm across: too tall for FT-1 standing and too thick lying down; print at 0.5 scale, or a 10 mm slice of the shaft.

## Regulatory route

- Regulator: FDA 510(k) K180239 (2018-05-16)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/ring-slice-11mm.stl` ([preview](print/ring-slice-11mm.png)) | 20.8 x 20.8 x 10.8 | D40 | a 10.9 mm long ring of the shaft segment at full size, with its intramedullary bore |
