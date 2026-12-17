# 4WEB Medical osteotomy truss wedge (mid-size, open truss, AM Ti-6Al-4V ELI): reconstruction

Packed with bone graft and tapped into an opening-wedge cut in the foot (for example a calcaneal Evans osteotomy), it holds the opening while the bone heals; graft flows through the open truss.

Catalog row `4web-medical-osteotomy-truss-system` in [`../catalog.md`](../catalog.md). Process LPBF (additive manufacturing; process not named), material Ti-6Al-4V ELI. **Fidelity D**: the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `4web-medical-osteotomy-truss-system.step`, `4web-medical-osteotomy-truss-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K172294 Osteotomy Truss System](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K172294.pdf) (FDA, 2018-02-22) | US-gov public record | 510(k) summary: three footprints, widths and thicknesses, Ti-6Al-4V ELI |
| S2 | [4WEB Medical Unveils 3D-Printed Osteotomy Truss System](https://prnewswire.com/news-releases/4web-medical-unveils-3d-printed-osteotomy-truss-system-275739021.html) (PR Newswire, 2016) | copyrighted, cited only | 3D printed |
| S3 | [Osteotomy Truss System (Stryker)](https://www.stryker.com/us/en/foot-and-ankle/products/osteotomy-truss-system.html) (Stryker, 2025) | copyrighted, cited only | size counts |
| S4 | [openFDA 510(k) records K220463 and K240388](https://api.fda.gov/device/510k.json?search=applicant:%224WEB%22+AND+device_name:%22osteotomy%22) (FDA, 2024-11-01) | US-gov public record | supporting |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Eight edge rails, four corner posts and diagonal bracing built from cylinders between the corners of a wedge-shaped envelope, fused.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 20 mm | est.: footprint length along the taper for an Evans-type wedge (S1 only says three footprints) | +-4 |
| `W` | 18 mm | est.: footprint width | +-4 |
| `t_small` | 4 mm | est.: thin edge thickness | +-1.5 |
| `t_big` | 10 mm | est.: thick edge thickness (about a 15 deg opening) | +-3 |
| `strut` | 1.5 mm | est.: truss strut diameter (4WEB struts are not published) | +-0.5 |

## What the evidence pins down

- Ti-6Al-4V ELI (ASTM F136), additively manufactured, open-truss wedge in three footprints (S1, S2)

## Still guessed

- all dimensions and the truss geometry
- **Plausible, not from evidence:** open truss layout: edge rails, corner posts, X-bracing
- **Plausible, not from evidence:** strut diameter
- **Plausible, not from evidence:** footprint and thickness

## Model and FT-1

- Bounding box 20.2 × 18.2 × 9.9 mm, volume 0.6 cm³ (2.6 g in Ti-6Al-4V ELI by handbook density; 1.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.11 (up axis z, height 9.89 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.35 (up axis z, height 9.89 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.823 (up axis y, height 18.22 mm)
- Fine features: none flagged
- Full-size section that fits: The whole wedge, on its side.

## Printing it on FT-1

Fits FT-1 at full size lying on its side (20 x 18 x 10 mm).

## Regulatory route

- Regulator: FDA 510(k) K172294 (2018-02-22)
