# Corin Trinity EVO acetabular shell, 54 mm, taper size 4 (AM porous titanium alloy, K242744): reconstruction

The cementless acetabular component of a total hip: pressed into the reamed acetabulum and held by bone ingrowth into its porous (optionally calcium phosphate coated) outer layer and optional screws, it carries a polyethylene or CoCr dual-mobility liner for the femoral head.

Catalog row `corin-trinity-evo-acetabular-shell` in [`../catalog.md`](../catalog.md). Process powder bed fusion (S1: additively manufactured porous outer structure; process and alloy grade not named), material Ti-6Al-4V. **Fidelity B**: the 54 mm outer diameter of the modeled shell is stated in its GUDID record (S3); wall, holes and liner seat are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `corin-trinity-evo-acetabular-shell.step`, `corin-trinity-evo-acetabular-shell.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Trinity EVO Acetabular Shell 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K242744.pdf) (US FDA, 2025-06-05) | US-gov public record | additively manufactured porous outer structure, optional calcium phosphate coating, size range identical to the predicate Trinity PLUS, liners and screws |
| S2 | [GUDID record, Corin Trinity PLUS Acetabular Shell](https://accessgudid.nlm.nih.gov/devices/05055343898123) (US FDA / NLM, 2026-12) | US-gov public record | the predicate Trinity PLUS has a 48 mm shell (taper size 2); not used for the modeled size |
| S3 | [GUDID record CO76.3253.000.00: Trinity EVO Cup Ø54mm Taper Size 4 uncoated](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22CO76.3253.000.00%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | the 54 mm outer diameter of the modeled shell |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical shell, 54 mm OD (S3) with an estimated 3.5 mm wall, radial screw holes, an apical hole, a conical liner seat and anti-rotation scallops at the rim (medlib.acetabular_shell).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 54 mm | S3 GUDID CO76.3253.000.00 (stated: Trinity EVO Cup 54 mm, taper size 4) | exact |
| `wall` | 3.5 mm | est.: overall wall (dense plus porous) of a press-fit modular shell; not published | +-1 |
| `n_holes` | 3 count | est.: S1 lists screws; the hole layout is not published | +-2 |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm acetabular screws | +-0.5 |
| `hole_polar` | 38 deg | est.: dome holes about 38 deg from the pole | +-10 |
| `hole_spread` | 35 deg | est.: azimuth step between holes | +-10 |
| `apex_hole_d` | 6 mm | est.: threaded apical hole for the impactor | +-1.5 |
| `rim_band` | 4.5 mm | est.: liner taper seat at the rim | +-2 |
| `rim_taper` | 9 deg | est.: liner taper half-angle | +-3 |
| `n_scallops` | 6 count | est.: anti-rotation scallops for the liner | +-4 |

## What the evidence pins down

- hemispherical press-fit shell with an AM porous outer structure (S1)
- size range identical to the Trinity PLUS predicate (S1)
- 54 mm OD, taper size 4 (S3)

## Still guessed

- alloy grade (assumed Ti-6Al-4V)
- wall and porous-layer thickness
- hole layout
- liner locking geometry
- the randomized porous structure (no numbers published)
- **Plausible, not from evidence:** 3.5 mm overall wall
- **Plausible, not from evidence:** three dome screw holes and an apical hole
- **Plausible, not from evidence:** liner taper band and six anti-rotation scallops
- **Plausible, not from evidence:** the porous outer layer is drawn solid

## Model and FT-1

- Bounding box 54.0 × 54.0 × 26.8 mm, volume 13.3 cm³ (58.9 g in Ti-6Al-4V by handbook density; 35.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.559x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.41 (up axis z, height 26.83 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.559 (up axis z, height 26.83 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.385 (up axis z, height 26.83 mm)
- Fine features: none flagged
- Full-size section that fits: the polar cap inside a 35.7 mm circle, 14.9 mm tall, fits D40 at full size

## Printing it on FT-1

The shell does not fit FT-1 at full size (54 mm). Print the polar cap as a full-size section: the dome inside a 35.7 mm circle and 14.9 mm tall, with the apical hole and the edges of the screw holes (D40).

## Regulatory route

- Regulator: FDA 510(k) K242744 (2025-06-05)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 11.5 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
