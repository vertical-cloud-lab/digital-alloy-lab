# WAAM subsea welding-neck flange, 11 in API 6A 10,000 psi (Saipem, printed by Vallourec): reconstruction

Flanged pressure connection in a subsea pipeline system: a welding-neck flange that joins a pipe end to a 10,000 psi API 6A connection (S1).

Catalog row `saipem-vallourec-waam-11in-api6a-subsea-flange` in [`../catalog.md`](../catalog.md). Process WAAM (wire arc DED), then machined, material HSLA steel. **Fidelity B**: S1 states the type (welding neck), size (11 in) and rating (API 6A, 10,000 psi), and API 6A's Type 6BX table fixes the flange, hub and bolting (S2, read from a reproduction of the table and cross-checked against IKM's datasheets for the smaller sizes, S3). The BX-158 ring groove is from a gasket maker's reproduction of API 6A's groove table (S4). The neck's taper and the length of the weld end are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `saipem-vallourec-waam-11in-api6a-subsea-flange.step` and `saipem-vallourec-waam-11in-api6a-subsea-flange.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Wire Arc Additive Manufacturing for Subsea Components - The First of a Kind 3D Printed Subsea Flange (Arcangeletti et al., Saipem and Vallourec, OTC-32364-MS)](https://doi.org/10.4043/32364-MS) (Offshore Technology Conference, 2023-04-24) | abstract read through OpenAlex (W4366777536); paper not read | text: 11 in API 6A 10,000 psi welding neck, ASTM A694 F65-equivalent grade, DNVGL-ST-B203 AMC 3, pre-build piece, full-scale print, NDT, then destructive tests in critical areas |
| S2 | [API Specification 6A, Type 6BX flanges for 10,000 psi rated working pressure, 11 in row](https://www.api.org/products-and-services/standards) (American Petroleum Institute, current edition) | standard, cited only | OD 25.75 in, thickness 5.56 in, hub at base 16.88 in, bolt circle 22.25 in, 16 bolts in 1.88 in holes, ring BX-158 (values read from a reproduction of the table found by a web search; see S3 for the cross-check) |
| S3 | [API flange datasheets, Type 6BX 69.0 MPa (10,000 psi), 1-13/16 to 9 in](https://www.ikm.no/getfile.php/13189030-1609850229/Import/new-equipment-catalog/WFlange%20API/472838.pdf) (IKM, 2021-01-05) | copyrighted, cited only | the 9 in sheet: 550 mm OD, 16 holes of 42 mm, BX-157; the 1-13/16, 2-9/16, 3-1/16 and 7-1/16 in sheets give 185, 230, 270 and 480 mm and 8, 8, 8 and 12 holes, matching the same API table rows as S2's 11 in values |
| S4 | [Technical data sheet: Style BX ring type joint gasket (TME BX)](https://cdn.shopify.com/s/files/1/0881/7528/files/TME_BX.pdf) (TME, not dated) | copyrighted, cited only | a gasket maker's reproduction of API 6A's BX ring and groove table: BX-158 is the ring for 11 in at 10,000 and 15,000 psi, and its groove is 14.064 in outside diameter (G), 1.149 in wide (N) and 0.56 in deep (E), with 23 deg walls |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 654 mm flange disk, 141 mm thick, with sixteen 47.8 mm holes on a 565 mm circle and a BX-158 ring groove in its face (357.2 mm outside diameter, 29.2 mm wide, 14.2 mm deep, 23 deg walls), and a hub that tapers from 429 mm at the flange back to a 400 mm neck over 103 mm, all bored to 279 mm. The flange and bolting are API 6A's Type 6BX 10,000 psi row for 11 in (S2); S1 states the type, size, rating and alloy.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `bore` | 279.4 mm | S1: 11 in nominal size (API 6A bore equals the nominal size) | +-2 % |
| `od` | 654.05 mm | S2: flange OD, 11 in Type 6BX 10,000 psi | +-1 % |
| `t` | 141.224 mm | S2: total flange thickness | +-2 % |
| `hub_base_d` | 428.752 mm | S2: hub diameter at the flange back | +-2 % |
| `bc` | 565.15 mm | S2: bolt circle | +-1 % |
| `n_bolts` | 16 count | S2: number of bolts | stated |
| `hole_d` | 47.752 mm | S2: bolt hole diameter (1-3/4 in studs) | +-2 % |
| `neck_d` | 400.05 mm | S2 row, read as the welding neck's diameter at the weld end (est. interpretation of the column) | +-5 % |
| `hub_l` | 103.124 mm | S2 row, read as the hub length behind the flange (est. interpretation of the column) | +-15 % |
| `groove_od` | 357.226 mm | S4: BX-158 groove outside diameter G (S2 names the ring) | +0.004/-0 in |
| `groove_w` | 29.1846 mm | S4: BX-158 groove width N at the face | +0.004/-0 in |
| `groove_h` | 14.224 mm | S4: BX-158 groove depth E | +0.02/-0 in |
| `groove_angle` | 23 deg | S4: angle of the groove walls (the drawing shows both walls at 23 deg) | +-0.25 |

## What the evidence pins down

- an 11 in API 6A 10,000 psi welding-neck flange in an ASTM A694 F65-equivalent grade, the largest part Vallourec had printed by WAAM (S1)
- made, inspected and tested to DNVGL-ST-B203 for AMC 3; a pre-build piece first, then the full-scale flange, NDT and destructive tests in its critical areas (S1)
- OD, thickness, hub, bolt circle, bolt count and hole size from API 6A (S2)
- the BX-158 ring groove: 357.2 mm outside diameter, 29.2 mm wide and 14.2 mm deep, with 23 deg walls (S4)

## Still guessed

- the hub taper and neck length
- the groove's corner radii
- the as-printed preform before machining
- **Plausible, not from evidence:** the hub drawn as a straight cone from the flange back to the neck diameter
- **Plausible, not from evidence:** a flat face

## Model and FT-1

- Bounding box 654.0 × 654.0 × 244.3 mm, volume 41987.6 cm³ (329602.8 g in HSLA steel by handbook density; 112106.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0547x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.045 (up axis z, height 244.35 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0547 (up axis z, height 244.35 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0318 (up axis z, height 244.35 mm)
- Fine features: none flagged
- Full-size section that fits: the flange is 654 mm across; an 11 mm slab through the bore wall and a bolt hole at full size shows the thick-section WAAM wall the qualification tested

## Printing it on FT-1

Not a candidate for FT-1 at full size (a 654 mm forging-class part in pipeline steel); the 0.07x whole model shows the shape. Its value for the lab is the qualification route: DNVGL-ST-B203 AMC 3 testing of a printed pressure part.

## Notes

Saipem's 2021 R&D program; the same team's WAAM tee branch (OTC 2025) is cataloged separately. Destructive tests mean this flange was a qualification article, not a part put into service.
