# Could FT-1's parts be printed instead of machined? (#260, PR 294, 2026-12-11)

The request on PR 294: say, for each FT-1 part (MK-01 to MK-30, [`../cad/ft_model.py`](../cad/ft_model.py)), whether
it could be 3D-printed instead of machined or cut to shorten the three-week path, with "keep it metal" a fine answer.
This folder screens all 62 pieces in [`../fab/parts.py`](../fab/parts.py) (FT-1's 40 and FT-1T3's 22, as at 99c41ed)
against where each one sits. It runs CalculiX on the parts where load, stiffness or heat decides, slices the
candidates for the lab's printer, and compares time and cost with machining and with cutting them flat.

## Short answer

- **Four pieces print, all in PC (PETG would do) on the lab's Bambu Lab H2D:**
  - MK-18a, the S1 guide-laser target stand;
  - MK-20a, the camera post's foot;
  - MK-20c, the three C-mount Scheimpflug wedges;
  - MK-17b, FT-0's lead terminal bracket.

  They sit outside the box, or are used before the laser runs at power. Printing them takes **9.4 shop hours**
  (7.6–13.9) off the shop: mill, lathe, and one SendCutSend part's CAM and receiving. That is 5.7 % of the 165 h
  on FT-1's path: 1.2–1.9 working days at the 5–8 shop hours a day that set FT-1's date
  ([`../README.md`](../README.md)). In exchange they take about 7.7 h of unattended printer time, roughly 1.5 h of
  someone's time (estimate) and under $10 of filament.
- **Everything inside the box stays metal.** Of the other 58 pieces, 37 keep metal as drawn and 3 are bought. 18 could
  be cut flat in metal instead; the flat-parts request on this PR decides those, and this study only says they
  shouldn't be printed. Six things rule printing out, roughly in order of how many parts each decides:
  1. **Heat.** The 200 °C well blocks, heater plates, sleeves and substrates, and everything clamped to them.
  2. **Scattered laser light.** The bed throws 160–280 W of 1070 nm back diffusely (absorptivity 0.3–0.6), and parts
     beside the bed see up to ~4 kW/m², time-averaged. Black and carbon-filled grades absorb ~90 % of it. Parked
     beside the bed, a printed recoater arm averages 76–100 °C (FEA, below). That is past the glass transition of
     PA6-CF (68 °C), PPA-CF (85), PPS-CF (100) and PA12.
  3. **Stiffness at the recoater blade.** Printed, the arm and bracket let the blade move 8–104 times as far as 6061
     does for the same drag: 12–157 µm per newton against 1.5, with 30 µm layers. The first mode drops from 78 Hz to
     8–27 Hz.
  4. **The beam enclosure.** The window stack and beam tube catch a polished plate's specular return (up to ~340 W)
     and the cover slide's ghosts. They are the Class 1 guard ([`../process/README.md`](../process/README.md)).
  5. **Aluminium powder.** Anything that holds or touches it stays conductive and grounded (NFPA 484).
  6. **Seals and the argon.** FDM parts aren't gas-tight. Nylons take up 1.3–2.6 % water, and carbon-filled nylon lost
     3.5–5 % of its mass in NASA's vacuum outgassing test ([`sources/notes.md`](sources/notes.md) §2). Inside the box
     that goes into the gas that crosses the melt pool.
- **The T3 nozzle and collector (MK-27a/c, 15.1 shop hours, the biggest prize) stay 6061.** Under the as-drawn
  thermal FE's conditions, a printed nozzle body's exit face, 10 mm from the near blank, reaches 131–187 °C:
  Rigid 10K 131, PEKK 139, ULTEM 1010 144, PPS-CF 187. For comparison, 6061 reaches 54 °C and DMLS AlSi10Mg 56. Heat
  alone doesn't rule out ULTEM 1010 or Rigid 10K, which stay under their heat-deflection temperatures there. What does
  rule them out is that spatter lands on that face, that whatever the body outgasses crosses the melt pool next, and
  that FDM won't hold the 30 Ø1.5 holes. Nor would a polymer body shorten FT-1's path: the T3 pieces are made
  while FT-1 is commissioned on the Ø40 (DMLS is another matter: below). A printed copy is worth making, though, for a cold-flow check of the gas sheet before
  the metal is cut.
- **The piston riser (MK-15b) stays metal.** A printed plate and riser move 6–33 µm under 10 N, against 0.8 µm in
  6061. The rod's O-ring friction alone could move the build plate by a fifth of a layer or more.
- **Fixtures and fit-check copies are where printing pays most** (§5). One is a drill and tap template for the
  deck. Others are copies of the window stack, the beam tube, the T3 block and heater plate, to check fits and the
  beam's clearance before metal is cut, and copies of the nozzle and collector for the cold-flow check. Add a jig
  for setting the blade's height, and mounts for cables, thermocouples and the camera: about 20 h of printer time,
  and none of it in the shop.
- **Services:** the four print parts don't need one. Instant quotes (Craftcloud and JLC3DP; Xometry and Protolabs
  want an e-mail or an account first, so they weren't quoted) put them at $3–27 arriving in about three weeks from
  China, or $140–170 for delivery in 1–4 business days, where a US vendor's minimum order sets the price. The H2D
  does them the same day for about $5 of filament (§6).
- **Metal printing is the one service worth using, for the gas parts.** DMLS AlSi10Mg for the nozzles and
  collectors (MK-11a/b on the Ø40 bed, MK-27a/c on T3) is $60–84 a part, arriving 7–17 business days after the order.
  That leaves about 1 h of shop work on each (face the base, ream the holes, tap; estimate), instead of 6.4–8.1 h.
  - On T3 it takes about 13 h off FT-1T3's queue, with weeks to spare before the T3 bars (weeks 6–7).
  - On the Ø40 it would take about 11 h off FT-1's path. But the shop calendar wants FT-0's pieces by working day 9,
    so only the fastest offers, ordered on day 0, would make it, with no slack over the holidays.
  - AlSi10Mg conducts nearly as well as 6061: the FEA puts the T3 body at 54 °C, against 52 °C.
- **One finding for the metal design:** even in 6061, the T3 recoater's 8 mm upright (MK-28e) makes the blade rise
  10 µm per newton of upward force from the powder, and 19 µm as the hopper empties. The X-LSM's carriage
  isn't in that number. It doesn't change any verdict here, but it is worth a stiffer upright (§7).

## 1. How each part was screened

For each piece, in the place and state where it is used ([`screen.py`](screen.py)):

| Check | What decides it | Source |
|---|---|---|
| Temperature | the 200 °C blocks and plates; the nozzle and collector on the block; box air 39 °C; the X-LSM150B 37–39 °C | [`../analysis/out/fea/thermal_t3.md`](../analysis/out/fea/thermal_t3.md) |
| Scattered 1070 nm light | Lambertian scatter of 400 × (1 − A) W from the three T3 blanks (A 0.3–0.6), time-averaged at the laser's duty (0.83 with no dwell, 0.61 with the +10 K dwell), plus a 600 W/m² multi-bounce floor; per part in [`out/scatter_by_part.csv`](out/scatter_by_part.csv). No shadowing, so an upper bound | `scatter_by_part()` in [`screen.py`](screen.py) |
| Back-reflection and ghosts | which parts a polished plate's specular return and the cover slide's ghosts reach | [`../process/README.md`](../process/README.md), [`../process/out/ft1t3-optics.md`](../process/out/ft1t3-optics.md) |
| Argon and outgassing | ASTM E595 TML / CVCM and water uptake | [`sources/notes.md`](sources/notes.md) §2 |
| Al powder | conductive, grounded equipment for Al dust | NFPA 484 (combustible metals) |
| Loads, stiffness, creep | FEA where it decides (§3); otherwise each part's role in [`../fab/parts.py`](../fab/parts.py) | [`fea_printed.py`](fea_printed.py) |
| Tolerance | the drawings' tolerances, against ±0.2 mm on industrial FDM and ±0.3–0.5 mm on desktop FDM | SPIROL's insert guide, [`sources/notes.md`](sources/notes.md) §4 |
| Laser path, sealed volume | in the beam envelope, a window seat, a seal or a guard | [`../cad/README.md`](../cad/README.md) |

The materials considered, with their printers ([`sources/materials-datasheets.csv`](sources/materials-datasheets.csv)).
"H2D" is the lab's Bambu Lab H2D (350 °C hot end, 120 °C bed, 65 °C chamber, 0.2 or 0.4 mm nozzles for this
repo). PEEK, PEKK and ULTEM need a hot-chamber industrial printer. A Stratasys F900 runs its oven at up to 155 °C for
PEKK, 185 °C for ULTEM 9085 and 220 °C for ULTEM 1010, and Victrex asks for a chamber of at least 150 °C for PEEK:

| Material | Product | Printer | E xy / z (GPa) | HDT 0.45 / 1.82 MPa (°C) | Tg (°C) | Water (%) | E595 TML / CVCM (%) | Source |
|---|---|---|---:|---:|---:|---|---|---|
| PEEK | ThermaX PEEK | no: 360-480 C hot end, hot chamber | 3.72 | 140 / - | 143 | - | - | [3DXTech](https://cdn.shopify.com/s/files/1/0625/4185/6821/files/Themax_PEEK_TDS_v3.pdf?v=1723942765) |
| PEEK-CF | CarbonX Carbon Fiber PEEK (sold as CarbonX PEEK+ | no: 360-480 C hot end, hot chamber | 8.1 | 265 / - | 143 | - | - | [3DXTech](https://cdn.shopify.com/s/files/1/0625/4185/6821/files/CarbonX_CF_PEEK_TDS_v3.pdf?v=1723942765) |
| PEKK | Antero 800NA | no: Stratasys oven (F900 / Fortus) | 2.64 / 2.77 | 158 / 157 | 156 | - | TML 0.347 %, CVCM 0.004 %, WVR 0.267 % (F900, T20D); anneale | [Stratasys](https://www.stratasys.com/siteassets/materials/materials-catalog/fdm-materials/antero-800na/mds_fdm_antero-800na_1026a.pdf?v=4ab1d6) |
| PEKK (ESD) | Antero 840CN03 | no: Stratasys oven (F900 / Fortus) | 2.94 / 2.88 | 157.7 / 158.0 | 157.6 | - | TML 0.41 % (ZX) / 0.45 % (XZ); CVCM <0.01 / 0.01 %; WVR 0.17 | [Stratasys](https://www.stratasys.com/siteassets/materials/materials-catalog/fdm-materials/antero-840cn03/mds_fdm_antero840cn03_0824a.pdf?v=4a4775) |
| PEI (ULTEM 1010) | ULTEM 1010 resin | no: Stratasys oven (F900 / Fortus) | 3.04 / 3.00 | 216.88 / 215.12 | 209.37 | - | TML 0.55 % (XY) / 0.58 % (ZX); CVCM 0.02 / 0.03 %; WVR 0.39  | [Stratasys](https://www.stratasys.com/siteassets/materials/materials-catalog/fdm-materials/ultem1010/mds_fdm_ultem-1010-resin_1126a.pdf?v=4add57) |
| PEI (ULTEM 9085) | ULTEM 9085 resin (natural) | no: Stratasys oven (F900 / Fortus) | 2.52 / 2.41 | 178.2 / 170.2 | 177.3 | - | TML 0.33-0.37 %, CVCM <0.01-0.02 %, WVR 0.22-0.38 % (F900; n | [Stratasys](https://www.stratasys.com/contentassets/264560ca109a4876a3761fde68c3ab5e/mds_fdm_ultem9085_0426a.pdf?v=498f6c) |
| PC | PC (Stratasys) | Stratasys (or the H2D for generic PC) | 1.92 / 1.91 | 144.0 / 140.7 | 142.5 | - | - | [Stratasys](https://www.stratasys.com/siteassets/materials/materials-catalog/fdm-materials/pc/mds_fdm_pc_0426a.pdf?v=4995e1) |
| PC | Bambu PC | yes (H2D) | 2.11 / 1.45 | 112 / 117 | 145 | 0.25 (saturated, 25 C 55 % RH) | - | [Bambu Lab](https://cdn.shopify.com/s/files/1/0645/5876/0155/files/Bambu_PC_Technical_Data_Sheet.pdf) |
| PPS | ThermaX PPS | H2D at its limit (bed 120-160 C asked) | 2.65 | 90 / - | - | - | - | [3DXTech](https://cdn.shopify.com/s/files/1/0625/4185/6821/files/THERMAX_PPS_TDS_v3.pdf?v=1723942766) |
| PPS-CF | Bambu PPS-CF | yes (H2D) | 8.23 / 2.85 | 264 / 235 | 100 | 0.05 (saturated, 25 C 55 % RH) | - | [Bambu Lab](https://cdn.shopify.com/s/files/1/0574/3116/2995/files/Bambu_PPS-CF_Technical_Data_Sheet.pdf) |
| PPA-CF | Bambu PPA-CF | yes (H2D) | 11.8 / 4.3 | 227 / 196 | 85 | 1.30 (saturated, 25 C 55 % RH) | - | [Bambu Lab](https://cdn.shopify.com/s/files/1/0584/7236/6216/files/Bambus_PPA-CF_Technical_Data_Sheet_2ab26420-79f5-4692-888e-090006814050.pdf) |
| PA6-CF | Bambu PA6-CF | yes (H2D) | 4.43 / 2.17 | 186 / 164 | 68 | 2.35 (saturated, 25 C 55 % RH) | - | [Bambu Lab](https://cdn.shopify.com/s/files/1/0651/1555/4032/files/Bambu_PA6-CF_Technical_Data_Sheet-v2.pdf) |
| PA-CF (high-temperature nylon) | Bambu PAHT-CF | yes (H2D) | 3.86 / 2.18 | 194 / 170 | 70 | 0.88 (saturated, 25 C 55 % RH) | - | [Bambu Lab](https://cdn.shopify.com/s/files/1/0584/7236/6216/files/Bambu_PAHT-CF_Technical_Data_Sheet_V2.pdf) |
| PA6-GF | Bambu PA6-GF | yes (H2D) | 2.85 / 1.95 | 182 / 158 | 67 | 2.56 (saturated, 25 C 55 % RH) | - | [Bambu Lab](https://cdn.shopify.com/s/files/1/0574/3116/2995/files/Bambu_PA6-GF_Technical_Data_Sheet.pdf) |
| ASA | Bambu ASA | yes (H2D) | 2.45 / 2.12 | 100 / 92 | - | 0.45 (saturated, 25 C 55 % RH) | - | [Bambu Lab](https://cdn.shopify.com/s/files/1/0645/5876/0155/files/Bambu_ASA_Technical_Data_Sheet.pdf) |
| PETG | Bambu PETG HF | yes (H2D) | 1.81 / 1.54 | 69 / 62 | 66 | 0.40 (saturated, 25 C 55 % RH) | - | [Bambu Lab](https://cdn.shopify.com/s/files/1/0584/7236/6216/files/Bambu_PETG_HF_Technical_Data_Sheet.pdf) |
| Photopolymer (high-temp) | High Temp Resin V2 (FLHTAM02) | service (SLA) | 2.8 | 238 / 101 | - | <1 (24 h immersion weight gain) | - | [Formlabs](https://media.formlabs.com/m/41c07afd78a70b19/original/-ENUS-High-Temp-TDS.pdf) |
| Photopolymer (glass-filled) | Rigid 10K Resin (FLRG1001/FLRG1011) | service (SLA) | 10 | 218 / 110 | - | <0.1 (24 h immersion weight gain) | - | [Formlabs](https://media.formlabs.com/m/522eb50e6c8ac0e3/original/-ENUS-Rigid-10K-TDS.pdf) |
| Photopolymer (tough) | Tough 2000 Resin (FLTO2001) | service (SLA) | 2.1 | 59 / 50 | - | 0.6 (24 h immersion weight gain) | - | [Formlabs](https://media.formlabs.com/m/22b228e34b2eb42d/original/-ENUS-Tough-2000-TDS.pdf) |
| Epoxy (dual-cure) | EPX 82 | service (DLS (Carbon)) | 2.8 | 130 / 120 | - | ~2 (equilibrium at 23 C 50 % RH) | - | [Carbon](https://docs.carbon3d.com/files/technical-data-sheets/tds_carbon_epx-82.pdf) |
| Epoxy (flame-retardant) | EPX 86FR | service (DLS (Carbon)) | 3.3 | 135 / 130 | - | 1 (24 h), 4 (14 days) ASTM D570 | - | [Carbon](https://docs.carbon3d.com/files/technical-data-sheets/tds_carbon_epx-86fr.pdf) |
| Cyanate ester (high-temp) | CE 221 | service (DLS (Carbon)) | 3.9 | 230 / 200 | ~220 (DMA tan delta) | <0.5 (24 h), <1 (14 days) ASTM D570 | - | [Carbon](https://docs.carbon3d.com/files/technical-data-sheets/tds_carbon_ce-221.pdf) |
| Epoxy (high-temp, low-outgassing) | EPX 150 | service (DLS (Carbon)) | 2.7 | 148 (inert bake; 155 dry) / 132 (inert bake; 140 dry) | - | - | TML 0.96 %, CVCM 0.05 %, WVR 0.51 % (ASTM E595-15(2021), nit | [Carbon](https://docs.carbon3d.com/files/technical-data-sheets/tds_carbon_epx-150.pdf) |
| Ceramic-filled photopolymer | Accura CeraMAX Composite | service (SLA) | 9.46-9.68 | 220 (UV + 2 h 120 C); 148 (UV only) / 97 (UV + thermal); 95 (UV only) | 94 (thermal post-cure, DMA E''); 82 (UV only) | - | - | [3D Systems](https://ko.3dsystems.com/sites/default/files/2017-02/3D-Systems_Accura_CeraMAX_DATASHEET_01.22.17_USEN_WEB.pdf) |
| PA12 | HP 3D High Reusability PA 12 | service (MJF) | 1.7 / 1.8 | 175 (XY and Z) / 95 (XY); 106 (Z) | - | - | - | [HP](https://ipfl.co.uk/wp-content/uploads/2022/09/HP-MJF-PA12.pdf) |
| PA12 glass beads | HP 3D High Reusability PA 12 Glass Beads | service (MJF) | 2.9 / 3.0 | 170 (XY); 172 (Z) / 113 (XY); 118 (Z) | - | - | - | [HP](https://info.sculpteo.com/hubfs/Material%20documentation/PA11%20HP/TDS%20HP%20pa12%20pa12gb%20pa11%20pp%20(1).pdf) |
| PA12 | PA 2200 (Balance, 120 um) | service (SLS) | 1.65 / 1.65 | 157 (X); 145 (Z) / 64 (X); 57 (Z) | - | - | - | [EOS](https://www.eos.info/polymer-solutions/data-sheets/pds-pa-2200-balance) |
| PA12 glass-filled | PA 3200 GF | service (SLS) | 3.2 / 2.5 | 157 (X) / 96 (X) | - | - | - | [EOS](https://www.eos.info/polymer-solutions/polymer-materials/data-sheets/mds-pa-3200-gf) |
| AlSi10Mg | EOS Aluminium AlSi10Mg, as manufactured (EOS M 2 | service (LPBF (DMLS)) |  | - / - | - | - | - | [EOS](https://www.eos.info/metal-solutions/data-sheets/aluminium/pds-eos-aluminium-alsi10mg-eos-m-290-30um) |
| AlSi10Mg | EOS Aluminium AlSi10Mg, stress-relieved (90 min  | service (LPBF (DMLS)) |  | - / - | - | - | - | [EOS](https://www.eos.info/metal-solutions/metal-materials/data-sheets/mds-eos-aluminium-alsi10mg) |
| AlSi10Mg | Protolabs DMLS AlSi10Mg, stress-relieved | service (DMLS (service bureau)) |  | - / - | - | - | - | [Protolabs](https://www.protolabs.com/media/dgghgc10/dmls-aluminum-alsi10mg-120821.pdf) |
| 316L stainless | EOS StainlessSteel 316L, as manufactured (EOS M  | service (LPBF (DMLS)) |  | - / - | - | - | - | [EOS](https://www.eos.info/05-datasheet-images/Assets_MDS_Metal/EOS_StainlessSteel_316l/material_datasheet_eos_stainlesssteel_316l_en_web.pdf) |

The FEA uses the values in [`materials.py`](materials.py): the datasheets' moduli in the bed (xy) and across the
layers (z), and a modulus that falls with temperature toward each grade's Tg. That fall is estimated from
Stratasys's tests at temperature ([`sources/notes.md`](sources/notes.md) §1); the datasheets don't give it. A creep
factor for 10 h under load is estimated the same way.

## 2. The verdict for each piece

Shop hours are [`../fab/out/hours.csv`](../fab/out/hours.csv)'s expected hours as machined (PR 266's allowances).
The full table, with the low and high hours and the scatter each part sees, is [`out/screen.md`](out/screen.md)
([`out/screen.csv`](out/screen.csv)).

| Piece | State | Made now | Shop h | Verdict | Why | How |
|---|---|---|---:|---|---|---|
| MK-01 | S1 | CNC mill | 5.2 | flat | carries the X-LSM150B (its mounting face sets the recoater's straightness), the block's standoffs and the overflow cups; 306 x 245, 0.07 m2 of surface in the argon; a printed plate this size warps and holds water | waterjet or laser-cut 10 mm 6061, tap and counterbore by hand (the flat-parts request) |
| MK-02a | S2 | CNC mill | 4.6 | keep metal | window seat and O-ring seal; part of the Class 1 beam enclosure; a polished plate's specular return lands on the stack (process README: holder 36-39 %, clamp ring 22-29 %, ring and flange 13-17 %, up to ~340 W) | 6061, black-anodized as the process README suggests |
| MK-02b | S2 | CNC mill | 3.9 | keep metal | closes the light path at the tube (2.1 mm beam margin); catches returns and ghosts | 6061 |
| MK-02c | S2 | CNC mill | 2.5 | keep metal | takes 22-29 % of a polished plate's return (up to ~340 W, kW/cm2 at the 5 mm beam) | 6061, black-anodized |
| MK-02d | S2 | CNC mill | 2.5 | keep metal | takes 36-39 % of a polished plate's return; 2.2 mm from the beam's 2w envelope; fume and spatter | 6061, black-anodized |
| MK-02e | S2 | CNC mill | 2.4 | keep metal | as MK-02d | 6061, black-anodized |
| MK-03 | FT-0 | CNC mill | 5.4 | keep metal | 200 C, H7 bore, heater holes | 6061 |
| MK-03s | FT-0 | lathe (carbide, slow) or diamond saw + drill | 2.2 | keep metal | an M3 clamps the block down through each standoff: ~25 MPa at the hot end; a polymer above its Tg creeps and loosens | Macor (or a bought ceramic spacer) |
| MK-04 | FT-0 | lathe + CNC mill | 7.0 | keep metal | 200 C, cartridge bores, rod socket | 6061 |
| MK-05 | FT-0 | lathe + CNC mill | 5.1 | keep metal | the alloy is melted onto it | 6061 |
| MK-06a | FT-0 | cut-off saw + lathe + CNC mill | 6.2 | keep metal | sliding O-ring seal, carries 2.5 W from the plate, straightness | 304 tube |
| MK-06c | FT-1T3 | cut-off saw + lathe + CNC mill | 6.3 | keep metal | as MK-06a | 304 tube |
| MK-06d | FT-1T3 | cut-off saw + lathe + CNC mill | 4.7 | keep metal | as MK-06a | 304 tube |
| MK-07 | FT-0 | CNC mill + lathe (4-jaw) | 6.1 | keep metal | two O-ring glands on a sliding rod, rated for rough vacuum so it moves to FT-1V unchanged; printed FDM leaks, SLA outgasses in vacuum | 6061 |
| MK-08a | FT-1 | sheet: laser-cut and bent (SendCutSend) | 1.1 | flat | already bent 304 sheet; holds Al powder (conductive and grounded, NFPA 484) | bent sheet as drawn |
| MK-08b | FT-1 | sheet: laser-cut and bent (SendCutSend) | 1.1 | flat | as MK-08a | bent sheet as drawn |
| MK-08c | FT-1 | CNC mill | 4.9 | keep metal | touches powder; holds the blade cord; faces the scan field | 6061 (or a bent 304 strip) |
| MK-08d | FT-1 | CNC mill | 4.9 | flat | FEA on the T3 pair (MK-28d/e, the same section): printed, the blade moves 8-104x as far as in 6061 for the same drag (Rigid 10K 8x, PPA-CF 18x, PC 38x, MJF PA12 104x) and the first mode falls from 78 Hz to 8-27 Hz; parked beside the bed, black printed grades average 76-100 C | laser-cut 6061 (8 mm plate), or keep milled |
| MK-08e | FT-1 | CNC mill | 5.0 | flat | as MK-08d: the 8 mm upright is the soft spot even in 6061 | laser-cut 6061 upright and foot, screwed, or keep milled |
| MK-09a | S1 | CNC mill | 7.0 | flat | the gantry's first mode is 61.6 Hz against a 60 Hz minimum; the head weighs 5.8 kg; next to the beam's entrance | waterjet 12 mm 6061 (the flat-parts request) |
| MK-09c | S1 | saw + CNC mill | 3.7 | keep metal | joint stiffness sets the 61.6 Hz | 6061 angle |
| MK-09d | S1 | CNC mill | 5.3 | flat | as MK-09a | waterjet 6061 |
| MK-09e | S1 | CNC mill | 5.1 | flat | as MK-09a | waterjet 6061 |
| MK-09f | S1 | CNC mill | 4.8 | flat | as MK-09a | waterjet 6061 |
| MK-10a | S2 | saw + lathe + CNC mill + slitting saw | 6.6 | keep metal | the beam enclosure; the slide's ghosts focus on its wall (44 kW/cm2 per watt of ghost); 9-10 % of a polished plate's return; carries the stray-beam thermostats | 6061 tube |
| MK-10c | S2 | CNC mill | 5.4 | keep metal | clamps the lens; ghosts at the lens's nose; beam enclosure | 6061 |
| MK-11a | FT-0 | CNC mill | 6.4 | keep metal | on the 200 C block 10 mm from the build area: scatter, spatter, plume; the slot's 4 mm sets the gas sheet | 6061 as drawn; or DMLS AlSi10Mg from a service, $60-82 and 7-17 business days (Craftcloud, 2026-12-11), leaving ~1 h of shop (face the base, ream, tap; estimate), but FT-0 needs it by working day 9: only the fastest offer, ordered on day 0, makes it |
| MK-11b | FT-0 | CNC mill | 6.4 | keep metal | as MK-11a, and it swallows the fume and spatter | 6061 as drawn; or DMLS AlSi10Mg, as MK-11a |
| MK-12 | FT-1 | sheet: laser-cut and bent (SendCutSend) | 0.8 | flat | already bent 304; powder falls on it | bent sheet as drawn |
| MK-15a | FT-1 | CNC mill | 4.8 | flat | a 180 x 297 x 10 plate: as a flat part it is a cut profile; printed it is ~530 cm3 and 1-2 days | waterjet 10 mm 6061 |
| MK-15b | FT-1 | CNC mill | 3.6 | keep metal | FEA: printed plate and riser move 6-33 um under 10 N on the riser, against 0.8 um in 6061 (7.5-40x softer); the rod's O-ring friction (estimated 5-20 N) would move the plate by a fifth of a 30 um layer to more than one, and the screws' preload creeps out of a polymer | 6061 (or a stack of waterjet plates) |
| MK-15c | FT-1 | CNC mill + saw slit | 6.7 | keep metal | the acoustic-emission sensor needs a metal path; rod clamp square to 0.02 mm | 6061 |
| MK-16 | FT-0 | CNC mill | 3.5 | flat | hot powder and spatter from the recoater; Al powder (conductive) | bent 304 or 6061 sheet |
| MK-17 | FT-0 | buy | 0.1 | buy | bought | bought collar |
| MK-17b | FT-0 | sheet: laser-cut and bent (SendCutSend) | 0.8 | **print** | outside the box, holds the heater leads' terminal block; ~41-50 C beside the gland; light load; FT-0 only | PC (or PETG), 3 walls, heat-set M3 inserts; in-house |
| MK-18a | S1 | CNC mill | 3.7 | **print** | S1 has only the guide laser (no full power, no box); holds the target plate at the focal plane to ~0.2 mm | PETG or PC, in-house; a ribbed shell, not the solid block; label it 'guide laser only' |
| MK-18b | S1 | sheet: laser-cut (SendCutSend) or bandsaw + mill; anodise outside | 0.8 | keep metal | the anodized target itself | 6061 sheet, black-anodized (laser-cut) |
| MK-19 | FT-0 | CNC mill | 4.7 | flat | window seat and seal in the enclosure wall; diffuse 1070 nm on the inner face; little to gain (4.7 h for 3) | laser-cut 6061 ring and a flat gasket, or keep milled; SLA would work but adds the outgassing and laser-guard questions |
| MK-20a | FT-0 | lathe | 1.6 | **print** | outside the box; ~40 C; holds a 12 mm post (camera ~0.2-0.3 kg); bonded with epoxy | PC or PETG with an M6 heat-set insert (or a printed M6 boss and a bought insert); in-house |
| MK-20c | FT-0 | lathe + sine vise | 3.4 | **print** | outside the box, behind the lens; light load; needs to be opaque and hold 1.42 / 2.87 / 2.48 deg to +-0.2 deg (fab MK-20c) | black PC or PETG on a 0.2 mm nozzle with the C-mount threads printed and chased, or SLA black resin; saves the lathe and the outside anodizing |
| MK-22a | S1 | CNC mill | 3.7 | keep metal | the dichroic leaks some 1070 nm into this branch; alignment of the photodiode on the head | 6061 (Thorlabs cage parts bought) |
| MK-22b | S1 | CNC mill + saw slit | 6.6 | keep metal | holds the 400 W collimator: pointing stability and heat | 6061 |
| MK-24 | FT-1T3 | CNC mill + wire EDM (outside service, estimate) | 7.3 | keep metal | 200 C, the bore by wire EDM | 6061 |
| MK-24s | FT-1T3 | lathe (carbide, slow) or diamond saw + drill | 2.2 | keep metal | as MK-03s | Macor |
| MK-25 | FT-1T3 | CNC mill | 5.6 | keep metal | 200 C | 6061 |
| MK-26 | FT-1T3 | CNC mill | 3.9 | keep metal | the alloy is melted onto them | 6061 |
| MK-27a | FT-1T3 | CNC mill | 7.0 | keep metal | FEA: a printed body's exit face, 10 mm from the near blank, reaches 131-187 C against 54 C in 6061 (150-222 C in the bounding case), and its lowest 2 mm about 74 C; spatter lands on that face, what it outgasses crosses the melt pool next, and FDM won't hold the 30 Ø1.5 holes | 6061 as drawn; or DMLS AlSi10Mg from a service, $60-84 and 7-17 business days (Craftcloud, 2026-12-11), well before the T3 bars in weeks 6-7, leaving ~1 h of shop (face the base that seals on the PEEK, ream the 30 holes, tap; estimate) instead of 7.0 h. Print an SLA or FDM copy for a cold-flow anemometer check |
| MK-27b | FT-1T3 | CNC mill | 2.5 | keep metal | already a polymer: 197-199 C on the block; a 2 mm printed plate is porous and not flat enough | PEEK sheet, milled (or waterjet) |
| MK-27c | FT-1T3 | CNC mill | 8.1 | keep metal | as MK-27a, and it takes the fume and spatter | 6061 as drawn; or DMLS AlSi10Mg, as MK-27a (8.1 h machined); a printed copy for the cold-flow check |
| MK-27d | FT-1T3 | CNC mill | 2.4 | keep metal | as MK-27b | PEEK sheet |
| MK-27e | FT-1T3 | hand: cut from bought wire cloth | 0.8 | buy | woven wire cloth, cut by hand | bought cloth |
| MK-27f | FT-1T3 | buy | 0.1 | buy | a dowel | bought |
| MK-28a | FT-1T3 | sheet: laser-cut and bent (SendCutSend) | 1.3 | flat | bent 304; Al powder | bent sheet as drawn |
| MK-28b | FT-1T3 | sheet: laser-cut and bent (SendCutSend) | 0.8 | flat | bent 304; Al powder | bent sheet as drawn |
| MK-28c | FT-1T3 | CNC mill | 4.9 | keep metal | the brightest scatter of any recoater part (the first bounce at grazing range); touches powder; holds the blade cord | 6061 (or a bent 304 strip) |
| MK-28d | FT-1T3 | CNC mill | 4.9 | flat | FEA: printed, the blade moves 8-104x as far as in 6061 for the same drag, 12-157 um per newton against 1.5, and the first mode falls from 78 Hz to 8-27 Hz; black printed grades average 76-100 C parked beside the bed | laser-cut 8 mm 6061, or keep milled |
| MK-28e | FT-1T3 | CNC mill | 5.2 | flat | as MK-28d | laser-cut 6061 upright and foot, or keep milled |
| MK-29a | FT-1T3 | lathe + CNC mill | 4.4 | keep metal | 200 C, H7 fits both ways | 6061 |
| MK-29b | FT-1T3 | lathe + CNC mill | 4.9 | keep metal | the alloy is melted onto them | 6061 |
| MK-29c | FT-1T3 | lathe + CNC mill | 6.9 | keep metal | 200 C | 6061 |
| MK-29d | FT-1T3 | CNC mill | 2.3 | keep metal | inside the hopper in the powder: conductive and grounded (NFPA 484); set the 30 mm dose width | 6061 (or bent 304) |
| MK-30 | FT-1T3 | CNC mill | 3.5 | flat | hot powder and spatter; Al powder | bent 304 or 6061 sheet |

| Verdict | Pieces | Shop hours now, low / expected / high |
|---|---:|---|
| keep metal | 37 | 85.1 / 176.0 / 277.9 |
| flat (metal) | 18 | 32.0 / 68.9 / 94.5 |
| **print** | **4** | **7.6 / 9.4 / 13.9** |
| buy | 3 | 0.8 / 1.0 / 1.3 |

On FT-1's path (states S1, S2, FT-0 and FT-1: 40 pieces, 165.3 h expected), the four print parts are all there is to
print. FT-1T3's 22 pieces (90.0 h) all stay metal.

## 3. FEA

CalculiX 2.21, C3D10 meshed with gmsh from the fab pieces' own solids ([`fea_printed.py`](fea_printed.py); every table
is in [`out/fea.md`](out/fea.md), the numbers in [`out/fea.json`](out/fea.json)). The printed grades are transversely
isotropic: in-plane and across-layer moduli from the datasheets, each part built the way it would be printed (the arm
flat, the bracket on its side), and knocked down to the temperature the scatter case gives. The input decks for
the recoater in 6061 and in PPA-CF are in [`out/ccx/`](out/ccx/). The script writes every other deck too, and they
are 1.4–4 MB each gzipped, so they aren't committed.

### 3.1 Scattered light on the recoater, parked beside the bed (MK-28d/e)

| Material | α at 1070 nm | Arm mean / max (°C), A 0.3, no dwell | Arm mean (°C), A 0.6, +10 K dwell | Tg (°C) |
|---|---:|---:|---:|---:|
| 6061-T6 (bare) | 0.15 | 45.2 / 46.7 | 43.9 | – |
| PA6-CF (black) | 0.9 | 100.0 / 135.7 | 76.5 | 68 |
| PPA-CF (black) | 0.9 | 99.6 / 133.2 | 76.3 | 85 |
| PPS-CF (black) | 0.9 | 99.6 / 133.2 | 76.3 | 100 |
| PA12, MJF (grey-black) | 0.9 | 100.4 / 138.5 | 76.6 | ~55 |
| ULTEM 9085 (amber) | 0.4 | 72.1 / 91.4 | 60.1 | 177 |
| Rigid 10K (white) | 0.3 | 65.9 / 76.4 | 57.2 | – |
| PC (natural) | 0.25 | 62.7 / 73.6 | 55.1 | 145 |

Parked, the hopper's center is 24.5 mm past the near blank's end (x 76.5 against 52). The black grades go past their glass transition. The light
grades stay cooler, but they are also the least stiff (PC, ULTEM 9085), except Rigid 10K.

### 3.2 Recoater stiffness (MK-28d arm + MK-28e bracket; MK-08d/e is the same section)

The foot is fixed on the X-LSM150B carriage. The hopper is a stiff block carrying 0.132 kg empty plus 0.190 kg of
powder. Each grade is at its temperature from 3.1.

| Material | Blade sag, full (µm) | Rise as the powder runs out (µm) | Creep in 10 h (µm, est.) | Drag: z (µm/N) | Lift (µm/N) | f1 (Hz) | Drag z vs 6061 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 6061-T6 | 32 | 19 | 0 | 1.5 | 10 | 78 | 1x |
| Rigid 10K (SLA) | 267 | 156 | 89 | 11.8 | 84 | 27 | 8x |
| PPA-CF (FDM) | 460 | 270 | 153 | 26.9 | 147 | 19 | 18x |
| PPS-CF (FDM) | 498 | 292 | 125 | 29.6 | 159 | 18 | 20x |
| ULTEM 9085 (FDM) | 906 | 531 | 101 | 42.0 | 287 | 15 | 28x |
| PC (FDM) | 1,131 | 663 | 200 | 56.9 | 359 | 13 | 38x |
| PA6-CF (FDM) | 1,208 | 708 | 650 | 65.2 | 385 | 13 | 43x |
| PA12 (MJF) | 3,307 | 1,941 | 2,205 | 156.7 | 1,050 | 8 | 104x |

The layers are 30 µm. A printed arm and bracket drift by several layers as the powder runs out and as they creep,
and the blade moves most of a layer for each newton of drag. The first mode falls to 8–27 Hz, where the stage's
moves excite it. So **the recoater stays metal**, cut flat or milled.

### 3.3 The T3 slot nozzle body on the block (MK-27a on its 2 mm PEEK plate, MK-27b)

This was run two ways. The calibrated run (h 120 W/m²K inside, the exit face's radiation sink weighted by view
factor) puts the 6061 body at 50.3 °C with no laser, where [`thermal_t3.md`](../analysis/out/fea/thermal_t3.md) has
46 °C. The bounding run (h 40, the exit face seeing 200 °C over its whole view) is in `fea.md`.

| Body | Mean (°C) | Lowest 2 mm, mean (°C) | Exit face, max (°C) | Exit face, bounding (°C) | HDT 0.45 MPa (°C) |
|---|---:|---:|---:|---:|---:|
| 6061-T6, as drawn | 52.1 | 52.5 | 54.0 | 83.1 | – |
| AlSi10Mg, DMLS | 53.9 | 54.4 | 56.2 | 86.9 | – |
| Rigid 10K (SLA) | 52.3 | 73.9 | 131.3 | 152.1 | 218 |
| PEKK, Antero 800NA (FDM) | 53.4 | 74.1 | 139.2 | 159.2 | 158 |
| ULTEM 1010 (FDM) | 53.0 | 73.8 | 143.7 | 164.7 | 217 |
| PPS-CF (FDM, black) | 61.0 | 75.3 | 186.7 | 222.1 | 264 (Tg 100) |

All rows are A 0.3 with no dwell. The polymer body can't spread the light that lands on its exit face, so that
face runs 75–135 K above the 6061 one. PEKK runs within 20 K of its HDT. ULTEM 1010 and Rigid 10K have 70–90 K of
margin, so heat alone doesn't rule them out. The reasons they stay metal are in the short answer above. The collector
(MK-27c) takes the fume and the spatter, and runs at 79 °C in 6061 (the thermal FE). It stays metal for the same
reasons, and more so.

### 3.4 The piston stage's bracket plate and riser (MK-15a + MK-15b)

The plate is held on 12 mm discs round its four M6, with 10 N down on the riser's top.

| Material | Riser top under 10 N (µm) | Stiffness (N/µm) | Softer than 6061 |
|---|---:|---:|---:|
| 6061-T6 | 0.8 | 12.3 | 1x |
| PPA-CF (FDM) | 6.1 | 1.6 | 7.5x |
| PA6-CF (FDM) | 15.5 | 0.6 | 19x |
| PC (FDM) | 28.7 | 0.3 | 35x |
| PA12 (MJF) | 33.0 | 0.3 | 40x |

The O-ring on the piston rod is estimated at 5–20 N of friction, and it loads the riser each time the piston steps.
Printed, that would move the build plate by a fifth of a 30 µm layer (PPA-CF) to more than a layer. Screw preload also creeps out
of a polymer, so **it stays metal**. The shop can still save time here by cutting it from waterjet plate.

## 4. The four print parts

All four are on FT-1's path and in-house. Print times are PrusaSlicer's estimate with speeds set near the H2D's
([`slice.py`](slice.py), [`out/slice.csv`](out/slice.csv)); Bambu Studio will differ, so treat them as ±30 %.

| Piece | Machined now (shop h, low / exp. / high) | Flat instead | Printed in-house | Design changes for printing |
|---|---|---|---|---|
| **MK-18a** S1 guide-laser target stand | CNC mill, 1.7 / 3.7 / 5.2 | not drawn; a bent-sheet hat would need 5–6 days at SendCutSend | PC, 0.2 mm layers, 3 walls, 25 % gyroid: 5.2 h printer, 79 g; ~0.3 h hands-on | Print the 60 × 60 block as a ribbed shell (about half the time). 4 × M3 heat-set inserts for the target, and M5 counterbores with a washer for the deck screws. Face the top on the mill or with sandpaper on glass if it isn't flat to 0.1 mm. A 0.1 mm height error moves a mark 13 µm at the 80 mm target's edge (field angle 7.6° at 301 mm), well inside the spot and its depth of focus. Mark it "guide laser only". The 80 × 80 anodized plate covers the stand from the beam's side |
| **MK-20a** camera post foot | lathe, 1.7 / 1.6 / 2.6 | a laser-cut disc, tapped by hand: ~0.85 h plus 5–6 days | PC, 0.15 h printer, 3 g; ~0.1 h | An M6 heat-set insert in a solid boss (6 wall loops, SPIROL: boss ≥1.5 × the knurl). Bonded with the same structural epoxy as drawn. Outside the box at ~40 °C, under a 0.2–0.3 kg camera |
| **MK-20c** three Scheimpflug wedges, C-mount | lathe + sine vise, 3.5 / 3.4 / 5.3, plus outside anodizing | none (a wedge) | black PC on a 0.2 mm nozzle, 0.1 mm layers: 1.5 h printer for all three, 7 g; ~0.3 h | Print the wedge angle in (1.42°, 2.87° and 2.48°, ±0.2°, as fab/parts.py and the model give them; settled in issue 486), which takes out the sine-vise setups. Mark each wedge with its angle. Print the 1"-32 C-mount threads and chase them with a tap and die, or print plain bores and bond in bought C-mount adapter rings. Opaque black, so no anodizing. If the printed threads don't hold, an SLA copy in black resin is the fallback |
| **MK-17b** FT-0 lead terminal bracket | already flat: SendCutSend 5052, 0.75 h of CAM and receiving | as drawn | PC, 0.9 h printer, 14 g; ~0.2 h | Thicken the 0.080 in. sheet to a 3 mm plate with ribs, with heat-set M3 inserts where the sheet has screws. FT-0 only, outside the box beside the gland, ~41–50 °C. This one saves SendCutSend's wait rather than shop time |

What the four cost and take, against machining them:

| | Machined | Printed in-house (H2D) | Printed at a service |
|---|---|---|---|
| Shop time | 9.4 h (7.6–13.9) | 0 | 0 |
| Someone's time | (in the shop hours) | ~1.5 h: set up, inserts, clean-up (estimate) | ~0.5 h: order, receive |
| Machine time | (in the shop hours) | ~7.7 h printer, unattended | – |
| Material | 6061 bar (in the shop hours' stock) | 103 g of PC, ~$5 at $51.99/kg ([MatterHackers](https://www.matterhackers.com/s/store?q=bambu%20lab%20PC%20filament)) | see §6 |
| Cost at the shop's $65/h | ~$610 (9.4 h) | ~$100 of someone's time | quote + ~$30 of time |
| Lead time | the shop queue (S1's parts are cut in week 1) | same day | 2–8 days |

## 5. Fixtures, jigs, guards, mounts and fit-check copies

These don't replace metal parts; they make the metal parts and the assembly go faster. Print times are from
[`out/slice.csv`](out/slice.csv) (fit-check copies at 0.28 mm, 2 walls, 10 % infill, PLA or PETG).

| Print | For | Printer time | Why it saves time |
|---|---|---:|---|
| Deck (MK-01) drill and tap template | the deck's 245 × 306 plate | 7.5 h (or a 2 mm plate of just the hole pattern, ~1.5 h, estimate) | If the deck is cut flat (waterjet or laser), its tapped and counterbored holes are hand work: a template with drill bushings spots them in one setup |
| Window ring (MK-02a), slide holder base and cover (MK-02d/e) | the window stack | 0.65 + 0.51 + 0.75 h | Check the stack's fit on the lid, the O-ring seats and the slide's swap before cutting 9.8 h of metal |
| Beam tube half-shells (MK-10a) | the beam's clearance | 2.9 h | Fit the tube on the head and check the 2.1 mm beam margin with the guide laser at S1, before the slitting-saw work |
| T3 well block (MK-24), heater plate (MK-25) | the bed swap and the recoater's path | 2.3 + 2.0 h | The block's bore goes out for wire EDM (6–16 working days): check the bed swap, the blade's travel and the nozzle's seat on a copy while it is away |
| T3 nozzle (MK-27a) and collector (MK-27c), cold-flow copies | the gas sheet | 1.2 + 1.0 h (PC or PETG); SLA for the Ø1.5 holes | Measure the sheet's velocity over the blanks with a hot-wire or vane anemometer at 86 L/min before the 15 h of metal is cut. This checks the CFD (2.85 m/s, slot-exit CoV 8 %) |
| Blade-height jig | setting the blade to the plate | ~1 h (estimate) | A printed bridge with a dial-indicator clamp that sits on the block top |
| Thermocouple and cable clips, strain reliefs | inside the frame, outside the box | minutes each | Printed clips on the T-slot (PC or PETG outside the box; inside, use metal clips or Kapton) |
| Camera and photodiode mounts, a guide-laser alignment target | S1, FT-0 | <1 h each | Holds a phone or a USB camera at the window for S1's checks; a cross-hair target that fits the beam tube's bore |
| Fan duct and the Pi's case | the box's electronics | 1–3 h | Outside the box; no heat or light |

Guards don't belong on this list. A printed part as a laser guard isn't acceptable at 400 W (IEC 60825-4 asks a
guard to survive the beam it can see), and the box's walls already are the guard.

## 6. Services: lead times and quotes

The services were read from their public pages on 2026-12-11 ([`sources/print-services.csv`](sources/print-services.csv)):

| Service | Where | Processes | Lead time stated | Quote |
|---|---|---|---|---|
| Xometry | USA | FDM (incl. ULTEM, PEKK on Stratasys), SLA, SLS/MJF, DMLS | FDM "as fast as one day"; PEKK from 4 days; DMLS 7–10 days expedited | account |
| Protolabs | USA | FDM, SLA, MJF/SLS, DMLS | FDM 2–3 business days; SLA from 1 day; DMLS 7 days or less | account |
| JLC3DP (JLCPCB) | China | SLA, MJF/SLS, FDM, SLM | 2–3 days to build, plus shipping | account |
| Craftcloud | marketplace (US and EU vendors) | FDM, SLA, SLS, MJF, metal | per vendor offer | instant, no login |
| Xtrued | Lehi, UT | FDM, resin, MJF, metal | FDM 1–8 business days | instant, no login; FDM minimum $30 an order |
| GoEngineer | Midvale, UT | FDM, PolyJet, SLA, SAF | often the same business day | request for quote; $200 minimum |
| Forgely3D | Roy and Murray, UT | FDM | 2–5 business days | request for quote |

Instant quotes, read on 2026-12-11 between 02:55 and 03:30 UTC for 12 parts, shipping to the US
([`quotes/`](quotes/README.md)). Craftcloud (about 200 vendors) and JLC3DP price an uploaded STL without an
account. **Xometry asks for a business e-mail and Protolabs for a sign-in before showing any price, so they
weren't quoted.** No account was made, no e-mail entered and nothing ordered. If you want those two quoted, say
which account or e-mail to use. A selection of the 3,094 offers ([`quotes/summary.md`](quotes/summary.md) has
all 51 part-and-material rows):

| Part | As | Cheapest (part + shipping), arrives by | Fastest arrives, at | Against |
|---|---|---:|---:|---|
| MK-18a | FDM (PLA) | $22.87, by 12-30 | 12-14, $159.91 | H2D: 5.2 h, ~$4 of PC; machined 3.7 h |
| MK-20a | SLA resin | $3.44, by 12-30 | 12-17, $140.01 | H2D: 0.15 h; machined 1.6 h |
| MK-20c | SLA resin, all three | $4.08, by 12-30 | 12-17, $147.04 | H2D: 1.5 h; machined 3.4 h + anodizing |
| MK-11a | DMLS AlSi10Mg | $59.41, by 01-05 | 12-22, $81.75 | machined 6.4 h (~$420 at $65/h) |
| MK-11b | DMLS AlSi10Mg | $59.41, by 01-05 | 12-22, $81.75 | machined 6.4 h |
| MK-27a | DMLS AlSi10Mg | $59.41, by 01-05 | 12-22, $83.61 | machined 7.0 h (~$460) |
| MK-27c | DMLS AlSi10Mg | $59.41, by 01-05 | 12-22, $81.75 | machined 8.1 h (~$530) |
| MK-27a | SLA resin (cold-flow copy) | $5.24, by 12-30 | 12-17, $149.24 | H2D, PC: 1.2 h |
| MK-28e | CF nylon FDM (rejected by FEA) | $18.57, by 12-30 | 12-15, $132.81 | machined 5.2 h |
| MK-28e | ULTEM 9085 (rejected by FEA) | $113.40, by 12-24 | 12-16, $197.19 | machined 5.2 h |

Craftcloud gives dated delivery estimates (the later date is shown). For JLC3DP, the arrival is the build time
plus the carrier's business days from 2026-12-11, without holidays. The cheapest offers are JLC3DP's, shipped
from China by its 8–10 business day line. The fastest come from US vendors, and most of their price is the
vendor's minimum order: one $1.93 PLA part is quoted at $62.74. Several parts on one order would cost little
more than one. JLC3DP's FDM has a 30 × 30 × 10 mm minimum, which MK-20a and MK-20c are under. Its aluminium is
6061 (SLM), not AlSi10Mg, and its 316L is also offered by binder jetting; [`quotes/README.md`](quotes/README.md)
has the details.

## 7. What carries to the full machine (PR 266)

- **The screen carries.** The full machine has the same zones: a heated bed (200 °C now, 500 °C reserved), a
  1070 nm scan field throwing scatter and a polished plate's return at the window stack, a gas sheet across the
  melt pool, Al powder in the hopper, recoater and overflow, and a vacuum-tight chamber. So the same rule holds:
  inside the chamber, the window stack and the beam path, keep metal. The chamber is vacuum-purged, which makes
  outgassing worse than in FT-1's argon box. PR 266's printed-chamber option
  ([`robot-build/manufacturing-route.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-260-20261113-2332/desktop-lpbf/robot-build/manufacturing-route.md))
  would need all six of §1's checks.
- **The recoater result carries most directly.** Its arm and bracket, and the brush cartridge that rides in the
  blade cartridge's pocket, can't be printed polymer. Worth checking on the full machine's own recoater:
  T3's 8 mm upright, even in 6061, gives 10 µm per newton of lift and a 19 µm rise as the hopper empties.
- **The nozzle and collector conclusion carries:** steady temperature doesn't rule out ULTEM 1010 or Rigid 10K, but
  spatter, outgassing into the gas sheet, and the holes' precision do. DMLS AlSi10Mg does carry: at $60–84 for
  parts this size, with 2–3 weeks' lead, it suits the full machine's gas parts, and any part whose inside can't be
  milled.
- **The outside parts carry:** camera feet and wedges, terminal brackets, cable clips, sensor and Pi mounts, and the
  robot cell's cradles, cap stands and fingertip caps (PR 266's [`robot-tooling.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-260-20261113-2332/desktop-lpbf/robot-tooling.csv)
  lists several as "two small machined parts") could be PC or PA-CF on the H2D. Those near powder need to be
  conductive grades, and the fingertip caps need a stiffness check.
- **Fit-check copies carry best of all.** The full machine has 76 parts and 370 h on the 4th-axis plan. A day of
  printing that catches one remade part pays for itself.

## 8. Not done, and the limits

- **The scatter model is an upper bound.** It has no shadowing and a Lambertian bed. The multi-bounce floor
  (600 W/m²) and the absorptivities at 1070 nm (black 0.9, natural 0.25–0.4, bare 6061 0.15) are estimates. No
  public absorption coefficient for natural PEEK or PA at 1064–1070 nm was found ([`sources/notes.md`](sources/notes.md) §3).
- **The temperature knock-downs and creep factors are estimates**, shaped on Stratasys's tests at temperature.
  The bonded FE has no bolt preload, contact or insert pull-out. No pull-out or creep data at temperature were
  found for heat-set inserts in printed high-temperature polymers.
- **The nozzle model is simpler than the thermal FE**: one film coefficient for the argon side, calibrated to within
  4 K of that FE's 6061 body. It is steady-state, and has no spatter or transient laser hits.
- **Print times are PrusaSlicer's estimates**, not Bambu Studio's, and none of the parts has been printed. Before a
  print on the H2D, check the nozzles as [`CLAUDE.md`](../../../CLAUDE.md) says: every nozzle the print uses must be
  0.2 or 0.4 mm.
- **Quotes:** only pages that price without an account were used; Xometry and Protolabs weren't quoted (§6).
  The DMLS parts' printability (orientation, supports, the Ø1.5 holes) was judged from the drawings, not checked in a
  DFM tool, and the ~1 h of finishing each is an estimate.

## Files

| File | What |
|---|---|
| [`screen.py`](screen.py) | the verdict for each of the 62 pieces, the scatter on each FT-1 part; writes `out/screen.*`, `out/scatter_by_part.csv` |
| [`fea_printed.py`](fea_printed.py), [`fea_report.py`](fea_report.py) | the CalculiX cases (scatter, recoater, nozzle, nozzle_cal, riser); writes `out/fea.json`, `out/fea.md`, `out/ccx/` |
| [`materials.py`](materials.py) | the materials' properties, knock-downs and creep factors, with sources |
| [`slice.py`](slice.py) | PrusaSlicer runs on the print parts, rejected parts and fit-check copies; writes `out/slice.csv` |
| [`quotes_summary.py`](quotes_summary.py), [`quotes/`](quotes/README.md) | the instant quotes (all offers, gzipped), the summary per part and material, the access gates |
| [`sources/`](sources/) | datasheets, services and notes, from public pages only |

```
/tmp/venv312/bin/python desktop-lpbf/fast-track/printed/fea_printed.py all     # ~15 min on 4 cores
/tmp/venv312/bin/python desktop-lpbf/fast-track/printed/screen.py
/tmp/venv312/bin/python desktop-lpbf/fast-track/printed/slice.py               # needs prusa-slicer on PATH
```
