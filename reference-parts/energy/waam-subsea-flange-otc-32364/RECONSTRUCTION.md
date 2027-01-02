# Saipem / Vallourec WAAM subsea flange (OTC 32364): 11 in. API 6A 10,000 psi welding-neck flange in F65-equivalent steel: reconstruction

Welding-neck flange for a subsea pipeline system, rated 10,000 psi (API 6A, ring joint BX-158): the first trial of Saipem's 2021 R&D initiative to make subsea pipeline components by WAAM, printed by Vallourec and qualified to DNVGL-ST-B203 AMC 3 (S1).

Catalog row `waam-subsea-flange-otc-32364` in [`../catalog.md`](../catalog.md). Process WAAM (wire arc additive manufacturing), machined, material Steel A694 F65. **Fidelity B**: The paper's abstract (S1) states the part: an 11 in. API 6A 10,000 psi welding-neck flange in an A694 F65 equivalent grade. Its flange, hub, bolting and ring groove follow API 6A's 6BX table for that size and class (S3) and the BX-158 groove (S4). The weld neck beyond the standard hub, the raised-face height and the hub fillet's shape are plausible, and the paper's own drawing was not read.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`waam-subsea-flange-otc-32364.step`](waam-subsea-flange-otc-32364.step), [`waam-subsea-flange-otc-32364.stl`](waam-subsea-flange-otc-32364.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Wire arc additive manufacturing for subsea components: the first of a kind 3D printed subsea flange](https://doi.org/10.4043/32364-MS) (Offshore Technology Conference, OTC-32364-MS, 2023) | copyrighted, cited only | abstract, read from Crossref's public metadata for the DOI: Saipem launched an R&D initiative in 2021 to use WAAM for subsea pipeline components and assigned the first trial, a subsea flange, to Vallourec; ASTM A694 F65 equivalent grade; a welding neck 11 in. API 6A (10,000 psi) flange, the largest part Vallourec had printed by WAAM; manufactured, inspected and tested to DNVGL-ST-B203 for AMC 3; a pre-build piece first, then the full-scale flange, with destructive tests in critical areas after NDT |
| S2 | [Edison literature search: oil and gas](../edison/oil-gas/answer.md) (this repository, edison/oil-gas/answer.md, 2026-12-17) | search summary (ours) | summary |
| S3 | [Dimensions of API 6A Type 6BX integral flanges, 2,000-20,000 psi working pressure](https://wermac.org/flanges/dimensions_api-6a_6bx-integral-flanges_2000-20000-psi.html) (Wermac, n.d.) | web page, cited only | API Spec 6A's 6BX table, 10,000 psi, 11 in. row: bore 11.03 in., OD 25.75 in., raised face 16.88 in. diameter, total thickness 5.56 in., hub 17.75 in. at the flange and 15.75 in. at its end, 4.06 in. long with a 0.62 in. radius; bolt circle 22.25 in., 16 bolts of 1-3/4 in. in 1.88 in. holes; ring BX-158 |
| S4 | [Technical data sheet: style BX ring type joint gasket](https://cdn.shopify.com/s/files/1/0881/7528/files/TME_BX.pdf) (TME (gasket maker), 2012) | data sheet, cited only | BX-158 (11 in., 10,000-20,000 psi): groove outside diameter 14.064 in., width 1.149 in., depth 0.56 in.; ring outside diameter 13.860 in. |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's abstract (public in Crossref's metadata for the DOI) names the part: a welding-neck 11 in. API 6A 10,000 psi flange in an ASTM A694 F65 equivalent grade, made and tested to DNVGL-ST-B203 AMC 3.
2. API 6A's Type 6BX table for 11 in. at 10,000 psi (as reproduced by S3) gives the 11.03 in. bore, the 25.75 in. OD, the 5.56 in. total thickness, the 16.88 in. raised face, the hub (17.75 in. at the flange, 15.75 in. at 4.06 in., 0.62 in. radius), and 16 holes of 1.88 in. on a 22.25 in. circle (placed off the center lines, as API and ASME drill them); S4 gives the BX-158 groove (14.064 in. outside, 1.149 in. wide, 0.56 in. deep).
3. Beyond the standard hub, a plausible 4 in. neck tapers to an NPS 12 weld end (12.75 in. OD, so a 0.875 in. wall at the 11 in. bore) with a 37.5 deg bevel; the raised-face height (0.25 in.) is plausible. The model weighs about `model_mass` kg in steel.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `bore` | 280.2 mm | S3 (API 6A 6BX, 10,000 psi, 11 in.): 11.03 in. bore | +-1 |
| `flange_od` | 654 mm | S3 (API 6A 6BX, 10,000 psi, 11 in.): 25.75 in. +-0.12 in. | +-3 |
| `total_thickness` | 141.2 mm | S3 (API 6A 6BX, 10,000 psi, 11 in.): 5.56 in. including the raised face | +-2 |
| `raised_face_dia` | 428.8 mm | S3 (API 6A 6BX, 10,000 psi, 11 in.): 16.88 in. | +-2 |
| `raised_face_height` | 6.4 mm | est.: 0.25 in.; the height is not in S3's table | +-3 |
| `hub_dia_at_flange` | 450.8 mm | S3 (API 6A 6BX, 10,000 psi, 11 in.): 17.75 in. | +-2 |
| `hub_dia_at_end` | 400 mm | S3 (API 6A 6BX, 10,000 psi, 11 in.): 15.75 in. | +-2 |
| `hub_length` | 103.1 mm | S3 (API 6A 6BX, 10,000 psi, 11 in.): 4.06 in. from the back of the flange | +-2 |
| `hub_radius` | 15.7 mm | S3 (API 6A 6BX, 10,000 psi, 11 in.): 0.62 in. | +-1 |
| `bolt_circle` | 565.1 mm | S3 (API 6A 6BX, 10,000 psi, 11 in.): 22.25 in. | +-0.5 |
| `bolt_holes` | 16 count | S3 (API 6A 6BX, 10,000 psi, 11 in.): 16 bolts of 1-3/4 in. | 0 |
| `bolt_hole_dia` | 47.8 mm | S3 (API 6A 6BX, 10,000 psi, 11 in.): 1.88 in. +0.09 in. | +2.3/-0 |
| `groove_od` | 357.2 mm | S4: BX-158 groove outside diameter 14.064 in. | +-0.2 |
| `groove_width` | 29.2 mm | S4: BX-158 groove width 1.149 in. (drawn square-sided; BX grooves have tapered walls) | +-0.2 |
| `groove_depth` | 14.2 mm | S4: BX-158 groove depth 0.56 in. | +-0.5 |
| `weld_end_od` | 323.8 mm | est.: NPS 12 line pipe (12.75 in. OD), which with an 11 in. bore needs a 0.875 in. wall; S1 does not name the pipe | +-25 |
| `neck_length` | 101.6 mm | est.: from the end of the standard hub to the weld end | +-40 |
| `weld_bevel` | 37.5 deg | est.: standard butt-weld bevel (ASME B16.25) | +-2.5 |
| `model_mass` | 353 kg | computed from the model at 7.85 g/cm3 |  |

## What the evidence pins down

- the part: a welding-neck 11 in. API 6A 10,000 psi subsea flange, the largest part Vallourec had printed by WAAM, for a Saipem R&D initiative on WAAM subsea pipeline components (S1)
- ASTM A694 F65 equivalent grade; DNVGL-ST-B203 AMC 3; a pre-build piece, then the full-scale flange with destructive tests after NDT (S1)
- flange OD, thickness, raised face, hub, bolt circle, 16 bolt holes and ring BX-158 from API 6A's table (S3) and the groove (S4)

## Still guessed

- the neck length and weld-end size
- the paper's own drawing and machining allowances
- **Plausible, not from evidence:** the weld neck from the end of the standard hub to an NPS 12 weld end (4 in.)
- **Plausible, not from evidence:** the raised-face height (0.25 in.)
- **Plausible, not from evidence:** square-sided ring groove (BX grooves have tapered walls)
- **Plausible, not from evidence:** the hub fillet drawn as a chamfer
- **Plausible, not from evidence:** as-printed WAAM stock and machining allowance not drawn

## Model and FT-1

- Bounding box 654.0 × 652.2 × 345.9 mm, volume 44978.7 cm³ (353083.0 g in Steel A694 F65 by handbook density; 120093.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0434x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0318 (up axis z, height 345.9 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0434 (up axis z, height 345.9 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0318 (up axis z, height 345.9 mm)
- Fine features: none flagged
- Full-size section that fits: not an FT-1 part (654 mm): print/groove-slab-11mm, a full-size 106 x 11 x 47 mm slab through the ring groove and raised face, fits T3

## Printing it on FT-1

At 654 mm and several hundred kilograms, this flange is a WAAM part far outside FT-1's scale. The full-size slab in
`print/groove-slab-11mm` (106 x 11 x 47 mm, lying flat on T3) crosses the bore edge, the raised face and its step, and the
BX-158 groove: it shows how a small machine holds a ring-joint groove's flat bottom and square corners, nothing about the
WAAM build itself.
