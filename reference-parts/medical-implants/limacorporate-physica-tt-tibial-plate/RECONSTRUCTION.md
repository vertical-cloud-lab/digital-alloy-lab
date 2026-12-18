# LimaCorporate Physica TT Tibial Plate, size #5 (about 70 x 46 mm, EBM Ti-6Al-4V, two pegs and a spike; estimated envelope): reconstruction

The cementless tibial component of the Physica knee: it sits on the cut proximal tibia with no central keel, held by two pegs, a spike and bone ingrowth into its Trabecular Titanium underside, and it locks the polyethylene liner.

Catalog row `limacorporate-physica-tt-tibial-plate` in [`../catalog.md`](../catalog.md). Process EBM (Trabecular Titanium), material Ti-6Al-4V. **Fidelity D**: the peg and spike count and the absence of a keel are stated (S2), but no dimensions are published; the envelope is a typical mid-size tray

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `limacorporate-physica-tt-tibial-plate.step`, `limacorporate-physica-tt-tibial-plate.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K201084, Physica system (TT Tibial Plate and crosslinked vitamin E liners and patellae)](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K201084.pdf) (US FDA (510(k) summary), 2020-12-14) | US-gov public record | uncemented TT plate, indications, predicates (no dimensions) |
| S2 | [Physica TT Tibial Plate](https://limacorporate.com/en/product-detail/298/physica-tt-tibial-plate.html) (LimaCorporate, 2026) | copyrighted, cited only | layout: two pegs and one spike, no keel; Trabecular Titanium bone interface |
| S3 | [GUDID records for PHYSICA TT (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:"PHYSICA TT") (US FDA / NLM GUDID, 2026-12) | US-gov public record | ten sizes #1-#10 and the material entry Ti6Al4V EBM |
| S4 | [LimaCorporate Announces 1st Surgery Using Physica System Trabecular Titanium Tibial Plate](https://prnewswire.com/news-releases/limacorporate-announces-1st-surgery-using-physica-system-trabecular-titanium-tibial-plate-301290202.html) (LimaCorporate via PR Newswire, 2021-05-13) | copyrighted, cited only | first surgery (context only) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

medlib.tibial_baseplate without a keel: kidney outline with a posterior notch, even-width locking rim, two tapered pegs; a tapered spike added at the front of the midline.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ML` | 70 mm | est.: mediolateral width of size #5 of 10 (adult trays run about 60-82 mm); no size table is published | +-6 |
| `AP` | 46 mm | est.: anteroposterior depth, about 0.66 of ML | +-5 |
| `t_plate` | 4 mm | est.: plate thickness including the Trabecular Titanium underside | +-1 |
| `rim_h` | 3 mm | est.: peripheral rim that locks the liner | +-1 |
| `rim_w` | 1.5 mm | est.: rim wall | +-0.5 |
| `notch_w` | 14 mm | est.: posterior notch for the PCL | +-4 |
| `notch_d` | 8 mm | est.: notch depth | +-3 |
| `n_pegs` | 2 count | S2 (stated: two pegs) | exact |
| `peg_d` | 8 mm | est.: peg root diameter | +-2 |
| `peg_len` | 12 mm | est.: peg length below the plate | +-3 |
| `peg_x` | 19 mm | est.: pegs under the centers of the medial and lateral plateaus | +-4 |
| `n_spikes` | 1 count | S2 (stated: one spike) | exact |
| `spike_d` | 5 mm | est.: spike root diameter | +-1.5 |
| `spike_len` | 9 mm | est.: spike length below the plate | +-3 |
| `spike_y` | 10 mm | est.: spike on the midline, in front of the plate center | +-4 |

## What the evidence pins down

- two pegs, one spike and no keel (S2)
- ten sizes (S3)
- EBM Ti-6Al-4V (S3)

## Still guessed

- every dimension
- peg and spike positions and shapes
- the lattice depth and cell (TT numbers are published for other Lima products, not this plate)
- **Plausible, not from evidence:** outline about 70 x 46 mm with a PCL notch
- **Plausible, not from evidence:** 4 mm plate, 3 mm locking rim
- **Plausible, not from evidence:** 8 mm pegs under each plateau
- **Plausible, not from evidence:** spike on the midline toward the front
- **Plausible, not from evidence:** the Trabecular Titanium underside is drawn solid

## Model and FT-1

- Bounding box 70.0 × 45.2 × 19.0 mm, volume 11.6 cm³ (51.4 g in Ti-6Al-4V by handbook density; 31.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.579x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.579 (up axis z, height 18.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.511 (up axis z, height 18.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.297 (up axis z, height 18.99 mm)
- Fine features: none flagged
- Full-size section that fits: the plate cut 4 mm below its underside (plate, rim, peg and spike roots, about 70 x 46 x 11 mm) fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.57x, on T3 (112 x 51 mm, 11 mm tall). Worth printing at full size: the plate with its rim and the roots of the pegs and spike, cut flat a few mm below the plate and laid rim up.

## Regulatory route

- Regulator: FDA 510(k) K201084 (2020-12-14)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/tray-and-keel-root-11mm.stl` ([preview](print/tray-and-keel-root-11mm.png)) | 70 x 45.2 x 10.9 | T3 | the whole tray at full size with the root 7.9 mm of its keel and pegs (cut flat there): the plate, its porous underside and the junction where the keel meets the plate |
