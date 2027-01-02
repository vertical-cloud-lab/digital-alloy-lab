# IMI Critical Engineering LPBF Inconel 718 choke-valve trim (cage) with a DRAG multi-stage flow path (API 20S AMSL 3): reconstruction

Trim (cage) of a choke valve in oil and gas production: its DRAG multi-stage path cuts the pressure drop in steps so erosion and noise stay low. Printed in Inconel 718 to API 20S AMSL 3 for an operator field trial (S1, S3).

Catalog row `imi-critical-in718-choke-valve-cage` in [`../catalog.md`](../catalog.md). Process LPBF (Velo3D Sapphire), material IN718. **Fidelity C**: Velo3D's case study (S3) states the trim as 106 mm diameter x 150 mm tall, and Velo3D's side-on photo of the two finished trims (S4) gives the profile, scaled radially from the 106 mm and axially from the 150 mm: the perforated barrel and its eleven rows of outlet holes, the castellated collar with U-slots, and the spigot with three seal grooves. The bore and the DRAG path inside the wall are not visible and are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`imi-critical-in718-choke-valve-cage.step`](imi-critical-in718-choke-valve-cage.step), [`imi-critical-in718-choke-valve-cage.stl`](imi-critical-in718-choke-valve-cage.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Laying the groundwork for industrial 3D-printed parts](https://www.laserfocusworld.com/industrial-laser-solutions/article/14213498/laying-the-groundwork-for-industrial-3d-printed-parts) (Laser Focus World, 2021-12-21) | copyrighted, cited only | IMI Critical choke-valve cage with a DRAG flow path, Inconel 718, Velo3D Sapphire at Knust-Godwin, API 20S AMSL 3, two first articles in an operator field trial (December 2021) |
| S2 | [API Specification 20S, Additively Manufactured Metallic Components for Use in the Petroleum and Natural Gas Industries](https://www.api.org/products-and-services/standards/important-standards-announcements/api-20s) (American Petroleum Institute, 2021) | copyrighted, cited only | AMSL 3 is the highest specification level |
| S3 | [Print and repeat: validating metal AM part repeatability and scalability (case study)](https://web.archive.org/web/20240919181958/https://velo3d.com/wp-content/uploads/2023/09/Print-and-Repeat-Validating-Metal-AM-Part-Repeatability-Scalability-Final.pdf) (Velo3D, 2023) | copyrighted, cited only (read from the Internet Archive copy; the original URL now refuses) | part table: choke valve trim, Inconel 718, laser powder bed fusion, 106 mm diameter x 150 mm height; first printed November 2020 on a Sapphire at Knust-Godwin; the same print file then built six times, two trims per build, in six locations, each build tested twice in XY and twice in Z for UTS and yield per API 20S AMSL 3 |
| S4 | [Industrial 3D-printed parts for oil and gas field service applications (case study)](https://cdn.goengineer.com/velo3d-imi-critical-engineering-case-study-goengineer.pdf) (Velo3D (copy hosted by GoEngineer), 2021) | copyrighted; photos measured, not copied | Image 4a: two trims on the Sapphire build plate; Image 4b: the two trims after finishing, side on (left trim measured from the PDF's image mask: barrel 220 px, collar 280 px, spigot 203-213 px across, 379 px tall), marked API20S-3 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S3 states the trim as 106 mm diameter x 150 mm tall, Inconel 718 by laser powder bed fusion on a Velo3D Sapphire.
2. S4 Image 4b (the two finished trims, side on) is measured from the PDF's image mask: the widest feature, the collar, is
   280 px (106 mm, 0.379 mm/px across), and the trim is 379 px between its top and bottom face centers (150 mm, 0.396 mm/px
   along the axis; the camera is slightly above, so the two scales differ by about 4%).
3. Profile: 83.4 mm barrel from 95 mm to the top, with eleven staggered rows of about 36 one-millimeter outlet holes from
   100 mm up; a 106 mm collar from 56 to 95 mm with a 6 mm chamfer, six lugs, notches 14 mm wide and 15 mm deep and U-slots;
   an 80.7 mm spigot with three 3 mm seal grooves; a 77 mm tail.
4. The bore (60 mm) and the DRAG path in the wall (a channel behind each hole column, inner ports between the outlet rows,
   so the flow turns twice) are plausible: S4 shows neither.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od_max` | 106 mm | S3: 106 mm diameter (stated); the widest feature in S4 Image 4b is the collar, 280 px | +-0.5 |
| `height` | 150 mm | S3: 150 mm height (stated); 379 px in S4 Image 4b between the top and bottom face centers | +-0.5 |
| `barrel_od` | 83.4 mm | S4 Image 4b: 220 px of the collar's 280 px | +-3 |
| `collar_z0` | 56.1 mm | S4 Image 4b: collar underside 237 px below the top face (0.396 mm/px) | +-3 |
| `collar_z1` | 95.4 mm | S4 Image 4b: lug tops 138 px below the top face | +-3 |
| `collar_chamfer` | 6 mm | S4 Image 4b: the lug tops read 95 mm across (250 px) against the collar's 106 | +-2 |
| `lugs` | 6 count | S4 Image 4b: three lugs and two notches show on the near half | +-1 |
| `notch_w` | 14 mm | S4 Image 4b (scaled) | +-3 |
| `notch_depth` | 15 mm | S4 Image 4b (scaled) | +-3 |
| `uslot_w` | 9 mm | S4 Image 4b: U-slot in a lug (scaled); two of the six lugs carry one (est.) | +-2 |
| `spigot_od` | 80.7 mm | S4 Image 4b: 213 px | +-3 |
| `tail_od` | 77 mm | S4 Image 4b: 203 px | +-3 |
| `grooves` | 3 count | S4 Image 4b: three seal grooves on the spigot | exact |
| `groove_z` | 36.7 mm | S4 Image 4b: grooves at about 31, 37 and 43 mm from the bottom (middle one given) | +-3 |
| `hole_rows` | 11 count | S4 Image 4b: eleven rows of outlet holes | +-1 |
| `hole_cols` | 36 count | S4 Image 4b: about 15 columns across the near half, 6.9 mm apart at the front, staggered | +-6 |
| `hole_pitch_z` | 3.6 mm | S4 Image 4b: 9.2 px between rows | +-0.5 |
| `hole_band_z0` | 99.7 mm | S4 Image 4b: the lowest row just above the collar | +-3 |
| `hole_dia` | 1 mm | S4 Image 4b: holes about 2.5 px across (est.) | +-0.3 |
| `bore` | 60 mm | plausible: plug diameter, not visible in S4 | +-8 |
| `channel` | 2 mm | plausible: one 2 mm square mid-wall channel behind each hole column (the DRAG turns) | +-1 |
| `inner_port` | 1.6 mm | plausible: three inner ports per channel, between the outlet rows | +-0.5 |

## What the evidence pins down

- 106 mm diameter x 150 mm height, Inconel 718, laser powder bed fusion; first printed November 2020 on a Velo3D Sapphire at Knust-Godwin; then built six times, two per build, in six locations (S3)
- built and tested to API 20S at AMSL 3 (marked API20S-3), flow-tested at IMI Critical; two first articles in a December 2021 field trial (S1, S3, S4)
- profile from S4's photo: 83 mm barrel with eleven rows of small outlet holes, a 106 mm castellated collar with six lugs, an 81 mm spigot with three grooves and a 77 mm tail

## Still guessed

- the bore
- the internal DRAG labyrinth
- the hole size and column count (to about 6)
- U-slot count
- feature heights to about 3 mm (the photo is taken from slightly above)
- **Plausible, not from evidence:** 60 mm bore
- **Plausible, not from evidence:** the DRAG path inside the wall: a 2 mm channel behind each of the 36 hole columns, with three 1.6 mm inner ports per channel between the outlet rows
- **Plausible, not from evidence:** U-slots in two of the six lugs
- **Plausible, not from evidence:** 1 mm outlet holes

## Model and FT-1

- Bounding box 106.0 × 106.0 × 150.0 mm, volume 466.3 cm³ (3819.0 g in IN718 by handbook density; 1245.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.142x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.104 (up axis y, height 105.97 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.142 (up axis y, height 105.97 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.123 (up axis y, height 105.97 mm)
- Fine features: smallest channel/hole 0.142 mm at 0.142 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm axial slab through the wall, 23.5 x 106.5 mm on T3 (print/wall-slab-11mm): one hole column with its channel and inner ports, a lug with its U-slot and the top seal groove

## Printing it on FT-1

The trim is 150 mm tall and 106 mm across, so it does not fit FT-1 whole. The print piece is an 11 mm axial slab through
the wall, 23.5 x 11 x 106.5 mm lying on its side on T3 (print/wall-slab-11mm): a column of eleven 1 mm outlet holes, the
2 mm channel behind it and its three inner ports, a castellation lug with its U-slot, and the top seal groove. The 1 mm
holes are near FT-1's small-hole limit: print them, but expect them to need reaming, as the real part's finishing would.
