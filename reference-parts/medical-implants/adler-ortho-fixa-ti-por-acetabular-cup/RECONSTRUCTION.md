# Adler Ortho Fixa Ti-Por acetabular cup, 52 mm (EBM Ti-6Al-4V): reconstruction

The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous surface and optional screws, and carries the liner that the femoral head articulates in.

Catalog row `adler-ortho-fixa-ti-por-acetabular-cup` in [`../catalog.md`](../catalog.md). Process EBM, material Ti-6Al-4V. **Fidelity B**: the size of the modeled cup is stated in its GUDID record (S2, size 52 = 52 mm OD); wall and holes are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `adler-ortho-fixa-ti-por-acetabular-cup.step`, `adler-ortho-fixa-ti-por-acetabular-cup.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A midterm comparison of highly porous titanium cups and hydroxyapatite-coated sockets in metachronous bilateral total hip arthroplasty](https://doi.org/10.1159/000500876) (Castagnini F, Bordini B, Yorifuji M, Giardina F, Natali S, Pardo F, Traina F; Med Princ Pract 28(6):559-565, 2019) | copyrighted, cited only | EBM Ti6Al4V, 0.4 mm spikes, 0.7 mm holes, 65 % porosity (comparison paper) |
| S2 | [GUDID record 0793352: FIXA Ti-Por CUP Size 52 Group B](https://api.fda.gov/device/udi.json?search=catalog_number:%220793352%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | size 52, the outer diameter of the modeled cup in mm (sizes run 48-64 in 2 mm steps) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical cup at the stated size 52 (S2); wall and holes are estimates; the spiked porous exterior is represented by the lattice coupon.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 52 mm | S2 GUDID 0793352 (stated: Size 52; cup sizes are the outer diameter in mm) | exact |
| `wall` | 4.5 mm | est.: porous EBM exterior over a solid shell | +-1.2 |
| `porous_layer` | 1.5 mm | est.: S1 describes a thick porous exterior without a number | +-0.7 |
| `spike_h` | 0.4 mm | S1 (stated spike height) | +-0.1 |
| `n_holes` | 3 count | est.: three-hole variant | +-2 |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm bone screws | +-0.3 |
| `apex_hole_d` | 6 mm | est.: apical hole for the introducer, typical of the cup family | +-1.5 |
| `rim_band` | 5 mm | est.: liner taper seat at the rim | +-2 |
| `rim_taper` | 9 deg | est.: liner taper half-angle | +-3 |
| `n_scallops` | 0 count | est.: none modeled | +-4 |

## What the evidence pins down

- size 52 (S2)
- EBM Ti6Al4V (S1)
- 0.4 mm spikes, 0.7 mm holes, 65 % porosity (S1)

## Still guessed

- wall, holes
- porous layer thickness
- **Plausible, not from evidence:** 4.5 mm wall, three holes
- **Plausible, not from evidence:** liner taper band

## Model and FT-1

- Bounding box 52.0 × 52.0 × 25.8 mm, volume 15.1 cm³ (66.9 g in Ti-6Al-4V by handbook density; 40.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.581x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.426 (up axis z, height 25.83 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.581 (up axis z, height 25.83 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.4 (up axis z, height 25.83 mm)
- Fine features: smallest wall 0.232 mm at 0.581 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.7 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.407 mm at 0.581 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size

## Printing it on FT-1

The shell does not fit FT-1 at full size. Print the polar cap as a full-size section (`print/pole-cap-36mm.stl`) and the lattice coupon (`print/lattice-coupon.stl`) at full scale.

## Regulatory route

- Regulator: CE (MDD/MDR; notified body not found)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **dodecahedron** (est.: S1 describes a spiked porous structure with no named cell; a dodecahedral cell stands in)
- Sourced pore um: 700 (S1 (stated hole size 0.7 mm))
- Sourced porosity pct: 65 (S1)
- Sourced porous layer mm: 1.5 (est.)
- Modeled: cell 1.65 x 1.65 x 1.65 mm, strut 0.343 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 64.4 %, pore size 694 um (mean local thickness), largest sphere 953 um, mean void intercept 614 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [10.0, 10.0, 5.5] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.343 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.694 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 13.8 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
