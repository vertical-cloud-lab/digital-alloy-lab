# KLS Martin IPS mandibular reconstruction plate, 100 x 8 x 2.5 mm, 120 deg in-plane arc: reconstruction

Bridges the gap left after a segment of the lower jaw is removed: screws hold it to the remaining bone on either side while the graft heals.

Catalog row `kls-martin-ips-implants-mandibular-reconstruction` in [`../catalog.md`](../catalog.md). Process laser sintering (powder bed fusion; machine not named) or subtractive, material CP Ti. **Fidelity B**: the main envelope ranges (thickness, width, length, pitch, curvature) are stated in the 510(k) comparison table (S1); the representative values are picked inside them

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `kls-martin-ips-implants-mandibular-reconstruction.step`, `kls-martin-ips-implants-mandibular-reconstruction.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K163579 KLS Martin Individual Patient Solutions](https://www.accessdata.fda.gov/cdrh_docs/pdf16/K163579.pdf) (FDA, 2017-11-21) | US-gov public record | thickness 1-3 mm, width 7-8.5 mm, length 31-320 mm, hole pitch >= 8 mm, screws 2.0-3.2 mm, in-plane curvature 90-180 deg |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Curved bar (polyline outline: an annular sector closed by half-round ends) extruded to thickness, with 2.4 mm clearance holes at the stated 8 mm pitch along the centerline; as many holes as leave at least 3 mm of metal between the end holes and the ends (twelve on a 100 mm plate).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 100 mm | S1 stated range 31-320 mm; value chosen inside it | range |
| `width` | 8 mm | S1 stated range 7-8.5 mm | range |
| `thick` | 2.5 mm | S1 stated range 1.0-3.0 mm | range |
| `pitch` | 8 mm | S1 stated (hole pitch 8 mm or greater) | min |
| `arc` | 120 deg | S1 stated range 90-180 deg in plane | range |
| `hole_d` | 2.4 mm | est.: clearance hole for the 2.0 mm screws at the low end of S1 (screws 2.0-3.2 mm) | +-0.3 |
| `end_metal` | 3 mm | est.: least metal between an end hole and the plate end | min |

## What the evidence pins down

- thickness 1-3 mm, width 7-8.5 mm, hole pitch >= 8 mm, in-plane curvature 90-180 deg (S1)

## Still guessed

- real patient shape (the plate follows the patient's jaw)
- hole positions and any thinning between holes
- **Plausible, not from evidence:** a plain constant-curvature arc
- **Plausible, not from evidence:** half-round ends with no lobes
- **Plausible, not from evidence:** hole size (2.4 mm clearance for 2.0 mm screws, est.) and count
- **Plausible, not from evidence:** no countersinks or threads
- **Plausible, not from evidence:** flat (no out-of-plane bend)

## Model and FT-1

- Bounding box 86.4 × 28.5 × 2.5 mm, volume 1.8 cm³ (8.2 g in CP Ti by handbook density; 4.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.27 (up axis z, height 2.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.414 (up axis z, height 2.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.241 (up axis z, height 2.5 mm)
- Fine features: none flagged
- Full-size section that fits: the whole plate fits FT-1

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall). Lay it flat on the plate face.

## Regulatory route

- Regulator: FDA 510(k) K163579 (2017-11-21)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/whole-part.stl` ([preview](print/whole-part.png)) | 86.4 x 28.5 x 2.5 | T3 | the whole plate at full size, flat: 2.5 mm bar, screw holes and the curved outline |
