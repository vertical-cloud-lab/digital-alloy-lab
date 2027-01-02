# BowTie Implant 90-JFA-100040: SI joint interarticular implant, 40 mm long (3D-printed Ti-6Al-4V ELI): reconstruction

Impacted into the sacroiliac joint line so one lobe sits in the sacrum and the other in the ilium; with the machined iliac and transfix screws it holds the joint while it fuses.

Catalog row `sail-fusion-bowtie-si` in [`../catalog.md`](../catalog.md). Process Additive manufacturing (powder bed fusion type not stated), material Ti-6Al-4V ELI. **Fidelity C**: the modeled implant's length is stated in its GUDID record (S4, 90-JFA-100040); the bowtie cross-section, height, widths, nose and windows are estimates, as no drawing or size table is published

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `sail-fusion-bowtie-si.step`, `sail-fusion-bowtie-si.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K232149: BowTie SI Joint Fusion System](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K232149.pdf) (US FDA (applicant Sail Fusion, LLC), 2024-04-20) | US-gov public record | device description, material and manufacturing method, performance tests, predicates |
| S2 | [openFDA 510(k) database records](https://api.fda.gov/device/510k.json?search=applicant:%22Sail%20Fusion%22) (US FDA (openFDA), 2026-12-17) | US-gov public record | K-numbers, decision dates, product codes |
| S3 | [GUDID records (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22BowTie%22) (US FDA / NLM AccessGUDID, 2026-12-17) | US-gov public record | catalog sizes in device descriptions |
| S4 | [GUDID record 90-JFA-100040: BowTie Implant, Left, 40mm](https://api.fda.gov/device/udi.json?search=version_or_model_number:%2290-JFA-100040%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | length (40 mm) of the modeled implant; the implant records run 30-50 mm in 5 mm steps, left and right handed, all under K232149 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A six-point bowtie outline in the YZ plane extruded 40 mm along x, a tapered nose cut at the leading end, and three graft windows cut normal to the joint plane.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 40 mm | S4 GUDID 90-JFA-100040 (stated: 40mm) | exact |
| `height` | 14 mm | est.: across the joint line, about 7 mm into the sacrum and 7 mm into the ilium | +-30 % |
| `wing_w` | 12 mm | est.: width of each lobe of the bowtie, sized to an SI joint gap prepared with a box cutter | +-30 % |
| `waist_w` | 5 mm | est.: the narrow waist that sits in the joint line | +-40 % |
| `tip_len` | 6 mm | est.: tapered leading end for impaction | +-50 % |
| `window_d` | 3 mm | est.: graft windows through the waist, leaving 1 mm walls each side | +-30 % |

## What the evidence pins down

- length 40 mm (S4 GUDID 90-JFA-100040: BowTie Implant, Left, 40mm)
- the printed part is the interarticular component, Ti-6Al-4V ELI per ASTM F3001; the screws are machined (S1)

## Still guessed

- cross-section shape and size (height, lobe and waist widths)
- how the transfix screw engages the implant
- nose and windows
- handedness (left and right versions exist; the difference is not published)
- porous surface
- **Plausible, not from evidence:** a bowtie cross-section (two lobes meeting at a waist on the joint line), read from the product's name
- **Plausible, not from evidence:** tapered leading end
- **Plausible, not from evidence:** graft windows
- **Plausible, not from evidence:** the porous surface (S1 lists ASTM F1854 porous coating characterization) is drawn solid
- **Plausible, not from evidence:** the machined iliac and transfix screws are not modeled

## Model and FT-1

- Bounding box 40.0 × 12.0 × 14.0 mm, volume 4.1 cm³ (18.2 g in Ti-6Al-4V ELI by handbook density; 11.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.917x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.917 (up axis y, height 12.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.871 (up axis z, height 14.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.506 (up axis z, height 14.0 mm)
- Fine features: none flagged

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.91x, on T3 (112 x 51 mm, 11 mm tall). Lay it on one lobe's flat face; the waist, the nose and the windows are the features to check.

## Regulatory route

- Regulator: FDA 510(k) K232149 (2024-04)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-slab-11mm.stl` ([preview](print/lower-slab-11mm.png)) | 40 x 12 x 10.8 | T3 | the lower 10.9 mm of the implant at full size, cut flat: one lobe, the waist, the tapered nose and the graft windows |
