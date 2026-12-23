# Corin Trinity PLUS acetabular shell, 48 mm (AM porous titanium alloy, K172551): reconstruction

The cementless acetabular component of a total hip: pressed into the reamed acetabulum and held by bone ingrowth into its porous outer layer and optional screws, it carries a polyethylene or CoCr dual-mobility liner that the femoral head (Corin 12/14 stems) articulates in.

Catalog row `corin-trinity-plus-acetabular-shell` in [`../catalog.md`](../catalog.md). Process powder bed fusion (S1: additively manufactured porous outer structure, ASTM F3001 powder; laser or electron beam not named), material Ti-6Al-4V ELI. **Fidelity B**: the 48 mm outer diameter is a stated size (S2 GUDID), which fixes the hemispherical envelope; the wall, porous layer, holes and liner seat are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `corin-trinity-plus-acetabular-shell.step`, `corin-trinity-plus-acetabular-shell.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Trinity PLUS Acetabular Shell 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K172551.pdf) (US FDA, 2018-06-15) | US-gov public record | additively manufactured porous outer structure, titanium alloy powder per ASTM F3001, polyethylene and dual-mobility liners, titanium screws |
| S2 | [GUDID record, Corin Trinity PLUS Acetabular Shell](https://accessgudid.nlm.nih.gov/devices/05055343898123) (US FDA / NLM, 2026-12) | US-gov public record | a 48 mm shell, taper size 2 (the modeled size) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical shell from the 48 mm OD (stated, S2) and an estimated 3.5 mm wall, with radial screw holes, an apical hole and a conical liner seat at the rim (medlib.acetabular_shell).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 48 mm | S2 GUDID record (stated: 48 mm shell, taper size 2); the catalog row lists 46-71 mm from the maker's listing (secondary) | nominal |
| `wall` | 3.5 mm | est.: overall wall (dense plus porous) of a press-fit modular shell; not published | +-1 |
| `n_holes` | 3 count | est.: S1 lists titanium screws; the hole layout is not published | +-2 |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm acetabular screws | +-0.5 |
| `hole_polar` | 35 deg | est.: dome holes about 35 deg from the pole | +-10 |
| `hole_spread` | 40 deg | est.: azimuth step between holes | +-10 |
| `apex_hole_d` | 6 mm | est.: threaded apical hole for the impactor | +-1.5 |
| `rim_band` | 4 mm | est.: liner taper seat at the rim (taper size 2 per S2; taper geometry not published) | +-2 |
| `rim_taper` | 9 deg | est.: liner taper half-angle | +-3 |

## What the evidence pins down

- 48 mm shell, taper size 2 (S2)
- titanium alloy per ASTM F3001 with an AM porous outer structure (S1)

## Still guessed

- wall and porous-layer thickness
- whether the dense shell is printed with the porous layer
- hole layout
- taper and locking geometry
- the randomized porous structure (no pore, strut or porosity numbers published)
- **Plausible, not from evidence:** 3.5 mm overall wall
- **Plausible, not from evidence:** three dome screw holes and an apical hole
- **Plausible, not from evidence:** liner taper band at the rim
- **Plausible, not from evidence:** the porous outer layer is drawn solid; no pore or porosity values are public

## Model and FT-1

- Bounding box 48.0 × 48.0 × 23.8 mm, volume 10.3 cm³ (45.6 g in Ti-6Al-4V ELI by handbook density; 27.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.63x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.462 (up axis z, height 23.81 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.63 (up axis z, height 23.81 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.433 (up axis z, height 23.81 mm)
- Fine features: none flagged
- Full-size section that fits: the polar cap inside a 35.7 mm circle, 14.9 mm tall, fits D40 at full size

## Printing it on FT-1

The shell does not fit FT-1 at full size (48 mm). Print the polar cap as a full-size section: the dome inside a 35.7 mm circle and 14.9 mm tall, with the apical hole and the edges of the screw holes (D40).

## Regulatory route

- Regulator: FDA 510(k) K172551 (2018-06-15)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 13.7 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
