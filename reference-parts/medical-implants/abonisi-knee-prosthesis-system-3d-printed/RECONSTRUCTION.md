# Abonisi printed tibial tray with trabecular porous underside, mid size (about 70 x 46 mm; estimated envelope): reconstruction

The tibial component of a primary total knee: it sits on the cut proximal tibia, bone grows into its trabecular porous underside, and it locks the polyethylene insert that the printed femoral condyle rides on.

Catalog row `abonisi-knee-prosthesis-system-3d-printed` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V. **Fidelity D**: the NMPA notice (S1) states only that the trays are printed with a trabecular porous interface; no dimensions or alloy are published, so the envelope is a typical mid-size tray

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `abonisi-knee-prosthesis-system-3d-printed.step`, `abonisi-knee-prosthesis-system-3d-printed.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Knee Prosthesis System approved](https://english.nmpa.gov.cn/2025-02/19/c_1073670.htm) (NMPA (English site), 2025-02-19) | government public notice, cited only | printed femoral condyles and tibial trays with a trabecular porous bone interface; primary TKA indication (no dimensions or alloy) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

medlib.tibial_baseplate: a kidney outline with a posterior notch extruded as the plate, an even-width locking rim, a tapered central keel and two wings.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 70 mm | est.: mediolateral width of a mid-size tray (adult trays run about 60-82 mm); no sizes are published | +-6 |
| `AP` | 46 mm | est.: anteroposterior depth, about 0.66 of ML | +-5 |
| `t_plate` | 4 mm | est.: plate thickness including the trabecular underside | +-1 |
| `porous_layer` | 1 mm | est.: depth of the trabecular layer (recorded only; drawn solid) | +-0.5 |
| `rim_h` | 3 mm | est.: peripheral rim that locks the polyethylene insert | +-1 |
| `rim_w` | 1.5 mm | est.: rim wall | +-0.5 |
| `notch_w` | 14 mm | est.: posterior notch for the PCL | +-4 |
| `notch_d` | 8 mm | est.: notch depth | +-3 |
| `keel_d` | 14 mm | est.: keel diameter at the plate | +-3 |
| `keel_len` | 30 mm | est.: keel length below the plate | +-8 |
| `wing_span` | 34 mm | est.: span of the two keel wings at the plate | +-8 |
| `wing_t` | 2.5 mm | est.: wing thickness | +-1 |

## What the evidence pins down

- the tibial tray is printed with a trabecular porous bone interface (S1)
- primary total knee, cementless biological fixation (S1)

## Still guessed

- every dimension
- the alloy
- keel or peg layout
- the trabecular structure
- the printed femoral condyle (not modeled)
- **Plausible, not from evidence:** symmetric outline about 70 x 46 mm with a PCL notch
- **Plausible, not from evidence:** 4 mm plate, 3 mm locking rim
- **Plausible, not from evidence:** central keel with two wings
- **Plausible, not from evidence:** the trabecular underside is drawn solid
- **Plausible, not from evidence:** Ti-6Al-4V (est.; the alloy is not published)

## Model and FT-1

- Bounding box 70.0 × 45.2 × 37.0 mm, volume 14.3 cm³ (63.5 g in Ti-6Al-4V by handbook density; 38.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.405x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.297 (up axis z, height 37.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.405 (up axis z, height 37.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.297 (up axis z, height 37.0 mm)
- Fine features: none flagged
- Full-size section that fits: the tray cut 4 mm below the plate (plate, rim and keel root, about 70 x 46 x 11 mm) fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.40x, on D40 (39.8 mm, 15 mm tall). Worth printing at full size: the plate with its rim and the root of the keel, cut flat a few mm below the plate and laid rim up.

## Regulatory route

- Regulator: NMPA (China) Class III, 2025

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/tray-and-keel-root-11mm.stl` ([preview](print/tray-and-keel-root-11mm.png)) | 70 x 45.2 x 10.9 | T3 | the whole tray at full size with the root 7.9 mm of its keel and pegs (cut flat there): the plate, its porous underside and the junction where the keel meets the plate |
