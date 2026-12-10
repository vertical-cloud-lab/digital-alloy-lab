# Electronics parts: where each model comes from (#352)

Every electrical part in the fast-track model (`desktop-lpbf/fast-track/cad/ft_electrical.py`) is built here.
Grades:

- **A**: the maker's own CAD.
- **B**: a dimensioned drawing, or the maker's data sheet table.
- **C**: scaled photos. The note says which photo and which known dimension set the scale.
- **D**: an envelope.

**Fetched / committed.** None of the makers' STEP files may be redistributed (`vendor_cad.py` says why for each
maker: Mean Well, AutomationDirect, ebm-papst and IDEC), so the repo holds only their URL, size and sha256. `python -m vendor.electronics.fetch_vendor`, run from
`desktop-lpbf/cad`, downloads them into `~/.cache/digital-alloy-lab/vendor-electronics` and checks each one. With the
cache in place, the build uses the maker's solids (grade A). Without it, or with `DAL_VENDOR_CAD=0`, the build uses
the drawn model. The drawn model comes from the same maker's drawing and from measurements of the STEP, so it is
grade B. Only the outlines and the ports (where the cables plug in) are needed for the checks, and both versions give
the same ones.

All sources were read on 2026-12-10 unless noted. "est." marks a number that is not from the source.

## Control cabinet and its back panel

| Part | Grade (fetched / committed) | Source | Notes |
|---|---|---|---|
| Enclosure, Saginaw SCE-24H2408LP (24 x 24 x 8 in, NEMA 4/12, 0.075 in steel) | B / B | [H-LP data sheet](https://asset.solutionsdirectonline.com/doc/Saginaw_Control_Engineering/saginaw_h_lp_data_sheet.pdf), [SCE-24H2008LP drawing](https://asset.solutionsdirectonline.com/doc/Saginaw_Control_Engineering/saginaw_24h2008lp_drawing.pdf) (the 24 x 20 sister) | The 24 x 24 size is in the data sheet's table. Its features come from the 24 x 20 drawing: hinges concealed on the left, two clamp latches and a padlock hasp on the right, welded feet with dia. 11.2 holes. Feet 18.00 x 25.19 in and studs 19.25 in square are est. from that drawing's pattern (the width added to the width). |
| Back panel SCE-24P24 (21 x 21 in) | B / B | as above | Same thickness and stud pattern as the SCE-24P20 drawing (est. for 24 x 24) |
| DIN rail, AutomationDirect DN-R35S1 | B / B | [AutomationDirect drawing](https://ftp.automationdirect.com/support/drawings/2d/DN-R35S1.zip) | TS35 x 7.5, 1.0 thick, slots 6.3 x 18 every 25 |
| End brackets, DN-EB35 | A / B | [STEP](https://ftp.automationdirect.com/support/drawings/3d/step/DN-EB35.STEP) | |
| Feed-through terminals, DN-T12-A (24-12 AWG, 20 A) | A / B | [STEP](https://ftp.automationdirect.com/support/drawings/3d/step/DN-T12-A.STEP) | Replaces the scaffold's UT 2.5 / UT 4. The drawn profile between the STEP's extents is est. |
| PE terminals, DN-G10 | A / B | [STEP](https://ftp.automationdirect.com/support/drawings/3d/step/DN-G10.STEP) | |
| Wiring duct, Panduit G1X2LG6 (1 x 2 in) with cover | B / B | [Panduit spec sheet](https://assets.rs-online.com/v1698728530/Datasheets/f03aeba461ef94bcd3dc6f1f9beb251c.pdf) | 32 wide, 53.8 high with its cover; slots 7.9 every 20.3 |
| Q1 main breaker, Eaton FAZ-C20-2-NA (UL 489, 2-pole, 20 A) | A / B | [STEP](https://ftp.automationdirect.com/support/drawings/3d/step/FAZ-C20-2-NA.STEP), [cut sheet](https://cdn.automationdirect.com/static/specs/cutsheet/FAZ-C20-2-NA_cutsheet.pdf) | |
| Q2 to Q4, Eaton FAZ 1-pole (C6 / C6 / C10) | B / B | the 2-pole STEP, cut down to one pole | AutomationDirect has no STEP for the 1-pole parts at the same address. The 1-pole has the 2-pole's profile at 17.7 wide. |
| Mean Well HRP-600-24 (heater supply, FT-1 with the T3 bed) | A / B | [3D zip](https://www.meanwell.com/upload/pdf/HRP-600/HRP-600-3D.zip), [data sheet](https://www.meanwell.com/Upload/PDF/HRP-600/HRP-600-SPEC.PDF) | The AC block sits at the fan end and the DC block at the output end. Air goes in at the fan end and out at the output end. Mounted on its side, using the side M4 holes. |
| Mean Well LRS-350-24 (heater supply, FT-0 and FT-1 with the Ø40 bed) | A / B | [3D zip](https://www.meanwell.com/upload/pdf/LRS-350/LRS-350-3D.zip), [data sheet](https://www.meanwell.com/Upload/PDF/LRS-350/LRS-350-SPEC.PDF) | 215 x 115 x 30. The 9-pin block is at one end and the fan is under the cover. |
| Mean Well SDR-240-24 (24 V control) | A / B | [3D zip](https://www.meanwell.com/upload/pdf/SDR-240/SDR-240-3D.zip), [data sheet](https://www.meanwell.com/Upload/PDF/SDR-240/SDR-240-SPEC.PDF) | The rail bracket behind the case is not among the STEP's solids. It is drawn from the STEP's measured extents. |
| Mean Well HDR-150-15, two (the head's +15 V and -15 V) | A / B | [3D zip](https://www.meanwell.com/upload/pdf/HDR-150/HDR-150-3D.zip), [data sheet](https://www.meanwell.com/Upload/PDF/HDR-150/HDR-150-SPEC.PDF) | Chosen over two LRS-100-15. The output screw positions in the drawn model are est. |
| Mean Well HDR-60-5 (the Pi node) | A / B | [3D zip](https://www.meanwell.com/upload/pdf/HDR-60/HDR-60-3D.zip) | |
| Mean Well DDR-30G-12 (12 V for the hopper's vibration motor, FT-1) | A / B | [3D zip](https://www.meanwell.com/upload/pdf/DDR-30/DDR-30-3D.zip), [data sheet](https://www.meanwell.com/Upload/PDF/DDR-30/DDR-30-SPEC.PDF) | Chosen over the DDR-15G-12. The G suffix is the 9-36 V input. |
| Safety relay, Omron G9SE-201 | B / B | [Omron data sheet](https://files.omron.eu/downloads/latest/datasheet/en/j198_g9se_safety_relay_unit_datasheet_en.pdf), p. 12 | The push-in terminal positions were measured off the drawing at 300 dpi (est.). |
| K3, K4 and the Pi's output relays, Phoenix Contact PLC-RSC-24DC/21 (2966171) | B outline, C profile / same | [Phoenix data sheet](https://media.digikey.com/pdf/Data%20Sheets/Phoenix%20Contact%20PDFs/2966171.pdf), the maker's product photo | 6.2 x 80 x 94. The stepped profile is scaled from the photo using the 80 and 94 (+-3). PLC-ATP end plates, 2 mm. |
| K1, K2 heater contactors, WEG CWBS12-33-30C03 (24 VDC coil) | B outline, C profile / same | [WEG CWBS catalog](https://static.weg.net/medias/downloadcenter/h43/h0c/WEG-contactors-for-safety-applications-CWBS-50070878-en.pdf) | 45 x 78.4, and 139.2 deep with the front auxiliary block: the catalogue's dimensioned figure (B). The steps of the profile between those are scaled from the same figure, using its 78.4 and 139.2 as the known dimensions (C, +-3). |
| SSRs, Sensata Crydom D1D20 on an HS201DR heat sink | B / B | [D1D20 data sheet](https://www.farnell.com/datasheets/4427472.pdf), [HS201DR drawing](https://www.farnell.com/cad/1599117.pdf) | The sink's four through-channels (6.8 wide, 10.5 pitch, 71 tall) are est. |
| SOLO SL4848-VR-D PID controllers (door) | A / B | [STEP](https://ftp.automationdirect.com/support/drawings/3d/step/SL4848-VR-D.STEP), [drawing](https://cdn.automationdirect.com/static/drawings/SL4848-VR-D.pdf) | |
| CN708 limit controller (door) | B / B | [DwyerOmega CN700 spec](https://assets.dwyeromega.com/pdf/process-control-and-monitoring-devices/controllers/pid-controllers/CN700_Series.pdf) | **Discontinued.** The TSF-4040 fits the same 71 x 29 cutout but displays only °F. The bezel's thickness and key positions are est. |
| Pi 5 | B / B | [Raspberry Pi 5 mechanical drawing](https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf) | The maker's STEP is MIT-licensed ([zip](https://datasheets.raspberrypi.com/rpi5/RaspberryPi5-step.zip)) but 77 MB, too big to load in every build. The board, holes and edge connectors come from the drawing and from the STEP's measured positions. |
| MCC 134, MCC 128 HATs | B outline, C terminals / same | [DS-MCC-134](https://files.digilent.com/datasheets/DS-MCC-134.pdf), [DS-MCC-128](https://files.digilent.com/datasheets/DS-MCC-128.pdf), [HAT spec](https://raw.githubusercontent.com/raspberrypi/hats/master/hat-board-mechanical.pdf) | 65 x 56.5 (B). The screw-terminal strip, 35 x 8 x 11, is scaled from DS-MCC-134's page-1 photo against the HAT's 65 mm edge (C, an oblique view, +-5). The 11 mm standoffs and 12.6 stack pitch are est.: MCC does not give them. |
| Pi DIN plate, Winford DINP07-PI01M | B / B | [Winford drawing](https://www.winford.com/products/cad/dinp07-pi01m_rev_a_dwg.pdf) | A STEP exists, but no license is stated, so it is not fetched. The plate standing square to the panel is est. from the STEP's extents. |
| 16-channel opto input, eletechsup 24DIA16_R | C / C | [eletechsup product page](https://www.eletechsup.com/products/24dia16-6-5-25v-16-ch-di-npn-digital-plc-io-expanded-3000vdc-photoelectronic-iso) | The case's sizes are the maker's text (70 x 88 x 47), and they are the known dimensions. The two 10-way terminal rows on the case's ends, and the case's orientation on the rail, are scaled from the product page's photos against the case's 88 (C, +-3). |
| Pi output interface, 8 x Weidmüller MICROOPTO MOS 5VTTL/24VDC 0,1A (8937920000), in place of the ULN2803A board | B / B | [Weidmüller data sheet (German, 2023-02-19)](https://de.misumi-ec.com/pdf/ds/WML1/8937920000_MOS_5VTTL_24VDC_0_1A_de.pdf), p. 5 (Maßbild); [English data sheet (2012)](https://asset.conrad.com/media10/add/160267/c1/-/en/000505475DS02/datasheet-505475-weidmueller-ssr-8937920000-01-a-switching-voltage-max-24-v-dc-1-pcs.pdf), p. 2 | No board built around a ULN2803A comes with a maker's drawing, so it is replaced by a part that has one. Each module is 6.1 wide, 88.1 across the rail and 90.3 above its top (97.8 above the panel). It switches on at about 2 V with under 0.1 mA in, so a Pi 5's 3.3 V GPIO drives it directly, and it sources 100 mA at 24 V into a PLC-RSC coil, which draws 9 mA. It needs 5 V at up to 9 mA each, taken from the HDR-60-5. The stepped profile is traced off the drawing at 6.86 px/mm; its two dimensioned extents agree within 0.1 %. The screw clamps' positions are scaled from the plan view (est.). Weidmüller's STEP comes through CADENAS, whose terms (§8) forbid distributing it, so it is not fetched. |
| USB-RS485 adapter, Waveshare USB TO RS485 (SKU 17286) | B / B | [Waveshare page and dimension drawing](https://www.waveshare.com/usb-to-rs485.htm) | It sits on a printed carrier on the rail (this model). |

## Computing

| Part | Grade | Source | Notes |
|---|---|---|---|
| Tower PC, Dell Pro Tower QCT1250 (the OptiPlex Tower 7020's case is the same envelope) | B envelope and slots, C rear and front features | [Dell owner's manual](https://dl.dell.com/content/manual20644456-dell-pro-tower-qct1250-owner-s-manual.pdf?language=en-us) | 324.3 x 154 x 293. Slot covers, PSU grille, C14 inlet, I/O plate, RJ45 and exhaust grille are scaled from the manual's 300 ppi rear view. Its height and width scales agree within 0.4 %. The RTC4 goes in SLOT3 (x16): in Dell's board figure (est.), a 161 mm card in SLOT1 may reach the DIMM latches. |
| SCANLAB RTC4 PCIe board | B outline, C connectors and headers | [SCANLAB RTC4 data sheet](https://www.scanlab.de/sites/default/files/2026-11/SCANLAB-RTC4-PCIe-Ethernet-EN.pdf), PCI Express CEM r2.0 (card outline and bracket) | 161 x 106.65, half length, full-height bracket. On the bracket, the SCAN HEAD connector is a DB-25 at 62.3 and the LASER connector a **DE-9** at 19.9. The scaffold had a DA-15 there. Positions are scaled from the data sheet photo (est., +-2). The used card on eBay may be a different revision: measure it. |

## On the machine

| Part | Grade (fetched / committed) | Source | Notes |
|---|---|---|---|
| 120 mm fan, ebm-papst 4414 F (24 VDC, 170 m3/h) | A / B | [STEP zip](https://img.ebmpapst.com/products/datasheets/4414F-977376.zip), [data sheet](https://img.ebmpapst.com/products/datasheets/DC-axial-fan-4414F-ENU.pdf) | New BOM line **E7**: it had been tagged E4, which is the scan-head frame. Air goes in at the hub face and out over the struts, so the strut face is toward the enclosure. |
| Finger guard, ebm-papst LZ30-4 | B / B | [data sheet](https://img.ebmpapst.com/products/datasheets/EC-LZ304-ENU.pdf) | 8 rings. The ring pitch (about 4.5) is est. |
| Fan bracket | this model | `fan.py` | Bent 2 mm 5052, 25 mm stand-off |
| Stack light, PATLITE LR4-302WJNW-RYG (3 tiers, 24 VDC, direct mount) | B / B | [PATLITE LR4 spec](https://www.patlite.com/catalogimg/EN_KF_0000000627_sMbvNSFq.pdf), [product page](https://www.patlite.com/product/detail0000000627.html) | PATLITE's CAD terms limit the STEP to registered PATLITE Web Members, so it is not fetched. The 3-tier height (80 + 3 x 40 + 19) is from the 1-tier drawing and the unit height (est.). |
| Stack-light plate | this model | `ft_electrical.stack()` | 3 mm 6061 on the post's top |
| Interlock station box, IDEC FB3W-413Z (200 x 76 x 59.5, four ø22.3 holes at 36 mm centers, polycarbonate) | B / B | [IDEC FB enclosure data sheet](https://www.idec.com/en-us/medias/download/FB_EnclosureDatasheet_us.pdf), p. 2 (external, internal and back dimensions) | The 3 mm cover, the ø21.3 knockouts 18 up from the back, the cover screws and the M4 rear holes (144 x 62) are IDEC's. The 22 mm split between the cover and the base and the R6 corners are est. from the data sheet's photo. IDEC: on 30 or 36 mm centers the HW contact blocks fit one way only, so each operator is turned to put its blocks across the box. The yellow background label behind the E-stop (68 x 40, ISO 13850) is this model. |
| E-stop, IDEC XW1E-BV403M-R (ø40 mushroom, push-lock turn-reset, 3 NC) | A / B | [STEP](https://www.idec.com/en-us/medias/download/XW1E-BV4xxMx-rev10.STEP), [XW catalog](https://www.idec.com/en-us/medias/download/XWSeries_us.pdf), p. 581 (dimensions) | Projection 32, 47.2 behind the panel (48.7 with the XW9Z-VL2M terminal cover), housing 18.5 + 20.1 x 37 (IDEC's drawing). The head's profile is measured off the STEP, sectioned every 1.1 mm; the drawn model agrees with the STEP's extents within 0.4 mm. In the STEP, the panel's front face is at z 21.08, 32.0 behind the head's front. |
| Key switch, IDEC HW1K-2PB11 (2 positions, maintained, 1 NO + 1 NC) | A / B | [STEP](https://www.idec.com/en-us/medias/download/HW1K-xxxx--xH-rev10.STEP), [HW catalog](https://www.idec.com/en-us/medias/download/HWSeries_us.pdf) | The STEP carries four contact blocks; the model keeps the first layer's two (49.4 behind the panel). The key's bow (16.4 x 2.4, turned 45°) is measured off the STEP. |
| RESET button, IDEC HW1B-M1F10-S (flush, momentary, 1 NO, blue) | A / B | [STEP](https://www.idec.com/en-us/medias/download/HW1B-x1xxx-rev10.STEP), HW catalog | One contact block, on the +x half of the adapter as in IDEC's file. |
| EMISSION ON lamp, IDEC HW1P-1FQD-R-24V (LED, 24 V, red) | A / B | [STEP](https://www.idec.com/en-us/medias/download/HW1P-1Q.STEP), HW catalog | Bezel ø28.9, lens ø23.5 at 7.0 proud, 44.35 behind the panel. |
| Station gland M20 | B | as the cabinet's glands | In the right end's ø21.3 knockout (IDEC's own adapter HW9Z-PG135 takes PG13.5) |
| Zaber PS14S-48V37 supply | C / C | [Zaber product photo](https://www.zaber.com/fs/accessories/PS14S-48V37/PS14S-48V37_1x1.jpg) | Zaber publishes no CAD or drawing for it. The size is 200 x 69 x 44 (+-10 %), scaled from this 1500 px photo against the NEMA 5-15P plug's ground pin (ø4.76, 3/16 in): 3.1-3.3 px/mm at the plug, 2.9-3.2 at the brick. Comparable 180 W bricks measure 176 x 74 x 40 and 200 x 80 x 37. The DC cord's 2-pin 5 mm plug is Zaber's text. Measure the unit when it arrives. |

## Connectors, glands and cables

| Part | Grade | Source | Notes |
|---|---|---|---|
| Cable glands M16 and M20, HUMMEL HSK-K / LAPP SKINTOP ST-M class | B | [HUMMEL M16](https://www.hummel.com/fileadmin/pim_import/Datenblaetter/1209160050_EN.pdf), [M20](https://www.hummel.com/fileadmin/pim_import/Datenblaetter/1209200050_EN.pdf), [LAPP T21](https://t3.lappcdn.com/fileadmin/DAM/Miltronic_LV_LT_EE/testfolder/FAQ/T21_Thread_Dimensions_Tightening_Torque_Values_and_Dimensions_for_Cable_Glands.pdf) | M25 is est. from the series |
| D-sub hoods, HARTING 09670090344 (DE-9) and 09670250344 (DB-25) | B | [DE-9](https://www.harting.com/en-GB/p/09670090344), [DB-25](https://www.harting.com/en-GB/p/09670250344) | |
| IEC C14 inlet, Schurter 6100-3; C13 cord | B | [Schurter 6100-3](https://catalogue.schurter.com/en/datasheet/typ_6100-3.pdf) | |
| RJ45 plug, USB-A | A (measured) | the makers' STEP, measured | |
| Cable bend radii | B | LAPP ÖLFLEX CLASSIC 110 and 110 CY product information (4 x OD and 6 x OD fixed), TIA-568.0-D (4 x OD for patch cords) | The model holds each cable to its own larger design radius (7.5 x OD shielded, 5 x OD unshielded) and reports both. |

## Thermocouples (drawn by `ft_model.py` as MON6, not swapped here)

The probes and patches belong to the monitoring parts (MON6), which `ft_model.py` draws itself; this subsystem
supplies their amplifier (the MCC 134 above) and their cable (the heater and TC harness). They are graded here because
#352 lists them; changing their geometry is left to the monitoring parts' owner. PR #360 (#353, monitoring) redraws
the patches as Labfacility XE-3450-001 silicone patches; where it does, its grades supersede the patch row below.

| Part | Grade | Source | Notes |
|---|---|---|---|
| Plate, well-block and box-air probes: 1/16 in. sheathed type K, Super OMEGACLAD XL (Omega KMTXL-062U-6 class, molded mini transition, stripped leads) | B (the sheath) | [Omega Super OMEGACLAD XL data sheet](https://assets.dwyeromega.com/pdf/test-and-measurement-equipment/temperature/sensors/thermocouple-probes/KQXL_NQXL.pdf), p. 3 | Drawn as Ø1.58 rods (0.062 in. = 1.57), the true sheath. The molded transition and the leads aren't drawn; the plate probe's leads run down the hollow rod in the pigtail to the lead terminal block. The data sheet's p. 3 gives no transition dimensions, and omega.com's product pages answer the runner with 403. |
| Beam-tube and window-ring patches: self-adhesive polyimide type K, Omega SA1-K | B (the source) / the drawn envelope is smaller | [Omega SA1](https://www.omega.com/en-us/temperature-measurement/temperature-surface-sensors/sa1/p/SA1-K) (per Omega's page and manual [M0503](https://assets.omega.com/manuals/M0503.pdf): 25 x 19 x 0.3 mm pad) | ft_model draws 12 x 10 x 2 boxes. **Fit problem the real size shows:** the 19 mm pad is taller than the window ring's side (7.5 mm with the T3 window, 12 mm with the Ø50.8 one), so on the ring it has to go on the flange's top face or the box door instead, or be a smaller cement-on type; the beam tube's patch fits (Ø95 tube, 100+ mm long). |
