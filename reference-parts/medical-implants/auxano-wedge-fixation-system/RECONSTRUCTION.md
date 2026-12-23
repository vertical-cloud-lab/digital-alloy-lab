# Auxano ARKEO Evans wedge 02-12008, 20 x 20 x 8 mm (AM Ti-6Al-4V ELI): reconstruction

Holds an Evans calcaneal lengthening (or a Cotton cuneiform) opening-wedge osteotomy open while it fuses; its hollow, fenestrated body is packed with bone graft and a plate fixes the osteotomy.

Catalog row `auxano-wedge-fixation-system` in [`../catalog.md`](../catalog.md). Process powder bed fusion (ASTM F3001), material Ti-6Al-4V ELI. **Fidelity B**: the footprint and height are a stated catalog size (S1 list, S2 GUDID 02-12008); the thin end, wall and fenestrations are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `auxano-wedge-fixation-system.step`, `auxano-wedge-fixation-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K251791, Auxano Wedge Fixation System](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K251791.pdf) (US FDA (510(k) summary), 2025-09-25) | US-gov public record | 510(k) summary: Ti-6Al-4V ELI per ASTM F3001; footprints 16 x 11 to 22 x 22 mm and heights 4.5-12 mm; hollow, fenestrated, open proximal face, packed with graft |
| S2 | [GUDID record 02-12008: ARKEO Evan's Wedge, 20x20x08](https://api.fda.gov/device/udi.json?search=version_or_model_number:%2202-12008%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | the modeled size: 20 x 20 mm footprint, 8 mm height (the brand name in GUDID is ARKEO, Wedge Fixation System) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

medlib.wedge minus an inner wedge offset by the wall and open through the thick end; square fenestrations cut through both bone faces and rounded slots through the side walls.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 20 mm | S2 GUDID 02-12008 (stated 20x20x08); S1 lists 20 x 20 mm; taken as the depth along the taper | exact |
| `W` | 20 mm | S2 GUDID 02-12008 (stated); S1 | exact |
| `t_big` | 8 mm | S2 GUDID 02-12008 (stated 8 mm height, taken at the thick end); S1 lists 8 mm | exact |
| `t_small` | 3 mm | est.: thin (medial) end of an Evans wedge | +-1 |
| `wall` | 1 mm | est.: shell wall of the hollow wedge (research hints) | +-0.5 |
| `fen` | 5 mm | est.: square fenestrations in the bone faces | +-1.5 |
| `fen_pitch` | 8 mm | est.: fenestration spacing (leaves a 3 mm web) | +-2 |
| `side_fen_l` | 5 mm | est.: side-wall fenestration length | +-2 |
| `side_fen_h` | 2.5 mm | est.: side-wall fenestration height | +-1 |
| `corner_r` | 2 mm | est. | +-1 |

## What the evidence pins down

- 20 x 20 mm footprint, 8 mm height (S1, S2)
- hollow and fenestrated with an unenclosed proximal face, Ti-6Al-4V ELI per ASTM F3001 (S1)

## Still guessed

- thin-end height
- wall thickness
- fenestrations
- whether the 8 mm is the thick-end height
- **Plausible, not from evidence:** 3 mm thin end
- **Plausible, not from evidence:** 1 mm wall
- **Plausible, not from evidence:** fenestration sizes and layout
- **Plausible, not from evidence:** the open end being the thick end

## Model and FT-1

- Bounding box 20.0 × 20.0 × 8.0 mm, volume 0.7 cm³ (3.1 g in Ti-6Al-4V ELI by handbook density; 1.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.38 (up axis z, height 8.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.34 (up axis z, height 8.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.781 (up axis z, height 8.0 mm)
- Fine features: none flagged
- Full-size section that fits: The whole wedge, lying on one bone face.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Print the whole wedge lying on one bone face; the 1 mm roof over the cavity needs support, which can be cleared out through the open end and the fenestrations.

## Regulatory route

- Regulator: FDA 510(k) K251791 (2025-09-25)
