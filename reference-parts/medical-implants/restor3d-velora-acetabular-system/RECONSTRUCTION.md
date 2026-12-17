# restor3d Velora acetabular shell, 54 mm (AM Ti-6Al-4V, TIDAL Technology, K252067): reconstruction

The cementless acetabular component of a total hip: pressed into the reamed acetabulum and held by bone ingrowth into its porous surface and optional screws, it carries the polyethylene liner that the femoral head (Conformis Actera or Cordera stems) articulates in.

Catalog row `restor3d-velora-acetabular-system` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM, TIDAL Technology; ASTM F2924 material, laser or electron beam not named in S1), material Ti-6Al-4V. **Fidelity B**: the 54 mm outer diameter is one of the stated cup sizes (S1, 40-72 mm), which fixes the envelope; the wall, porous layer, holes and liner seat are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `restor3d-velora-acetabular-system.step`, `restor3d-velora-acetabular-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Velora Acetabular System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K252067.pdf) (US FDA, 2025-12-05) | US-gov public record | cup sizes 40-72 mm and the liner table (36/40 mm liners for cups 52 mm and up), Ti-6Al-4V per ASTM F2924, additive manufacturing (TIDAL Technology), acetabular screws |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical shell from the 54 mm OD (a stated size, S1) and an estimated 3.5 mm wall, with radial screw holes, an apical hole and a conical liner seat at the rim (medlib.acetabular_shell).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 54 mm | S1 size table (stated range 40-72 mm); 54 mm taken as a mid size | nominal |
| `liner_id` | 36 mm | S1 liner table (stated: 36 or 40 mm liners for cups 52 mm and up); recorded, not modeled | exact |
| `wall` | 3.5 mm | est.: overall wall (dense plus porous) of a modular shell holding a 36-40 mm liner; S1 gives no wall or porous-layer thickness | +-1 |
| `n_holes` | 3 count | est.: S1 lists acetabular screws; hole count and layout are not published | +-2 |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm acetabular screws (screw size not in S1) | +-0.5 |
| `hole_polar` | 35 deg | est.: holes in the dome about 35 deg from the pole | +-10 |
| `hole_spread` | 40 deg | est.: azimuth step between holes | +-10 |
| `apex_hole_d` | 6 mm | est.: threaded apical hole for the impactor, typical of the shell family | +-1.5 |
| `rim_band` | 4.5 mm | est.: liner seat (taper and locking band) at the rim | +-2 |
| `rim_taper` | 9 deg | est.: liner taper half-angle | +-3 |

## What the evidence pins down

- cup sizes 40-72 mm and the liner groups (S1)
- Ti-6Al-4V per ASTM F2924, additively manufactured (S1)

## Still guessed

- wall and porous-layer thickness
- hole count and positions
- liner locking geometry
- the TIDAL porous structure (cell type, pore size, porosity)
- **Plausible, not from evidence:** 3.5 mm overall wall
- **Plausible, not from evidence:** three dome screw holes and an apical hole
- **Plausible, not from evidence:** liner taper band at the rim
- **Plausible, not from evidence:** the porous outer layer is drawn solid; no pore or porosity values are public

## Model and FT-1

- Bounding box 54.0 × 54.0 × 26.8 mm, volume 13.3 cm³ (59.1 g in Ti-6Al-4V by handbook density; 35.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.559x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.41 (up axis z, height 26.83 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.559 (up axis z, height 26.83 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.385 (up axis z, height 26.83 mm)
- Fine features: none flagged
- Full-size section that fits: the polar cap inside a 35.7 mm circle, 14.9 mm tall, fits D40 at full size

## Printing it on FT-1

The shell does not fit FT-1 at full size (54 mm). Print the polar cap as a full-size section: the dome inside a 35.7 mm circle and 14.9 mm tall, with the apical hole and the edges of the screw holes (D40).

## Regulatory route

- Regulator: FDA 510(k) K252067 (2025-12-05)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 11.5 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
