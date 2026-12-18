# Maxx Freedom Porous Tibial Base Plate, size 4 (about 70 x 47 mm asymmetric, EBM Ti-6Al-4V ELI; estimated envelope): reconstruction

The tibial component of the Freedom total knee, cemented or cementless: it sits on the cut proximal tibia, bone grows into its porous distal face and keel, and it locks the polyethylene liner the femoral component rides on.

Catalog row `maxx-freedom-porous-tibial-base-plate` in [`../catalog.md`](../catalog.md). Process EBM plus CNC machining, material Ti-6Al-4V ELI. **Fidelity D**: only the size count and the asymmetry are published (S1, S3); the size-4 envelope is a typical asymmetric tray and the keel a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `maxx-freedom-porous-tibial-base-plate.step`, `maxx-freedom-porous-tibial-base-plate.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K241597, Freedom Total Knee System - Porous Tibial Base Plate](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K241597.pdf) (US FDA (510(k) summary), 2025-02-13) | US-gov public record | EBM printing plus machining, Ti-6Al-4V ELI per ASTM F3001, eight asymmetric sizes left and right, porous distal face |
| S2 | [510(k) summary K252777, Freedom Metaphyseal Cone Implants](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K252777.pdf) (US FDA (510(k) summary), 2025-10-31) | US-gov public record | the baseplate has fins/keel that pass through the Freedom cones' 12 mm relief slots; same vendor |
| S3 | [GUDID records for Maxx Orthopedics Freedom porous base plates (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=company_name:"Maxx+Orthopedics"+AND+device_description:"porous") (US FDA / NLM GUDID, 2026-12) | US-gov public record | catalog numbers: Porous Tibial Base Plate, left and right, sizes 1-8 (no dimensions) |
| S4 | [510(k) summary K253314, Freedom Infinia Total Knee System](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K253314.pdf) (US FDA (510(k) summary), 2025-10-29) | US-gov public record | an added brand, Freedom Infinia, the same as the Freedom predicates in design, dimensions, materials and manufacturing; its porous tibial base plates are additively manufactured Ti-6Al-4V ELI |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Asymmetric outline (shared anterior half, posterior depth graded from the medial to the lateral plateau, PCL notch) extruded as the plate, an even-width locking rim from a 2D offset, and a tapered keel with two fins, all in plain CadQuery.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 70 mm | est.: mediolateral width of size 4 of 8 (adult trays run about 60-82 mm); no size table is published | +-6 |
| `AP_med` | 47 mm | est.: depth of the medial plateau (the deeper side of an asymmetric tray) | +-5 |
| `AP_lat` | 42 mm | est.: depth of the lateral plateau, about 10 % shorter than the medial one on asymmetric trays | +-4 |
| `t_plate` | 4 mm | est.: plate thickness including the porous distal face | +-1 |
| `porous_layer` | 1 mm | est.: lattice depth on the distal face (recorded only; drawn solid) | +-0.5 |
| `rim_h` | 3 mm | est.: peripheral rim that locks the tibial liner | +-1 |
| `rim_w` | 1.5 mm | est.: rim wall | +-0.5 |
| `notch_w` | 15 mm | est.: posterior notch for the PCL | +-4 |
| `notch_d` | 8 mm | est.: notch depth | +-3 |
| `keel_d` | 15 mm | est.: keel diameter at the plate | +-3 |
| `keel_len` | 32 mm | est.: keel length below the plate | +-8 |
| `wing_span` | 38 mm | est.: span of the two fins at the plate (fins narrower than the cones' 12 mm slots, S2) | +-8 |
| `wing_t` | 2.5 mm | est.: fin thickness | +-1 |

## What the evidence pins down

- eight asymmetric sizes, left and right (S1, S3)
- EBM Ti-6Al-4V ELI with a porous distal face, machined after printing (S1, S2)
- the baseplate carries fins/keel (S2)

## Still guessed

- every dimension
- keel and fin geometry
- lattice type, pore size and porosity
- the liner locking detail
- **Plausible, not from evidence:** asymmetric outline 70 mm wide, medial plateau 47 mm deep, lateral 42 mm
- **Plausible, not from evidence:** 4 mm plate, 3 mm locking rim
- **Plausible, not from evidence:** central keel with two fins
- **Plausible, not from evidence:** the porous distal face is drawn solid

## Model and FT-1

- Bounding box 70.0 × 46.2 × 39.0 mm, volume 15.3 cm³ (67.8 g in Ti-6Al-4V ELI by handbook density; 40.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.385x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.282 (up axis z, height 39.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.385 (up axis z, height 39.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.296 (up axis z, height 39.0 mm)
- Fine features: none flagged
- Full-size section that fits: the tray cut 4 mm below the plate (plate, rim and keel root, about 70 x 46 x 11 mm) fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.38x, on D40 (39.8 mm, 15 mm tall). Worth printing at full size: the plate with its rim and the root of the keel, cut flat a few mm below the plate and laid rim up, which shows the asymmetry.

## Regulatory route

- Regulator: FDA 510(k) K241597 (2025-02-13); K253314 (2025-10-29)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/tray-and-keel-root-11mm.stl` ([preview](print/tray-and-keel-root-11mm.png)) | 70 x 46.2 x 10.9 | T3 | the whole tray at full size with the root 7.9 mm of its keel and pegs (cut flat there): the plate, its porous underside and the junction where the keel meets the plate |
