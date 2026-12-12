# The control cabinet's cantilevered parts: inventory, screen and CalculiX FEA (#408)

Written by `analysis/fea/ft_cabinet.py md` from `cabinet.json`. Sterling asked, after the fast-track progression video (v3): *"Are some of those electrical box components going to be badly cantilevered?"* Every part in the cabinet stands out from a vertical back panel, so each is a cantilever; this file says how far each one's center of mass sits from its mount, what holds it, and what that mount sees at 1 g, in a handling or transport shock and in vibration.

## 1. Inventory

Written by `ft_cabinet.py inventory` (2026-12-12 08:54 UTC) from `cad/ft_electrical.py`'s own `cabinet()` for each layout. **Center of mass**: the centroid of the part's drawn solids at uniform density (an estimate; world mm, +x out of the back panel toward the door). **Arm**: from the mount's plane to the center of mass: a DIN part's from the rail's top (x 459.2, where its clip seats), a side-mounted supply's from the panel's face (x 451.7), a door part's from the door's inner face (x 640.2), the cabinet's from the stand's uprights' front face (x 437). **Mass**: the maker's data sheet where linked; "est." where no maker or distributor figure was found (the note says how it was estimated).

### Cabinet, FT-0 layout (FT-0)

| Part | Mass (kg) | Source | Mount | Center of mass x, y, z | Depth from panel | Arm | Moment at 1 g (N m) |
|---|---|---|---|---|---|---|---|
| SDR-240-24, 24 V control supply | 1.030 | [1.03 kg](https://www.meanwell.com/Upload/PDF/SDR-240/SDR-240-SPEC.PDF) | one DIN clip on its rear bracket (63 wide), rail A | 517, 0, 606 | 127 | 57.7 | 0.583 |
| LRS-350-24 heater supply (24 V 14.6 A) | 0.760 | [0.76 kg](https://www.meanwell.com/Upload/PDF/LRS-350/LRS-350-SPEC.PDF) | 2 x M4 into its side (Mean Well: 4-M4 L=5, both sides; one row of 2, 150 apart), through the back panel (drawn 2.7 mm; Saginaw's is 11 ga, 3.0 mm) | 509, 8, 199 | 115 | 57.3 | 0.427 |
| K1 heater contactor (E-stop, HEAT_EN) | 0.545 | [0.545 kg](https://static.weg.net/medias/downloadcenter/h43/h0c/WEG-contactors-for-safety-applications-CWBS-50070878-en.pdf) | one DIN clip (44.8 wide), rail C | 515, -102, 299 | 142 | 55.9 | 0.299 |
| K2 heater contactor (CN708 limit) | 0.545 | [0.545 kg](https://static.weg.net/medias/downloadcenter/h43/h0c/WEG-contactors-for-safety-applications-CWBS-50070878-en.pdf) | one DIN clip (44.8 wide), rail C | 515, -56, 299 | 142 | 55.9 | 0.299 |
| SSR zone 1: Crydom D1D20 on heat sink | 0.428 | [0.0755 kg](https://www.farnell.com/datasheets/4427472.pdf), [0.353 kg](https://www.farnell.com/datasheets/2612615.pdf) | the heat sink's DIN clip (45 wide), rail C | 514, -10, 298 | 117 | 55.1 | 0.232 |
| Pi output interface: 8 x Weidmüller MOS 5VTTL/24VDC 0,1A (8937920000) | 0.278 | [0.0348 kg x 8](https://uk.misumi-ec.com/pdf/ds/WML1/8937920000_MOS_5VTTL_24VDC_0_1A_en.pdf) | eight 6.1 mm clips, rail B | 501, -9, 446 | 98 | 41.7 | 0.114 |
| Pi output relays (8 x PLC-RSC-24DC/21) | 0.261 | [0.0311 kg x 8](https://www.phoenixcontact.com/en-us/products/relay-module-plc-rsc-24dc-21-2966171) (net [idx]), [0.01215 kg](https://www.phoenixcontact.com/en-ie/products/separating-plate-plc-atp-bk-2966841) (net [idx]) | eight 6.2 mm clips, rail B | 494, -61, 442 | 94 | 34.6 | 0.089 |
| Pi node: Raspberry Pi 5, MCC 134, MCC 128 | 0.163 | [0.163 kg](https://www.winford.com/products/dinp07-pi01.php) (est.) | the DIN plate's clip, the plate square to the panel, rail B | 509, 116, 444 | 106 | 49.6 | 0.079 |
| Safety relay box: Omron G9SE-201 | 0.150 | [0.15 kg](https://files.omron.eu/downloads/latest/datasheet/en/j198_g9se_safety_relay_unit_datasheet_en.pdf) | one DIN clip (17.5 wide), rail B | 512, -115, 445 | 116 | 52.6 | 0.077 |
| HDR-150-15, the head's +15 V rail | 0.310 | [0.31 kg](https://www.meanwell.com/Upload/PDF/HDR-150/HDR-150-SPEC.PDF) | one DIN clip (105 wide), rail A | 483, 85, 606 | 62 | 23.4 | 0.071 |
| HDR-150-15, the head's -15 V rail | 0.310 | [0.31 kg](https://www.meanwell.com/Upload/PDF/HDR-150/HDR-150-SPEC.PDF) | one DIN clip (105 wide), rail A | 483, 191, 606 | 62 | 23.4 | 0.071 |
| Q1 main breaker, 2-pole 20 A | 0.272 | [0.272 kg](https://cdn.automationdirect.com/static/specs/eatonfazna.pdf) | one DIN clip (35.4 wide), rail A | 484, -106, 606 | 75 | 24.4 | 0.065 |
| Wiring duct, vertical (field cables) | 0.221 | [0.414 kg x 0.533](https://www.elliottelectric.com/P/Item/PAN/G1X2LG6/) (distributor + est.) | screwed flat to the panel (its base on the panel) | 478, 372, 445 | 54 | 26.1 | 0.057 |
| Field terminals, DN-T12-A | 0.350 | [0.0073 kg x 48](https://www.automationdirect.com/pn/DN-T12-A) (ship/pack) | one clip a terminal, rail C | 475, 134, 297 | 44 | 16.1 | 0.055 |
| SOLO SL4848-VR-D, zone 1 (plate) (door) | 0.181 | [0.181 kg](https://www.automationdirect.com/pn/SL4848-VR-D) (ship) | in a 45 x 45 door cutout, its mounting bracket on the door's back | 610, 120, 544 | 90 | 30.2 | 0.054 |
| Wiring duct, top | 0.204 | [0.414 kg x 0.493](https://www.elliottelectric.com/P/Item/PAN/G1X2LG6/) (distributor + est.) | screwed flat to the panel (its base on the panel) | 478, 106, 692 | 54 | 26.2 | 0.052 |
| Wiring duct, between rails A and B | 0.204 | [0.414 kg x 0.493](https://www.elliottelectric.com/P/Item/PAN/G1X2LG6/) (distributor + est.) | screwed flat to the panel (its base on the panel) | 478, 106, 525 | 54 | 26.2 | 0.052 |
| Wiring duct, between rails B and C | 0.204 | [0.414 kg x 0.493](https://www.elliottelectric.com/P/Item/PAN/G1X2LG6/) (distributor + est.) | screwed flat to the panel (its base on the panel) | 478, 106, 366 | 54 | 26.2 | 0.052 |
| HDR-60-5, 5 V for the Pi node | 0.190 | [0.19 kg](https://www.meanwell.com/Upload/PDF/HDR-60/HDR-60-SPEC.PDF) | one DIN clip (52.5 wide), rail A | 483, 271, 606 | 62 | 23.7 | 0.044 |
| Q2 breaker, +-15 V supplies (FAZ-C6-1-NA) | 0.136 | [0.136 kg](https://cdn.automationdirect.com/static/specs/eatonfazna.pdf) | one DIN clip (17.7 wide), rail A | 484, -79, 606 | 75 | 24.4 | 0.033 |
| Q3 breaker, 24 V control supply (FAZ-C6-1-NA) | 0.136 | [0.136 kg](https://cdn.automationdirect.com/static/specs/eatonfazna.pdf) | one DIN clip (17.7 wide), rail A | 484, -60, 606 | 75 | 24.4 | 0.033 |
| Q4 breaker, heater supply (FAZ-C10-1-NA) | 0.136 | [0.136 kg](https://cdn.automationdirect.com/static/specs/eatonfazna.pdf) | one DIN clip (17.7 wide), rail A | 484, -41, 606 | 75 | 24.4 | 0.033 |
| K3, K4: PLC-RSC-24DC/21 relays | 0.074 | [0.0311 kg x 2](https://www.phoenixcontact.com/en-us/products/relay-module-plc-rsc-24dc-21-2966171) (net [idx]), [0.01215 kg](https://www.phoenixcontact.com/en-ie/products/separating-plate-plc-atp-bk-2966841) (net [idx]) | two 6.2 mm clips, rail B | 494, -97, 442 | 94 | 35.3 | 0.026 |
| Mains terminals, UT 4 | 0.162 | [0.0073 kg x 8](https://www.automationdirect.com/pn/DN-T12-A) (ship/pack), [0.026 kg x 4](https://www.automationdirect.com/pn/DN-G10) (ship/pack) | one clip a terminal, rail D | 475, 187, 211 | 44 | 15.6 | 0.025 |
| 16-channel opto input board: eletechsup 24DIA16_R on a Phoenix UM 72 carrier | 0.090 | [0.09 kg](https://www.phoenixcontact.com/us/products/2906225/pdf) (est.) | the UM 72 profile's clip, rail B | 480, 52, 444 | 55 | 20.6 | 0.018 |
| DC distribution | 0.117 | [0.0073 kg x 16](https://www.automationdirect.com/pn/DN-T12-A) (ship/pack) | one clip a terminal, rail D | 475, 263, 211 | 44 | 16.1 | 0.018 |
| CN708 limit controller (K2, latching) (door) | 0.065 | [0.065 kg](https://assets.omega.com/manuals/M4628.pdf) | in a 71 x 29 door cutout, its mounting bracket on the door's back | 613, 260, 544 | 78 | 27.4 | 0.017 |
| DIN rail A | 0.152 | [0.315 kg x 0.481](https://www.automationdirect.com/pn/DN-R35S1) (ship/pack) | screwed flat to the panel | 454, 105, 606 | 8 | 2.8 | 0.004 |
| DIN rail B | 0.152 | [0.315 kg x 0.481](https://www.automationdirect.com/pn/DN-R35S1) (ship/pack) | screwed flat to the panel | 454, 105, 445 | 8 | 2.8 | 0.004 |
| DIN rail C | 0.152 | [0.315 kg x 0.481](https://www.automationdirect.com/pn/DN-R35S1) (ship/pack) | screwed flat to the panel | 454, 105, 298 | 8 | 2.8 | 0.004 |
| DIN rail D | 0.067 | [0.315 kg x 0.213](https://www.automationdirect.com/pn/DN-R35S1) (ship/pack) | screwed flat to the panel | 454, 247, 212 | 8 | 2.8 | 0.002 |
| End clamp, rail A left | 0.017 | [0.017 kg](https://www.automationdirect.com/pn/DN-EB35) (ship/pack) | clamped to its rail by a screw | 474, -129, 606 | 44 | 14.8 | 0.002 |
| End clamp, rail A right | 0.017 | [0.017 kg](https://www.automationdirect.com/pn/DN-EB35) (ship/pack) | clamped to its rail by a screw | 474, 303, 606 | 44 | 14.8 | 0.002 |
| End clamp, rail B left | 0.017 | [0.017 kg](https://www.automationdirect.com/pn/DN-EB35) (ship/pack) | clamped to its rail by a screw | 474, -129, 445 | 44 | 14.8 | 0.002 |
| USB-RS485 adapter | 0.030 | 0.03 kg (est.) | a printed carrier's clip, rail B | 467, 166, 444 | 25 | 7.7 | 0.002 |
| End clamp, rail B right | 0.017 | [0.017 kg](https://www.automationdirect.com/pn/DN-EB35) (ship/pack) | clamped to its rail by a screw | 474, 187, 445 | 44 | 14.8 | 0.002 |
| End clamp, rail C left | 0.017 | [0.017 kg](https://www.automationdirect.com/pn/DN-EB35) (ship/pack) | clamped to its rail by a screw | 474, -129, 298 | 44 | 14.8 | 0.002 |
| End clamp, rail C right | 0.017 | [0.017 kg](https://www.automationdirect.com/pn/DN-EB35) (ship/pack) | clamped to its rail by a screw | 474, 261, 298 | 44 | 14.8 | 0.002 |
| End clamp, rail D left | 0.017 | [0.017 kg](https://www.automationdirect.com/pn/DN-EB35) (ship/pack) | clamped to its rail by a screw | 474, 147, 212 | 44 | 14.8 | 0.002 |
| End clamp, rail D right | 0.017 | [0.017 kg](https://www.automationdirect.com/pn/DN-EB35) (ship/pack) | clamped to its rail by a screw | 474, 310, 212 | 44 | 14.8 | 0.002 |
| Back panel SCE-24P24 (drawn as a flat 2.7 mm plate on 4 studs; Saginaw's is an 11 ga bent panel, 0.88 in deep) | 7.70 | [7.7 kg](https://www.cochranesupply.com/media/assets/product/documents/Saginaw/SCE-24P24.pdf) (ship) | 4 x 1/4 in collar studs welded to the back wall, 60.3 mm from the corners | 450, 125, 445 | | 13.4 | |
| Cabinet body, door, feet, hinges, latches, studs (1.9 mm steel) | 22.70 | [22.7 kg](https://www.saginawcontrol.com/partnumber_info/?n=SCE-24H2408LP) (ship) | 4 welded feet, each bolted to a 30 mm T-slot upright's front face | 539, 125, 445 | | 102.4 | |

Whole cabinet: **38.6 kg** + 1.5 kg of wiring (est.), its center of mass at x 513, y 107, z 443: **76 mm in front of the stand's uprights** and 716 mm above the bench top, a moment of 29.9 N m about the uprights' face at 1 g.

### Cabinet, FT-1 layout (FT-1, FT-1T3, FT-1 (bed d40), FT-1V)

| Part | Mass (kg) | Source | Mount | Center of mass x, y, z | Depth from panel | Arm | Moment at 1 g (N m) |
|---|---|---|---|---|---|---|---|
| HRP-600-24 heater supply (24 V 27 A) | 1.500 | [1.5 kg](https://www.meanwell.com/Upload/PDF/HRP-600/HRP-600-SPEC.PDF) | 4 x M4 into its side (Mean Well: 8-M4 L=4, both sides; 2 rows 38.3 apart), through the back panel (drawn 2.7 mm; Saginaw's is 11 ga, 3.0 mm) | 504, 9, 216 | 105 | 52.5 | 0.773 |
| SDR-240-24, 24 V control supply | 1.030 | [1.03 kg](https://www.meanwell.com/Upload/PDF/SDR-240/SDR-240-SPEC.PDF) | one DIN clip on its rear bracket (63 wide), rail A | 517, 0, 606 | 127 | 57.7 | 0.583 |
| K1 heater contactor (E-stop, HEAT_EN) | 0.545 | [0.545 kg](https://static.weg.net/medias/downloadcenter/h43/h0c/WEG-contactors-for-safety-applications-CWBS-50070878-en.pdf) | one DIN clip (44.8 wide), rail C | 515, -102, 299 | 142 | 55.9 | 0.299 |
| K2 heater contactor (CN708 limit) | 0.545 | [0.545 kg](https://static.weg.net/medias/downloadcenter/h43/h0c/WEG-contactors-for-safety-applications-CWBS-50070878-en.pdf) | one DIN clip (44.8 wide), rail C | 515, -56, 299 | 142 | 55.9 | 0.299 |
| SSR zone 1: Crydom D1D20 on heat sink | 0.428 | [0.0755 kg](https://www.farnell.com/datasheets/4427472.pdf), [0.353 kg](https://www.farnell.com/datasheets/2612615.pdf) | the heat sink's DIN clip (45 wide), rail C | 514, -10, 298 | 117 | 55.1 | 0.232 |
| SSR zone 2: Crydom D1D20 on heat sink | 0.428 | [0.0755 kg](https://www.farnell.com/datasheets/4427472.pdf), [0.353 kg](https://www.farnell.com/datasheets/2612615.pdf) | the heat sink's DIN clip (45 wide), rail C | 514, 36, 298 | 117 | 55.1 | 0.232 |
| Pi output interface: 8 x Weidmüller MOS 5VTTL/24VDC 0,1A (8937920000) | 0.278 | [0.0348 kg x 8](https://uk.misumi-ec.com/pdf/ds/WML1/8937920000_MOS_5VTTL_24VDC_0_1A_en.pdf) | eight 6.1 mm clips, rail B | 501, -9, 446 | 98 | 41.7 | 0.114 |
| Pi output relays (8 x PLC-RSC-24DC/21) | 0.261 | [0.0311 kg x 8](https://www.phoenixcontact.com/en-us/products/relay-module-plc-rsc-24dc-21-2966171) (net [idx]), [0.01215 kg](https://www.phoenixcontact.com/en-ie/products/separating-plate-plc-atp-bk-2966841) (net [idx]) | eight 6.2 mm clips, rail B | 494, -61, 442 | 94 | 34.6 | 0.089 |
| Pi node: Raspberry Pi 5, MCC 134, MCC 128 | 0.163 | [0.163 kg](https://www.winford.com/products/dinp07-pi01.php) (est.) | the DIN plate's clip, the plate square to the panel, rail B | 509, 116, 444 | 106 | 49.6 | 0.079 |
| Safety relay box: Omron G9SE-201 | 0.150 | [0.15 kg](https://files.omron.eu/downloads/latest/datasheet/en/j198_g9se_safety_relay_unit_datasheet_en.pdf) | one DIN clip (17.5 wide), rail B | 512, -115, 445 | 116 | 52.6 | 0.077 |
| HDR-150-15, the head's +15 V rail | 0.310 | [0.31 kg](https://www.meanwell.com/Upload/PDF/HDR-150/HDR-150-SPEC.PDF) | one DIN clip (105 wide), rail A | 483, 85, 606 | 62 | 23.4 | 0.071 |
| HDR-150-15, the head's -15 V rail | 0.310 | [0.31 kg](https://www.meanwell.com/Upload/PDF/HDR-150/HDR-150-SPEC.PDF) | one DIN clip (105 wide), rail A | 483, 191, 606 | 62 | 23.4 | 0.071 |
| Q1 main breaker, 2-pole 20 A | 0.272 | [0.272 kg](https://cdn.automationdirect.com/static/specs/eatonfazna.pdf) | one DIN clip (35.4 wide), rail A | 484, -106, 606 | 75 | 24.4 | 0.065 |
| Wiring duct, vertical (field cables) | 0.221 | [0.414 kg x 0.533](https://www.elliottelectric.com/P/Item/PAN/G1X2LG6/) (distributor + est.) | screwed flat to the panel (its base on the panel) | 478, 372, 445 | 54 | 26.1 | 0.057 |
| Field terminals, DN-T12-A | 0.350 | [0.0073 kg x 48](https://www.automationdirect.com/pn/DN-T12-A) (ship/pack) | one clip a terminal, rail C | 475, 180, 297 | 44 | 16.1 | 0.055 |
| SOLO SL4848-VR-D, zone 1 (plate) (door) | 0.181 | [0.181 kg](https://www.automationdirect.com/pn/SL4848-VR-D) (ship) | in a 45 x 45 door cutout, its mounting bracket on the door's back | 610, 120, 544 | 90 | 30.2 | 0.054 |
| SOLO SL4848-VR-D, zone 2 (block) (door) | 0.181 | [0.181 kg](https://www.automationdirect.com/pn/SL4848-VR-D) (ship) | in a 45 x 45 door cutout, its mounting bracket on the door's back | 610, 185, 544 | 90 | 30.2 | 0.054 |
| Wiring duct, top | 0.204 | [0.414 kg x 0.493](https://www.elliottelectric.com/P/Item/PAN/G1X2LG6/) (distributor + est.) | screwed flat to the panel (its base on the panel) | 478, 106, 692 | 54 | 26.2 | 0.052 |
| Wiring duct, between rails A and B | 0.204 | [0.414 kg x 0.493](https://www.elliottelectric.com/P/Item/PAN/G1X2LG6/) (distributor + est.) | screwed flat to the panel (its base on the panel) | 478, 106, 525 | 54 | 26.2 | 0.052 |
| Wiring duct, between rails B and C | 0.204 | [0.414 kg x 0.493](https://www.elliottelectric.com/P/Item/PAN/G1X2LG6/) (distributor + est.) | screwed flat to the panel (its base on the panel) | 478, 106, 366 | 54 | 26.2 | 0.052 |
| HDR-60-5, 5 V for the Pi node | 0.190 | [0.19 kg](https://www.meanwell.com/Upload/PDF/HDR-60/HDR-60-SPEC.PDF) | one DIN clip (52.5 wide), rail A | 483, 271, 606 | 62 | 23.7 | 0.044 |
| Q2 breaker, +-15 V supplies (FAZ-C6-1-NA) | 0.136 | [0.136 kg](https://cdn.automationdirect.com/static/specs/eatonfazna.pdf) | one DIN clip (17.7 wide), rail A | 484, -79, 606 | 75 | 24.4 | 0.033 |
| Q3 breaker, 24 V control supply (FAZ-C6-1-NA) | 0.136 | [0.136 kg](https://cdn.automationdirect.com/static/specs/eatonfazna.pdf) | one DIN clip (17.7 wide), rail A | 484, -60, 606 | 75 | 24.4 | 0.033 |
| Q4 breaker, heater supply (FAZ-C10-1-NA) | 0.136 | [0.136 kg](https://cdn.automationdirect.com/static/specs/eatonfazna.pdf) | one DIN clip (17.7 wide), rail A | 484, -41, 606 | 75 | 24.4 | 0.033 |
| DDR-30G-12, 12 V for the hopper's vibration motor (M3) | 0.120 | [0.12 kg](https://www.meanwell.com/Upload/PDF/DDR-30/DDR-30-SPEC.PDF) | one DIN clip (35 wide), rail D | 483, 323, 212 | 62 | 23.7 | 0.028 |
| K3, K4: PLC-RSC-24DC/21 relays | 0.074 | [0.0311 kg x 2](https://www.phoenixcontact.com/en-us/products/relay-module-plc-rsc-24dc-21-2966171) (net [idx]), [0.01215 kg](https://www.phoenixcontact.com/en-ie/products/separating-plate-plc-atp-bk-2966841) (net [idx]) | two 6.2 mm clips, rail B | 494, -97, 442 | 94 | 35.3 | 0.026 |
| Mains terminals, UT 4 | 0.162 | [0.0073 kg x 8](https://www.automationdirect.com/pn/DN-T12-A) (ship/pack), [0.026 kg x 4](https://www.automationdirect.com/pn/DN-G10) (ship/pack) | one clip a terminal, rail D | 475, 187, 211 | 44 | 15.6 | 0.025 |
| 16-channel opto input board: eletechsup 24DIA16_R on a Phoenix UM 72 carrier | 0.090 | [0.09 kg](https://www.phoenixcontact.com/us/products/2906225/pdf) (est.) | the UM 72 profile's clip, rail B | 480, 52, 444 | 55 | 20.6 | 0.018 |
| DC distribution | 0.117 | [0.0073 kg x 16](https://www.automationdirect.com/pn/DN-T12-A) (ship/pack) | one clip a terminal, rail D | 475, 263, 211 | 44 | 16.1 | 0.018 |
| CN708 limit controller (K2, latching) (door) | 0.065 | [0.065 kg](https://assets.omega.com/manuals/M4628.pdf) | in a 71 x 29 door cutout, its mounting bracket on the door's back | 613, 260, 544 | 78 | 27.4 | 0.017 |
| DIN rail A | 0.152 | [0.315 kg x 0.481](https://www.automationdirect.com/pn/DN-R35S1) (ship/pack) | screwed flat to the panel | 454, 105, 606 | 8 | 2.8 | 0.004 |
| DIN rail B | 0.152 | [0.315 kg x 0.481](https://www.automationdirect.com/pn/DN-R35S1) (ship/pack) | screwed flat to the panel | 454, 105, 445 | 8 | 2.8 | 0.004 |
| DIN rail C | 0.152 | [0.315 kg x 0.481](https://www.automationdirect.com/pn/DN-R35S1) (ship/pack) | screwed flat to the panel | 454, 105, 298 | 8 | 2.8 | 0.004 |
| DIN rail D | 0.067 | [0.315 kg x 0.213](https://www.automationdirect.com/pn/DN-R35S1) (ship/pack) | screwed flat to the panel | 454, 247, 212 | 8 | 2.8 | 0.002 |
| End clamp, rail A left | 0.017 | [0.017 kg](https://www.automationdirect.com/pn/DN-EB35) (ship/pack) | clamped to its rail by a screw | 474, -129, 606 | 44 | 14.8 | 0.002 |
| End clamp, rail A right | 0.017 | [0.017 kg](https://www.automationdirect.com/pn/DN-EB35) (ship/pack) | clamped to its rail by a screw | 474, 303, 606 | 44 | 14.8 | 0.002 |
| End clamp, rail B left | 0.017 | [0.017 kg](https://www.automationdirect.com/pn/DN-EB35) (ship/pack) | clamped to its rail by a screw | 474, -129, 445 | 44 | 14.8 | 0.002 |
| USB-RS485 adapter | 0.030 | 0.03 kg (est.) | a printed carrier's clip, rail B | 467, 166, 444 | 25 | 7.7 | 0.002 |
| End clamp, rail B right | 0.017 | [0.017 kg](https://www.automationdirect.com/pn/DN-EB35) (ship/pack) | clamped to its rail by a screw | 474, 187, 445 | 44 | 14.8 | 0.002 |
| End clamp, rail C left | 0.017 | [0.017 kg](https://www.automationdirect.com/pn/DN-EB35) (ship/pack) | clamped to its rail by a screw | 474, -129, 298 | 44 | 14.8 | 0.002 |
| End clamp, rail C right | 0.017 | [0.017 kg](https://www.automationdirect.com/pn/DN-EB35) (ship/pack) | clamped to its rail by a screw | 474, 307, 298 | 44 | 14.8 | 0.002 |
| End clamp, rail D left | 0.017 | [0.017 kg](https://www.automationdirect.com/pn/DN-EB35) (ship/pack) | clamped to its rail by a screw | 474, 147, 212 | 44 | 14.8 | 0.002 |
| End clamp, rail D right | 0.017 | [0.017 kg](https://www.automationdirect.com/pn/DN-EB35) (ship/pack) | clamped to its rail by a screw | 474, 346, 212 | 44 | 14.8 | 0.002 |
| Back panel SCE-24P24 (drawn as a flat 2.7 mm plate on 4 studs; Saginaw's is an 11 ga bent panel, 0.88 in deep) | 7.70 | [7.7 kg](https://www.cochranesupply.com/media/assets/product/documents/Saginaw/SCE-24P24.pdf) (ship) | 4 x 1/4 in collar studs welded to the back wall, 60.3 mm from the corners | 450, 125, 445 | | 13.4 | |
| Cabinet body, door, feet, hinges, latches, studs (1.9 mm steel) | 22.70 | [22.7 kg](https://www.saginawcontrol.com/partnumber_info/?n=SCE-24H2408LP) (ship) | 4 welded feet, each bolted to a 30 mm T-slot upright's front face | 539, 124, 445 | | 102.2 | |

Whole cabinet: **40.1 kg** + 1.5 kg of wiring (est.), its center of mass at x 513, y 106, z 438: **76 mm in front of the stand's uprights** and 710 mm above the bench top, a moment of 31.0 N m about the uprights' face at 1 g.

### On brackets outside the cabinet

| Part | Mass (kg) | Source | Mount | Arm | Moment at 1 g (N m) | States |
|---|---|---|---|---|---|---|
| 120 mm fan, ebm-papst 4414 F with its LZ30-4 guard, on the bent bracket (E7) | 0.225 | [0.175 kg](https://www.farnell.com/datasheets/1763679.pdf), [0.05 kg](https://ie.farnell.com/ebm-papst/lz30-4/fan-guard-119mm-steel/dp/2748460) (distributor [idx]) | two 18 mm feet of a bent 2 mm 5052 bracket on the box's back wall (FT-1) or the cube's back plate (FT-1V); the fan's 4 corner screws through the bracket's plate | 39.8 | 0.088 | FT-1, FT-1T3 (box wall), FT-1V (cube back plate) |
| Stack light, PATLITE LR4-302WJNW-RYG, on its 3 mm 6061 plate on the back-right post's top (S1) | 0.170 | [0.17 kg](https://cdn.automationdirect.com/static/specs/patlite40mmlr4.pdf) | 3 studs through the plate; the plate (50 wide) on the post's top by one M6 into its core | 45.0 | 0.075 | S2 onward |

Not cantilevered, so not screened: the PC and the interlock station stand on the bench, and the Zaber supply lies on it.

## 2. Screen (hand calculations)

Design shock: **[IEC 60721-3-2:2018 class 2M4](https://cdn.standards.iteh.ai/samples/105231/b6c2cadf0a64420cb91ecace2021f80a/IEC-60721-3-2-2018-COR2-2022.pdf)**, half-sine pulses of 10 g for 11 ms and 30 g for 6 ms (IEC 60721-3-2:2018 (Corrigendum 2, 2022), Table 5, class 2M4, its mildest transportation-and-handling class: "half sine pulse of 100 m/s2 and 11 ms" and "300 m/s2 and 6 ms", "Both shocks would normally be used to encompass different aspects of the shock environment"; each applied as an IEC 60068-2-27 test Ea pulse along both directions of each axis. IEC 60068-2-27's own severity tables are not free to read; this class is.). A part on a mount of natural frequency f sees the shock response spectrum's value at f (5 % damping, the larger of the two pulses'): at most **49.5 g** (at 135 Hz), which the screen applies to every part, plus 1 g of gravity. The FEA then uses each mount's own frequency.

- **DIN clip:** the hook force is the moment over the 30 mm between the clip's top hook and its bottom latch (the TS35's flanges' centers). No maker of these parts publishes a clip load; the FEA checks the rail under it and the parts' own shock ratings.
- **Side screws:** the supply pivots on its side face's lower edge; each screw's tension is the moment's share by its height over that edge. Capacity: M4 in the supply's case: Mean Well gives only the screws' maximum depth (HRP-600 L=4, LRS-350 L=5), not the wall. Taken as 1.0 mm aluminum (est.): thread stripping over 1.0 mm of engagement, A = pi x 4 x 1.0 x 0.75 = 9.4 mm2 at 0.6 x 228 MPa (5052-H32) = 1.29 kN a screw, before any safety factor (est.).
- **Stand:** each 30-3030 upright (I = 27,474 mm4 from 80/20's drawn section) fixed at the bench: at 1 g, half the cabinet's weight at its arm about the posts' axis; in the shock, half its mass at the spectrum's peak, horizontal, at its height over the bench.

| Layout | Part | Mass (kg) | Arm (mm) | Moment 1 g (N m) | Hand result | Flag |
|---|---|---|---|---|---|---|
| FT-0 | SDR-240-24, 24 V control supply | 1.03 | 57.7 | 0.58 | hook 19 N at 1 g, 982 N in the shock | single DIN clip under a heavy part (>= 0.5 kg); large moment arm (>= 50 mm, >= 0.3 kg) |
| FT-0 | Pi output interface: 8 x Weidmüller MOS 5VTTL/24VDC 0,1A (8937920000) | 0.28 | 41.7 | 0.11 | hook 4 N at 1 g, 192 N in the shock | passes |
| FT-0 | K1 heater contactor (E-stop, HEAT_EN) | 0.55 | 55.9 | 0.30 | hook 10 N at 1 g, 504 N in the shock | single DIN clip under a heavy part (>= 0.5 kg); large moment arm (>= 50 mm, >= 0.3 kg) |
| FT-0 | K2 heater contactor (CN708 limit) | 0.55 | 55.9 | 0.30 | hook 10 N at 1 g, 504 N in the shock | single DIN clip under a heavy part (>= 0.5 kg); large moment arm (>= 50 mm, >= 0.3 kg) |
| FT-0 | SSR zone 1: Crydom D1D20 on heat sink | 0.43 | 55.1 | 0.23 | hook 8 N at 1 g, 390 N in the shock | large moment arm (>= 50 mm, >= 0.3 kg) |
| FT-0 | LRS-350-24 heater supply (24 V 14.6 A) | 0.76 | 57.3 | 0.43 | top screw 17 N at 1 g, 864 N in the shock; stripping 1290 N (est.): SF 1.5 | sheet panel carrying a point load (side-mounted supply); one row of screws: the moment is carried by the case's edge bearing on the panel; large moment arm (>= 50 mm) |
| FT-0 | The cabinet on its stand (two 30-3030 uprights, 60 x 60 x 6 foot plates) | 40.11 | 75.9 | 29.87 | post 10 MPa at 1 g, 3810 MPa in a horizontal shock (6105-T5: 241 MPa yield) | large moment arm on two slender posts; center of mass (x 513) in front of both foot plates (x <= 467): the stand tips forward unless its feet are bolted to the bench; horizontal shock at 716 mm above the bench |
| FT-1 | SDR-240-24, 24 V control supply | 1.03 | 57.7 | 0.58 | hook 19 N at 1 g, 982 N in the shock | single DIN clip under a heavy part (>= 0.5 kg); large moment arm (>= 50 mm, >= 0.3 kg) |
| FT-1 | Pi output interface: 8 x Weidmüller MOS 5VTTL/24VDC 0,1A (8937920000) | 0.28 | 41.7 | 0.11 | hook 4 N at 1 g, 192 N in the shock | passes |
| FT-1 | K1 heater contactor (E-stop, HEAT_EN) | 0.55 | 55.9 | 0.30 | hook 10 N at 1 g, 504 N in the shock | single DIN clip under a heavy part (>= 0.5 kg); large moment arm (>= 50 mm, >= 0.3 kg) |
| FT-1 | K2 heater contactor (CN708 limit) | 0.55 | 55.9 | 0.30 | hook 10 N at 1 g, 504 N in the shock | single DIN clip under a heavy part (>= 0.5 kg); large moment arm (>= 50 mm, >= 0.3 kg) |
| FT-1 | SSR zone 1: Crydom D1D20 on heat sink | 0.43 | 55.1 | 0.23 | hook 8 N at 1 g, 390 N in the shock | large moment arm (>= 50 mm, >= 0.3 kg) |
| FT-1 | SSR zone 2: Crydom D1D20 on heat sink | 0.43 | 55.1 | 0.23 | hook 8 N at 1 g, 390 N in the shock | large moment arm (>= 50 mm, >= 0.3 kg) |
| FT-1 | HRP-600-24 heater supply (24 V 27 A) | 1.50 | 52.5 | 0.77 | top screw 7 N at 1 g, 362 N in the shock; stripping 1290 N (est.): SF 3.6 | sheet panel carrying a point load (side-mounted supply); large moment arm (>= 50 mm) |
| FT-1 | The cabinet on its stand (two 30-3030 uprights, 60 x 60 x 6 foot plates) | 41.58 | 75.9 | 30.96 | post 10 MPa at 1 g, 3918 MPa in a horizontal shock (6105-T5: 241 MPa yield) | large moment arm on two slender posts; center of mass (x 513) in front of both foot plates (x <= 467): the stand tips forward unless its feet are bolted to the bench; horizontal shock at 710 mm above the bench |
| FT-1, FT-1V | 120 mm fan, ebm-papst 4414 F with its LZ30-4 guard, on the bent bracket (E7) | 0.23 | 39.8 | 0.09 | - | light bracket (2 mm 5052 legs) with a rotating mass: its first mode against the fan's speed |
| S2 onward | Stack light, PATLITE LR4-302WJNW-RYG, on its 3 mm 6061 plate on the back-right post's top (S1) | 0.17 | 45.0 | 0.07 | plate 34 MPa in the shock (SF 8); M6 620 N; 3.7 N m about it | passes |

Parts under 0.1 N m at 1 g with no flag (breakers, terminals, relays, the HDR supplies, the door's controllers, ducts and rails) are left out of this table; they are in the FEA all the same.

