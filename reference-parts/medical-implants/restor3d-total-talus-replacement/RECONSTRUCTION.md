# restor3d Total Talus Replacement, 100 % size with suture hole (generic adult talus shape, CoCr): reconstruction

Replaces a collapsed or necrotic talus between the tibia, calcaneus and navicular, with polished joint surfaces and porous regions where soft tissue is sutured on.

Catalog row `restor3d-total-talus-replacement` in [`../catalog.md`](../catalog.md). Process LPBF (laser powder bed fusion), material CoCrMo. **Fidelity D**: the sources give no dimensions (each implant replicates the patient's talus, and GUDID states sizes only as a percentage of it); the envelope is a typical adult talus and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `restor3d-total-talus-replacement.step`, `restor3d-total-talus-replacement.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Summary of Safety and Probable Benefit, HDE H230003 restor3d Total Talus Replacement](https://www.accessdata.fda.gov/cdrh_docs/pdf23/H230003B.pdf) (FDA, 2023-11) | US-gov public record | FDA HDE summary: CoCr LPBF, patient-matched near replica of the talus, polished articular surfaces, porous suture-attachment regions, 4,500 N fatigue |
| S2 | [restor3d Total Talus Replacement H230003](https://www.fda.gov/medical-devices/recently-approved-devices/restor3d-total-talus-replacement-h230003) (FDA, 2023-11-17) | US-gov public record | approval record |
| S3 | [GUDID record 1102-13: Total Talus, With Suture Hole, 100%](https://api.fda.gov/device/udi.json?search=version_or_model_number:%221102-13%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | the modeled variant (100 % size, with a suture hole); the brand's records 1102-01 to 1102-05 and 1102-11 to 1102-15 give the size set 90, 95, 100, 105 and 110 %, with and without the suture hole |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Talar body as the intersection of two rounding ellipsoids, a cylindrical trochlear dome and two flat malleolar facets; ellipsoids added for the neck, the oval head (turned 20 deg medially), the posterior and lateral processes; a cylinder cut for the concave posterior calcaneal facet and a groove for the sulcus; scaled to the stated envelope, then a 2.5 mm suture hole drilled through the neck.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 54 mm | est.: typical adult talus length, 50-60 mm in published adult anatomy (not in the catalog sources; patient specific) | +-6 |
| `W` | 38 mm | est.: typical adult talus width with the lateral process, about 38-42 mm | +-5 |
| `H` | 29 mm | est.: typical adult talus height, about 28-32 mm from the dome to the underside | +-4 |
| `dome_r` | 21 mm | est.: sagittal radius of the trochlear dome, about 20-22 mm in adults | +-3 |
| `troch_w` | 30 mm | est.: width of the talar body between the malleolar facets (raw model, before scaling) | +-3 |
| `head_w` | 30 mm | est.: medial-lateral width of the talar head (oval about 30 x 21 mm), turned 20 deg medially on the neck | +-4 |
| `neck_turn` | 20 deg | est.: medial deviation of the neck and head in plan (adult range about 15-25 deg) | +-5 |
| `suture_d` | 2.5 mm | est.: diameter of the suture hole (S3 states the hole, not its size or place); drawn medial to lateral through the talar neck | +-1 |
| `size_step` | 5 % | S3 (stated): sizes 90, 95, 100, 105 and 110 % of the patient's talus | exact |

## What the evidence pins down

- CoCr (ASTM F75 powder) made by laser powder bed fusion, polished articulating surfaces (S1)
- sizes 90, 95, 100, 105 and 110 % of the patient's talus, with or without a suture hole (S3)

## Still guessed

- every dimension (a generic adult talus, 54 x 38 x 29 mm +-5) and the facet shapes
- suture hole size and position
- the porous regions
- **Plausible, not from evidence:** generic talus shape: cylindrical trochlear dome, flat malleolar facets, neck turned medially, convex oval head, rounded posterior process, lateral process, concave posterior calcaneal facet and sulcus
- **Plausible, not from evidence:** suture hole size and place (S3 states only that the variant has one)
- **Plausible, not from evidence:** porous suture pads are left out (no pore data in S1)

## Model and FT-1

- Bounding box 54.0 × 37.9 × 28.9 mm, volume 27.4 cm³ (227.0 g in CoCrMo by handbook density; 73.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.519x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.381 (up axis z, height 28.91 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.519 (up axis z, height 28.91 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.385 (up axis z, height 28.91 mm)
- Fine features: none flagged
- Full-size section that fits: An 11 mm thick horizontal slab of the lower body, printed flat.

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.51x, on D40 (39.8 mm, 15 mm tall). For a full-size piece, print the 11 mm slab of the lower body, `print/lower-slab-11mm.stl`, flat on T3.

## Regulatory route

- Regulator: FDA HDE H230003 (2023-11-17)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-slab-11mm.stl` ([preview](print/lower-slab-11mm.png)) | 53.8 x 37.9 x 10.8 | T3 | a 10.9 mm slab of the talus body at full size, printed flat: the curved underside that faces the calcaneus |
