# PL-30 flushing-water pressure-reducing valve body (CuNi PBF-LB), Seawolf-class submarine: reconstruction

Body of the pressure-reducing valve that feeds the flushing-water (sanitary) system of a Seawolf-class submarine; printed because no casting had been made in over a decade and a new one would take 16 months (S1).

Catalog row `sib-seawolf-pl30-flushing-water-prv-body` in [`../catalog.md`](../catalog.md). Process PBF-LB (Penn United), machined and finished by VACCO, material CuNi 70/30 (C71500). **Fidelity C**: the body's outline, the port heights and the gooseneck inlet are scaled from VACCO's photo (S1) with a 3/4 in union nut as the scale; the seat stack inside is that of a spring-loaded PRV.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `sib-seawolf-pl30-flushing-water-prv-body.step` and `sib-seawolf-pl30-flushing-water-prv-body.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [US Navy cuts Seawolf submarine valve replacement lead time with Additive Manufacturing](https://www.metal-am.com/us-navy-cuts-seawolf-submarine-valve-replacement-lead-time-with-additive-manufacturing/) (Metal AM, 2026-10-06) | copyrighted, cited only | PL-30 flushing-water PRV, CuNi body by PBF-LB (Penn United), machined and assembled by VACCO, hydrotested at PSNS; photo sub-valve.jpg (580 x 350 px, courtesy VACCO Industries) used to scale the body |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Scaled from VACCO's photo in S1 (sub-valve.jpg, enlarged 3x): the right-hand union nut is about 170 px across corners, taken as a 3/4 in union nut (about 52 mm), so about 0.31 mm/px. The round body is about 220 px wide and 410 px from the bonnet joint to the bottom cover; the left union sits about 40 px below the top and its gooseneck joins the body about 190 px above the bottom; the right union is about 240 px above the bottom. The gooseneck is drawn as a short horizontal stub, a sphere at the bend and a straight leg into the inlet chamber. Inside, a spring-loaded PRV's stack: inlet chamber, seat partition, outlet chamber, and the bonnet's piston or diaphragm bore at the top. The valve faces the camera at about 30 deg, so lengths along the ports carry +-25 %.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `body_d` | 67 mm | S1 photo: main body about 220 px wide at 0.31 mm/px | +-17 mm |
| `body_h` | 125 mm | S1 photo: about 410 px from the bonnet joint to the bottom cover | +-30 mm |
| `top_block` | 72 mm | S1 photo: the top of the body is square with flat faces, a little wider than the round body | +-18 mm |
| `top_block_h` | 34 mm | S1 photo: flat-faced upper part about 110 px tall | +-10 mm |
| `bottom_flange_d` | 76 mm | S1 photo: bottom cover ring with small cap screws, a little wider than the body | +-18 mm |
| `bottom_flange_t` | 9 mm | est. | +-3 mm |
| `inlet_z` | 112 mm | S1 photo: left union about 40 px below the top of the body | +-12 mm |
| `inlet_entry_z` | 48 mm | S1 photo: the gooseneck joins the body about 190 px above the bottom | +-12 mm |
| `outlet_z` | 73 mm | S1 photo: right union about 240 px above the bottom | +-12 mm |
| `inlet_end_x` | 72 mm | S1 photo: inlet spigot ends about mid-nut, 218 px from the body axis | +-18 mm |
| `outlet_end_x` | 56 mm | S1 photo: outlet spigot ends about mid-nut, 177 px from the axis | +-14 mm |
| `nozzle_od` | 30 mm | S1 photo: gooseneck and outlet stub 75-90 px across; 3/4 in CuNi pipe size | +-6 mm |
| `spigot_od` | 34 mm | est.: union thread on the body ends | +-4 mm |
| `spigot_len` | 16 mm | est.: thread engagement inside the union nut | +-4 mm |
| `port_bore` | 19 mm | est.: 3/4 in | +-4 mm |
| `bonnet_bore` | 50 mm | est.: piston or diaphragm bore under the bonnet | +-8 mm |
| `bonnet_depth` | 22 mm | est. | +-6 mm |
| `chamber_d` | 40 mm | est.: outlet chamber above the seat and inlet chamber below it | +-8 mm |
| `partition_z` | 58 mm | est.: seat partition between the inlet entry and the outlet port | +-8 mm |
| `partition_t` | 8 mm | est. | +-3 mm |
| `seat_d` | 16 mm | est.: seat orifice of a 3/4 in PRV | +-4 mm |
| `bottom_bore` | 46 mm | est.: recess for the bottom cover | +-6 mm |
| `screw_hole` | 5 mm | est.: tap drill for M6 cap screws (bottom cover and bonnet) | +-1 mm |

## What the evidence pins down

- round body with a flat-faced square top, a gooseneck inlet entering low and a straight outlet at mid height, union ends, a bolted bottom cover and a bonnet with a brass spring housing on top (S1 photo)
- CuNi PBF-LB body, machined, NDT, hydrotested, delivered and installed within nine months (S1)

## Still guessed

- absolute size (+-25 %): the scale is a union nut of assumed size
- every internal passage, the seat and the wall thickness
- **Plausible, not from evidence:** 3/4 in union spigots and 19 mm port bores
- **Plausible, not from evidence:** inlet chamber, 16 mm seat in an 8 mm partition, outlet chamber, 50 mm bonnet bore
- **Plausible, not from evidence:** six bottom-cover and four bonnet cap-screw holes
- **Plausible, not from evidence:** 70/30 CuNi (S1 says copper-nickel only)

## Model and FT-1

- Bounding box 128.0 × 76.0 × 129.0 mm, volume 363.5 cm³ (3249.5 g in CuNi 70/30 (C71500) by handbook density; 970.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.197x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.145 (up axis y, height 75.98 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.197 (up axis y, height 75.98 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.123 (up axis y, height 75.98 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slab through the port axes, trimmed to 108 x 47 mm around the seat partition and outlet port, fits T3 at full size

## Printing it on FT-1

About 145 x 76 x 125 mm: too big for FT-1 at full size. Print the whole body at about 0.1x on D40, or a full-size 11 mm slab through the seat partition and outlet port trimmed to 108 x 47 mm, which tests CuNi walls and a 16 mm seat bore of the size that must pass the hydrostatic test (S1).

## Notes

The hull and system are not named in S1 beyond 'flushing water'; on submarines that is the sanitary system's seawater supply, not a reactor-plant system. Only the CuNi body is modeled; the bonnet, the brass spring housing, the bottom cover and the union nuts are separate parts.
