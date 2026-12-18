# KLS Martin IPS Forearm patient-specific distal radius plate (typical shape; AM Ti-6Al-4V): reconstruction

Holds a distal radius corrective osteotomy (or fracture) in the planned position: the screws go into the radius on both sides of the cut through holes placed from the patient's CT plan.

Catalog row `kls-martin-ips-forearm-system` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V. **Fidelity D**: the plates are patient specific and S1 gives no dimensions; the envelope is a typical distal radius corrective osteotomy plate and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `kls-martin-ips-forearm-system.step`, `kls-martin-ips-forearm-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K250865, KLS Martin Individual Patient Solutions (IPS) Forearm System](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K250865.pdf) (US FDA (510(k) summary), 2025-11-14) | US-gov public record | 510(k) summary: patient-specific AM Ti-6Al-4V (ASTM F136) radius and ulna plates, guides and models; sizes inside the predicates' ranges; used with KLS Martin screws |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Shaft-and-head outline extruded through a cylindrical shell so the plate curves across its width; screw holes with countersinks and two pin holes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 60 mm | est.: typical distal radius corrective osteotomy plate (research hints) | +-15 |
| `w_shaft` | 11 mm | est.: shaft width (research hints) | +-3 |
| `w_head` | 24 mm | est.: distal head width, about the volar distal radius | +-5 |
| `head_len` | 15 mm | est.: distal head length | +-4 |
| `t` | 2.2 mm | est.: plate thickness (research hints) | +-0.6 |
| `hole_d` | 2.8 mm | est.: hole for a 2.5-2.7 mm locking screw | +-0.4 |
| `csk_d` | 4.8 mm | est.: countersink, 90 deg, 1 mm deep | +-0.5 |
| `pin_d` | 1.3 mm | est.: pin hole for a 1.2 mm wire that registers the cutting guide | +-0.3 |
| `R` | 20 mm | est.: radius the plate is curved to across its width (volar radius) | +-6 |
| `n_holes` | 7 count | est.: four shaft and three head holes (research hints: 8 +-3) | +-3 |

## What the evidence pins down

- patient-specific AM Ti-6Al-4V (ASTM F136) radius and ulna plates used with KLS Martin screws, with matching guides and models (S1)

## Still guessed

- every dimension and the outline (each plate follows one patient's bone and plan)
- **Plausible, not from evidence:** shaft-and-head outline
- **Plausible, not from evidence:** hole count and layout
- **Plausible, not from evidence:** guide pin holes
- **Plausible, not from evidence:** curvature across the width
- **Plausible, not from evidence:** all dimensions

## Model and FT-1

- Bounding box 60.0 × 24.0 × 6.9 mm, volume 1.9 cm³ (8.5 g in Ti-6Al-4V by handbook density; 5.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.61 (up axis z, height 6.85 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.595 (up axis y, height 24.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.346 (up axis y, height 24.0 mm)
- Fine features: none flagged
- Full-size section that fits: The whole plate.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall). Print the whole plate on its convex outer face, with light supports under the curved underside.

## Regulatory route

- Regulator: FDA 510(k) K250865 (2025-11-14)
