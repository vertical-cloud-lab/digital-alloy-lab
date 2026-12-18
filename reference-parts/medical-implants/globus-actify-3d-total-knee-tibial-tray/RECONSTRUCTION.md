# Globus ACTIFY 3D tibial tray, mid size (about 70 x 46 mm, printed Ti-6Al-4V ELI; estimated envelope): reconstruction

The cementless tibial component of a total knee: it sits on the cut proximal tibia, bone grows into its porous underside and keel, and it locks the UHMWPE insert that the CoCr femoral component rides on.

Catalog row `globus-actify-3d-total-knee-tibial-tray` in [`../catalog.md`](../catalog.md). Process powder bed fusion per ASTM F3001 (AM; process not named), material Ti-6Al-4V ELI. **Fidelity D**: no dimensions or lattice numbers are published (S1, S2); the envelope is a typical mid-size tray and the keel a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `globus-actify-3d-total-knee-tibial-tray.step`, `globus-actify-3d-total-knee-tibial-tray.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K240669, ACTIFY 3D Total Knee System, ACTIFY Total Knee System](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K240669.pdf) (US FDA (510(k) summary), 2024-06-20) | US-gov public record | AM tray and patella base in Ti-6Al-4V ELI per ASTM F3001; cementless use; tests; no dimensions |
| S2 | [ACTIFY 3D Total Knee System](https://www.globusmedical.com/products/actify-3d-total-knee-system/) (Globus Medical, 2026) | copyrighted, cited only | product renders: a lattice-backed tray with a keel (shape only, no dimensions) |
| S3 | [510(k) summary K262251, ACTIFY Total Knee System, ACTIFY 3D Total Knee System (ACTIFY MC Tibial Insert)](https://www.accessdata.fda.gov/cdrh_docs/pdf26/K262251.pdf) (US FDA (510(k) summary), 2026-07-31) | US-gov public record | the system and its inserts (context only) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

medlib.tibial_baseplate: a kidney outline with a posterior notch extruded as the plate, an even-width locking rim, a tapered central keel and two wings.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 70 mm | est.: mediolateral width of a mid-size cementless tray (adult trays run about 60-82 mm); no size table is published | +-6 |
| `AP` | 46 mm | est.: anteroposterior depth, about 0.66 of ML for an average tibia | +-5 |
| `t_plate` | 4 mm | est.: plate thickness including the porous underside, typical of printed cementless trays | +-1 |
| `porous_layer` | 1 mm | est.: lattice depth on the underside (recorded only; drawn solid) | +-0.5 |
| `rim_h` | 3 mm | est.: peripheral rim that locks the UHMWPE insert | +-1 |
| `rim_w` | 1.5 mm | est.: rim wall | +-0.5 |
| `notch_w` | 14 mm | est.: posterior notch for the PCL | +-4 |
| `notch_d` | 8 mm | est.: notch depth | +-3 |
| `keel_d` | 14 mm | est.: keel (stem boss) diameter at the plate | +-3 |
| `keel_len` | 30 mm | est.: keel length below the plate | +-8 |
| `wing_span` | 34 mm | est.: span of the two keel wings at the plate | +-8 |
| `wing_t` | 2.5 mm | est.: wing thickness | +-1 |

## What the evidence pins down

- printed Ti-6Al-4V ELI per ASTM F3001 (S1)
- cementless tray with a lattice underside (S1, S2)

## Still guessed

- every dimension (no size table is public)
- keel or peg layout
- the lattice and its depth
- the patella base (not modeled)
- **Plausible, not from evidence:** symmetric outline about 70 x 46 mm with a PCL notch
- **Plausible, not from evidence:** 4 mm plate and 3 mm locking rim
- **Plausible, not from evidence:** central keel with two wings
- **Plausible, not from evidence:** the porous underside is drawn solid (no lattice numbers are published)

## Model and FT-1

- Bounding box 70.0 × 45.2 × 37.0 mm, volume 14.3 cm³ (63.5 g in Ti-6Al-4V ELI by handbook density; 38.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.405x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.297 (up axis z, height 37.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.405 (up axis z, height 37.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.297 (up axis z, height 37.0 mm)
- Fine features: none flagged
- Full-size section that fits: the tray cut 4 mm below the plate (plate, rim and keel root, about 70 x 46 x 11 mm) fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.40x, on D40 (39.8 mm, 15 mm tall). Worth printing at full size: the plate with its rim and the root of the keel, cut flat a few mm below the plate and laid rim up. Add a lattice coupon once Globus publishes pore size or porosity.

## Regulatory route

- Regulator: FDA 510(k) K240669 (2024-06-20); K262251 (2026-07-31)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/tray-and-keel-root-11mm.stl` ([preview](print/tray-and-keel-root-11mm.png)) | 70 x 45.2 x 10.9 | T3 | the whole tray at full size with the root 7.9 mm of its keel and pegs (cut flat there): the plate, its porous underside and the junction where the keel meets the plate |
