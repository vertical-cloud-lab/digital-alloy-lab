# Aragon dynamic titanium chest-wall copy prosthesis (sternal hemiplate and three rib arms, 147 x 180 x 128 mm): reconstruction

Replaces the resected ribs 4-6 and half the breastbone after chest-wall sarcoma surgery; screws hold the plate to the remaining sternum and clips hold the rib arms to the ribs.

Catalog row `chest-wall-dynamic-titanium-copy-prosthesis-aragon` in [`../catalog.md`](../catalog.md). Process EBM (electron beam melting), material Ti-6Al-4V ELI. **Fidelity D**: the overall envelope is stated (S1: 147.36 x 180.14 x 128.30 mm) but the shape was read from the case description only, so the envelope is pinned and the details are guessed

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `chest-wall-dynamic-titanium-copy-prosthesis-aragon.step`, `chest-wall-dynamic-titanium-copy-prosthesis-aragon.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Dynamic 3D printed titanium copy prosthesis: a novel design for large chest wall resection and reconstruction](https://pmc.ncbi.nlm.nih.gov/articles/PMC4885975) (J Thorac Dis (Aragon, Perez Mendez), 2016) | copyrighted, cited only | case report: envelope 147.36 x 180.14 x 128.30 mm, ribs 4-6 and hemisternum, EBM |
| S2 | [Custom-made dynamic 3-dimensional-printed prostheses for chest wall reconstruction: A multicenter study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12683048/) (JTCVS Techniques (Cano et al.), 2025-09-19) | copyrighted, cited only | multicenter series: Ti-6Al-4V ELI |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Perforated plate and three rods (cylinders and spheres along a curved path) fused, then scaled so the bounding box equals the stated envelope.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `X` | 147.36 mm | S1 (stated): final implant, first axis (taken as the lateral reach) | exact |
| `Y` | 180.14 mm | S1 (stated): second axis (taken as the cranio-caudal height) | exact |
| `Z` | 128.3 mm | S1 (stated): third axis (taken as the depth the ribs wrap back) | exact |
| `plate_w` | 32 mm | est.: hemisternal plate width | +-8 |
| `plate_t` | 3 mm | est.: plate thickness | +-1 |
| `rod_d` | 7 mm | est.: rib rod diameter | +-2 |
| `n_ribs` | 3 count | S1 (stated): ribs 4-6 | exact |

## What the evidence pins down

- overall envelope 147.36 x 180.14 x 128.30 mm (S1)
- three ribs (4-6) and a hemisternum (S1)
- EBM (S1), Ti-6Al-4V ELI in the later series (S2)

## Still guessed

- rod and plate sizes, rib curvature, articulation design
- **Plausible, not from evidence:** plate and rod thicknesses
- **Plausible, not from evidence:** the shape: hemiplate with three rib arms curving back
- **Plausible, not from evidence:** ball joints in place of the dynamic spring articulations
- **Plausible, not from evidence:** plate perforations

## Model and FT-1

- Bounding box 147.4 × 180.1 × 128.3 mm, volume 38.7 cm³ (171.5 g in Ti-6Al-4V ELI by handbook density; 103.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.117x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0857 (up axis z, height 128.3 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.117 (up axis z, height 128.3 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.095 (up axis x, height 147.36 mm)
- Fine features: smallest wall 0.351 mm at 0.117 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.351 mm at 0.117 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: The plate end with the first 40 mm of one rib arm, flat.

## Printing it on FT-1

147 x 180 x 128 mm: far too big for FT-1; print at 0.11 scale or one rib arm with the plate end as a section.

## Regulatory route

- Regulator: custom-made device exemption (Spain)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/plate-middle-108mm.stl` ([preview](print/plate-middle-108mm.png)) | 46.5 x 108 x 9 | T3 | the middle 108 mm of the sternal hemiplate at full size, with the roots of the rib arms cut flat |
