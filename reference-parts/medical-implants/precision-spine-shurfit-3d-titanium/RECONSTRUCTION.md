# Precision Spine ShurFit curved 3D Ti cage, 28 mm, 15 mm, 6 deg (AM Ti-6Al-4V ELI): reconstruction

Placed through one side of the spine into the disc space (transforaminal lumbar interbody fusion) to restore height and hold graft while the vertebrae fuse.

Catalog row `precision-spine-shurfit-3d-titanium` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; type not stated), material Ti-6Al-4V ELI. **Fidelity B**: length, height, lordosis and the curved form are stated in GUDID record 72-CTB-2815 (S3); the width (not in the record), curvature, windows and teeth are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `precision-spine-shurfit-3d-titanium.step`, `precision-spine-shurfit-3d-titanium.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [ShurFit Lumbar Interbody 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K212075.pdf) (US FDA, 2021-12-08) | US-gov public record | 510(k) summary |
| S2 | [openFDA 510(k) database record for K212075 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K212075%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |
| S3 | [GUDID record 72-CTB-2815: 28 x 15mm 6 deg Curved 3D Ti Interbody (ShurFit Lumbar Interbody)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%2272-CTB-2815%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | length, height, lordosis and the curved 3D Ti form of the modeled size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Banana outline extruded and cut by a wedge sloping across the width (convex side taller); two graft windows along the arc midline and teeth stepping along the length.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 28 mm | S3 GUDID 72-CTB-2815 (stated; overall length along the chord) | exact |
| `W` | 10 mm | est.: not in the record; typical curved TLIF cage width (9-11 mm) | +-1 |
| `H` | 15 mm | S3 GUDID 72-CTB-2815 (stated); taken as the anterior (convex-side, tallest) height (est.) | exact |
| `lordosis` | 6 deg | S3 GUDID 72-CTB-2815 (stated) | exact |
| `radius_k` | 0.75 mm | est.: arc radius of the cage midline as a fraction of the length (typical TLIF banana) | +-0.2 |
| `win_l` | 7 mm | est.: two graft windows either side of a central strut | +-2 |
| `win_w` | 4.5 mm | est.: about 45 % of the width | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 28 mm long, 15 mm tall, 6 deg, curved 3D Ti (S3 GUDID 72-CTB-2815)
- AM Ti-6Al-4V ELI (S1)

## Still guessed

- width
- arc radius
- windows
- which side the stated height is measured on
- **Plausible, not from evidence:** 10 mm width
- **Plausible, not from evidence:** banana curvature
- **Plausible, not from evidence:** two graft windows
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** porous body drawn solid in the envelope

## Model and FT-1

- Bounding box 28.0 × 12.0 × 15.0 mm, volume 2.8 cm³ (12.4 g in Ti-6Al-4V ELI by handbook density; 7.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.916 (up axis y, height 12.01 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.14 (up axis y, height 12.01 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.744 (up axis z, height 15.0 mm)
- Fine features: none flagged
- Full-size section that fits: Full part fits D40 lying on its side; print it whole there.

## Printing it on FT-1

The whole part fits FT-1 at full size on D40 (39.8 mm, 15 mm tall). Lay it on its convex side on the D40 plate and print it whole. It is taller than T3 allows in every orientation (15 mm lying flat and 12 mm on its side, against T3's 11 mm).

## Regulatory route

- Regulator: FDA 510(k) K212075 (2021-12)
