# LINK MobileLink TrabecuLink cluster-hole acetabular shell, 54 mm OD (AM Ti6Al4V, K222066): reconstruction

The cementless acetabular component of a total hip: pressed into the reamed acetabulum and held by bone growing into its TrabecuLink surface, optionally with screws through the cluster holes; it carries the MobileLink polyethylene or dual mobility insert that the femoral head articulates in.

Catalog row `link-mobilelink-trabeculink-acetabular-shell` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; process not named in K222066), material Ti-6Al-4V. **Fidelity B**: the 54 mm OD is a stated GUDID catalog size (S5, sizes named as ODs in S4) and the porous layer depth, porosity and pore size are stated (S6); wall, holes and insert seat are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `link-mobilelink-trabeculink-acetabular-shell.step`, `link-mobilelink-trabeculink-acetabular-shell.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K222066, LINK MobileLink Acetabular Cup System (TrabecuLink shells)](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K222066.pdf) (US FDA (510(k) summary), 2023-04-14) | US-gov public record | additively manufactured Ti6Al4V (ISO 5832-3) with an integrated TrabecuLink porous surface; cluster-hole and multi-hole patterns; same sizes and interior geometry as the K182321 shells |
| S2 | [510(k) summary K182321, MobileLink Acetabular Cup System](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K182321.pdf) (US FDA (510(k) summary), 2019-05-24) | US-gov public record | the cluster-hole shell has closing screws and a polar screw |
| S3 | [510(k) summary K241636, MobileLink Acetabular Cup System - Line Extension (TrabecuLink augments, 4.5 mm screws, X-LINKed inserts)](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K241636.pdf) (US FDA (510(k) summary), 2024-11-08) | US-gov public record | 6.5 mm screws (K192559); inserts held by a snap mechanism and conical clamping, with notches at the rim |
| S4 | [510(k) summary K261009, MobileLink Acetabular Cup System - 40mm ID Inserts](https://www.accessdata.fda.gov/cdrh_docs/pdf26/K261009.pdf) (US FDA (510(k) summary), 2026-07-06) | US-gov public record | shell sizes are ODs ('OD sizes 54-80mm') |
| S5 | [GUDID records, MobileLink Acetabular Cup System TrabecuLink shells (models 183-201/42-72 cluster hole, 183-401/50-80 multi hole)](https://api.fda.gov/device/udi.json?search=brand_name:%22MobileLink%20Acetabular%20Cup%20System%22+AND+device_description:TrabecuLink&limit=100) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | GUDID model 183-201/54, TrabecuLink Shell, Cluster Hole (the modeled size) |
| S6 | [LINK MobileLink product page](https://www.link-ortho.com/products/mobilelink) (Waldemar Link GmbH & Co. KG, 2026) | copyrighted, cited only | TrabecuLink porosity 70 %, pore size 610-820 um, structure depth up to 1 mm; +/-15 deg screw angulation |
| S7 | [openFDA 510(k) records for MobileLink](https://api.fda.gov/device/510k.json?search=device_name:%22MobileLink%22&limit=20) (US FDA (openFDA), 2026-12-18) | US-gov public record | K-numbers, decision dates, product codes |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical shell from the 54 mm OD with an estimated 4 mm wall (medlib.acetabular_shell), a polar hole, a conical clamping band with rim notches, and a cluster of three radial screw holes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 54 mm | S5 GUDID model 183-201/54 (stated catalog size; S4 states the sizes as ODs) | +-0.5 |
| `wall` | 4 mm | est.: typical press-fit shell wall, including the porous layer (not published) | +-1 |
| `porous_layer` | 1 mm | S6 (stated: TrabecuLink structure depth up to 1 mm) | +0/-0.3 |
| `screw_d` | 6.5 mm | S1/S3 (stated: 6.5 mm MobileLink bone screws, K192559) | exact |
| `hole_d` | 7.5 mm | est.: clearance for a 6.5 mm screw with the stated +/-15 deg angulation (S6) | +-0.5 |
| `n_cluster` | 3 count | est.: three holes in the cluster (the count is not stated) | +-1 |
| `polar_hole_d` | 6 mm | est.: threaded polar hole for the closing screw (S2 names a polar screw) | +-1 |
| `rim_band` | 6 mm | est.: conical clamping band for the insert (S3 names conical clamping) | +-2 |
| `rim_taper` | 9 deg | est.: half-angle of the clamping cone | +-3 |
| `n_notches` | 12 count | est.: anti-rotation notches at the rim (S3 names rim notches; count not stated) | +-6 |
| `notch_w` | 3 mm | est. | +-1 |
| `notch_d` | 1 mm | est. | +-0.5 |

## What the evidence pins down

- 54 mm OD (S5, S4)
- TrabecuLink structure up to 1 mm deep, 70 % porosity, 610-820 um pores (S6)
- 6.5 mm screws (S1, S3)

## Still guessed

- wall thickness
- hole count, positions and diameters
- insert clamping geometry and notch count
- the TrabecuLink cell type
- **Plausible, not from evidence:** three clustered screw holes and a polar closing-screw hole (S2 names them; positions est.)
- **Plausible, not from evidence:** conical clamping band and 12 rim notches for the insert (S3 names both; sizes est.)
- **Plausible, not from evidence:** the 1 mm TrabecuLink layer is drawn solid in the envelope; the lattice coupon carries it

## Model and FT-1

- Bounding box 54.0 × 54.0 × 26.8 mm, volume 14.5 cm³ (64.2 g in Ti-6Al-4V by handbook density; 38.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.559x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.41 (up axis z, height 26.83 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.559 (up axis z, height 26.83 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.385 (up axis z, height 26.83 mm)
- Fine features: smallest wall 0.29 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest wall 0.162 mm at 0.559 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.6 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.335 mm at 0.559 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the polar cap with the three cluster holes and the polar hole, cut to fit the D40 plate, at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.55x, on D40 (39.8 mm, 15 mm tall). A full-size polar cap with the cluster holes, laid rim side down, shows the dome and hole pattern; print the lattice coupon (`print/lattice-coupon.stl`) at full scale for the 1 mm TrabecuLink layer on a dense base.

## Regulatory route

- Regulator: FDA 510(k) K222066 (2023-04-14)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **dodecahedron** (LINK does not publish the TrabecuLink cell type; a regular dodecahedral cell is a stand-in (est.))
- Sourced pore um: 715 (S6: midpoint of the stated 610-820 um)
- Sourced porosity pct: 70 (S6 (stated))
- Sourced porous layer mm: 1.0 (S6 (stated: structure depth up to 1 mm))
- Modeled: cell 1.47 x 1.47 x 1.47 mm, strut 0.291 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 67.4 %, pore size 716 um (mean local thickness), largest sphere 875 um, mean void intercept 552 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.291 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.716 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 12.3 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
