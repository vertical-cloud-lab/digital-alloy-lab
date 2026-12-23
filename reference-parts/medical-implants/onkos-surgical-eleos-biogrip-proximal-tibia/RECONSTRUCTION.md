# Onkos ELEOS BIOGRIP proximal tibia, 87 mm resection (AM Ti6Al4V, porous surface): reconstruction

A proximal tibial replacement for limb salvage: after a tumor or failed implant is resected with the top of the tibia, it fills the gap between the hinged knee above and the stem in the tibial canal below, and the patellar tendon is sutured to its porous anterior ridge to restore knee extension.

Catalog row `onkos-surgical-eleos-biogrip-proximal-tibia` in [`../catalog.md`](../catalog.md). Process additive manufacturing (S1: printed Ti6Al4V; laser or electron beam not named), material Ti6Al4V. **Fidelity C**: the 87 mm resection is stated for the plasma-sprayed predicate (S4), which S1 says differs only in process, porous surface and suture holes; the plateau, body, bores and suture ridge are estimated

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `onkos-surgical-eleos-biogrip-proximal-tibia.step`, `onkos-surgical-eleos-biogrip-proximal-tibia.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [ELEOS Limb Salvage System with BIOGRIP 510(k) summary (K203090)](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K203090.pdf) (US FDA, 2020-12-11) | US-gov public record | printed Ti6Al4V proximal tibia, additive porous surface in place of plasma spray, added suture holes; otherwise the predicate design |
| S2 | [ELEOS Limb Salvage System with BioGrip 510(k) summary (K203815)](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K203815.pdf) (US FDA, 2021-06-09) | US-gov public record | additively manufactured porous modular collars |
| S3 | [FDA GUDID device record PT-20000-02M, ELEOS segmental proximal tibia with BIOGRIP porous technology (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22PT-20000-02M%22) (US FDA / NLM, 2026-12) | US-gov public record | the BIOGRIP proximal tibia record (no size) |
| S4 | [FDA GUDID device record 25002200E, ELEOS proximal tibia with plasma, 87 mm resection (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%2225002200E%22) (US FDA / NLM, 2026-12) | US-gov public record | 87 mm resection of the plasma-sprayed predicate proximal tibia, taken as the modeled size |
| S5 | [FDA GUDID records HB-2400R-03M to HB-4000R-03M, ELEOS modular porous BIOGRIP collars (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=company_name:%22Onkos%22+AND+device_description:biogrip&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | collar outer diameters 24, 28, 32, 36 and 40 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Oval plateau extruded, lofted to a round shaft and extruded to the distal end; an anterior ridge with side-to-side suture holes added; hinge post bore and distal stem taper bore cut (plain CadQuery).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `resection` | 87 mm | S4 (stated): resection length of the predicate proximal tibia 25002200E | exact for the predicate |
| `bearing` | 14 mm | est.: height of the tibial hinge component and poly spacer above the metal body, inside the resection | +-4 |
| `ML` | 66 mm | est.: mediolateral width of the proximal plateau, a mid adult tibia | +-6 |
| `AP` | 44 mm | est.: anteroposterior depth of the plateau | +-5 |
| `t_plate` | 8 mm | est.: straight-walled plateau block under the bearing | +-2 |
| `taper_len` | 30 mm | est.: length over which the body narrows from the plateau to the shaft | +-8 |
| `shaft_d` | 30 mm | est.: shaft diameter at the distal end, near the 28-32 mm collars of S5 | +-4 |
| `post_bore_d` | 16 mm | est.: central bore for the hinge component post | +-3 |
| `post_bore_depth` | 30 mm | est. | +-8 |
| `stem_bore_d` | 14 mm | est.: female taper for the stem extension at the distal end | +-2 |
| `stem_bore_depth` | 24 mm | est. | +-6 |
| `ridge_w` | 18 mm | est.: width of the anterior suture ridge (tibial tubercle region) | +-4 |
| `ridge_proj` | 5 mm | est.: how far the ridge stands off the body | +-2 |
| `ridge_h` | 28 mm | est.: height of the ridge | +-6 |
| `suture_d` | 2.5 mm | est.: suture hole diameter | +-0.5 |
| `n_sutures` | 4 mm | est.: number of suture holes through the ridge | +-2 |

## What the evidence pins down

- printed Ti6Al4V proximal tibia with an additive porous surface and added suture holes (S1)
- 87 mm resection for the predicate (S4)

## Still guessed

- plateau outline and size
- bearing height inside the resection
- shaft and bore sizes
- number and layout of suture holes
- extent of the porous surface
- **Plausible, not from evidence:** 66 x 44 mm oval plateau
- **Plausible, not from evidence:** body tapering to a 30 mm shaft
- **Plausible, not from evidence:** anterior suture ridge with four holes
- **Plausible, not from evidence:** porous surface drawn solid

## Model and FT-1

- Bounding box 66.0 × 45.0 × 73.0 mm, volume 77.2 cm³ (None g in Ti6Al4V by handbook density; 206.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.333x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.244 (up axis y, height 44.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.333 (up axis y, height 44.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.231 (up axis y, height 44.99 mm)
- Fine features: none flagged
- Full-size section that fits: the top 10.9 mm (plateau with the hinge-post bore), cut flat, fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.33x, on D40 (39.8 mm, 15 mm tall). Print the full-size plateau-slab-11mm piece in `print/` on T3: the top 10.9 mm of the body, the oval plateau with the hinge-post bore, cut flat.

## Regulatory route

- Regulator: FDA 510(k) K203090 (2020-12); K203815 (2021-06)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/plateau-slab-11mm.stl` ([preview](print/plateau-slab-11mm.png)) | 66 x 44.6 x 10.8 | T3 | the top 10.9 mm of the proximal tibia body at full size, cut flat: the oval plateau with the hinge-post bore |
