# restor3d Total Talus Replacement (generic adult talus envelope, CoCr): reconstruction

Replaces a collapsed or necrotic talus between the tibia, calcaneus and navicular, with polished joint surfaces and porous regions where soft tissue is sutured on.

Catalog row `restor3d-total-talus-replacement` in [`../catalog.md`](../catalog.md). Process LPBF (laser powder bed fusion), material CoCrMo. **Fidelity D**: the sources give no dimensions (patient specific); the envelope is a typical adult talus and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `restor3d-total-talus-replacement.step`, `restor3d-total-talus-replacement.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Summary of Safety and Probable Benefit, HDE H230003 restor3d Total Talus Replacement](https://www.accessdata.fda.gov/cdrh_docs/pdf23/H230003B.pdf) (FDA, 2023-11) | US-gov public record | FDA HDE summary: CoCr LPBF, patient-matched, up to 10 % size steps, 4,500 N fatigue |
| S2 | [restor3d Total Talus Replacement H230003](https://www.fda.gov/medical-devices/recently-approved-devices/restor3d-total-talus-replacement-h230003) (FDA, 2023-11-17) | US-gov public record | approval record |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Five to seven elliptical sections lofted along the anterior-posterior axis, a cylindrical trochlear dome added on top, the underside flattened, then scaled to the stated envelope.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 54 mm | est.: typical adult talus length 50-60 mm (anatomy literature; not in the catalog sources) | +-6 |
| `W` | 38 mm | est.: typical adult talus width about 40 mm | +-5 |
| `H` | 29 mm | est.: typical adult talus height 30-35 mm, taken low because the underside is flattened | +-4 |
| `dome_r` | 22 mm | est.: sagittal radius of the trochlear dome | +-5 |
| `under_flat` | 11 mm | est.: depth below the body axis at which the underside is flattened | +-3 |
| `size_set` | 10 % | S1 (stated): small, nominal and large, up to 10 % either way | exact |

## What the evidence pins down

- CoCr (ASTM F75 powder) made by laser powder bed fusion, polished articulating surfaces
- size steps of about 10 % above and below nominal

## Still guessed

- every dimension (a generic adult talus, 54 x 38 x 29 mm +-5), the facet shapes, the porous regions
- **Plausible, not from evidence:** talus-like body, convex trochlear dome, head and neck forward, flattened underside
- **Plausible, not from evidence:** porous suture pads are left out (no pore data in S1)

## Model and FT-1

- Bounding box 54.0 × 37.9 × 29.0 mm, volume 35.8 cm³ (296.8 g in CoCrMo by handbook density; 95.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.517x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.379 (up axis z, height 29.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.517 (up axis z, height 29.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.363 (up axis y, height 37.93 mm)
- Fine features: none flagged
- Full-size section that fits: A 10 mm thick horizontal slab of the lower body, printed flat.

## Printing it on FT-1

About 54 x 38 x 29 mm, taller than FT-1's 11 mm build: print a 0.35-scale copy, or the lower 10 mm slab of the body lying flat.

## Regulatory route

- Regulator: FDA HDE H230003 (2023-11-17)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-slab-11mm.stl` ([preview](print/lower-slab-11mm.png)) | 54 x 37.5 x 10.8 | T3 | a 10.9 mm slab of the talus body at full size, printed flat: the curved underside that faces the calcaneus |
