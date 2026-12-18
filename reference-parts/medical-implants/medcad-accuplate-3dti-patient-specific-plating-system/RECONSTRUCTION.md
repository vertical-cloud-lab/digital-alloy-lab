# MedCAD AccuPlate 3DTi patient-specific plate, representative mandibular plate: 2.0 mm, 64 mm, eight holes (3D printed Ti-6Al-4V ELI, K230398): reconstruction

Fixes the mandible across an osteotomy or a non-continuity defect: designed from the patient's CT and bent to the bone surface, it is screwed to the bone on both sides with non-locking screws.

Catalog row `medcad-accuplate-3dti-patient-specific-plating-system` in [`../catalog.md`](../catalog.md). Process 3D printed (additive manufacturing; S1; process not named), material Ti-6Al-4V ELI. **Fidelity B**: the plate's thickness, widths, hole spacing and hole count follow limits stated in S1's design-envelope table; its length and bend are chosen inside S1's stated ranges because each plate is patient specific

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `medcad-accuplate-3dti-patient-specific-plating-system.step`, `medcad-accuplate-3dti-patient-specific-plating-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K230398, MedCAD AccuPlate 3DTi Patient-Specific Plating System](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K230398.pdf) (US FDA (510(k) summary), 2023-09-26) | US-gov public record | 3D printed Ti-6Al-4V ELI; design envelope table for mandibular (non-continuity) plates: thickness 0.8-2.0 mm, width >= 4.5 mm around holes and >= 2.5 mm elsewhere, hole spacing >= 4.5 mm, >= 2 holes per side, length 18-350 mm, curvature; non-locking screws 1.5-2.7 mm |
| S2 | [Dallas-Based MedCAD Introduces New 3D-Printed Facial Reconstruction Plates](https://dallasinnovates.com/dallas-based-medcad-introduces-new-3d%e2%80%91printed-facial-reconstruction-plates/) (Dallas Innovates, 2023) | copyrighted, cited only | launch press; nothing geometric |
| S3 | [510(k) summary K193280, MedCAD AccuPlate Patient-Specific Plate](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K193280.pdf) (US FDA (510(k) summary), 2021-02-12) | US-gov public record | the earlier CP titanium, subtractively made AccuPlate; nothing taken |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Two curved strips (3.5 mm bridges along the plate and a 6 mm bar across the line), each an annular sector 2.0 mm thick on a 40 mm radius, with 6 mm round lobes at the eight holes; holes and countersinks are cut radially (plain CadQuery). The build checks the S1 limits (width, spacing, length and bend ranges).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_t` | 2 mm | S1 table (stated: mandibular non-continuity plates 0.8-2.0 mm); the upper limit, usual for the mandible | chosen in 0.8-2.0 |
| `lobe_d` | 6 mm | est.: lobe width around each hole, above S1's stated minimum of 4.5 mm | +-1 |
| `bridge_w` | 3.5 mm | est.: bridge width between lobes, above S1's stated minimum of 2.5 mm | +-0.8 |
| `bar_w` | 6 mm | est.: solid bar across the osteotomy or fracture line | +-1.5 |
| `screw_d` | 2 mm | S1 (stated range 1.5-2.7 mm non-locking screws); 2.0 mm chosen | chosen in 1.5-2.7 |
| `hole_d` | 2.2 mm | est.: clearance for the 2.0 mm screws | +-0.2 |
| `hole_pitch` | 8 mm | est.: hole spacing, above S1's stated minimum of 4.5 mm | +-2 |
| `holes_per_side` | 4 count | est.: four holes each side (S1: at least two per side) | +-2 |
| `gap_half` | 5 mm | est.: half the hole-free span across the line | +-2 |
| `arc_R` | 40 mm | est.: radius of the mandibular body's lateral surface that the plate follows | +-10 |
| `csk_d` | 3.4 mm | est.: countersink for the non-locking screw heads | +-0.4 |
| `csk_depth` | 0.6 mm | est. | +-0.2 |

## What the evidence pins down

- 2.0 mm thickness at the stated upper limit (S1)
- at least 4.5 mm around holes and 2.5 mm elsewhere (S1)
- hole spacing at least 4.5 mm and at least two holes per side (S1)
- non-locking 1.5-2.7 mm screws (S1)
- 3D printed Ti-6Al-4V ELI (S1)

## Still guessed

- the plate's outline, length and bend (patient specific)
- the defect's position
- countersink size
- **Plausible, not from evidence:** a 64 mm strip bent on a 40 mm radius to follow the mandibular body
- **Plausible, not from evidence:** four holes each side of a hole-free 10 mm span across the line
- **Plausible, not from evidence:** 6 mm lobes, 3.5 mm bridges and a 6 mm bar
- **Plausible, not from evidence:** shallow countersinks

## Model and FT-1

- Bounding box 57.5 × 13.6 × 6.0 mm, volume 0.5 cm³ (2.4 g in Ti-6Al-4V ELI by handbook density; 1.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.83 (up axis z, height 6.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.622 (up axis z, height 6.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.361 (up axis z, height 6.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole plate fits FT-1 at full size

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall). Print it standing on one long edge, so the curve lies in the bed's plane and the holes print as horizontal tunnels; or lay it on its convex face with support under the ends.

## Regulatory route

- Regulator: FDA 510(k) K230398 (2023-09-26)
