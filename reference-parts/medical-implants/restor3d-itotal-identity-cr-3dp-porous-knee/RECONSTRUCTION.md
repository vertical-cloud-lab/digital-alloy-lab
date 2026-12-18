# restor3d iTotal Identity CR 3DP porous knee, tibial tray, typical 70 x 46 mm (AM Ti-6Al-4V, K243768): reconstruction

The tibial half of a total knee: fixed cementlessly to the resected top of the tibia by bone ingrowth into its porous underside and its keel, it holds the polyethylene insert that the CoCrMo femoral component rolls and slides on.

Catalog row `restor3d-itotal-identity-cr-3dp-porous-knee` in [`../catalog.md`](../catalog.md). Process powder bed fusion (S1: additive manufacturing with TIDAL Technology; laser or electron beam not named), material Ti-6Al-4V. **Fidelity D**: the tray is patient specific and S1 states no dimensions; this is a typical mid-size tray of its class

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `restor3d-itotal-identity-cr-3dp-porous-knee.step`, `restor3d-itotal-identity-cr-3dp-porous-knee.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [iTotal Identity CR 3DP Porous Knee 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K243768.pdf) (US FDA, 2025-05-19) | US-gov public record | patient-specific cementless CR knee: CoCrMo femur, Ti-6Al-4V tibial tray and porous Ti-6Al-4V patellar backing, made with TIDAL Technology (additive); no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Kidney outline with a posterior notch extruded 4 mm, a 3 mm locking rim on top and a tapered keel with wings below (medlib.tibial_baseplate).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 70 mm | est.: mediolateral width of a mid-size tray (patient specific; no sizes in S1) | +-8 |
| `AP` | 46 mm | est.: anteroposterior depth, about 0.66 of ML for an average tibia | +-6 |
| `t_plate` | 4 mm | est.: tray plate thickness including the porous underside | +-1 |
| `rim_h` | 3 mm | est.: peripheral rim that locks the polyethylene insert | +-1 |
| `rim_w` | 1.5 mm | est. | +-0.5 |
| `keel_d` | 14 mm | est.: keel diameter at the plate | +-3 |
| `keel_len` | 28 mm | est.: keel length below the plate | +-8 |
| `wing_span` | 36 mm | est.: span of the keel wings at the plate | +-8 |
| `wing_t` | 2.5 mm | est.: wing thickness | +-1 |
| `notch_w` | 14 mm | est.: posterior notch for the retained PCL | +-4 |
| `notch_d` | 9 mm | est. | +-3 |

## What the evidence pins down

- cementless CR knee with an additively manufactured Ti-6Al-4V tibial tray (S1)

## Still guessed

- outline and size (patient specific)
- fixation features (keel, pegs)
- locking rim
- porous layer (thickness, pore size, porosity)
- **Plausible, not from evidence:** 70 x 46 mm symmetric kidney outline with a PCL notch (a real tray is shaped to the patient's tibia)
- **Plausible, not from evidence:** keel with wings
- **Plausible, not from evidence:** insert-locking rim
- **Plausible, not from evidence:** the porous underside is drawn solid

## Model and FT-1

- Bounding box 70.0 × 45.1 × 35.0 mm, volume 14.1 cm³ (62.5 g in Ti-6Al-4V by handbook density; 37.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.429x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.314 (up axis z, height 35.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.429 (up axis z, height 35.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.297 (up axis z, height 35.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole plate with the first 4 mm of the keel, 11 mm tall, fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.42x, on D40 (39.8 mm, 15 mm tall). Print the tray-and-keel-root-11mm piece (the whole tray at full size with the root of its keel and pegs, cut flat) on T3.

## Regulatory route

- Regulator: FDA 510(k) K243768 (2025-05-19)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/tray-and-keel-root-11mm.stl` ([preview](print/tray-and-keel-root-11mm.png)) | 70 x 45.1 x 10.9 | T3 | the whole tray at full size with the root 7.9 mm of its keel and pegs (cut flat there): the plate, its porous underside and the junction where the keel meets the plate |
