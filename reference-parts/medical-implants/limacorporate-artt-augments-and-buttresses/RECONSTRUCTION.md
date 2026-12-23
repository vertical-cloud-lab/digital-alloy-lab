# LimaCorporate ArTT acetabular augment, 58 mm diameter, 15 mm eccentricity (3D-printed Ti-6Al-4V, K251718): reconstruction

Fills a segmental acetabular defect in revision hip surgery in place of structural allograft: screwed to the pelvis, it gives the EMPOWR cup a rim of support, and the cup is cemented to its concave face.

Catalog row `limacorporate-artt-augments-and-buttresses` in [`../catalog.md`](../catalog.md). Process powder bed fusion (S1: 3D printed Ti-6Al-4V; EBM is Lima's usual process but is not stated), material Ti-6Al-4V. **Fidelity B**: the diameter and eccentricity are the stated size-matrix values (S1), which fix the crescent's curvature and greatest thickness; the band's height and arc and the screw holes are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `limacorporate-artt-augments-and-buttresses.step`, `limacorporate-artt-augments-and-buttresses.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [ArTT Augments and Buttresses and Bone Screws 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K251718.pdf) (US FDA, 2025-08-29) | US-gov public record | size matrix (augments: nine diameters 50-66 mm, eccentricities 10/15/20 mm; buttresses: 50/56/62 mm, 15/30/60 mm tall), Ti-6Al-4V per ISO 5832-3, 3D printed, 4 and 6.5 mm bone screws, cemented to the cup |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The augment is the region inside the bone-side sphere (58 mm, offset 15 mm) and outside the cup's 58 mm sphere, made by revolving that crescent's profile about the offset axis, intersected with a 120 deg, 30 mm tall band, with two radial screw holes (plain CadQuery).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `dia` | 58 mm | S1 size matrix (stated: nine diameters from 50 to 66 mm); 58 mm is the middle size | nominal |
| `ecc` | 15 mm | S1 size matrix (stated: eccentricity 10, 15 or 20 mm); read here as the offset between the cup-side and bone-side spheres, i.e. the augment's greatest thickness (est. reading) | exact |
| `height` | 30 mm | est.: band height along the axis normal to the eccentricity, about half the diameter | +-8 |
| `span` | 120 deg | est.: arc of the defect the augment covers | +-30 |
| `hole_d` | 6.9 mm | est.: clearance for S1's 6.5 mm bone screws | +-0.3 |
| `hole_az` | 22 deg | est.: two screw holes either side of the thickest point | +-10 |

## What the evidence pins down

- nine diameters 50-66 mm and eccentricities 10/15/20 mm (S1)
- Ti-6Al-4V, 3D printed (S1)
- cemented to the cup, screwed to bone with 4 and 6.5 mm screws (S1)

## Still guessed

- the augment's outline (height, arc, end shape)
- screw-hole count and positions
- the porous structure
- the buttress shapes (not modeled)
- the printing process (EBM likely)
- **Plausible, not from evidence:** eccentricity read as the offset of two equal spheres (the augment's greatest thickness)
- **Plausible, not from evidence:** 30 mm band height and 120 deg arc
- **Plausible, not from evidence:** two 6.5 mm screw holes
- **Plausible, not from evidence:** the porous bone face is drawn solid (no pore or porosity values in S1)

## Model and FT-1

- Bounding box 31.6 × 57.9 × 30.0 mm, volume 22.7 cm³ (100.3 g in Ti-6Al-4V by handbook density; 60.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.5x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.367 (up axis z, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.5 (up axis z, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.359 (up axis z, height 30.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slab through the augment's middle (crescent and both screw holes) fits T3 at full size

## Printing it on FT-1

The augment does not fit FT-1 at full size (about 30 x 58 x 30 mm). Print an 11 mm slab through its middle (the whole crescent with both screw holes, about 58 x 30 mm) at full size on T3.

## Regulatory route

- Regulator: FDA 510(k) K251718 (2025-08-29)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/mid-slab-11mm.stl` ([preview](print/mid-slab-11mm.png)) | 29.8 x 57.9 x 10.9 | T3 | an 11 mm slab through the middle of the augment at full size: the crescent and both screw holes |
