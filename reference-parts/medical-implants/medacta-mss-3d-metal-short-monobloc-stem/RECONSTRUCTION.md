# Medacta MSS short monobloc stem, 3D Metal, size S12 (AM Ti6Al4V, K250644): reconstruction

The humeral component of a reverse (or anatomic) shoulder: the short stem is pressed into the humeral canal for bone fixation, and its integral metaphysis carries the polyethylene liner that articulates on the glenosphere.

Catalog row `medacta-mss-3d-metal-short-monobloc-stem` in [`../catalog.md`](../catalog.md). Process additive manufacturing (DMLS, per the shared Mpact 3D Metal process K202568), material Ti-6Al-4V. **Fidelity C**: no stem dimension is published; the 12 mm diaphyseal diameter comes from the matching Ø12 broach record (S2), and the length, metaphysis and inclination are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `medacta-mss-3d-metal-short-monobloc-stem.step`, `medacta-mss-3d-metal-short-monobloc-stem.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [MSS - Monobloc stem 510(k) summary (K250644)](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K250644.pdf) (US FDA, 2026-02-03) | US-gov public record | short stem also made from Ti6Al4V powder by additive manufacturing; 11 sizes; small and large metaphysis diameters |
| S2 | [FDA GUDID device records 04.01.0347, Short monobloc stem - 3D Metal - S12, and 04.01.10.0975, Short Monobloc Stem Broach - Ø12 (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=company_name:%22Medacta%22+AND+device_description:%22monobloc%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | size S12 of the 3D Metal short stem and the matching Ø12 short-stem broach |
| S3 | [openFDA 510(k) database record for K250644 (decision date, applicant)](https://api.fda.gov/device/510k.json?search=k_number:%22K250644%22) (US FDA, 2026-12) | US-gov public record | decision 2026-02-03, Substantially Equivalent, Medacta International S.A. |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A rounded tip and a frustum from 9 to 12 mm (the Ø12 broach of size S12, S2) over 50 mm, a conical flare over 30 mm that runs up into an integral 36 mm metaphysis cylinder whose face is tilted 35 deg from the stem axis (145 deg inclination, est.), cut flat at the face and recessed 7 mm for the liner; laid with the stem along X.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `dia` | 12 mm | S2 (stated for the matching broach 04.01.10.0975: Short Monobloc Stem Broach – Ø12; read as the S12 stem's diaphyseal diameter) | +-1 |
| `tip_d` | 9 mm | est.: distal taper of a press-fit short stem | +-2 |
| `dia_len` | 50 mm | est.: diaphyseal part from the tip to the start of the metaphyseal flare | +-12 |
| `flare_len` | 30 mm | est.: metaphyseal flare, running from the diaphysis up into the metaphysis | +-8 |
| `flare_d` | 33 mm | est.: diameter the flare reaches inside the metaphysis (its exposed part ends where it meets the metaphysis) | +-5 |
| `face_z` | 80 mm | est.: height of the metaphysis face center above the tip, along the stem axis (short stem) | +-15 |
| `face_x` | 4 mm | est.: medial offset of the face center from the stem axis | +-4 |
| `met_d` | 36 mm | est.: outer diameter of the integral metaphysis (S1 lists small and large; the small one assumed) | +-4 |
| `met_h` | 14 mm | est.: metaphysis height along its axis | +-4 |
| `recess_d` | 30 mm | est.: liner recess in the metaphysis (S1: the liners couple with the metaphysis) | +-4 |
| `recess_depth` | 7 mm | est. | +-3 |
| `incl` | 145 deg | est.: neck-shaft inclination; not stated (S1 says it matches the predicates) | +-10 |

## What the evidence pins down

- size S12 of the 3D Metal short stem, 11 sizes S6-S16 (S1, S2)
- Ø12 matching broach (S2)
- additive Ti6Al4V (S1)

## Still guessed

- stem length and taper
- metaphysis diameter, height and liner recess
- inclination and offset
- suture holes, fins and any porous region
- **Plausible, not from evidence:** a short press-fit stem tapering from 12 to 9 mm
- **Plausible, not from evidence:** a metaphyseal flare that runs up into the metaphysis
- **Plausible, not from evidence:** an integral 36 mm metaphysis with a 30 mm liner recess (3 mm wall)
- **Plausible, not from evidence:** 145 deg inclination
- **Plausible, not from evidence:** no suture holes or porous structure drawn

## Model and FT-1

- Bounding box 90.3 × 37.5 × 36.0 mm, volume 17.8 cm³ (78.9 g in Ti-6Al-4V by handbook density; 47.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.396x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.306 (up axis z, height 35.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.396 (up axis y, height 37.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.23 (up axis y, height 37.5 mm)
- Fine features: smallest wall 0.396 mm at 0.396 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.396 mm at 0.396 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 10.8 mm mid-plane slab through the stem axis fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.39x, on D40 (39.8 mm, 15 mm tall). Print the full-size mid-plane slab in `print/` on T3: a 10.8 mm slice through the stem's axis that shows its whole length, taper and flare and the metaphysis with its liner recess.

## Regulatory route

- Regulator: FDA 510(k) K250644 (2026-02)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/mid-plane-slab-11mm.stl` ([preview](print/mid-plane-slab-11mm.png)) | 90.3 x 37.5 x 10.8 | T3 | a 10.8 mm full-size slice through the stem axis, lying flat: the whole stem length, taper and flare, and the metaphysis with its liner recess |
