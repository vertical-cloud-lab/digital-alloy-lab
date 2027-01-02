# LINK TrabecuLink acetabular augment, typical 54 x 15 mm (AM Ti6Al4V, K241636): reconstruction

Fills a segmental acetabular defect in revision hip surgery: its porous face is pressed against bone for ingrowth and the MobileLink shell seats against its concave face.

Catalog row `link-trabeculink-acetabular-augments` in [`../catalog.md`](../catalog.md). Process additive manufacturing (method not stated), material Ti-6Al-4V. **Fidelity D**: no dimension is stated; the 54 mm shell diameter and 15 mm thickness are read from a GUDID catalog number (S2), and the arc span, height and holes are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `link-trabeculink-acetabular-augments.step`, `link-trabeculink-acetabular-augments.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [MobileLink Acetabular Cup System - Line Extension 510(k) summary (K241636)](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K241636.pdf) (US FDA, 2024-11-08) | US-gov public record | additively manufactured Ti6Al4V, wedge-shaped, conforms to the shell, porous bone face |
| S2 | [FDA GUDID device records, brand TrabecuLink Augments (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22TrabecuLink%20Augments%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | catalog numbers 185-044/10 to 185-074/15 (no sizes); '3D-printed' |
| S3 | [openFDA 510(k) database record for K241636 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K241636%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A thick spherical shell (inner radius 27 mm, 15 mm thick, both read from a catalog number) cut to a 100 deg arc below the rim plane, with the region near the pole removed, and three radial screw holes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `shell_d` | 54 mm | est.: read from catalog number 185-054/15 (S2) as the shell diameter; not stated | +-10 |
| `thickness` | 15 mm | est.: read from catalog number 185-054/15 (S2) as the thickness; not stated | +-5 |
| `arc_span` | 100 deg | est.: arc of a typical acetabular augment | +-30 |
| `polar_min` | 25 deg | est.: the augment stops short of the dome's pole | +-10 |
| `n_holes` | 3 count | est.: screw holes through the thickness (count not stated) | +-1 |
| `hole_d` | 7 mm | est.: clearance for the 6.5 mm MobileLink screws (S1 also allows 4.5 mm screws) | +-0.5 |

## What the evidence pins down

- wedge-shaped, conforming to the shell (S1)
- additively manufactured Ti6Al4V (S1, S2)

## Still guessed

- every dimension
- the reading of the catalog numbers as diameter and thickness
- hole count and positions
- which faces are porous
- **Plausible, not from evidence:** a thick hemispherical-shell segment spanning 100 deg, from the rim plane to 25 deg off the pole
- **Plausible, not from evidence:** three radial screw holes
- **Plausible, not from evidence:** drawn solid: the real augment has a porous TrabecuLink bone face (S1)

## Model and FT-1

- Bounding box 34.7 × 64.3 × 38.1 mm, volume 26.9 cm³ (119.4 g in Ti-6Al-4V by handbook density; 72.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.433x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.317 (up axis x, height 34.67 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.433 (up axis x, height 34.67 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.323 (up axis z, height 38.06 mm)
- Fine features: none flagged
- Full-size section that fits: the lower 10.9 mm of the augment, cut flat, fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.43x, on D40 (39.8 mm, 15 mm tall). Print the full-size lower 10.9 mm slab in `print/` on T3: it shows the curved seat and the screw holes. No lattice is published for TrabecuLink augments, so no coupon is given.

## Regulatory route

- Regulator: FDA 510(k) K241636 (2024-11)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-slab-11mm.stl` ([preview](print/lower-slab-11mm.png)) | 23.8 x 46.8 x 10.8 | T3 | the lower 10.9 mm of the augment at full size, cut flat and trimmed to the T3 plate: its curved seat and screw holes |
