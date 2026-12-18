# Additive Orthopaedics Patient Specific Talus Spacer, nominal CoCr (generic adult talus shape): reconstruction

Replaces a collapsed talus in the ankle, between the tibia above and the calcaneus and navicular below and in front, as a polished spacer with no fixation, so the joint keeps motion.

Catalog row `additive-orthopaedics-patient-specific-talus-spacer` in [`../catalog.md`](../catalog.md). Process LPBF (laser powder bed fusion), material CoCrMo. **Fidelity D**: the sources give no dimensions (each spacer replicates the patient's talus, and GUDID states only Small, Nominal and Large); the envelope is a typical adult talus and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `additive-orthopaedics-patient-specific-talus-spacer.step`, `additive-orthopaedics-patient-specific-talus-spacer.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Summary of Safety and Probable Benefit, HDE H200001 Patient Specific Talus Spacer](https://www.accessdata.fda.gov/cdrh_docs/pdf20/H200001B.pdf) (FDA, 2021-02) | US-gov public record | FDA HDE summary: CoCr, laser powder bed fusion, polished replica of the patient's talus, three builds per case at 100, 90 and 110 % |
| S2 | [FDA HDE database record H200001](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfhde/hde.cfm?id=H200001) (FDA, 2021-02-17) | US-gov public record | approval record |
| S3 | [GUDID record AOPSTSXXXXN: Patient Specific Talus Spacer, Nominal, CoCr](https://api.fda.gov/device/udi.json?search=version_or_model_number.exact:%22AOPSTSXXXXN%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | the modeled variant (nominal size, CoCr); the brand's other records give Small and Large sizes and titanium versions (-TI), plus nylon trials |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Talar body as the intersection of two rounding ellipsoids, a cylindrical trochlear dome and two flat malleolar facets; ellipsoids added for the neck, the oval head (turned 20 deg medially), the posterior and lateral processes; a cylinder cut for the concave posterior calcaneal facet and a groove for the sulcus; then scaled to the stated envelope. No holes: the spacer has no fixation.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 50 mm | est.: typical adult talus length, 50-60 mm in published adult anatomy (research hints: 50 +-8; not in the catalog sources; patient specific) | +-8 |
| `W` | 38 mm | est.: typical adult talus width with the lateral process (research hints) | +-6 |
| `H` | 30 mm | est.: typical adult talus height from the dome to the underside (research hints) | +-5 |
| `dome_r` | 21 mm | est.: sagittal radius of the trochlear dome, about 20-22 mm in adults | +-3 |
| `troch_w` | 30 mm | est.: width of the talar body between the malleolar facets (raw model, before scaling) | +-3 |
| `head_w` | 30 mm | est.: medial-lateral width of the talar head (oval about 30 x 20 mm), turned 20 deg medially on the neck | +-4 |
| `neck_turn` | 20 deg | est.: medial deviation of the neck and head in plan (adult range about 15-25 deg) | +-5 |
| `size_set` | 10 % | S1 (stated): three builds per case at 100, 90 and 110 %; S3 lists them as Nominal, Small and Large | exact |

## What the evidence pins down

- CoCr (ASTM F75 powder) made by laser powder bed fusion, a polished replica of the patient's talus with no fixation (S1)
- three sizes per case, 90, 100 and 110 % (S1), listed as Small, Nominal and Large in CoCr or titanium (S3)

## Still guessed

- every dimension (a generic adult talus, 50 x 38 x 30 mm +-6) and the facet shapes
- **Plausible, not from evidence:** generic talus shape: cylindrical trochlear dome, flat malleolar facets, neck turned medially, convex oval head, rounded posterior process, lateral process, concave posterior calcaneal facet and sulcus

## Model and FT-1

- Bounding box 50.0 × 37.9 × 29.9 mm, volume 26.4 cm³ (218.4 g in CoCrMo by handbook density; 70.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.502x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.368 (up axis z, height 29.91 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.502 (up axis z, height 29.91 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.414 (up axis z, height 29.91 mm)
- Fine features: none flagged
- Full-size section that fits: An 11 mm thick horizontal slab of the lower body, printed flat.

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.50x, on D40 (39.8 mm, 15 mm tall). For a full-size piece, print the 11 mm slab of the lower body, `print/lower-slab-11mm.stl`, flat on T3.

## Regulatory route

- Regulator: FDA HDE H200001 (2021-02-17)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-slab-11mm.stl` ([preview](print/lower-slab-11mm.png)) | 43.1 x 36.6 x 10.9 | T3 | a 10.9 mm slab of the talus body at full size, printed flat: the curved underside that faces the calcaneus |
