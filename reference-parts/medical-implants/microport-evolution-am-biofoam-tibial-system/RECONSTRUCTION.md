# MicroPort EVOLUTION AM BIOFOAM tibial base, size 4 without screw holes (one piece with keel, printed Ti-6Al-4V; estimated envelope): reconstruction

The tibial component of the EVOLUTION total knee for cementless use: it sits on the cut proximal tibia, bone grows into its porous underside, keel and spikes, and it locks the polyethylene insert the femoral component rides on.

Catalog row `microport-evolution-am-biofoam-tibial-system` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V. **Fidelity D**: S1 gives only the size range and the one-piece tray-plus-keel layout; the size-4 envelope, keel and spikes are typical values

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `microport-evolution-am-biofoam-tibial-system.step`, `microport-evolution-am-biofoam-tibial-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K253728, EVOLUTION AM BIOFOAM Tibial System](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K253728.pdf) (US FDA (510(k) summary), 2026-08-21) | US-gov public record | additive manufacturing of Ti-6Al-4V, one-piece tray with integrated keel, 11 sizes left and right, with and without screw holes, fixation spikes, no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Tray outline (shared anterior half, posterior depth graded across the PCL notch) extruded as the plate, an even-width locking rim from a 2D offset, a tapered keel with two fins and four conical spikes, all in plain CadQuery.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 70 mm | est.: mediolateral width of size 4 of 11 (adult trays run about 60-82 mm); no size table is published | +-6 |
| `AP_med` | 46 mm | est.: depth of the medial plateau | +-5 |
| `AP_lat` | 44 mm | est.: depth of the lateral plateau; S1 does not say whether the tray is symmetric, so the two sides differ only slightly | +-5 |
| `t_plate` | 4 mm | est.: plate thickness including the BIOFOAM porous underside | +-1 |
| `porous_layer` | 1.5 mm | est.: BIOFOAM porous depth on the underside (recorded only; drawn solid) | +-0.7 |
| `rim_h` | 3 mm | est.: peripheral rim that locks the tibial insert | +-1 |
| `rim_w` | 1.5 mm | est.: rim wall | +-0.5 |
| `notch_w` | 16 mm | est.: posterior notch for the PCL | +-4 |
| `notch_d` | 8 mm | est.: notch depth | +-3 |
| `keel_d` | 16 mm | est.: keel diameter at the plate | +-3 |
| `keel_len` | 35 mm | est.: integrated keel length below the plate | +-8 |
| `wing_span` | 40 mm | est.: span of the two keel fins at the plate | +-8 |
| `wing_t` | 2.5 mm | est.: fin thickness | +-1 |
| `spike_d` | 4 mm | est.: fixation spike diameter at the plate (S1 names spikes, not their size) | +-1.5 |
| `spike_len` | 7 mm | est.: fixation spike length | +-3 |
| `spike_x` | 20 mm | est.: spike offset from the midline, one per plateau | +-5 |
| `spike_y` | 10 mm | est.: spike offset front and back of the keel axis | +-5 |

## What the evidence pins down

- 11 sizes (1-8, 2+, 6+, 8+), left and right, with and without screw holes (S1)
- one printed piece: tray plus integrated keel, same geometry as the predicate's assembled base and keel (S1)
- Ti-6Al-4V, additively manufactured, with fixation spikes (S1)

## Still guessed

- every dimension
- keel, fin and spike geometry
- whether the outline is symmetric
- BIOFOAM pore size and porosity
- the insert locking detail
- **Plausible, not from evidence:** tray 70 mm wide and about 46 mm deep, PCL notch
- **Plausible, not from evidence:** 4 mm plate, 3 mm locking rim
- **Plausible, not from evidence:** integrated tapered keel with two fins and four short spikes
- **Plausible, not from evidence:** the BIOFOAM porous underside is drawn solid

## Model and FT-1

- Bounding box 70.0 × 45.3 × 42.0 mm, volume 16.6 cm³ (73.4 g in Ti-6Al-4V by handbook density; 44.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.357x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.262 (up axis z, height 42.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.357 (up axis z, height 42.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.297 (up axis z, height 42.0 mm)
- Fine features: none flagged
- Full-size section that fits: the tray cut 3.9 mm below its underside (plate, rim and the roots of the keel and spikes, 70 x 45 x 10.9 mm) fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.35x, on D40 (39.8 mm, 15 mm tall). Print the full-size piece in `print/` on T3, rim up: the whole 70 x 45 mm tray with its locking rim, cut flat 3.9 mm below its underside so it keeps the roots of the keel, fins and spikes (70 x 45 x 10.9 mm). It shows the plate and where the integrated keel meets it; the porous underside is drawn solid.

## Regulatory route

- Regulator: FDA 510(k) K253728 (2026-08)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/tray-and-keel-root-11mm.stl` ([preview](print/tray-and-keel-root-11mm.png)) | 70 x 45.3 x 10.9 | T3 | the whole tray at full size with the root 7.9 mm of its keel and pegs (cut flat there): the plate, its porous underside and the junction where the keel meets the plate |
