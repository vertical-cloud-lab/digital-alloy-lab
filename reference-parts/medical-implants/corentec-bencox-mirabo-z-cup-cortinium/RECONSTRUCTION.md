# Corentec BENCOX Mirabo Z Cup Cortinium, 54 mm 3-hole (machined Ti-6Al-4V shell, DED porous CP Ti coating): reconstruction

The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its DED-printed porous titanium coating and optional screws, and carries the crosslinked polyethylene liner.

Catalog row `corentec-bencox-mirabo-z-cup-cortinium` in [`../catalog.md`](../catalog.md). Process machined Ti-6Al-4V shell; porous CP Ti coating by DED (laser metal deposition), material Ti-6Al-4V. **Fidelity B**: the 54 mm outer diameter and the three holes are stated (S4), which fixes the envelope; the wall, coating, flattened pole, hole positions and liner seat are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `corentec-bencox-mirabo-z-cup-cortinium.step`, `corentec-bencox-mirabo-z-cup-cortinium.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K210614, BENCOX Mirabo Z Cup Cortinium](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K210614.pdf) (US FDA (510(k) summary), 2022-05-24) | US-gov public record | machined Ti-6Al-4V (F136) non-hemispherical shell with an AM pure titanium (F1580) porous coating; screw holes; XLPE liners |
| S2 | [510(k) summary K223223, BENCOX Mirabo Z Cup Cortinium (50 mm)](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K223223.pdf) (US FDA (510(k) summary), 2023-02-27) | US-gov public record | thinner 50 mm shell added, same AM process (context) |
| S3 | [Corentec acetabular cup with 3D printed coating approved by FDA](https://www.asiae.co.kr/en/article/2022052611050159558) (Asia Economy (asiae.co.kr), 2022-05-26) | copyrighted, cited only | DED/DMT coating from the subsidiary; pore size 200-500 um (press) |
| S4 | [GUDID records for BENCOX Mirabo Z Cup Cortinium (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=device_description:"Cortinium") (US FDA / NLM GUDID, 2026-12) | US-gov public record | GUDID H1.A23.1054: BENCOX Mirabo Z cup Cortinium - 3hole, D54 (3-hole cups D44-D74) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

medlib.acetabular_shell from the stated 54 mm OD and an estimated 4.5 mm wall, with the apical hole, a tapered seat band and scallops; the pole flattened by a plane cut 1 mm up; three radial cluster holes spaced so neighbors keep at least 1.5 mm of metal at the inner surface (the build checks it).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 54 mm | S4 (stated: GUDID H1.A23.1054, 3-hole, D54) | +-0.1 |
| `wall` | 4.5 mm | est.: overall wall including the coating | +-1 |
| `coating` | 0.6 mm | est.: DED porous coating thickness (recorded only; drawn solid) | +-0.3 |
| `pole_flat` | 1 mm | est.: depth of the polar flat; S1 says non-hemispherical but not how | +-0.7 |
| `n_holes` | 3 count | S4 (stated: 3-hole) | exact |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm bone screws | +-0.3 |
| `apex_hole_d` | 6 mm | est.: threaded apical hole for the impactor | +-1.5 |
| `rim_band` | 4.5 mm | est.: liner seat band at the rim | +-2 |
| `rim_taper` | 9 deg | est.: seat taper half-angle | +-3 |
| `n_scallops` | 10 count | est.: anti-rotation scallops for the liner | +-4 |

## What the evidence pins down

- 54 mm outer diameter, three holes (S4)
- non-hemispherical shell (S1)
- machined Ti-6Al-4V shell with a DED CP Ti coating (S1, S3)
- coating pores 200-500 um (S3, press)

## Still guessed

- how the shell departs from a hemisphere
- wall and coating thickness
- hole positions
- liner locking geometry
- coating porosity and strut size
- **Plausible, not from evidence:** 4.5 mm wall with a 0.6 mm coating (drawn solid)
- **Plausible, not from evidence:** a 1 mm polar flat standing in for the non-hemispherical shape
- **Plausible, not from evidence:** three cluster holes with 8.1 mm of metal between neighbors at the inner surface
- **Plausible, not from evidence:** apical hole, liner seat band and 10 scallops

## Model and FT-1

- Bounding box 54.0 × 54.0 × 26.0 mm, volume 16.4 cm³ (72.5 g in Ti-6Al-4V by handbook density; 43.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.577x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.423 (up axis z, height 26.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.577 (up axis z, height 26.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.385 (up axis z, height 26.0 mm)
- Fine features: none flagged
- Full-size section that fits: the polar cap inside a 35.8 mm circle (about 12 mm tall, with the flat and the apical hole) fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.57x, on D40 (39.8 mm, 15 mm tall). Only the outer coating is printed on the real cup (by DED onto a machined shell); a powder-bed print of the polar cap with the flat and the apical hole, laid rim side down, shows the shell's shape at full size.

## Regulatory route

- Regulator: FDA 510(k) K210614 (2022-05-24); K223223 (2023-02-27)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 12.3 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
