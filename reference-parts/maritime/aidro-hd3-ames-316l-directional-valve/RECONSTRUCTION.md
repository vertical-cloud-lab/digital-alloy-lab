# Aidro HD3-AMES printed 316L directional-control valve body (CETOP 03 / NG6 subplate, marine hydraulics): reconstruction

Solenoid-operated directional control valve body for hydraulic actuators (cranes, winches) on corrosion-exposed decks; printed in 316L with a lighter, stiffer body than the machined block (S4).

Catalog row `aidro-hd3-ames-316l-directional-valve` in [`../catalog.md`](../catalog.md). Process LPBF (Aidro, now Danfoss), material 316L. **Fidelity C**: Aidro's brochure (S4) has photos of this printed body; its form (spool housing with open end bosses, four bolt tubes, S-shaped tank duct, nameplate frame) is scaled from the NG6 fixing-hole spacing (40.5 mm, tabulated in S5 and S6) using the four bolt tubes visible in the photo (330 px = 40.5 mm); the interface is the standard ISO 4401-03 pattern (S5, S6). Wall thickness and the interior are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `aidro-hd3-ames-316l-directional-valve.step` and `aidro-hd3-ames-316l-directional-valve.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Review of additive manufacturing in marine and offshore applications (Metals 16:596)](https://doi.org/10.3390/met16060596) (MDPI Metals, 2026-05) | CC BY 4.0 | Aidro 316L HD3-AMES valves: stackable valve 5 to 1.3 kg, valve block 0.8 to 0.3 kg |
| S2 | [Edison Scientific search summary (this repo)](../edison/marine-alloys-qualification/answer.md) (Edison Scientific, 2026-12-17) | search summary (this repo) | table rows on Aidro |
| S3 | [ISO 4401 / CETOP RP121H size 03 (NG6) mounting interface (standard)](https://www.iso.org/standard/36118.html) (ISO, 2005) | copyrighted, cited only | NG6 interface (the standard itself was not read; its dimensions are taken from S5 and S6) |
| S4 | [Stainless steel AMES valves, metal 3D printed (brochure)](https://aidro.it/wp-content/uploads/2021/06/AIDRO_Brochure_AMES.pdf) (Aidro, 2021) | copyrighted, cited only | page 1: HD3-AMES, 316L LPBF body with solenoid actuators, subplate interface per ISO 4401 / DIN 24340 (CETOP 03); photo of the printed valve with coils; photos of the conventional block (0.8 kg) and the printed body (0.3 kg) side by side; the printed body shows four bolt tubes, a red nameplate on a frame, an S-shaped tank duct, and open threaded end bosses |
| S5 | [Mounting surfaces for subplate valves, table P005-2/E (ISO 4401: 2005)](https://www.atos.com/tables/english/P005.PDF) (Atos, undated) | copyrighted, cited only | size 03 (4401-03-02-0-05): ports A, B, P, T diameter 7.5 mm max, 4 OR 108 seals |
| S6 | [Interface ISO size 03 to ISO 4401-03-02, form A6 to DIN 24 340 (drawing 400-P-030501)](https://www.bucherhydraulics.com/ff/400-P-030501-en.pdf) (Bucher Hydraulics, 2015) | copyrighted, cited only | dimensioned drawing: M5 fixing holes; x = 0, 12.7, 21.5, 30.2, 40.5 mm; y = 0.75, 5.1, 15.5, 25.9, 31, 31.75 mm; ports 7.0 mm max |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Scaled from Aidro's brochure photo of the printed body (S4, 344 x 382 px): the standard NG6 bolt spacing (40.5 mm) between the visible front bolt tubes sets the scale (8.15 px/mm at 2x). Port and bolt coordinates are the ISO 4401-03 values (S5, S6). The coils are not modeled. The model's mass is in part.yaml, to compare with S4's 0.3 kg.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `bolt_x` | 40.5 mm | S6 (dimensioned drawing): fixing holes 40.5 mm apart along the valve axis; S5 tabulates the same interface | +-0.1 mm |
| `bolt_y` | 31 mm | S6: fixing holes 31 mm apart across (31.75 and 0.75 mm from the datum, so 31.0 mm); replaces the 30.2 mm in the earlier D-grade build, which is the B-port x | +-0.1 mm |
| `port_d` | 7.5 mm | S5: ports A, B, P, T 7.5 mm max (S6: 7.0 mm max) | +-0.5 mm |
| `A_x` | 12.7 mm | S6: A port x from the F1 datum | +-0.2 mm |
| `B_x` | 30.2 mm | S6: B port x | +-0.2 mm |
| `PT_x` | 21.5 mm | S6: P and T port x | +-0.2 mm |
| `T_y` | 5.1 mm | S6: T port y | +-0.2 mm |
| `AB_y` | 15.5 mm | S6: A and B port y | +-0.2 mm |
| `P_y` | 25.9 mm | S6: P port y | +-0.2 mm |
| `L` | 74 mm | S4 photo (printed body, 344 x 382 px): body width 600 px at 2x enlargement; bolt tubes 330 px apart = 40.5 mm so 8.15 px/mm gives 73.6 mm (the tubes are nearer the camera than the end bosses, so the true length may be up to 10 % larger) | +-8 mm |
| `H` | 45 mm | S4 photo: 470 px vertical extent at 8.15 px/mm = 57.7 mm, less about 15 mm for the 25 deg view of the 31 mm depth, gives about 47 mm; cross-check: the conventional 0.8 kg steel block beside it measures about 43 mm on the same photo (hole spacing 400 px = 40.5 mm) | +-5 mm |
| `spool_od` | 26 mm | S4 photo: end boss height 215 px / 8.15 | +-3 mm |
| `spool_id` | 18 mm | S4 photo: end bore about 150 px / 8.15 | +-3 mm |
| `spool_z` | 25 mm | S4 photo: boss axis about 0.6 of the height above the interface plane | +-4 mm |
| `tube_od` | 13 mm | S4 photo: bolt tube 105 px / 8.15 | +-2 mm |
| `bolt_d` | 5.5 mm | est.: M5 clearance hole through each bolt tube (S6 specifies M5 fixing holes) | +-0.5 mm |
| `port_tube_od` | 11 mm | S4 photo: S-shaped tank duct about 90 px / 8.15 | +-2 mm |
| `label_w` | 46 mm | S4 photo: nameplate 380 px wide / 8.15 | +-4 mm |
| `label_d` | 24 mm | S4 photo: nameplate depth, foreshortened (est.) | +-5 mm |
| `wall` | 2.5 mm | est.: LPBF 316L wall | +-1 mm |

## What the evidence pins down

- 316L LPBF body, CETOP 03 / ISO 4401-03 subplate interface, solenoid-operated, body 0.3 kg against 0.8 kg conventional (S4)
- bolt pattern 40.5 x 31 mm (M5), ports P, T, A, B 7.5 mm at the S6 coordinates (S5, S6)

## Still guessed

- the geometry between the interface and the end bosses (lattice and ribs are not modeled)
- internal routing and spool bore
- **Plausible, not from evidence:** the interior (spool bore size, passages)
- **Plausible, not from evidence:** wall thicknesses
- **Plausible, not from evidence:** the base web between the bolt tubes
- **Plausible, not from evidence:** tube heights

## Model and FT-1

- Bounding box 74.0 × 48.0 × 45.0 mm, volume 46.1 cm³ (366.8 g in 316L by handbook density; 123.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.333x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.244 (up axis z, height 45.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.333 (up axis z, height 45.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.265 (up axis y, height 48.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slice through the ports (74 x 36 mm) fits T3 (112 x 51 mm)

## Printing it on FT-1

The 45 mm tall body is too tall for FT-1; print an 11 mm full-size slice on T3 through the interface ports and bolt tubes, or the body at 0.33x on D40.

## Notes

S4 states 0.3 kg for the printed HD3-AMES body (0.8 kg conventional); the review's 5 kg to 1.3 kg is a different, stackable valve and was the earlier basis of this model.
