# Remaining semiconductors against makers' data sheets (helper report)

Round 6 fresh board review, 2026-12-26. A helper wrote this under the review's cold rule (it opened none of
`ROUNDS.md`, `review/`, `round5/`, or round 6's `README.md`, `adversarial/`, `checks/`, `circuit-checks/`,
`part-checks/`). Scope: the diodes, LEDs, transistor, regulators, analog and logic chips that the first helper
(`../footprints-critical/REPORT.md`) did not cover. The text below is the helper's report as returned at about 10:00 UTC,
after the cold list was pushed; the reviewer saved it here unchanged except for this header. Data sheets are linked,
not copied.

**Verdict: none of the 50 fitted semiconductors in my scope (24 part numbers) would be fitted backwards, has a pinout that differs from the board, or misses its pads; nothing to fix before ordering, six notes.**

I read every pin table and package drawing myself from rendered pages. Pad landings come from my own computation with the board dump, the CPL rows and the cached EasyEDA library data. Compass directions below are in the KiCad view (north = toward the top edge, −y).

## Findings

None. The notes below all still solder and work.

1. **U30 output capacitor (for the circuit reviewer).** The AMS1117 sheet (p4, "Stability") says "The addition of 22µF solid tantalum on the output will ensure stability for all operating conditions"; `design.py` line 240 fits C20, a 22 µF ceramic. The sheet gives no ESR limits and I did not analyze stability. Smallest fix if wanted: a 22 µF tantalum on C20's pads, or accept as is.
2. **Margins that depend on PS1/PS2 (outside my scope), calculated from the sheets.**
   - U30 needs +5V_H of at least 4.6 V (3.3 V plus 1.3 V maximum dropout at 0.8 A, p3).
   - D11 (SMAJ15A, VRWM 15 V, VBR 16.7 V minimum) sits on a gate driven from the unregulated +12V_L, so that rail must stay under 15 V.
   - D10 (SMAJ12A, VBR 13.3 V minimum) is fine for a 0-10 V output.
3. **Red and yellow LED library numbering.** JLCPCB's library calls pad 2 "K" for C2286 and C2287, and pad 1 "K" for green C12624. In all three the K pad is on the −x side of the canvas, so the cathode lands on board pad 1 in all 12 rows (measured). A number-matching check will flag D5, D9 and D6 as landing on the other net; your `out/jlc_library_landing.json` shows `ok: false` for D5 and D6 for this reason. I opened that file only after my own computation. No action.
4. **Green LEDs on 3.3 V through 1 k (D7, D60, D61, D62).** VF is 2.5-3.0 V at 5 mA (KENTO p3), so they get roughly 0.4-0.9 mA: lit but dim (calculated). Smallest fix if brightness matters: 470 Ω.
5. **U22 toe fillet is small at the short end.** It is +0.10 mm at UMW's shortest lead and +0.15 mm by JLCPCB's own library outline. This is KiCad's standard SOT-89-3 pattern; no action.
6. **Library oddities that turned out harmless.**
   - D11's library symbol has unnamed pins ("1", "2"); its drawn bar and the footprint's silkscreen bar are both at pad 1.
   - D3's library names its pins "−" (pad 1, cathode by the drawn bar) and "+".
   - The 1N4148W library package is titled SOD-123F; Semtech's flat-lead drawing (HE 3.55-3.85) fits the pads.

## Diodes and TVS

Pad 1 is the cathode on every board footprint, and the silkscreen bar lies beyond pad 1 (3.51 mm from center on D_SMA, 3.66 on D_SMB, 2.36 on D_SOD-123).

| Ref | Maker's statement (page) | Pad 1 net / pad 2 net | Cathode end on board | Library cathode pad lands on | Sense |
|---|---|---|---|---|---|
| D1 SS210 | "Color band denotes cathode end" (p1) | +24V / +24V_F | north | "K" on pad 1, miss 0.20 mm | Series reverse-polarity diode, correct |
| D2 SMBJ58A-13-F | Unidirectional (no C suffix, marking NG); "Cathode Band for Uni-Directional Device" (p1) | +24V / GND | south | "K" on pad 1, 0.21 | Clamp across the 24 V rail, correct |
| D3 B5819W | "The marking bar indicates the cathode" (p1) | VSYS / +5V | west | "−" on pad 1, 0.05 | 5 V feeds VSYS, correct |
| D10 SMAJ12A | Unidirectional (marking BE); "Cathode Band (for Uni-directional products only)" (p1, p2) | AOUT / GND_L | south | "C" on pad 1, 0.19 | Correct |
| D11 SMAJ15A | Same sheet, unidirectional (marking BM) | GATE_OUT / GND_L | south | pad 1, 0.19 | Correct |
| D51, D52, D53 1N4148W | Pin 1 = cathode, band at pin 1 (p1) | FA1, FA2, FA3 / 0V_F | west, west, east | "K" on pad 1, 0.08 | Antiparallel across LED plus opto LED, correct |
| D54 1N4148W | Same | FL4 / 0V_F | north | "K" on pad 1, 0.08 | Antiparallel across the opto LED, correct |
| D20-D23, D25 PSM712 | Pins 1 and 2 = lines, pin 3 = common; "For 7V, pin 3 is positive. For 12V, pins 1 and 2 are positive" (p1, p2) | 1 = x_N, 2 = x_P, 3 = GND_H | n/a | Pads 1, 2, 3 on 1, 2, 3 | Lines clamp at +12 V / −7 V against GND_H; pins 1 and 2 are interchangeable |

## LEDs

All three KENTO sheets (p2) say the same: terminal 1 is "+" (anode), terminal 2 is "−" (cathode). The top-side corner mark is at the cathode end, and the back-side triangle points to it. On the board, pad 1 is the cathode and the silkscreen bar is 1.485 mm beyond it.

| Ref | Color | CPL rotation | Cathode net (pad 1) | Anode net (pad 2) | Cathode end | Library K pad lands on |
|---|---|---|---|---|---|---|
| D4 | green | 0 | GND | LED_PWR | west | board pad 1 |
| D7 | green | 270 | GND_H | LED_HEAD | north | board pad 1 |
| D8 | green | 0 | GND_L | LED_LASER | west | board pad 1 |
| D41, D42 | green | 0 | FL1, FL2 | FA1, FA2 | west | board pad 1 |
| D43 | green | 180 | FL3 | FA3 | east | board pad 1 |
| D60 | green | 270 | GND | LED_P1 | north | board pad 1 |
| D61, D62 | green | 180 | GND | LED_P2, LED_PERMIT | east | board pad 1 |
| D5 | red | 270 | GND | LED_GATE | north | board pad 1 (library pad 2) |
| D9 | red | 0 | GND_L | LED_GATE_L | west | board pad 1 (library pad 2) |
| D6 | yellow | 0 | GND | LED_ARM | west | board pad 1 (library pad 2) |

Landing misses are 0.04 mm in every row.

## Transistor, regulators, reference

| Ref | Maker pins (page) | Board nets | Library names | Result |
|---|---|---|---|---|
| Q1 2N7002 | 1 gate, 2 source, 3 drain (p1) | NARM, GND_L, OPA_IN | G, S, D | Correct |
| U22 UMW 78L05 SOT-89 | 1 output, 2 GND and tab, 3 input (p1 picture; numbered TO-92 and block diagram; ordering p21) | +5V_L, GND_L, +12V_L | OUT, GND, IN | Correct; library pin-1 dot lands at board pad 1 |
| U30 AMS1117-3.3 SOT-223 | 1 ground/adjust, 2 VOUT, 3 VIN (p1) | GND_H, +3V3_H (tab too), +5V_H | GND, VOUT, VIN, tab VOUT | Correct |
| U25 REF3025 | 1 IN, 2 OUT, 3 GND (p1) | +5V_L, VREF_2V5, GND_L | IN, OUT, GND | Correct |

## Analog and interface ICs

| Ref | Maker pins (page) | Board nets | Result |
|---|---|---|---|
| U24 DAC8551 DGK | 1 VDD, 2 VREF, 3 VFB, 4 VOUT, 5 SYNC#, 6 SCLK, 7 DIN, 8 GND (p3) | +5V_L, VREF_2V5, DAC_OUT, DAC_OUT, L_CS, L_SCLK, L_MOSI, GND_L | Correct; VFB tied to VOUT as the sheet asks |
| U26 OPA197 D | 1, 5, 8 NC; 2 −IN; 3 +IN; 4 V−; 6 OUT; 7 V+ (p3, p4) | NC pins open; OPA_FB, OPA_IN, GND_L, OPA_OUT, +12V_L | Correct |
| U27 UCC27517 DBV | 1 VDD, 2 GND, 3 IN+, 4 IN−, 5 OUT (p4) | +12V_L, GND_L, GATE_L, NARM, GATE_DRV_L | Correct; OUT is high only with IN+ high and IN− low (Table 3) |
| U33-U36 SP3485 drivers | 1 RO, 2 RE#, 3 DE, 4 DI, 5 GND, 6 A non-inverting, 7 B inverting, 8 VCC (p4) | open, +3V3_H, +3V3_H, H_CLK / H_SYNC / H_X / H_Y, GND_H, x_P, x_N, +3V3_H | Correct; _P = A, so _P is high when DI is high |
| U38 SP3485 receiver | Same | H_STATUS, GND_H, GND_H, GND_H, GND_H, ST_P, ST_N, +3V3_H | Correct; R21 pulls A up and R22 pulls B down, so RO idles high |

## Logic

| Ref | Maker pins (page) | Board nets | Result |
|---|---|---|---|
| U10 74LVC1G123DC | 1 A#, 2 B, 3 CLR#, 4 GND, 5 Q, 6 CEXT, 7 REXT/CEXT, 8 VCC (p3, p4) | GND, XY_SYNC, WD_CLR, GND, SYNC_OK, WDS_C, WDS_RC, +3V3 | Correct |
| U12 | Same | GND, WD_HB, WD_CLR, GND, HB_OK, WDH_C, WDH_RC, +3V3 | Correct |
| U51 | Same | IN4, +3V3, WD_CLR, GND, P2_OK, HBP_C, HBP_RC, +3V3 | Correct; triggers on IN4 falling edges |
| U52 | Same | GND, GATE_DRV, GATE_DRV, GND, DWELL_WIN, DW_C, DW_RC, +3V3 | Consistent with the function table. B and CLR# rise together, which the table does not list as its own row; that is the circuit reviewer's call |
| U11, U13, U54 SN74LVC1G08 DBV | 1 A, 2 B, 3 GND, 4 Y, 5 VCC (p3) | SYNC_OK, HB_OK → ARM; GATE_REQ, ARM → GATE_DRV; GATE_DRV, NDWELL → FAULT_RAW | Correct |
| U50 SN74LVC1G02 DBV | Same order (p3) | IN1, IN2 → P1_OK | Correct |
| U53 SN74LVC3G14 DCU | 1 1A, 2 3Y, 3 2A, 4 GND, 5 2Y, 6 3A, 7 1Y, 8 VCC (p1) | DWELL_WIN → NDWELL (pin 7); BTN_RC → BTN (pin 5); FAULT_F → NFAULT (pin 2) | Correct |
| U55, U57 SN74LVC1G11 DBV-6 | 1 A, 2 GND, 3 B, 4 Y, 5 VCC, 6 C (p3) | P1_OK, P2_OK, NFAULT → PERMITS_OK; GATE_DRV, DWELL_WIN, PERMIT → GATE_FINAL | Correct |
| U56 SN74LVC1G175 DBV-6 | 1 CLK, 2 GND, 3 D, 4 Q, 5 VCC, 6 CLR# (p3) | BTN, GND, PERMITS_OK, PERMIT, +3V3, PERMITS_OK | Correct |

JLCPCB's library symbol names match the makers' names for every IC, and every library pad lands on the same-numbered board pad (misses up to 0.40 mm).

## Package against pads

Values are in mm, worst to best over the maker's tolerance range; positive means pad beyond lead. All pitches match (0.95, 0.65, 1.27, 0.5, 1.5, and 2.30 against 2.29).

| Package (maker drawing) | Refs | Toe | Heel | Side | Max height |
|---|---|---|---|---|---|
| SMA, MDD | D1, D10, D11 | +0.60 to +0.90 | +0.05 to +1.15 | +0.05 to +0.25 | 2.45 |
| SMB, Diodes Inc. | D2 | +0.61 to +0.90 | +0.08 to +1.14 | +0.05 to +0.17 | 2.50 |
| SOD-123, JSCJ | D3 | +0.18 to +0.33 | +0.13 to +0.48 | +0.28 to +0.38 | 1.25 |
| SOD-123 flat lead, Semtech | D51-D54 | +0.18 to +0.33 | +0.10 to +0.15 to body edge | +0.30 to +0.35 | 1.15 |
| 0603 LED, KENTO | 12 LEDs | +0.38 to +0.48 | about +0.04 (pad gap 0.70 = maker's suggested 0.70) | +0.075 | 0.60 |
| SOT-23, ProTek | D20-D23, D25 | +0.43 to +0.63 | +0.25 to +0.60 | +0.05 to +0.12 | 1.11 |
| SOT-23, JSCJ | Q1 | +0.40 to +0.55 | +0.43 to +0.78 | +0.05 to +0.15 | 1.15 |
| SOT-23 DBZ, TI | U25 | +0.36 to +0.63 | +0.25 to +0.92 | +0.05 to +0.15 | 1.12 |
| SOT-23-5 DBV, TI | U27, U11, U13, U54, U50 | +0.30 to +0.50 | +0.23 to +0.73 | +0.05 to +0.15 | 1.45 |
| SOT-23-6 DBV, TI | U55, U57, U56 | +0.30 to +0.50 | +0.23 to +0.73 | +0.05 to +0.18 | 1.45 |
| VSSOP-8 DGK, TI | U24 | +0.40 to +0.55 | +0.38 to +0.83 | +0.06 to +0.13 | 1.10 |
| SOIC-8 D, TI | U26 | +0.36 to +0.55 | +0.13 to +1.19 | +0.05 to +0.15 | 1.75 |
| NSOIC-8, MaxLinear | U33-U36, U38 | +0.35 to +0.55 | +0.13 to +1.20 | +0.05 to +0.15 | 1.75 |
| VSSOP8 SOT765-1, Nexperia | U10, U12, U51, U52 | +0.43 to +0.53 | +0.33 to +0.68 | +0.04 to +0.09 | 1.00 |
| VSSOP-8 DCU, TI | U53 | +0.43 to +0.53 | +0.38 to +0.63 | +0.05 to +0.09 | 0.90 |
| SOT-89, UMW | U22 | +0.10 to +0.55 | pad inner edge at body edge (0 to 0.15) | +0.16 to +0.29 | 1.60 |
| SOT-223, AMS | U30 | +0.51 to +0.80 | not bounded (maker gives only 0.31 minimum foot); pad starts 0.30 to 0.50 outside the body | +0.33 to +0.43 | 1.80 |

For U22, JLCPCB's own library outline placed with the CPL row puts the body center 0.10 mm from the board footprint's center, the outer leads inside pads 1 and 3, and the tab inside the board's tab pad with 0.25 mm to spare.

Pin 1 is at board pad 1 for every maker's top view. The SOT-23-6, SOIC-8 and VSSOP-8 parts could physically sit turned 180°; the landing computation says the CPL rows do not do that.

All fitted parts have a CPL row and a BOM line with the expected C number. The unfitted D24, U2 and U37 are in neither.

## Could not confirm

- **Feeder orientation.** Whether the physical reels at JLCPCB sit as the library footprints assume (LED and diode polarity in reality). Only JLCPCB's placement preview or the first board shows it. For that check: band or LED corner mark at the silkscreen-bar end, using the compass columns above.
- **Current REF3025 revision.** Four ti.com addresses returned 404; I read SBVS032F (2008) from LCSC.
- **Nexperia's own copy.** Its site answered 403 and I stopped; I read LCSC's copy of Rev. 8 (2023).
- **Makers' own sites for MDD, JSCJ, KENTO, UMW, Semtech Electronics and ProTek.** Not tried; I read LCSC's stored copies.
- **AMS1117 SOT-223 tab label.** The sheet prints "TAB IS OUTPUT" only beside the TO-252 view; the tab as output rests on JLCPCB's library naming it VOUT.
- **SOT-223 heel.** The maker gives only a minimum foot length.
- **Far-end polarity.** I confirmed _P = A (non-inverting) on the board, not what the scan head expects on each DB-25 pin.
- **Heights against any enclosure limit.** Not compared.
- **Unfitted D24, U2, U37.** Not checked against library data; their footprints equal their fitted siblings.

## Sources

Fetched 2026-12-26. "LCSC" means `https://datasheet.lcsc.com/datasheet/pdf/<hash>.pdf?productCode=<C number>`.

| Part | Document, revision | Pages | URL | sha256 |
|---|---|---|---|---|
| SS210 (MDD) | "SS22 THRU SS2200", Rev 2024A4 | 1, 3 | LCSC 78d8cef4ab1bd9d0cc29c4349be0cd89, C14996 | a456a883171824a32cec75ed39dae86d8a54b9a2c1774a4bc99262d3b05d3bae |
| SMBJ58A-13-F (Diodes Inc.) | DS19002 Rev. 20-2, May 2017 | 1, 3, 5 | https://www.diodes.com/assets/Datasheets/ds19002.pdf | 752945fa3acaf46947c4f9ffdca98027af4ffb4845c5250713f0b608a547d97f |
| B5819W (JSCJ) | "B5817W-5819W", D, Mar 2015 | 1, 3 | LCSC 4ac2c059be7c462694ab0715ce987a85, C8598 | 1a0fd53a8ed6c62591a3983fd4c29b607975d30ba96c9381679109461399d442 |
| SMAJ12A, SMAJ15A (MDD) | "SMAJ5.0(C)A THRU SMAJ440(C)A", Rev 2025A6 | 1, 2, 5 | LCSC 57d80c866df506764ddd60be335ccdff, C113957 | 2bd81a6a2db3710efef792b2457c4265e285519cb58796af13d365b7a3f34e49 |
| PSM712-LF-T7 (ProTek) | 05094.R8, 10/12 | 1, 2, 5 | LCSC c2ed56a8cad54293a14003751ad8d348, C32677 | a3a92d04a81e2da531b9b41e0cccef41b9e3797f970d1869f2db96148f4ab233 |
| 1N4148W (Semtech Electronics) | Rev 05, 20/09/2016 | 1, 3 | LCSC 8abd7fc00ebe41ffb03ad1383c10753b, C81598 | 54de8e4089bb8221cf6cf191ee3acc2bdb20c9933cf59e7b5de3ef4ee291ce3f |
| KT-0603G green (KENTO) | Rev A.0, 2022-06-06 | 2, 3, 5, 6 | LCSC 8d9a5978c65a41f9aa8608494a1f3063, C12624 | 8696d2d2ac15f5c24c96c93a303fdbd8a44032cad6112058cce384860d419c58 |
| KT-0603R red (KENTO) | Rev A.0, 2018-12-06 | 1-6 | LCSC 011ec3e8cb1e825f6961d29bc4db4c7a, C2286 | a3bac1cc9c59cb306ad03512945cce12c87bb54252abc223b796e1d20d41d4a1 |
| KT-0603Y yellow (KENTO) | Rev A.0, 2018-12-06 | 1-6 | LCSC ba7b73648918210433b88ee1f2fd7ebf, C2287 | 86f7efb743b271c3cc9d63a09ae3c2fd457c8ea8513dae81b350436317520574 |
| 2N7002 (JSCJ) | J, Sep 2016 | 1, 4 | LCSC a141b8bd86b14475955ac8c4d3eea0a8, C8545 | 7941fb423af7c6c6c8979063a7e8819bb19217ece275efcce18948950a41d9f6 |
| 78L05 (UMW) | "UMW 78Lxx", Jan. 2025 | 1, 2, 16, 17, 21 | LCSC abf0a8625cd1e343baabba40c4ec674c, C347258 | 5f9e6691534956010ac880489f1fc9dadf33e48e9b1a538354bfcb16c1c2f72e |
| AMS1117-3.3 (AMS) | "AMS1117", SOT-223 drawing 042292 | 1, 3, 4, 7 | http://www.advanced-monolithic.com/pdf/ds1117.pdf | 189a2651878a87d590b768eaa9b44217a3fdf460352ce6ecaff127221282a3f0 |
| REF3025AIDBZR (TI) | SBVS032F, Aug 2008 | 1, 2, 15 | LCSC 83cb04ab27884d1fa99fa603d62ed3e3, C11334 | ffa7c37e7b71c28290a091082bc2fac26bb979dea2c8daa849934bce9c7c0784 |
| DAC8551IADGKR (TI) | SLAS429E, June 2017 | 3, 28 | https://www.ti.com/lit/ds/symlink/dac8551.pdf | 56fcdb7afc6c24286050334ff328fd1b8778542770bf9587fbad36b9a9d2115b |
| OPA197IDR (TI) | SBOS737C, March 2018 | 3, 4, 50 | https://www.ti.com/lit/ds/symlink/opa197.pdf | 27653a7d5e965cbb2d23f7998919ebd774efd5cd3e126b8f0881469ae91166fd |
| UCC27517DBVR (TI) | SLUSAY4D, Dec 2014 | 4, 31, Table 3 | https://www.ti.com/lit/ds/symlink/ucc27517.pdf | 6b7b8c088746010dfbce36367a03de3e971a91bd6fb705adad0c6258d44bf90c |
| SP3485EN-L/TR (MaxLinear) | Rev. 2.0.2 | 4, 8 | https://www.maxlinear.com/ds/sp3485.pdf | e3f71227b89ae4ba0a925dec9138f2ea2746c5651ec593b52bce275cb67dbc70 |
| 74LVC1G123DC (Nexperia) | Rev. 8, 14 August 2023 | 3, 4, 18 | LCSC caeb75ee05f2aab34d56b6ad408f22ca, C77273 | af0d5c70498aaec172b8cfaeab97dddb92fcbcd2a89f774bd2a4c5dea25bdff0 |
| SN74LVC1G08DBVR (TI) | SCES217AA, Aug 2026 | 3, 40 | https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf | 6539a3fc8feea1ec0f10650dc658297ad126251e2533f58abb8663956767fa36 |
| SN74LVC1G02DBVT (TI) | SCES213Y, Aug 2026 | 3, 26 | https://www.ti.com/lit/ds/symlink/sn74lvc1g02.pdf | 38895735614b7fee3e6ccee1c02026dc1256ff83da5375cdcc4022ad84460d0f |
| SN74LVC3G14DCUR (TI) | SCES367J, Nov 2013 | 1, 15 | https://www.ti.com/lit/ds/symlink/sn74lvc3g14.pdf | 8c5b91c144dfac265cd941f39fbaa38dce0e6ce489da10e4105abff99075ede5 |
| SN74LVC1G11DBVR (TI) | SCES487J, Nov 2026 | 3, 34 | https://www.ti.com/lit/ds/symlink/sn74lvc1g11.pdf | 05464c6cc1df6867150f87b4ce274f41f34e1f7135fc81174f5b9cef70e3d561 |
| SN74LVC1G175DBVR (TI) | SCES560H, Nov 2026 | 3, 25 | https://www.ti.com/lit/ds/symlink/sn74lvc1g175.pdf | 460020f64fba5c3e69221476e8293d8ad0f279dea8e220e34ed6b1cdf5951877 |

The Diodes Inc. and AMS files are byte-identical to LCSC's copies for C135085 and C6186.

## Files

I ran no git commands and wrote in the repo only under this folder:

- `jlc_pins_vs_board.py`
- `package_vs_pads.py`
- `pins_vs_nets.py`
- `polarity_table.py`
- `results.json`

Data sheets are in `/tmp/r6/rest/ds/` and are not copied into the repo.
