# Patient-specific Ti-6Al-4V cranioplasty plate (Guelph OVC / ADEISS, Renishaw AM400; dog 1 sized): reconstruction

Replaces a piece of skull removed with a tumor in a dog, protecting the brain and the soft tissue; it takes the place of titanium mesh that the surgeon would otherwise bend in the operating room (S1).

Catalog row `adeiss-ovc-canine-cranioplasty-ti64-plate-workflow` in [`../catalog.md`](../catalog.md). Process LPBF (SLM), material Ti-6Al-4V. **Fidelity D**: stated (S1): Ti-6Al-4V, Renishaw AM400, 40 um layers, tumor 51 x 33 mm plus a 5 mm margin. Plate thickness, skull curvature, screw holes and outline are estimated; the real plate follows each dog's CT.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`adeiss-ovc-canine-cranioplasty-ti64-plate-workflow.step`](adeiss-ovc-canine-cranioplasty-ti64-plate-workflow.step), [`adeiss-ovc-canine-cranioplasty-ti64-plate-workflow.stl`](adeiss-ovc-canine-cranioplasty-ti64-plate-workflow.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Schedule feasibility and workflow for additive manufacturing of titanium plates for cranioplasty in canine skull tumors](https://doi.org/10.1186/s12917-020-02343-1) (James J, Oblak ML, zur Linden AR, James FMK, Phillips J et al.; University of Guelph OVC with ADEISS, BMC Vet Res 16:180, 2020-06-06) | CC BY 4.0 | Ti-6Al-4V on a Renishaw AM400 at 40 um layers; 5 mm surgical margin; tumor sizes 28 x 33 x 51 mm (dog 1), 35 x 25 x 32 mm (dog 2), 40 x 28 x 29 mm (dog 3); plate designed in ADEPT over each dog's skull (figures not scaled: the article text could not be fetched in this session, so the catalog notes were used) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the tumor (51 x 33 mm, dog 1) and the 5 mm surgical margin, giving a 61 x 43 mm defect; a 6 mm screw rim
   is added all around (estimated).
2. The plate is a 1.0 mm spherical shell (R = 42 mm) cut to an ellipse of 73 x 55 mm.
3. Fourteen 2.0 mm holes sit on the rim ring, for CMF screws (S1 says the same self-cutting screws as mesh).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `defect_len` | 61 mm | S1 (stated): tumor 51 mm + 2 x 5 mm margin (dog 1) | +-15 % |
| `defect_wid` | 43 mm | S1 (stated): tumor 33 mm + 2 x 5 mm margin (dog 1) | +-15 % |
| `overlap` | 6 mm | est.: rim of plate beyond the defect for screws | +-3 mm |
| `t` | 1 mm | est.: plate thickness (not stated); thin CMF-plate class | +-0.5 mm |
| `R` | 42 mm | est.: radius of the calvarium of a small-breed dog (spherical stand-in) | +-25 % |
| `n_holes` | 14 count | est.: screw count around the rim | +-4 |
| `hole_d` | 2 mm | est.: clearance for self-cutting 1.5-2.0 mm CMF screws, as for titanium mesh (S1 states the same screws as mesh) | +-0.4 mm |

## What the evidence pins down

- defect size (tumor + 5 mm margin), Ti-6Al-4V, AM400, 40 um layers (S1)

## Still guessed

- plate thickness
- skull radius
- hole count and size
- outline shape
- **Plausible, not from evidence:** a spherical cap instead of the dog's real skull surface
- **Plausible, not from evidence:** an elliptic outline (real outlines follow the resection)
- **Plausible, not from evidence:** 14 rim holes at even spacing; 1.0 mm thickness

## Model and FT-1

- Bounding box 73.0 × 55.0 × 23.3 mm, volume 3.8 cm³ (17.0 g in Ti-6Al-4V by handbook density; 10.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.49x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.472 (up axis z, height 23.33 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.49 (up axis z, height 23.33 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.285 (up axis z, height 23.33 mm)
- Fine features: none flagged
- Full-size section that fits: the whole plate, about 73 x 55 mm in plan, if printed at a reduced scale; or its caudal half

## Printing it on FT-1

At full size the plate is about 73 x 55 x 23 mm and does not fit FT-1; print at 0.49x on the D40 plate or print a section. The 1.0 mm
shell is above the 0.40 mm line and the 2.0 mm holes above the 0.8 mm line. Print dome-up with supports under the rim.
