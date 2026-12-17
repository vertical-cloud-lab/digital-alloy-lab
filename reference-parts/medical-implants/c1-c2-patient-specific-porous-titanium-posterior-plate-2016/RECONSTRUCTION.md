# Custom C1/C2 posterior porous titanium plate, typical size (3D-printed, CSIRO 2016): reconstruction

Sits on the back of the upper cervical spine over the C2 lamina and C1, held by screws, to fuse C1 to C2 when the standard hardware cannot fit the patient's anatomy.

Catalog row `c1-c2-patient-specific-porous-titanium-posterior-plate-2016` in [`../catalog.md`](../catalog.md). Process powder bed fusion (EBM or LPBF; not named in S1), material CP Ti. **Fidelity D**: no plate dimension is published (S1); only the purpose and a 44 mm screw are stated

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`c1-c2-patient-specific-porous-titanium-posterior-plate-2016.step`](c1-c2-patient-specific-porous-titanium-posterior-plate-2016.step), [`c1-c2-patient-specific-porous-titanium-posterior-plate-2016.stl`](c1-c2-patient-specific-porous-titanium-posterior-plate-2016.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Application of a 3D custom printed patient specific spinal implant for C1/2 arthrodesis](https://pmc.ncbi.nlm.nih.gov/articles/PMC5233864) (J Spine Surg (Phan, Sgro, Maharaj, D'Urso, Mobbs), 2016-12) | copyrighted, cited only | DOI 10.21037/jss.2016.12.06; porous Ti CSIRO; trans-articular screws 44 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Polyline outline wrapped on a sphere of radius 60 mm to the plate thickness, with four vertical screw holes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 42 mm | est.: spans C1 arch to the C2 lamina; none stated (S1) | +-8 |
| `wide_c1` | 24 mm | est.: width over C1 | +-5 |
| `wide_c2` | 18 mm | est.: width over C2 | +-4 |
| `thickness` | 3 mm | est.: porous plate, thick enough to print | +-1 |
| `hole_d` | 3.6 mm | est.: screw holes for about 3.5 mm screws | +-0.5 |
| `screw_len` | 44 mm | S1 (stated transarticular screw length; not part of the plate) | exact |
| `curv_R` | 60 mm | est.: gentle curvature over the posterior arch | +-20 |

## What the evidence pins down

- patient-specific porous titanium C1/C2 posterior arthrodesis implant (S1)
- 44 mm transarticular screw (S1)

## Still guessed

- all plate dimensions
- hole positions and angles
- alloy grade (S1: porous titanium)
- **Plausible, not from evidence:** plate outline
- **Plausible, not from evidence:** four screw holes
- **Plausible, not from evidence:** thickness
- **Plausible, not from evidence:** curvature

## Model and FT-1

- Bounding box 24.0 × 42.0 × 8.4 mm, volume 2.6 cm³ (11.5 g in CP Ti by handbook density; 6.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.31 (up axis z, height 8.39 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.76 (up axis z, height 8.39 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.492 (up axis x, height 24.0 mm)
- Fine features: none flagged

## Printing it on FT-1

Fits FT-1 at full size.

## Regulatory route

- Regulator: custom-made device (Australia)
