# Medacta Mpact 3D Metal Foam Cup, ø56 mm (AM Ti-6Al-4V, K253630): reconstruction

A cementless porous acetabular cup for hips with bone loss: pressed into the reamed acetabulum (with screws, and with the F-Cage where needed) for bone ingrowth, with a polyethylene cup cemented inside it for the femoral head to articulate in.

Catalog row `medacta-mpact-3d-metal-foam-cup` in [`../catalog.md`](../catalog.md). Process LPBF (DMLS, per the shared K202568 process), material Ti-6Al-4V. **Fidelity B**: the 56 mm OD is a stated size (S1); wall, holes and the apical hole are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `medacta-mpact-3d-metal-foam-cup.step`, `medacta-mpact-3d-metal-foam-cup.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K253630, Mpact 3D Metal Foam](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K253630.pdf) (US FDA (510(k) summary), 2026-08-28) | US-gov public record | 18 sizes ø46-80 mm in 2 mm steps, AM Ti-6Al-4V per ASTM F2924, cemented Apricot or Versacem cup inside, impactor/alignment feature shared with K202568 |
| S2 | [openFDA 510(k) record K253630](https://api.fda.gov/device/510k.json?search=k_number:K253630) (US FDA (openFDA), 2026-12-18) | US-gov public record | received 2025-11-19, decision 2026-08-28, product code LPH |
| S3 | [510(k) summary K202568, Mpact 3D Metal Implants - DMLS Technology](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K202568.pdf) (US FDA (510(k) summary), 2021-12-20) | US-gov public record | the shared manufacturing process is DMLS |
| S4 | [Medacta 3D Metal page](https://medacta.com/EN/3d-metal) (Medacta International, 2026) | copyrighted, cited only | 3D Metal in general: 3D printed Ti6Al4V, pore size 450-900 um, porosity 65-80 % |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical shell from the stated 56 mm OD with an estimated 5 mm wall (medlib.acetabular_shell, no liner taper), an apical hole and nine radial screw holes in two rings.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 56 mm | S1 (stated sizes ø46-80 mm in 2 mm steps; the mid size chosen) | +-0.5 |
| `wall` | 5 mm | est.: room for a cement mantle inside and screw holes (not published) | +-1.5 |
| `n_holes` | 9 count | est.: two rings of screw holes, as on revision shells like the predicate (count not stated) | +-4 |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm cancellous screws (Mpact screws are 6.5 mm) | +-0.5 |
| `apex_hole_d` | 6 mm | est.: apical threaded hole for the impactor (S1 names an impactor/alignment feature) | +-1 |

## What the evidence pins down

- ø56 mm OD, one of 18 stated sizes (S1)
- AM Ti-6Al-4V per ASTM F2924 (S1)
- takes a cemented cup, not a locked liner (S1)

## Still guessed

- wall thickness
- hole count and positions
- the porous structure and its depth
- the impactor/alignment feature
- **Plausible, not from evidence:** nine screw holes in two rings (est.)
- **Plausible, not from evidence:** an apical impactor hole
- **Plausible, not from evidence:** a plain inner bowl for the cemented cup
- **Plausible, not from evidence:** the porous 'foam' structure is drawn solid

## Model and FT-1

- Bounding box 56.0 × 56.0 × 27.8 mm, volume 18.7 cm³ (82.7 g in Ti-6Al-4V by handbook density; 49.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.539x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.395 (up axis z, height 27.84 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.539 (up axis z, height 27.84 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.371 (up axis z, height 27.84 mm)
- Fine features: none flagged
- Full-size section that fits: the polar cap inside a 35.8 mm circle, 15 mm tall, fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.53x, on D40 (39.8 mm, 15 mm tall). A full-size polar cap with the inner ring of holes and the apical hole, laid rim side down, shows the dome and hole spacing; the foam structure is not published, so no lattice coupon is given.

## Regulatory route

- Regulator: FDA 510(k) K253630 (2026-08-28)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 13.3 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
