# Optimotion Blue porous tibial baseplate, size 4 (about 71 x 47 mm, printed Ti-6Al-4V; estimated envelope): reconstruction

The tibial component of the Optimotion Blue total knee, cemented or cementless: it sits on the cut proximal tibia, bone grows into its printed porous underside, a stem extension or plug fits its central boss, and it locks the vitamin E polyethylene insert.

Catalog row `optimotion-blue-total-knee-am-porous-tibial-baseplate-and-patella` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V. **Fidelity D**: the summaries (S1, S2) give size counts and features but no dimensions; the envelope is a typical mid-size tray

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `optimotion-blue-total-knee-am-porous-tibial-baseplate-and-patella.step`, `optimotion-blue-total-knee-am-porous-tibial-baseplate-and-patella.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K191084, Optimotion Blue Total Knee System](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K191084.pdf) (US FDA (510(k) summary), 2020-04-07) | US-gov public record | printed porous Ti-6Al-4V tibial tray, eight tray sizes, locking mechanism for the insert, stem extensions and tibial plug |
| S2 | [510(k) summary K220049, Optimotion Implants Porous Metal-Backed Patella](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K220049.pdf) (US FDA (510(k) summary), 2022-03-14) | US-gov public record | the separate AM porous metal-backed patella (three pegs, CP Ti); not modeled |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

medlib.tibial_baseplate for the plate and locking rim, plus a chamfered cylindrical stem boss with a blind bore from its tip and two tapered wings, in plain CadQuery.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 71 mm | est.: mediolateral width of size 4 of 8 (adult trays run about 60-82 mm); no size table is published | +-6 |
| `AP` | 47 mm | est.: anteroposterior depth, about 0.66 of ML | +-5 |
| `t_plate` | 4 mm | est.: plate thickness including the porous underside | +-1 |
| `porous_layer` | 1 mm | est.: lattice depth on the underside (recorded only; drawn solid) | +-0.5 |
| `rim_h` | 3 mm | est.: peripheral rim of the insert locking mechanism (S1 names the mechanism, not its form) | +-1 |
| `rim_w` | 1.5 mm | est.: rim wall | +-0.5 |
| `notch_w` | 14 mm | est.: posterior notch for the PCL | +-4 |
| `notch_d` | 8 mm | est.: notch depth | +-3 |
| `boss_d` | 16 mm | est.: stem boss diameter (takes the stem extension or plug, S1) | +-3 |
| `boss_len` | 26 mm | est.: stem boss length below the plate | +-6 |
| `bore_d` | 10 mm | est.: bore in the boss for the stem extension taper or plug | +-2 |
| `bore_depth` | 16 mm | est.: bore depth from the boss tip | +-5 |
| `wing_span` | 36 mm | est.: span of the two wings at the plate | +-8 |
| `wing_t` | 2.5 mm | est.: wing thickness | +-1 |

## What the evidence pins down

- printed porous Ti-6Al-4V tray (S1)
- eight tray sizes (S1)
- the tray takes stem extensions and a tibial plug (S1)

## Still guessed

- every dimension
- the boss, bore and wing geometry
- the lattice and its depth
- the printed patella back (S2; not modeled)
- **Plausible, not from evidence:** symmetric outline about 71 x 47 mm with a PCL notch
- **Plausible, not from evidence:** 4 mm plate, 3 mm locking rim
- **Plausible, not from evidence:** 16 mm stem boss with a 10 mm bore for the stem extension or plug
- **Plausible, not from evidence:** two wings
- **Plausible, not from evidence:** the porous underside is drawn solid

## Model and FT-1

- Bounding box 71.0 × 46.4 × 33.0 mm, volume 15.3 cm³ (68.0 g in Ti-6Al-4V by handbook density; 41.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.455x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.333 (up axis z, height 32.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.455 (up axis z, height 32.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.293 (up axis z, height 32.99 mm)
- Fine features: none flagged
- Full-size section that fits: the tray cut 4 mm below the plate (plate, rim and boss root, about 71 x 46 x 11 mm) fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.45x, on D40 (39.8 mm, 15 mm tall). Worth printing at full size: the plate with its rim and the root of the stem boss, cut flat a few mm below the plate and laid rim up.

## Regulatory route

- Regulator: FDA 510(k) K191084 (2020-04-07); K220049 (2022-03-14)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/tray-and-keel-root-11mm.stl` ([preview](print/tray-and-keel-root-11mm.png)) | 71 x 46.4 x 10.9 | T3 | the whole tray at full size with the root 7.9 mm of its keel and pegs (cut flat there): the plate, its porous underside and the junction where the keel meets the plate |
