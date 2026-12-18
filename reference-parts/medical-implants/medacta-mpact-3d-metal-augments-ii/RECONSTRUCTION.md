# Medacta Mpact 3D Metal Augments II, Ø56 x 15 mm (EBM Ti6Al4V, K242232): reconstruction

Fills a segmental defect in the acetabulum during revision hip surgery: its porous face is pressed against bone for ingrowth, and the shell is cemented to its concave face (or two augments are screwed together in the double augment technique).

Catalog row `medacta-mpact-3d-metal-augments-ii` in [`../catalog.md`](../catalog.md). Process EBM, material Ti-6Al-4V. **Fidelity B**: the diameter and thickness are a stated GUDID catalog size (S3); the arc span, height and holes are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `medacta-mpact-3d-metal-augments-ii.step`, `medacta-mpact-3d-metal-augments-ii.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K242232, Mpact 3D Metal Augments II](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K242232.pdf) (US FDA (510(k) summary), 2025-04-23) | US-gov public record | EBM additive manufacturing, Ti6Al4V per ASTM F2924, sizes Ø46-Ø80, cemented to the shell, double augment technique |
| S2 | [510(k) summary K171966, Mpact 3D Metal Implants and Augments 3D Metal](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K171966.pdf) (US FDA (510(k) summary), 2018-03-27) | US-gov public record | the first-generation augments are EBM porous defect fillers (the primary predicate) |
| S3 | [GUDID records, Mpact 3D Metal Augments II (49 records)](https://api.fda.gov/device/udi.json?search=brand_name:%22Mpact%203D%20Metal%20Augments%20II%22&limit=100) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | GUDID 01.38.55615 'Augments II Ø56 15mm' (the modeled size) |
| S4 | [openFDA 510(k) record K242232](https://api.fda.gov/device/510k.json?search=k_number:K242232) (US FDA (openFDA), 2026-12-18) | US-gov public record | decision date, applicant, product code |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A thick spherical shell (inner radius 28 mm from the stated Ø56 size, 15 mm thick) cut to a 110 deg arc below the rim plane, with the region near the pole removed, and three radial screw holes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `shell_d` | 56 mm | S3 GUDID 'Augments II Ø56 15mm' (stated size: the shell OD the concave face fits) | +-0.5 |
| `thickness` | 15 mm | S3 GUDID 'Augments II Ø56 15mm' (stated; read as the radial thickness) | +-0.5 |
| `arc_span` | 110 deg | est.: arc of a typical acetabular augment | +-30 |
| `polar_min` | 25 deg | est.: the augment stops short of the dome's pole | +-10 |
| `n_holes` | 3 count | est.: screw holes through the thickness (count not stated) | +-1 |
| `hole_d` | 7 mm | est.: clearance for a 6.5 mm cancellous screw (Mpact screws are 6.5 mm) | +-0.5 |

## What the evidence pins down

- concave face fits a 56 mm shell (S3)
- 15 mm thick (S3)
- EBM Ti6Al4V per ASTM F2924 (S1, S2)

## Still guessed

- arc span and height of the augment
- hole count and positions
- the Double Augment Technique Screw's seat
- which faces are porous and which solid
- the lattice
- **Plausible, not from evidence:** a thick hemispherical-shell segment spanning 110 deg, from the rim plane to 25 deg off the pole
- **Plausible, not from evidence:** three radial screw holes
- **Plausible, not from evidence:** drawn solid: the real augment is a porous net structure (S1, S2)

## Model and FT-1

- Bounding box 36.2 × 70.4 × 39.0 mm, volume 31.6 cm³ (140.2 g in Ti-6Al-4V by handbook density; 84.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.414x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.304 (up axis x, height 36.21 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.414 (up axis x, height 36.21 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.295 (up axis z, height 38.97 mm)
- Fine features: none flagged
- Full-size section that fits: one end of the arc with a screw hole, cut to about 38 x 15 x 15 mm, fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.41x, on D40 (39.8 mm, 15 mm tall). A full-size end piece of the arc, with one screw hole, laid on its flat end shows the concave seat and the 15 mm thickness; the porous structure is not published for the augment, so no lattice coupon is given.

## Regulatory route

- Regulator: FDA 510(k) K242232 (2025-04-23)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-slab-11mm.stl` ([preview](print/lower-slab-11mm.png)) | 24.9 x 46.8 x 10.8 | T3 | the lower 10.9 mm of the augment at full size, cut flat and trimmed to the T3 plate: its porous body and screw holes |
