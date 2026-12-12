# The control cabinet's cantilevered parts: inventory, screen and CalculiX FEA (#408)

Written by `analysis/fea/ft_cabinet.py md` from `cabinet.json`. Sterling asked, after the fast-track progression video (v3): *"Are some of those electrical box components going to be badly cantilevered?"* Every part in the cabinet stands out from a vertical back panel, so each is a cantilever; this file says how far each one's center of mass sits from its mount, what holds it, and what that mount sees at 1 g, in a handling or transport shock and in vibration.

## Verdict

**Criteria.** In service, at 1 g: SF >= 2 on yield. In transport: the design shock ([IEC 60721-3-2:2018 class 2M4](https://cdn.standards.iteh.ai/samples/105231/b6c2cadf0a64420cb91ecace2021f80a/IEC-60721-3-2-2018-COR2-2022.pdf): half-sine 10 g / 11 ms and 30 g / 6 ms along +-x, +-y and +-z, each with 1 g of gravity) reaching the cabinet through a crate's cushion (10 % damped; the parts behind a 5 Hz one, the harsher case, and the enclosure behind the crate's 4 Hz), SF >= 1.5 on yield and SF >= 2 on a screw's stripping. Every first mode at least 20 % away from the vacuum pump's 28.75 Hz (23.0-34.5 Hz; FT-1V) and the fan's 48.3 Hz (38.7-58.0 Hz; FT-1, FT-1V). The stand: first mode above 10 Hz (over a person's walking pace and its first harmonics, about 2-9 Hz) and at most 1 mm at 1 g. The 2M4 pulse straight into the cabinet's feet (no cushion) is given for information in section 4: the bought enclosure itself fails it, so the cabinet must not ship that way. Yields: steel 180 MPa (est.), 5052-H32 193 MPa, 6105-T5 241 MPa, 6061-T6 276 MPa. Stresses in MPa. FT-1 stands for its layout's states (FT-1, FT-1T3, FT-1V); FT-0 has neither the fan nor the pump.

| Part | Mount | Worst load case | Peak stress (MPa) and SF | Deflection | First mode | Verdict | Fix |
|---|---|---|---|---|---|---|---|
| The cabinet on its stand (all states; FT-1's run, 44 kg) | its 4 foot tabs bolted to two 30-3030 uprights at its back; the uprights on B9's 1/2 in. base plates, through-bolted to the bench (#409) | in service, 1 g (its center of mass 96 mm in front of the uprights' axis) | tab 62 (SF 2.9) | 4.8 mm at the door's top | 3.6 Hz (rocks fore and aft) | **FAIL** | **Braced table (C6b)**: two front legs, a cross-bar the cabinet's bottom bolts to (2 x M6), side rails; since the merge with #409 every post (the uprights and the legs) stands on a B9 plate through-bolted to the bench. After, with rigid joints: body 31 MPa (SF 5.8), 0.48 mm, first mode 10.9 Hz: **PASS**. With 80/20's bolted joints (4.1b) it sways at 8.3-9.7 Hz (8.9 Hz in the middle class) and sags 0.59-0.81 mm: **PASS** on sag, **under the 10 Hz criterion** on the first mode (a near-miss: a tap test on the built table decides) |
| The enclosure (Saginaw SCE-24P24: body, door, back panel) in transport | its 4 feet bolted to a crate's floor | 2M4 30 g 6 ms along +x, straight into its feet | body 904 at a panel stud (SF 0.20); FT-0 818 (SF 0.22) | 10.8 mm | 18.4 Hz (the door) | **FAIL** | **Ship it in a cushioned crate**: foam or isolators of 4 Hz or softer, about 10 % damped (the cabinet sinks 16 mm or more into it), with 45 mm of travel. The cabinet then sees at most 2.5 g: body 109 MPa (SF 1.65; FT-0 103, SF 1.74), 2.8 mm: **PASS** (the worst of three meshes, 4.6b). A 5 Hz cushion is not soft enough (127 MPa, SF 1.41). The parts inside are checked behind the stiffer 5 Hz one |
| SDR-240-24 24 V supply, rail A (FT-0, FT-1; 1.03 kg) | one DIN clip on TS35 x 7.5 (1.0 mm), screws every 100 mm | cushioned 2M4 along -z (3.7 g at the part) + 1 g | rail base 246 (SF 0.73); 1 g 52 (SF 3.4); screws 48 N | 0.1076 mm at 1 g, 0.506 in the shock | 38.3 Hz | **FAIL** | **Rail A becomes TS35 x 15** (1.5 mm, AutomationDirect DN-R35HS1; C6b): rail base 81 MPa (SF 2.23), 70.0 Hz: **PASS** |
| K1, K2 heater contactors (WEG), rail C (FT-0, FT-1; 0.55 kg) | one DIN clip on TS35 x 7.5, screws every 100 mm | cushioned 2M4 along -z (3.5 g at the part) + 1 g | rail base 121 (SF 1.49); 1 g 27 (SF 6.6); screws 25 N | 0.0550 mm at 1 g, 0.245 in the shock | 54.9 Hz (in the fan's band) | **FAIL** | **Rail C screwed every 50 mm** (C6b): rail base 108 MPa (SF 1.67), 72.0 Hz: **PASS** |
| SSRs on heat sinks (Crydom D1D20), rail C (FT-0, FT-1; 0.43 kg) | one DIN clip on TS35 x 7.5, screws every 100 mm | cushioned 2M4 along -z (3.5 g at the part) + 1 g | rail base 95 (SF 1.90); 1 g 21 (SF 8.5); screws 20 N | 0.0421 mm at 1 g, 0.190 in the shock | 65.1 Hz | **PASS** | none needed; rail C's 50 mm screws (for K1, K2) take it to SF 2.19 |
| HDR-150-15 supplies (control) (FT-0, FT-1; 0.31 kg) | one DIN clip on TS35 x 7.5, screws every 100 mm | cushioned 2M4 along -z (3.3 g at the part) + 1 g | rail base 33 (SF 5.41); 1 g 8 (SF 23.3); screws 15 N | 0.0078 mm at 1 g, 0.034 in the shock | 131.3 Hz | **PASS** | - |
| Omron G9SE safety relay (control) (FT-0, FT-1; 0.15 kg) | one DIN clip on TS35 x 7.5, screws every 100 mm | cushioned 2M4 along -z (3.3 g at the part) + 1 g | rail base 34 (SF 5.27); 1 g 8 (SF 22.8); screws 10 N | 0.0203 mm at 1 g, 0.088 in the shock | 88.1 Hz | **PASS** | - |
| Pi node: Pi 5 and its HATs on a DIN case (control) (FT-0, FT-1; 0.16 kg) | one DIN clip on TS35 x 7.5, screws every 100 mm | cushioned 2M4 along -z (3.2 g at the part) + 1 g | rail base 31 (SF 5.78); 1 g 7 (SF 24.4); screws 8 N | 0.0133 mm at 1 g, 0.056 in the shock | 118.0 Hz | **PASS** | - |
| HRP-600-24 heater supply, on its side (FT-1, FT-1V; 1.50 kg) | 4 M4 in its side wall (two rows) | cushioned 2M4 along -z + 1 g | case wall 73 at a screw (SF 2.64); 1 g 17 (SF 11.7); screws 30 N (SF 43 on stripping) | 0.0211 mm at 1 g | 89.8 Hz | **PASS** | - |
| LRS-350-24 heater supply, on its side (FT-0; 0.76 kg) | 2 M4 in its side wall (one row) | cushioned 2M4 along -z + 1 g | case wall 143 at a screw (SF 1.35); 1 g 30 (SF 6.4); screws 18 N (SF 72 on stripping) | 0.1288 mm at 1 g | 37.6 Hz | **FAIL** | **A bent 2 mm 5052 shelf (H2c)** under the supply, screwed into its 4 bottom M4 holes, its upright leg behind the supply and screwed to the panel: wall 67 MPa (SF 2.88), shelf 37 (SF 5.2), 59.9 Hz, 0.0515 mm at 1 g: **PASS** |
| 120 mm fan on its bent bracket (FT-1, FT-1V; 0.225 kg) | 2 mm 5052 bracket, 2 screws a foot | 2M4 hard-mounted along x (32 g at its mode) + 1 g | 19 (SF 10.0) | 0.0011 mm at 1 g | 461.5 Hz | **PASS** | - |
| Stack light on its plate (all states; 0.17 kg, 219 mm tall) | 3 mm 6061 plate, one M6 into a frame post | 2M4 hard-mounted along +x (40 g at its mode) + 1 g | 144 (SF 1.9); 1 g 0.9 | 2.84 mm at the light's top in the shock | 71.4 Hz | **PASS** | - (the closest margin of the hard-mounted cases) |

- **Fixes in the CAD** (`cad/ft_electrical.py`, parts C6b and H2c in `parts.csv`): the braced table under the cabinet; rail A as TS35 x 15 (its devices sit 7.5 mm further out); rail C screwed every 50 mm, the other rails every 100 mm (the rails' screws are now drawn); the LRS-350-24's shelf. Not in the CAD: the crate.
- **The first LRS-350 fix was wrong and is replaced.** An angle over the supply, screwed into its "4-M4 L=3mm" face holes, passed the FEA (95.8 Hz, SF 3.2), but the CAD's clash check put it on the supply's fan: Mean Well's holes are in the bottom face. The shelf uses the same holes from below and leaves the fan and the label clear.
- **The stand's uprights moved for Saginaw's offset feet (#407), and the model's tabs carry that offset.** Since the merge with #409 the model's uprights stand where the CAD has them, 5.46 mm behind the cabinet's back (#408 ran them against it). The model's feet are still #408's 2.7 mm tabs in the back wall's plane, each joined to its upright by a rigid link, so each tab now also takes its load times that offset as plate bending. The tabs' peak at 1 g rose from 25 to 62 MPa on the uprights alone (SF 2.9) and from 15 to 29 MPa on the table (SF 6.1). Saginaw's feet are 5.08 mm plates on carriage bolts, so these figures are conservative.
- **The table's first mode depends on its joints (4.1b).** With 80/20's bolted brackets and B9's base plates as springs of the repo's joint classes it sways fore and aft at 8.3-9.7 Hz (8.9 Hz in the middle class) and sags 0.59-0.81 mm: the sag passes, the first mode falls under the stand's 10 Hz. A strut in each front leg's plane was checked and not drawn (it would bring the middle class to 10.4 Hz): it crosses the right rail and two cables. A tap test on the built table (a phone accelerometer app on the cabinet's top) gives the real figure.
- **The cabinet bolts into the cross-bar should have 30 mm fender washers inside the cabinet.** The model joins each bolt to the cabinet's 1.9 mm bottom over a 12 mm radius on a 20 mm mesh, so its peak there (31 MPa at 1 g; 140 MPa a g pushed toward the door) is a coarse point-load figure. A wide washer spreads the load as the model can't.
- **Global modes near the running speeds.** On the table, the cabinet's door has local modes at 24.8 and 31.2 Hz (the FT-1V pump's band, under 1.1 kg of effective mass), and the back wall and panel have one at 45.7 Hz (the fan's band, 5.2 kg). Neither machine is on the cabinet: the pump stands on the floor on a bellows hose, and the fan is on the machine's frame. Both reach the cabinet only through the floor and the bench, so these are not failures; if the door buzzes when the pump runs, set the pump on rubber feet.
- **Rail screws: M6, as the rail's maker suggests.** Every DIN row above is checked with M4 screws on 9 mm washers, the smaller screw. AutomationDirect's rail sheet suggests M6 for its slotted rails, and the parts list and the CAD now use M6 on 12 mm washers, which bear 2.85 mm each side of the 6.3 mm slot where the M4's bear 1.35 mm. That only adds margin: every part in its final place gains SF and its first mode rises away from the fan's band (section 4.2b). M6 alone doesn't fix the SDR-240 on the 7.5 mm rail (SF 1.21), so rail A stays deep. The worst rail-screw force is 48 N (the SDR-240's, cushioned, before the fix). A class 4.8 screw's proof load is 2.7 kN for M4 and 6.2 kN for M6 (ISO 898-1: 310 MPa on 8.78 and 20.1 mm2), so the screws are never the weak link (SF over 50).
- **DIN clips.** None of these parts' makers publishes a clip load. The rail's stress under the clip is checked instead (section 4.2), with the clip modeled as bonded to both flanges over 40 mm (est.).
- **Solver.** CalculiX 2.21's multithreaded SPOOLES gave corrupted static results for two local models (a single-node spike, and a +z answer 28 times its -z mirror). Every run here is single-threaded, and each local model checks that its +z and -z 1 g answers mirror.

## 1. Inventory

Written by `ft_cabinet.py inventory` (2026-12-12 08:54 UTC) from `cad/ft_electrical.py`'s own `cabinet()` for each layout. **Center of mass**: the centroid of the part's drawn solids at uniform density (an estimate; world mm, +x out of the back panel toward the door). **Arm**: from the mount's plane to the center of mass: a DIN part's from the rail's top (x 459.2, where its clip seats), a side-mounted supply's from the panel's face (x 451.7), a door part's from the door's inner face (x 640.2), the cabinet's from the stand's uprights' front face (x 437). **Mass**: the maker's data sheet where linked; "est." where no maker or distributor figure was found (the note says how it was estimated). This is the layout as found, before #408's fixes (rail A was TS35 x 7.5, and the LRS-350 had no shelf); the fixes are checked in the local models of section 4.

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

## 4. FEA (CalculiX 2.21)

### 4.1 The whole cabinet: on its stand, on the table, in a crate

S8R shells for the cabinet's 1.9 mm body and door (density raised so body, door and hardware weigh Saginaw's 22.7 kg), the back panel as Saginaw makes it (11 ga, 3.04 mm, with 0.88 in bent flanges; 7.7 kg) on its 4 studs, the door on 2 hinges and 2 latches. Every part is a rigid body over its footprint on the panel (a DIN part: the panel under its rail, over its width) or the door, carrying its mass and inertia as 8 point masses; ducts, rails, terminals and 1.5 kg of wiring (est.) lumped on the panel. B32R beams (CalculiX's BOX section, calibrated to 80/20's 30-3030 bending stiffness) for the stand: its two uprights and two ties (before), plus the table's two front legs, cross-bar, side rails and stub (after), every member's base fixed to the bench and its joints rigid (4.1b repeats the table with its joints as springs). Each foot bolt is a pin between the tab and the upright; each of the table's two M6 joins the cabinet's bottom (12 mm radius) to the cross-bar. In the crate runs the cabinet is alone, its four feet bolted to the crate's floor.

The shock: modal superposition of the first 40 modes (5 % damping) with the missing mass added as a static residual, each pulse along +-x, +-y and +-z, added to 1 g of gravity. With a cushion, the pulse first passes through a rigid mass on a spring of that frequency and 10 % damping (`cushioned()`). Behind 5 Hz the 2M4 pulses reach the cabinet's feet as 1.93 g (10 g 11 ms), 3.17 g (30 g 6 ms); the spring sags 9.9 mm under the cabinet's weight and travels about 36 mm (the 30 g / 6 ms pulse's 1.12 m/s over it, undamped). Behind 4 Hz the 2M4 pulses reach the cabinet's feet as 1.55 g (10 g 11 ms), 2.53 g (30 g 6 ms); the spring sags 15.5 mm under the cabinet's weight and travels about 45 mm (the 30 g / 6 ms pulse's 1.12 m/s over it, undamped). The crate runs are on the mesh refined at the studs (section 4.6), where the back wall's peak is; the coarse runs stay in the table because the parts' spectra (4.2-4.5) come from them. The stand and table runs take the pulse straight into the bench: the machine is not shipped standing, so these are for information.

| Run | Mass (kg) | First modes (Hz) | 1 g: peak von Mises (MPa) | Static capacity at SF 1.5, x / y / z (g) | Shock: peak von Mises, worst case (MPa) | Largest deflection, 1 g / shock (mm) |
|---|---|---|---|---|---|---|
| FT-1 on its stand as drawn (before) | 44.2 | 3.6, 14.3, 19.1, 20.3, 24.4 | body 28, door 1, panel 6, tab 62, post 14, tie 0 | body 1.6 / 5.5 / 4.3, door 5.4 / 51.5 / 161.4, panel 7.0 / 12.1 / 21.4, tab 0.7 / 2.3 / 1.9, post 1.7 / 4.0 / 11.8 | body 917 (30 g 6 ms, -z; SF 0.20), door 184 (30 g 6 ms, +x; SF 0.98), panel 294 (30 g 6 ms, +z; SF 0.61), tab 1358 (30 g 6 ms, +z; SF 0.13), post 392 (30 g 6 ms, +y; SF 0.62), tie 124 (30 g 6 ms, +y; SF 1.95) | 4.78 / 70.8 |
| FT-1 on the braced table (after) | 45.9 | 10.9, 19.4, 21.9, 24.8, 31.2 | body 31, door 3, panel 6, tab 29, post 6, tie 0 | body 0.9 / 4.1 / 3.9, door 5.0 / 43.7 / 47.9, panel 6.1 / 12.6 / 21.5, tab 2.4 / 2.5 / 4.1, post 5.7 / 7.7 / 25.7 | body 1282 (30 g 6 ms, -x; SF 0.14), door 265 (30 g 6 ms, +x; SF 0.68), panel 317 (30 g 6 ms, +z; SF 0.57), tab 1024 (30 g 6 ms, +z; SF 0.18), post 299 (30 g 6 ms, -y; SF 0.81), tie 87 (30 g 6 ms, +y; SF 2.76) | 0.48 / 32.1 |
| FT-1 in a crate, its feet hard on the floor | 41.6 | 18.4, 24.9, 33.7, 42.5, 47.0 | body 7, door 1, panel 5, tab 4 | body 3.4 / 13.2 / 17.4, door 5.5 / 79.3 / 191.0, panel 6.0 / 23.2 / 22.5, tab 5.5 / 24.6 / 28.6 | body 838 (30 g 6 ms, +x; SF 0.21), door 258 (30 g 6 ms, -x; SF 0.70), panel 676 (30 g 6 ms, -x; SF 0.27), tab 467 (30 g 6 ms, +x; SF 0.39) | 0.03 / 10.8 |
| FT-1 in a crate on a 5 Hz cushion | 41.6 | 18.4, 24.9, 33.7, 42.5, 47.0 | body 7, door 1, panel 5, tab 4 | body 3.4 / 13.2 / 17.4, door 5.5 / 79.3 / 191.0, panel 6.0 / 23.2 / 22.5, tab 5.5 / 24.6 / 28.6 | body 116 (30 g 6 ms, +x; SF 1.55), door 93 (30 g 6 ms, -x; SF 1.93), panel 76 (30 g 6 ms, -x; SF 2.37), tab 75 (30 g 6 ms, +x; SF 2.41) | 0.03 / 4.2 |
| FT-1 in a crate on a 4 Hz cushion | 41.6 | 18.4, 24.9, 33.7, 42.5, 47.0 | body 7, door 1, panel 5, tab 4 | body 3.4 / 13.2 / 17.4, door 5.5 / 79.3 / 191.0, panel 6.0 / 23.2 / 22.5, tab 5.5 / 24.6 / 28.6 | body 99 (30 g 6 ms, +x; SF 1.83), door 67 (30 g 6 ms, -x; SF 2.68), panel 62 (30 g 6 ms, -x; SF 2.92), tab 62 (30 g 6 ms, +x; SF 2.89) | 0.03 / 2.8 |
| FT-0 in a crate, its feet hard on the floor | 40.1 | 18.3, 24.9, 33.7, 42.5, 45.8 | body 6, door 0, panel 6, tab 4 | body 3.8 / 13.6 / 19.2, door 5.6 / 84.0 / 299.7, panel 6.5 / 22.5 / 21.2, tab 5.9 / 27.4 / 31.2 | body 726 (30 g 6 ms, -x; SF 0.25), door 252 (30 g 6 ms, -x; SF 0.72), panel 592 (30 g 6 ms, -x; SF 0.30), tab 407 (30 g 6 ms, -x; SF 0.44) | 0.03 / 10.8 |
| FT-0 in a crate on a 5 Hz cushion | 40.1 | 18.3, 24.9, 33.7, 42.5, 45.8 | body 6, door 0, panel 6, tab 4 | body 3.8 / 13.6 / 19.2, door 5.6 / 84.0 / 299.7, panel 6.5 / 22.5 / 21.2, tab 5.9 / 27.4 / 31.2 | body 107 (30 g 6 ms, -x; SF 1.68), door 90 (30 g 6 ms, -x; SF 1.99), panel 69 (30 g 6 ms, -x; SF 2.59), tab 72 (30 g 6 ms, -x; SF 2.52) | 0.03 / 4.2 |
| FT-1 in a crate, its feet hard on the floor; mesh refined at the studs | 41.6 | 18.4, 24.9, 33.7, 42.5, 47.0 | body 8, door 1, panel 5, tab 5 | body 3.3 / 12.0 / 15.9, door 5.5 / 79.8 / 191.2, panel 6.0 / 23.4 / 22.7, tab 5.6 / 22.4 / 22.7 | body 904 (30 g 6 ms, +x; SF 0.20), door 258 (30 g 6 ms, -x; SF 0.70), panel 675 (30 g 6 ms, -x; SF 0.27), tab 475 (30 g 6 ms, +x; SF 0.38) | 0.03 / 10.8 |
| FT-1 in a crate on a 5 Hz cushion; mesh refined at the studs | 41.6 | 18.4, 24.9, 33.7, 42.5, 47.0 | body 8, door 1, panel 5, tab 5 | body 3.3 / 12.0 / 15.9, door 5.5 / 79.8 / 191.2, panel 6.0 / 23.4 / 22.7, tab 5.6 / 22.4 / 22.7 | body 127 (30 g 6 ms, -x; SF 1.41), door 93 (30 g 6 ms, -x; SF 1.93), panel 76 (30 g 6 ms, -x; SF 2.37), tab 73 (30 g 6 ms, +x; SF 2.46) | 0.03 / 3.9 |
| FT-1 in a crate on a 4 Hz cushion; mesh refined at the studs | 41.6 | 18.4, 24.9, 33.7, 42.5, 47.0 | body 8, door 1, panel 5, tab 5 | body 3.3 / 12.0 / 15.9, door 5.5 / 79.8 / 191.2, panel 6.0 / 23.4 / 22.7, tab 5.6 / 22.4 / 22.7 | body 109 (30 g 6 ms, -x; SF 1.65), door 67 (30 g 6 ms, -x; SF 2.68), panel 62 (30 g 6 ms, -x; SF 2.92), tab 61 (30 g 6 ms, +x; SF 2.95) | 0.03 / 2.8 |
| FT-1 in a crate on a 3 Hz cushion; mesh refined at the studs | 41.6 | 18.4, 24.9, 33.7, 42.5, 47.0 | body 8, door 1, panel 5, tab 5 | body 3.3 / 12.0 / 15.9, door 5.5 / 79.8 / 191.2, panel 6.0 / 23.4 / 22.7, tab 5.6 / 22.4 / 22.7 | body 82 (30 g 6 ms, -x; SF 2.19), door 47 (30 g 6 ms, -x; SF 3.84), panel 46 (30 g 6 ms, -x; SF 3.89), tab 46 (30 g 6 ms, +x; SF 3.87) | 0.03 / 1.9 |
| FT-0 in a crate, its feet hard on the floor; mesh refined at the studs | 40.1 | 18.3, 24.9, 33.8, 42.5, 45.8 | body 7, door 0, panel 6, tab 5 | body 3.4 / 12.2 / 17.8, door 5.7 / 84.6 / 299.9, panel 6.5 / 22.7 / 21.4, tab 6.0 / 24.4 / 22.6 | body 818 (30 g 6 ms, +x; SF 0.22), door 251 (30 g 6 ms, -x; SF 0.72), panel 591 (30 g 6 ms, -x; SF 0.30), tab 411 (30 g 6 ms, -x; SF 0.44) | 0.03 / 10.9 |
| FT-0 in a crate on a 5 Hz cushion; mesh refined at the studs | 40.1 | 18.3, 24.9, 33.8, 42.5, 45.8 | body 7, door 0, panel 6, tab 5 | body 3.4 / 12.2 / 17.8, door 5.7 / 84.6 / 299.9, panel 6.5 / 22.7 / 21.4, tab 6.0 / 24.4 / 22.6 | body 121 (30 g 6 ms, -x; SF 1.49), door 90 (30 g 6 ms, -x; SF 1.99), panel 69 (30 g 6 ms, -x; SF 2.60), tab 70 (30 g 6 ms, -x; SF 2.57) | 0.03 / 4.2 |
| FT-0 in a crate on a 4 Hz cushion; mesh refined at the studs | 40.1 | 18.3, 24.9, 33.8, 42.5, 45.8 | body 7, door 0, panel 6, tab 5 | body 3.4 / 12.2 / 17.8, door 5.7 / 84.6 / 299.9, panel 6.5 / 22.7 / 21.4, tab 6.0 / 24.4 / 22.6 | body 103 (30 g 6 ms, -x; SF 1.74), door 65 (30 g 6 ms, -x; SF 2.76), panel 56 (30 g 6 ms, -x; SF 3.23), tab 57 (30 g 6 ms, -x; SF 3.17) | 0.03 / 3.0 |
| FT-1 in a crate, its feet hard on the floor; mesh refined twice at the studs | 41.6 | 18.4, 24.9, 33.8, 42.5, 47.1 | body 7, door 1, panel 5, tab 6 | body 3.5 / 11.3 / 16.7, door 5.5 / 80.0 / 191.2, panel 6.0 / 23.4 / 22.8, tab 4.1 / 18.2 / 20.7 | body 828 (30 g 6 ms, +x; SF 0.22), door 257 (30 g 6 ms, -x; SF 0.70), panel 677 (30 g 6 ms, -x; SF 0.27), tab 590 (30 g 6 ms, +x; SF 0.31) | 0.03 / 10.8 |
| FT-1 in a crate on a 5 Hz cushion; mesh refined twice at the studs | 41.6 | 18.4, 24.9, 33.8, 42.5, 47.1 | body 7, door 1, panel 5, tab 6 | body 3.5 / 11.3 / 16.7, door 5.5 / 80.0 / 191.2, panel 6.0 / 23.4 / 22.8, tab 4.1 / 18.2 / 20.7 | body 118 (30 g 6 ms, -x; SF 1.53), door 93 (30 g 6 ms, -x; SF 1.94), panel 76 (30 g 6 ms, -x; SF 2.38), tab 102 (30 g 6 ms, +x; SF 1.77) | 0.03 / 3.9 |
| FT-1 in a crate on a 4 Hz cushion; mesh refined twice at the studs | 41.6 | 18.4, 24.9, 33.8, 42.5, 47.1 | body 7, door 1, panel 5, tab 6 | body 3.5 / 11.3 / 16.7, door 5.5 / 80.0 / 191.2, panel 6.0 / 23.4 / 22.8, tab 4.1 / 18.2 / 20.7 | body 101 (30 g 6 ms, -x; SF 1.79), door 67 (30 g 6 ms, -x; SF 2.68), panel 62 (30 g 6 ms, -x; SF 2.92), tab 84 (30 g 6 ms, +x; SF 2.13) | 0.03 / 2.8 |

Modes, FT-1 on its stand as drawn (before): 1: 3.6 Hz (largest motion in the door; effective mass x 36.0, y 0.0, z 1.2 kg); 2: 14.3 Hz (largest motion in the door; effective mass x 0.0, y 36.7, z 0.0 kg); 3: 19.1 Hz (largest motion in the door; effective mass x 0.2, y 0.8, z 0.2 kg); 4: 20.3 Hz (largest motion in the body; effective mass x 0.1, y 6.3, z 0.0 kg); 5: 24.4 Hz (largest motion in the door; effective mass x 1.5, y 0.0, z 0.1 kg); 6: 33.2 Hz (largest motion in the body; effective mass x 4.4, y 0.0, z 2.3 kg)

Modes, FT-1 on the braced table (after): 1: 10.9 Hz (largest motion in the door; effective mass x 37.1, y 0.0, z 0.8 kg); 2: 19.4 Hz (largest motion in the door; effective mass x 0.1, y 0.0, z 0.2 kg); 3: 21.9 Hz (largest motion in the post; effective mass x 0.0, y 45.1, z 0.0 kg); 4: 24.8 Hz (largest motion in the door; effective mass x 1.1, y 0.0, z 0.0 kg); 5: 31.2 Hz (largest motion in the door; effective mass x 0.0, y 0.0, z 0.1 kg); 6: 35.7 Hz (largest motion in the body; effective mass x 0.3, y 0.0, z 0.4 kg)

FT-1 on its stand as drawn (before):

![ft1_drawn_h8_20 1g](cabinet/ft1_drawn_h8_20_1g.png)
![ft1_drawn_h8_20 mode1](cabinet/ft1_drawn_h8_20_mode1.png)
![ft1_drawn_h8_20 shock_disp](cabinet/ft1_drawn_h8_20_shock_disp.png)

FT-1 on the braced table (after):

![ft1_table2_h8_20 1g](cabinet/ft1_table2_h8_20_1g.png)
![ft1_table2_h8_20 mode1](cabinet/ft1_table2_h8_20_mode1.png)
![ft1_table2_h8_20 shock_disp](cabinet/ft1_table2_h8_20_shock_disp.png)

FT-1 in a crate, its feet hard on the floor; mesh refined at the studs:

![ft1_crate_studfine_h8_20 shock](cabinet/ft1_crate_studfine_h8_20_shock.png)
![ft1_crate_studfine_h8_20 shock_back](cabinet/ft1_crate_studfine_h8_20_shock_back.png)
![ft1_crate_studfine_h8_20 shock_disp](cabinet/ft1_crate_studfine_h8_20_shock_disp.png)

FT-1 in a crate on a 5 Hz cushion; mesh refined at the studs:

![ft1_crate_studfine_h8_20_c5 shock](cabinet/ft1_crate_studfine_h8_20_c5_shock.png)
![ft1_crate_studfine_h8_20_c5 shock_disp](cabinet/ft1_crate_studfine_h8_20_c5_shock_disp.png)

FT-1 in a crate on a 4 Hz cushion; mesh refined at the studs:

![ft1_crate_studfine_h8_20_c4 shock](cabinet/ft1_crate_studfine_h8_20_c4_shock.png)
![ft1_crate_studfine_h8_20_c4 shock_back](cabinet/ft1_crate_studfine_h8_20_c4_shock_back.png)
![ft1_crate_studfine_h8_20_c4 shock_disp](cabinet/ft1_crate_studfine_h8_20_c4_shock_disp.png)
![ft1_crate_studfine_h8_20_c4 mode1](cabinet/ft1_crate_studfine_h8_20_c4_mode1.png)

FT-0 in a crate on a 4 Hz cushion; mesh refined at the studs:

![ft0_crate_studfine_h8_20_c4 shock](cabinet/ft0_crate_studfine_h8_20_c4_shock.png)
![ft0_crate_studfine_h8_20_c4 shock_disp](cabinet/ft0_crate_studfine_h8_20_c4_shock_disp.png)

#### 4.1b The table's joints

The model in 4.1 joins every member rigidly and fixes every foot to the bench. The real table is 30-3030 joined by 80/20 corner brackets on drop-in T-nuts, each post standing on a B9 base plate through-bolted to the bench (since the merge with #409: 1/2 in. 6061, three M8 through-bolts, a gusseted 30-4336 and the post's M8 end screw; #408 had 60 x 60 x 6 plates on 2 x M6), and neither is rigid. Here each joint is a rotational spring: a 10 mm piece of the member at the joint, its modulus lowered so it turns 1/k rad more per kN m than the extrusion would (`_jk`, `_joint_E`; as soft in torsion, and still stiff along its axis). The brackets are every member's end where it meets another (the legs' tops under the cross-bar, the rails' and the stub's ends, the post's top, the ties' ends); the foot plates are the uprights' and the legs' feet. The joint classes are the repo's own, set for the scan-head frame's 80/20 joints ([struct.md](struct.md), "What joint stiffness is realistic": Huth's bolt-flexibility formula for a 30-series corner bracket's M6 screws on its heel's lever; the classes in [configurations/struct/README.md](../configurations/struct/README.md)): 1 to 10 kN m/rad for a bracket, 3 in the middle; a foot on a bolted plate 30, on a thick plate 100. B9's plates are the thick class; the runs with #408's 6 mm plates (the bolted class) stay for comparison. FT-1, 1 g down and the first six modes; with rigid joints this mesh gives the drawn table's own figures.

| Table | Brackets (kN m/rad) | Foot plates (kN m/rad) | First modes (Hz) | Sag at 1 g (mm) |
|---|---|---|---|---|
| as drawn | rigid | rigid | 10.94, 19.44, 22.02 | 0.476 |
| as drawn | 100 | 100 | 10.59, 19.42, 20.82 | 0.498 |
| as drawn | 30 | 30 | 9.97, 18.80, 19.38 | 0.539 |
| as drawn | 10 | 10 | 8.80, 15.47, 19.31 | 0.627 |
| as drawn | 3 | 3 | 6.99, 11.26, 17.32 | 0.824 |
| as drawn | rigid | 10 | 9.90, 17.12, 19.38 | 0.506 |
| as drawn | 10 | rigid | 9.82, 19.37, 19.88 | 0.586 |
| as drawn, a joint class (B9's plates) | 1 | 100 | 8.33, 16.67, 19.28 | 0.807 |
| as drawn, a joint class (B9's plates) | 3 | 100 | 8.92, 17.73, 19.32 | 0.701 |
| as drawn, a joint class (B9's plates) | 10 | 100 | 9.69, 19.19, 19.37 | 0.592 |
| on #408's 6 mm plates, a joint class | 1 | 30 | 8.07, 15.40, 19.26 | 0.824 |
| on #408's 6 mm plates, a joint class | 3 | 30 | 8.64, 16.41, 19.31 | 0.714 |
| on #408's 6 mm plates, a joint class | 10 | 30 | 9.40, 17.81, 19.35 | 0.603 |
| with a strut in each front leg's plane (not drawn) | rigid | rigid | 12.55, 19.53, 23.86 | 0.422 |
| with a strut in each front leg's plane (not drawn) | 1 | 100 | 9.46, 18.12, 19.32 | 0.724 |
| with a strut in each front leg's plane (not drawn) | 3 | 100 | 10.39, 19.20, 19.37 | 0.619 |
| with a strut in each front leg's plane (not drawn) | 10 | 100 | 11.37, 19.42, 20.68 | 0.521 |

In every case the first mode is the cabinet swaying fore and aft on the table (about 38 kg of effective mass along x), and the second is side to side. With the repo's joint classes the first mode is 8.3-9.7 Hz (8.9 Hz in the middle class) and sags 0.59-0.81 mm: the sag passes (1 mm), the first mode falls under the stand's 10 Hz. With every joint alike, it takes about 32 kN m/rad to reach 10 Hz, 3.2 times the stiff end of one bracket. Both kinds of joint matter about equally: at 10 kN m/rad the feet alone take it from 10.94 to 9.90 Hz, the brackets alone to 9.82 Hz and both to 8.80 Hz, so thicker foot plates alone don't recover it. B9's plates against #408's 6 mm ones, in the middle class: 8.92 Hz against 8.64 Hz, and 0.70 mm of sag against 0.71. A strut in each front leg's plane, from the bench to the leg at the side rails' height, gives 12.55 Hz with rigid joints and 10.39 Hz in the middle class, just past 10 Hz. Drawn in the CAD, the right strut crossed the right rail, the XY2-100 cable and the mains cord into the cabinet, so it is not drawn. What is left is a near-miss on a comfort criterion, not a strength or tipping one: the table holds the cabinet's center of mass between its legs, sags well under 1 mm, and nothing on the cabinet is sensitive to a sway at 8.3-9.7 Hz (the fan and the pump run at 48 and 29 Hz). A tap test on the built table measures the real figure. If it is low and the cabinet visibly shakes when people walk past, the next steps are stiffer joints (80/20 gusset or joining plates at the legs' tops and the rails' ends; the thick foot plates are in, B9), then a brace to the uprights' tops.

### 4.2 Heavy DIN parts on their rails

A length of rail as S8R shells with 1 mm elements. The rail: TS35 x 7.5 to EN 60715, 1.0 mm plated steel (DN-R35S1). Yield taken as 180 MPa (est.: cold-rolled low-carbon strip; no figure published). Its slots: DN-R35S1 drawing: slots 6.3 x 18 every 25 mm (din.din_rail). Its screws: M4 pan-head screws with DIN 125 washers (9 mm across) through the rail's slots into the panel; the washer clamps the base's two strips beside the slot (est.). The part is rigid, centered between two screws, its clip bonded to both flanges' outer edges over 40 mm (est.) of the rail. The TS35 x 15 rail (rail A's fix) is the same section 15 mm deep in 1.5 mm steel. Each direction's load is the in-cabinet shock spectrum at the part (from 4.1's crate runs: 'hard' without the cushion, 'cushioned' behind the 5 Hz one; coarse mesh) at the frequency of the local mode that moves it most in that direction, added to 1 g. 'Base' is the rail's base at the screws' washers, 'away' the rest of the rail. FT-1's envelopes; FT-0's are within a few percent.

| Part, rail, screw pitch | Mass (kg) | Local modes (Hz) | 1 g (MPa, SF) | Cushioned: shock at the part x, y, z (g) | Cushioned: rail, base / away (MPa, SF) | Cushioned: screw (N) | Hard: shock (g) | Hard: rail base (MPa, SF) | Deflection 1 g / cushioned shock (mm) |
|---|---|---|---|---|---|---|---|---|---|
| SDR-240-24, 24 V control supply, TS35 x 7.5 (1 mm), every 100 mm | 1.03 | 38, 208, 350 | 52 (3.4) | 3.5, 3.2, 3.7 | 246 (0.73) / 90 (2.00) | 48 | 41, 45, 25 | 1369 (0.13) | 0.1076 / 0.506 |
| K1 heater contactor (E-stop, HEAT_EN), TS35 x 7.5 (1 mm), every 100 mm | 0.55 | 55, 283, 470 | 27 (6.6) | 3.4, 3.2, 3.5 | 121 (1.49) / 44 (4.07) | 25 | 26, 38, 37 | 1040 (0.17) | 0.0550 / 0.245 |
| SSR zone 1: Crydom D1D20 on heat sink, TS35 x 7.5 (1 mm), every 100 mm | 0.43 | 65, 343, 527 | 21 (8.5) | 3.4, 3.2, 3.5 | 95 (1.90) / 35 (5.18) | 20 | 30, 33, 43 | 928 (0.19) | 0.0421 / 0.190 |
| HDR-150-15, the head's +15 V rail, TS35 x 7.5 (1 mm), every 100 mm | 0.31 | 131, 618, 629 | 8 (23.3) | 3.5, 3.2, 3.3 | 33 (5.41) / 12 (14.36) | 15 | 41, 32, 60 | 471 (0.38) | 0.0078 / 0.034 |
| Safety relay box: Omron G9SE-201, TS35 x 7.5 (1 mm), every 100 mm | 0.15 | 88, 366, 678 | 8 (22.8) | 3.5, 3.2, 3.3 | 34 (5.27) / 14 (12.46) | 10 | 38, 34, 42 | 342 (0.53) | 0.0203 / 0.088 |
| Pi node: Raspberry Pi 5, MCC 134, MCC 128, TS35 x 7.5 (1 mm), every 100 mm | 0.16 | 118, 603, 820 | 7 (24.4) | 3.7, 3.2, 3.2 | 31 (5.78) / 11 (15.81) | 8 | 60, 31, 46 | 348 (0.52) | 0.0133 / 0.056 |
| SDR-240-24, 24 V control supply, TS35 x 7.5 (1 mm), every 50 mm | 1.03 | 50, 167, 498 | 47 (3.9) | 3.5, 3.3, 3.6 | 212 (0.85) / 62 (2.89) | 42 | 40, 50, 34 | 1628 (0.11) | 0.0631 / 0.288 |
| K1 heater contactor (E-stop, HEAT_EN), TS35 x 7.5 (1 mm), every 50 mm | 0.55 | 72, 229, 674 | 24 (7.5) | 3.4, 3.2, 3.5 | 108 (1.67) / 31 (5.76) | 21 | 26, 43, 46 | 1133 (0.16) | 0.0318 / 0.143 |
| SSR zone 1: Crydom D1D20 on heat sink, TS35 x 7.5 (1 mm), every 50 mm | 0.43 | 85, 276, 756 | 19 (9.7) | 3.4, 3.2, 3.4 | 82 (2.19) / 24 (7.55) | 16 | 30, 38, 51 | 972 (0.19) | 0.0244 / 0.108 |
| SDR-240-24, 24 V control supply, TS35 x 15 (1.5 mm), every 100 mm | 1.03 | 70, 390, 682 | 20 (9.1) | 3.5, 3.2, 3.5 | 81 (2.23) / 26 (7.04) | 25 | 40, 35, 46 | 852 (0.21) | 0.0353 / 0.158 |

SDR-240-24, 24 V control supply, before and after (cushioned; same color scale, 0 to the rail's yield), then the same two states' displacement (mm, each on its own color scale):

![before](local/din_sdr_240_24_24_v_control__p100_h1_cushioned.png) ![after](local/din_sdr_240_24_24_v_control__p100_h1_r15x1.5_cushioned.png)

![before, displacement](local/din_sdr_240_24_24_v_control__p100_h1_cushioned_disp.png) ![after, displacement](local/din_sdr_240_24_24_v_control__p100_h1_r15x1.5_cushioned_disp.png)

K1 heater contactor (E-stop, HEAT_EN), before and after (cushioned; same color scale, 0 to the rail's yield), then the same two states' displacement (mm, each on its own color scale):

![before](local/din_k1_heater_contactor_e_st_p100_h1_cushioned.png) ![after](local/din_k1_heater_contactor_e_st_p50_h1_cushioned.png)

![before, displacement](local/din_k1_heater_contactor_e_st_p100_h1_cushioned_disp.png) ![after, displacement](local/din_k1_heater_contactor_e_st_p50_h1_cushioned_disp.png)

The nearest miss among the passing DIN parts, the SSRs on rail C's original 100 mm screws (SF 1.90; 50 mm screws take it higher), stress and displacement (mm):

![SSR](local/din_ssr_zone_1_crydom_d1d20__p100_h1_cushioned.png) ![SSR displacement](local/din_ssr_zone_1_crydom_d1d20__p100_h1_cushioned_disp.png)

#### 4.2b The rail screws: M4 (checked above) and M6 (the parts list's)

The same models on M6 screws and DIN 125 washers (12 mm across), as AutomationDirect's rail sheet suggests for its slotted rails: each washer clamps the rail's base over a 12 mm circle less the slot. Cushioned envelope.

| Part, rail, screws | M4: first mode (Hz) | M4: rail base (MPa, SF) | M6: first mode (Hz) | M6: rail base (MPa, SF) | M6: worst screw (N) |
|---|---|---|---|---|---|
| SDR-240-24 on rail A, TS35 x 15, 100 mm (the fix) | 70.0 | 81 (2.23) | 91.0 | 53 (3.42) | 28 |
| K1, K2 on rail C, 50 mm (the fix) | 72.0 | 108 (1.67) | 102.3 | 64 (2.83) | 21 |
| SSRs on rail C, 50 mm | 85.3 | 82 (2.19) | 120.9 | 49 (3.65) | 16 |
| HDR-150-15, 100 mm | 131.3 | 33 (5.41) | 165.4 | 21 (8.72) | 16 |
| G9SE safety relay, 100 mm | 88.1 | 34 (5.27) | 104.8 | 21 (8.58) | 10 |
| Pi node, 100 mm | 118.0 | 31 (5.78) | 149.1 | 19 (9.29) | 9 |
| SDR-240-24 on TS35 x 7.5, 100 mm (before) | 38.3 | 246 (0.73) | 48.4 (the fan's band) | 149 (1.21) | 51 |
| K1, K2 on TS35 x 7.5, 100 mm (before) | 54.9 (the fan's band) | 121 (1.49) | 69.2 | 76 (2.37) | 27 |
| SSRs on TS35 x 7.5, 100 mm (before) | 65.1 | 95 (1.90) | 82.1 | 58 (3.10) | 21 |

### 4.3 The side-screwed supplies

The supply's side wall (the case's side wall taken as 1.0 mm 5052 aluminum (est.: Mean Well gives only the screws' depth)) as S8R shells joined at its edges to the rest of the case (rigid, with the supply's mass and inertia); each M4 clamps the wall to the panel over a 4 mm radius. No contact, so the case's edge does not bear on the panel and the screws carry the whole moment (conservative). Stripping strength of an M4 in the wall: 1290 N (est., see 2). The LRS-350's shelf: 2 mm 5052 shells, its leg under the supply joined to the case at the 4 bottom holes, its upright leg clamped with the wall at the 2 side screws and screwed to the panel by 2 more, both legs 0.1 mm off the case (no contact).

| Run | Mass (kg) | Screws | Local modes (Hz) | 1 g: wall (MPa, SF) | Cushioned: shock x, y, z (g) | Cushioned: wall (MPa, SF) | Cushioned: shelf (MPa, SF) | Cushioned: worst screw (N, SF on stripping) | Hard: wall (MPa, SF) | Deflection at 1 g (mm) |
|---|---|---|---|---|---|---|---|---|---|---|
| HRP-600-24 (FT-1) | 1.50 | 4 side | 90, 164, 184 | 17 (11.7) | 3.3, 3.2, 3.4 | 73 (2.64) | - | 30 (43) | 939 (0.21) | 0.0211 |
| LRS-350-24 (FT-0), before | 0.76 | 2 side | 38, 189, 227 | 30 (6.4) | 3.3, 3.2, 3.7 | 143 (1.35) | - | 18 (72) | 799 (0.24) | 0.1288 |
| LRS-350-24 (FT-0), on the shelf | 0.76 | 2 side + 4 bottom + 2 panel | 60, 468, 548 | 15 (12.9) | 3.3, 3.2, 3.5 | 67 (2.88) | 37 (5.2) | 16 (82) | 644 (0.30) | 0.0515 |

LRS-350-24, before and after (cushioned; same color scale), then the same two states' displacement (mm, each on its own color scale):

![before](local/side_lrs350_h2_cushioned.png) ![after](local/side_lrs350_h2_shelf_cushioned.png)

![before, displacement](local/side_lrs350_h2_cushioned_disp.png) ![after, displacement](local/side_lrs350_h2_shelf_cushioned_disp.png)

### 4.4 The fan on its bracket

fan.py's bracket as S8R shells (2.5 mm elements), the fan and guard (0.225 kg) rigid on the plate's four corner screws, the feet screwed to a rigid wall at two screws a foot (est.). First modes **462, 1173, 1198 Hz**, against the fan's 48.3 Hz and the pump's 28.75 Hz. Worst stress 19 MPa (the shock along x at the bracket's 462 Hz mode, 32 g, hard-mounted): SF 10.0 on 5052-H32's 193 MPa.

### 4.5 The stack light on its plate

ft_electrical.stack()'s 3 mm 6061 plate (85 x 50) as S8R shells on the back-right post's 30 x 30 top (bonded there, the M6 clamping it), the light (0.17 kg, 219 mm tall) rigid over its 40 mm base, 45 mm out. First modes **71, 172 Hz**. At 1 g, 0.9 MPa. Hard-mounted 2M4 (the machine shipped on its frame), along +x at its 71 Hz mode (40 g): 144 MPa, SF 1.9 on 6061-T6's 276 MPa; the light's top moves 2.84 mm.

![stack light, hard-mounted](local/stack_h2_hard.png) ![its displacement](local/stack_h2_hard_disp.png)

### 4.6 Mesh convergence

#### 4.6a The local models (the worst case: the SDR-240 on TS35 x 7.5, screws every 100 mm)

| Element size (mm) | Nodes | First mode (Hz) | 1 g (MPa) | Cushioned: rail base (MPa, SF) | Cushioned: away from the base (MPa, SF) |
|---|---|---|---|---|---|
| 2 | 4902 | 38.6 | 41.3 | 194 (0.93) | 68 (2.63) |
| 1 | 14354 | 38.3 | 52.3 | 246 (0.73) | 90 (2.00) |
| 0.5 | 52902 | 39.3 | 53.0 | 249 (0.72) | 98 (1.84) |

Halving the elements from 1 mm to 0.5 mm moves the governing peak (the rail's base at a screw's washer) by 1.3 % and the first mode by 2.6 %, so the 1 mm results stand. The peak away from the base (at the clip's edge) rises 9 %: no verdict rests on it (the lowest such SF after the fixes is 4.1).

#### 4.6b The panel studs (the enclosure's own verdict)

The enclosure's peak is in its back wall at the edge of a panel stud (each stud ties the back wall and the panel as one rigid disc 8.5 mm in radius, est.), so its mesh there was refined twice, the rest of the cabinet left as it was. FT-1 in its crate:

| Mesh | Nodes | First mode (Hz) | Hard: body peak (MPa, SF) | Behind 5 Hz: body peak (MPa, SF) | Behind 4 Hz: body peak (MPa, SF) |
|---|---|---|---|---|---|
| coarse: 20 mm body, lines 8 mm apart at the stud | 35674 | 18.39 | 838 (0.21) | 116 (1.55) | 99 (1.83) |
| refined: lines 3.5-8 mm apart out to 35 mm from each stud | 43164 | 18.37 | 904 (0.20) | 127 (1.41) | 109 (1.65) |
| refined twice: every gap halved, 1.75-4 mm | 58722 | 18.37 | 828 (0.22) | 118 (1.53) | 101 (1.79) |

Behind 5 Hz the body's peak goes 116, 127, 118 MPa (SF 1.55, 1.41, 1.53) on the three meshes, and behind 4 Hz 99, 109, 101 MPa (SF 1.83, 1.65, 1.79). It sits on the edge of the stud's rigid disc, whose outline on the mesh changes with each refinement, so it jumps about (+10 %, then -8 %) instead of settling. The verdict takes the highest of the three. Behind 4 Hz every mesh passes; behind 5 Hz one fails, which is why the crate's spec is 4 Hz.

The finest mesh also refines the foot tabs (their bolts sit 16 mm from the studs' columns), and their peak, at a bolt, rises: 75, 73, 102 MPa (SF 2.41, 2.46, 1.77) behind 5 Hz, 62, 61, 84 MPa (SF 2.89, 2.95, 2.13) behind 4 Hz. The model clamps a disc at each bolt, a sharper corner than a washer, so this peak keeps rising as the mesh is refined; it passes on every mesh here.

The parts' spectra (4.2-4.5) come from the coarse mesh: refining at the studs moves the first five modes by 0.3 % at most, and the spectra rest on the modes.

## 5. The full machine's boxes (PR 266): what carries over

PR 266's power box PB1 (a 16 x 12 x 6 in steel NEMA 12 box on the tray, beside the rack; its `electrical.md` section 1) holds several of these parts on DIN rails on a vertical back panel: the SDR-240-24 and SDR-240-48, K1 and K2 (WEG CWBS12, as here), KM0-KM2 (WEG CWB9), the LRS-350-24 and the SSR. Its inside isn't drawn yet, so this is a transfer of section 4's local models, not an FEA of PB1. The transfer holds for the same part on the same rail and screws, if the machine ships in a crate cushioned like the cabinet's (the parts here were checked behind a 5 Hz cushion, where they saw 3.2-3.7 g; the cabinet's crate is 4 Hz or softer):

- **SDR-240-24 and SDR-240-48** (Mean Well's one SDR-240 sheet gives both 1.03 kg): on TS35 x 7.5 screwed every 100 mm (or 50 mm), the rail yields at its screws as rail A's did here (SF 0.73, 0.85). TS35 x 15 fixes it (SF 2.23), but in a 6 in deep box it stands the supply about 135 mm off the back panel: check the door clears it before choosing it.
- **K1, K2**: screw their rail every 50 mm (SF 1.67, 72 Hz). **KM0-KM2** share K1's 45 mm frame; K1's result covers them if WEG gives them no more than K1's 0.545 kg.
- **LRS-350-24**: don't hang it by one side's row of 2 M4. Screw it flat to the panel by its 4 bottom M4 (30 mm out from the panel, which a 6 in box suits), or use this report's shelf.
- **The 4U drawer's** rails lie flat on its floor, so its parts stand on their clips: 1 g loads them along the clip, not as a moment. Transport is another matter: a horizontal shock does load them as moments, and that needs the drawer's own model (not done here).

