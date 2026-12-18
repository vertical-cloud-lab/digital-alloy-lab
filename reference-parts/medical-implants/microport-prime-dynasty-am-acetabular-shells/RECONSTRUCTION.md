# MicroPort Prime AM Quad acetabular shell, 56 mm (printed Ti-6Al-4V shell and BIOFOAM coating): reconstruction

The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its printed porous coating and optional screws, and carries the polyethylene or dual-mobility liner.

Catalog row `microport-prime-dynasty-am-acetabular-shells` in [`../catalog.md`](../catalog.md). Process additive manufacturing from Ti-6Al-4V powder (process not named), shell and porous coating together, material Ti-6Al-4V. **Fidelity B**: the 56 mm outer diameter is a stated catalog size (S2), which fixes the hemispherical envelope; the wall, coating, holes and liner seat are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `microport-prime-dynasty-am-acetabular-shells.step`, `microport-prime-dynasty-am-acetabular-shells.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K202705, Prime and DYNASTY Additive Manufacturing Shells](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K202705.pdf) (US FDA (510(k) summary), 2021-08-20) | US-gov public record | shell and porous coating both printed from Ti-6Al-4V powder; Prime AM Solid 46-68 mm and Quad 42-68 mm, DYNASTY AM 46-76 mm |
| S2 | [GUDID records for PRIME (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:"PRIME") (US FDA / NLM GUDID, 2026-12) | US-gov public record | GUDID P3SAQD56: PRIME AM QUAD SHELL 56 MM GROUP D (the size modeled; also 46, 54 and 68 mm records) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

medlib.acetabular_shell from the stated 56 mm OD and an estimated 5 mm wall, with four radial holes, the apical hole, a tapered seat band and scallops; the build checks that neighboring holes keep at least 1.5 mm of metal at the inner surface.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 56 mm | S2 (stated: GUDID P3SAQD56, 56 mm), inside S1's 42-68 mm Quad range | +-0.1 |
| `wall` | 5 mm | est.: overall wall including the porous coating | +-1 |
| `porous_layer` | 1 mm | est.: printed BIOFOAM coating depth (recorded only; drawn solid) | +-0.5 |
| `n_holes` | 4 count | est.: four screw holes, read from the configuration name Quad (S1, S2) | +-1 |
| `hole_polar` | 35 deg | est.: holes 35 deg from the pole | +-10 |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm bone screws | +-0.3 |
| `apex_hole_d` | 6 mm | est.: threaded apical hole for the impactor | +-1.5 |
| `rim_band` | 4.5 mm | est.: liner seat band at the rim | +-2 |
| `rim_taper` | 9 deg | est.: seat taper half-angle | +-3 |
| `n_scallops` | 12 count | est.: anti-rotation scallops for the liner | +-4 |

## What the evidence pins down

- 56 mm outer diameter (S2)
- Quad configuration, 42-68 mm (S1)
- shell and coating printed together from Ti-6Al-4V (S1)

## Still guessed

- wall and coating thickness
- the hole count and layout behind the name Quad
- liner locking geometry
- coating pore size and porosity
- **Plausible, not from evidence:** 5 mm wall with a 1 mm porous coating (drawn solid)
- **Plausible, not from evidence:** four holes 35 deg from the pole, one per quadrant, 12.3 mm of metal between neighbors at the inner surface
- **Plausible, not from evidence:** apical hole
- **Plausible, not from evidence:** liner seat band and 12 scallops

## Model and FT-1

- Bounding box 56.0 × 56.0 × 27.8 mm, volume 19.3 cm³ (85.4 g in Ti-6Al-4V by handbook density; 51.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.539x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.395 (up axis z, height 27.84 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.539 (up axis z, height 27.84 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.371 (up axis z, height 27.84 mm)
- Fine features: none flagged
- Full-size section that fits: the polar cap inside a 35.8 mm circle (about 14 mm tall, with the apical hole and the four screw holes) fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.53x, on D40 (39.8 mm, 15 mm tall). Worth printing at full size: the polar cap with the apical hole and the four screw holes, cut flat and laid rim side down.

## Regulatory route

- Regulator: FDA 510(k) K202705 (2021-08-20)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 13.3 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
