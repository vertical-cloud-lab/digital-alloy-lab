# FT-1 scan controller rev A1: source facts for the installed-machine review

Collected 2026-12-25 by web research only (no bench work). Each bullet gives the value, its
conditions, a label and the source. Labels: **data sheet** (maker's document), **standard**,
**application note**, **forum/other**. "Not found" means no source was found in the time
available; nothing here is filled in from memory. Values marked *(read from plot)* were read
off a typical-characteristics curve and are approximate. Lines marked *Inference* are
arithmetic on the sourced numbers, not sourced facts.

Each section lists its sources once as keys (A, B, ...); bullets cite the key and the page or
table.

## Read first: where the board's BOM differs from the review brief

From `review/2026-12-23/bom/bom_verdicts.csv` in this repo and the LCSC product API
(`https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=<C number>`, read 2026-12-25):

- **C1** (C45162, RVT2A330M1010) is made by **Honor Elec** (HONORCAP), series RVT.
- **PS1** (C512048) is an **RLT** B0505S-1WR3 and **PS2** (C7465188) is an **EVISUN**
  B0512S-1WR3. Neither is a Mornsun part. The three data sheets differ (section 8).
- **U41 to U44** are **EL357N(A)(TA)-VG** (C359074): CTR rank A, not the unranked EL357N.
- Only the **74LVC1G123** (C77273) is Nexperia. The 1G08, 1G11, 1G175 and 1G02 on the BOM are
  **TI SN74LVC1Gxx** parts, so the TI data sheets apply (section 9).
- LCSC's data-sheet link for **6N137S(TA)** (C16496) is Everlight's combined 6N137 / EL2601 /
  EL2611 sheet (section 1).

Sites that blocked the runner: assets.nexperia.com (access denied), docs.broadcom.com (served
HTML), ipgphotonics.com (served a contact page), analog.com (timed out), manualshive.com (bot
wall), hammfg.com part pages (403; the drawing PDF loaded), e2e.ti.com, and
Wikipedia's IP-code and NEMA pages. Substitutes are named where used.

---

## A. Parts on the board

### 1. Everlight 6N137S(TA), with EL2601/EL2611, Vishay and Avago/Broadcom for comparison

Sources:
A = Everlight "6N137 EL26XX series", DPC-0000120 Rev. 8 (release date July 20, 2018), https://www.everlighteurope.com/custom/files/datasheets/DPC-0000120.pdf
B = Vishay "6N137, VO2601, VO2611, VO2630, VO2631, VO4661", doc 84732 Rev. 2.2 (15-Mar-2023), https://www.vishay.com/docs/84732/6n137.pdf
C = Avago "6N137, HCPL-26xx/06xx/4661, HCNW137/26x1", AV02-0940EN (16 April 2013), Farnell-hosted copy, https://www.farnell.com/datasheets/1790941.pdf (docs.broadcom.com blocked the runner)
D = onsemi data sheet HCPL2631/D, Rev. 4 (August 2024), covering 6N137, HCPL2601, HCPL2611, HCPL2630 and HCPL2631, https://www.onsemi.com/pdf/datasheet/hcpl2631-d.pdf

- **CM_H and CM_L of the plain Everlight 6N137: no value is given.** The table row for 6N137
  shows dashes for min, typ and max; test condition V_CM = 10 Vp-p, I_F = 0 mA (high) or
  7.5 mA (low), R_L = 350 Ω, 25 °C. Data sheet, A p. 4.
- Everlight EL2601: CM_H and CM_L 5,000 V/µs min at V_CM = 50 Vp-p. EL2611: 10,000 V/µs min at
  V_CM = 400 Vp-p (Fig. 14 circuit), and 20,000 V/µs min with the "recommended drive circuit"
  of Fig. 15. No typical values are given. Data sheet, A p. 4 (test circuits in Figs. 14 and 15). The
  "10 kV/µs min" on page 1 is stated for the EL2611 only. Data sheet, A p. 1.
- **Sources disagree on the plain 6N137.** LCSC's parametric listing (copied into the BOM)
  says "5 kV/µs CMTI"; Everlight's sheet gives that figure only for the EL2601. Forum/other
  (LCSC listing) versus data sheet (A p. 4).
- Everlight's definition: CM_H (CM_L) is the largest common-mode slew rate for which the
  output stays above 2.0 V (below 0.8 V). Data sheet, A p. 8 notes 11 and 12.
- Input threshold current I_FT: typ 2.5 mA, **max 5 mA** (V_CC 5.5 V, V_O 0.6 V, V_E 2.0 V,
  I_OL 13 mA; −40 to 85 °C). Data sheet, A p. 3.
- Recommended I_F: **not given by Everlight** (the sheet has no recommended-operating table).
  Its switching figures are specified at I_F = 7.5 mA. Data sheet, A p. 4.
- Propagation delays at I_F 7.5 mA, V_CC 5 V, C_L 15 pF, R_L 350 Ω, 25 °C: typ 35 and 40 ns,
  **max 75 ns** each; pulse-width distortion typ 5, max 35 ns; output rise 40 ns typ, fall
  10 ns typ. The sheet's t_PHL/t_PLH names in the table do not match its own notes 5 and 6;
  both limits are 75 ns. Data sheet, A p. 4 and p. 8.
- Operating temperature −40 to +85 °C; storage −55 to +125 °C; I_F abs max 50 mA; V_CC and
  V_O abs max 7.0 V. Data sheet, A p. 2.
- Isolation 5000 Vrms for 1 minute (40 to 60 % RH, pins 1-4 shorted, 5-8 shorted). Data
  sheet, A p. 2.
- A 0.1 µF (or larger) bypass capacitor must sit between pins 8 and 5, as close as possible.
  Data sheet, A p. 1 and p. 8 note 3. The enable pin has an internal pull-up. A p. 8 note 4.
- LED degradation or guard-band guidance: **not found in the Everlight sheet.**
- Vishay 6N137: |CM_H| and |CM_L| **1000 V/µs min**, no typ, at |V_CM| = 10 V. VO2601:
  5000 min, 10,000 typ at 50 V. VO2611: 15,000 min, 25,000 typ at 1 kV. All at V_CC 5 V,
  R_L 350 Ω, 25 °C. Data sheet, B p. 6.
- Vishay recommended conditions: I_FH 5 to 15 mA, I_FL 0 to 250 µA, T_amb −40 to +100 °C,
  pull-up 330 Ω to 4 kΩ. Threshold I_TH typ 2.4, max 5 mA. Delays typ 48/50 ns, max 75 ns at
  25 °C (100 ns over temperature). Isolation 5300 Vrms. Data sheet, B pp. 3-5 and 7.
- Avago 6N137: |CM_H| and |CM_L| **1,000 V/µs min, 10,000 typ** at |V_CM| = 10 V.
  HCPL-2630, HCPL-0600 and HCNW137: 5,000 min, 10,000 typ at 1 kV. HCPL-2601: 10,000 min,
  15,000 typ at 1 kV. HCPL-2611: 15,000 min, 25,000 typ at 1 kV. All at V_CC 5 V, R_L 350 Ω,
  25 °C. Data sheet, C p. 12 (table checked on the page image). Page 1 adds that 15 kV/µs
  at 1 kV needs Avago's application circuit (selection guide note 2).
- onsemi, at |V_CM| = 50 V: 6N137 and HCPL2630 **typ 10,000 V/µs with no minimum**;
  HCPL2601 and HCPL2631 5,000 min, 10,000 typ. HCPL2611 at |V_CM| = 400 V: 10,000 min,
  15,000 typ. Threshold current I_FT typ 3, max 5 mA. Data sheet, D switching and
  transfer tables.
- Avago guard band: recommended I_FH 5 to 15 mA; "the initial switching threshold is 5 mA or
  less", and 6.3 to 10 mA is recommended "to permit at least a 20% LED degradation
  guardband". Data sheet, C recommended operating conditions and its note.
- Summary of the comparison: Everlight gives no CMTI number at all for the plain 6N137 and
  onsemi gives only a typical; Vishay and Avago guarantee 1 kV/µs, and only for a 10 V
  step; the 2601 and 2611 grades are the ones guaranteed at 5 to 15 kV/µs with larger steps.

#### Added by the review's lead: a rated part with the same footprint

Source: Lite-On "Photocoupler Product Data Sheet, 6N137-L series", Spec No. DS70-2008-0035, Revision D
(effective 2017-10-17), as LCSC serves it for C92651,
https://datasheet.lcsc.com/datasheet/pdf/f541986eeb246b02868979a29d3adc38.pdf (read with pdftotext,
2026-12-25). Stock from LCSC's product record for C92651, read the same day.

- Part: **6N137S-TA1-L** (surface-mount lead form, tape and reel), LCSC C92651, 98,200 in stock.
- **|CM_H| and |CM_L|: 10 kV/µs minimum, 15 kV/µs typical**, at V_CM = 1000 V, R_L = 350 Ω, 25 °C, for
  V_CC = 3.3 V and for 5 V; I_F = 0 mA for the high state and 10 mA for the low state. Data sheet,
  switching table.
- Supply 2.7 to 5.5 V (absolute maximum 7 V); −40 to +85 °C. Data sheet.
- Input threshold current 5 mA maximum (1.35 to 1.5 mA typical); recommended I_FH 5 to 15 mA.
- t_PLH 90 ns maximum, t_PHL 75 ns maximum over temperature (R_L = 350 Ω, C_L = 15 pF).
- Same 8-pin pinout with enable and open-collector output; a 0.1 µF bypass between pins 8 and 5 is
  required, as for the Everlight part.
- Everlight EL2611S(TA)-V (C6612676) and EL2611S1(TA)-V (C6190234): **stock 0** at LCSC on
  2026-12-25. Vishay VO2611-X007T (C559568): 40 in stock, 15 kV/µs.
- *Not checked:* whether JLCPCB's assembly parts library lists C92651, and the part's behavior with a
  1 kΩ pull-up (every sheet tests at 350 Ω).

### 2. Everlight EL357N (board part: EL357N(A)(TA)-VG, C359074)

Sources:
A = Everlight "EL357N-G series", DPC-0000014 Rev. 10 (Sept 2026), https://www.everlighteurope.com/custom/files/datasheets/DPC-0000014.pdf
B = Broadcom white paper "AlGaAs LED Lifetime Performance in Automotive Optocouplers" (WP100), https://docs.broadcom.com/doc/AlGaAs-LED-Lifetime-Performance
C = Renesas application note R08AN0015EJ0100 "Lifetime of Optocoupler/Photocoupler", https://www.renesas.com/en/document/apn/lifetime-optocouplerphotocoupler
D = Vishay "Manufacturing and Reliability", doc 83718, https://www.vishay.com/docs/83718/manufacturing.pdf
E = Würth Elektronik application note ANO006 (optocoupler CTR degradation), https://www.we-online.com/components/media/o303314v410%20ANO006b%20EN.pdf

- CTR at I_F = 5 mA, V_CE = 5 V, 25 °C: unranked EL357N 50 to 600 %; **rank A 80 to 160 %**;
  B 130 to 260 %; C 200 to 400 %; D 300 to 600 %; E 100 to 200 %; F 150 to 300 %. Data sheet,
  A p. 3; part-number scheme on p. 6. The board's part is rank A, so its CTR minimum is 80 %.
- Operating temperature −55 to +110 °C; isolation 3750 Vrms; V_CEO 80 V; I_F abs max 50 mA.
  Data sheet, A p. 2. Fig. 10 derates I_F from 50 mA at about 25 °C to about 8 mA at 110 °C
  *(read from plot)*; Fig. 11, with the same title, starts from 60 mA instead, which
  disagrees with the 50 mA rating. Data sheet, A p. 5.
- Rise and fall time: max 18 µs each at V_CE 2 V, I_C 2 mA, **R_L 100 Ω** (not at 10 kΩ).
  V_CE(sat) typ 0.1, max 0.2 V at I_F 20 mA, I_C 1 mA. Data sheet, A p. 3.
- Switching time against load resistance (typical, I_F 16 mA, V_CC 5 V, 25 °C), *read from
  a log-log plot, so good to about ±30 %*: at **R_L = 10 kΩ, t_off about 60 µs (50 to
  100 µs), storage time about 20 µs, t_on about 1 µs**; at 1 kΩ t_off is about 20 to 25 µs;
  at 100 kΩ about 300 to 350 µs. Data sheet, A p. 5 Fig. 8. The board's LED current is
  lower than 16 mA, so its times will differ.
- V_CE(sat) against temperature (typical, I_F 5 mA, I_C 1 mA), *read from plot*: about
  0.06 V at −40 °C, 0.08 V at 0 °C, 0.14 V at 100 °C. Data sheet, A p. 5 Fig. 9.
- CTR against temperature (typical, collector current at V_CE 5 V normalized to 25 °C,
  I_F 5 mA), *read from plot*: about flat from −40 to +40 °C, about 0.7 of the 25 °C value
  at 85 °C and about 0.6 at 110 °C. The I_F 1 mA curve loses more, to roughly half by
  110 °C. Data sheet, A p. 4 Fig. 4.
- CTR against I_F (typical, 25 °C, normalized to I_F 5 mA at V_CE 5 V), *read from plot*:
  at V_CE 5 V about 0.3 at 0.5 mA, 0.5 at 1 mA, 0.85 at 3.4 mA, and a peak of about 1.3
  near 15 to 20 mA (1.5 at V_CE 10 V). **At V_CE 0.4 V (output saturated) the curve peaks
  at only about 0.75 near 3 to 5 mA** and falls to about 0.55 at 10 mA and 0.25 at 50 mA.
  Data sheet, A p. 4 Fig. 3. The sheet states its curves are typical, not guaranteed (p. 5).
- LED aging, Broadcom: stress test at 125 °C, I_F 20 mA; acceleration factor from the Black
  model, AF = (J_stress/J_use)² × exp[(E_a/k)(1/T_use − 1/T_stress)], E_a = 0.43 eV. Worked
  example: CTR 98.8 % after 2000 h of stress; for 5 mA average at 85 °C AF = 64.9, so
  2000 h maps to about 129,800 h (about 15 years). For its "Type 4" AlGaAs LED at 10 mA,
  50 % duty, 85 °C the CTR drops no more than 10 % in 30 field years. Application note, B
  pp. 1-3. This is Broadcom's LED, not Everlight's.
- Renesas: CTR loss depends mainly on I_F and ambient temperature; estimated life scales
  inversely with duty. For logic-output couplers the aging shows as a rise in threshold
  current, and the allowed rise at end of life is (design I_F − initial I_FHL)/initial I_FHL.
  Application note, C pp. 2-5. No percent-per-1000-h figure is given.
- Vishay: if other factors stay constant, the main cause of CTR degradation is degradation of
  the input LED. Application note, D p. 1. No numbers.
- Würth: stress test of 1000 h at 110 °C and 30 mA LED current. With the Black model, use
  at 5 mA, 100 % duty and 80 °C ambient gives an acceleration factor of 218, so 1000 h of
  stress stands for about 25 years; over that time the average CTR loss of Würth's parts is
  no more than 5 %. The note also plots the average minus 2σ. Application note, E (body
  text and Figs. 2 and 4).
- An Everlight note on LED aging: **not found.**

### 3. Chipanalog CA-IS3740HW, CA-IS3741LW, CA-IS3722HS

Sources:
A = Chipanalog CA-IS3740/41/42 data sheet (Chinese, Version 1.05, 2023/09/13), LCSC copy, https://datasheet.lcsc.com/datasheet/pdf/a47611d83f8b8be5a0525e8630cfd482.pdf?productCode=C428891
B = Chipanalog CA-IS371x/CA-IS372x data sheet (Chinese), LCSC copy, https://datasheet.lcsc.com/datasheet/pdf/7a41728767d8cfd8a0e142f700d570d7.pdf?productCode=C428879

- CA-IS374x CMTI: **100 kV/µs min, 150 kV/µs typ**, V_I = V_DD or 0 V, V_CM = 1200 V, at 5 V,
  3.3 V and 2.5 V supplies, −40 to 125 °C. Data sheet, A sections 7.8.1 to 7.8.3.
- CA-IS374x ESD: HBM ±6000 V, CDM ±2000 V, all pins. Data sheet, A "ESD ratings".
- CA-IS374x in the wide-body SOIC16 (W, both board parts): V_ISO 5000 Vrms (60 s), V_IOTM
  7070 Vpk, V_IOSM 7070 Vpk, V_IORM 1414 Vpk, V_IOWM 1000 Vrms (1414 VDC), creepage 8 mm,
  CTI > 600 V. Data sheet, A isolation table.
- CA-IS374x ambient −40 to 125 °C; V_IH 2.0 V min, V_IL 0.8 V max; input leakage ±20 µA max.
  Data sheet, A recommended conditions and electrical tables.
- Default output: CA-IS374x**H** goes high and CA-IS374x**L** goes low when the input is open
  or the input-side supply is off. So CA-IS3740HW defaults high and CA-IS3741LW defaults low.
  Data sheet, A ordering table and truth table.
- CA-IS372x CMTI: **75 kV/µs min, 100 kV/µs typ**, V_CM = 1200 V. Data sheet, B switching tables.
- CA-IS372x ESD: HBM ±4000 V, CDM ±1000 V. Data sheet, B ESD table.
- CA-IS3722HS (narrow SOIC8, "S"): **V_ISO 3750 Vrms**, V_IOTM 5300 Vpk, V_IOSM 5000 Vpk,
  V_IORM 637 Vpk, V_IOWM 450 Vrms; ambient −40 to 125 °C, junction 150 °C max; default high.
  Data sheet, B ordering table and isolation table.

### 4. MaxLinear SP3485EN

Source: A = MaxLinear SP3485 data sheet, Rev. 2.0.2, https://www.maxlinear.com/ds/sp3485.pdf

- ESD rating: **HBM ±2 kV**. No IEC 61000-4-2 rating is given. Data sheet, A p. 2.
- Common-mode input range −7 V to +12 V; receiver threshold ±0.2 V over that range; receiver
  input resistance 12 kΩ min. Data sheet, A p. 3.
- Driver short-circuit current ±250 mA max for −7 V ≤ V_O ≤ +12 V; the text says the limit
  lets the driver survive an indefinite short over that range "without catastrophic damage".
  Data sheet, A pp. 2, 7.
- Absolute maximum: V_CC 6.0 V; driver outputs and receiver inputs ±15 V. Data sheet, A p. 2.
- Thermal shutdown: **not found.** The data sheet text does not mention one.
- Operating temperature −40 to +85 °C (ordering information); θ_JA 128.4 °C/W (8-pin
  NSOIC). Data sheet, A p. 2 and the ordering table.
- Receiver fail-safe on open inputs is described. Data sheet, A p. 7.

### 5. ProTek PSM712 (C32677)

Source: A = ProTek Devices PSM712, 05094.R8 10/12, LCSC copy, https://datasheet.lcsc.com/datasheet/pdf/c2ed56a8cad54293a14003751ad8d348.pdf?productCode=C32677

- "Compatible with" IEC 61000-4-2 at 15 kV air, 8 kV contact; IEC 61000-4-4 at 40 A, 5/50 ns;
  IEC 61000-4-5 at 24 A, 8/20 µs (level 2 line-ground, level 3 line-line). Data sheet, A p. 1.
- 600 W peak pulse power per line at 8/20 µs; −55 to 150 °C. Data sheet, A p. 2.
- 7 V direction (pin 3 positive): stand-off 7.0 V, breakdown 7.5 V min at 1 mA, clamp 11.0 V
  max at 1 A, 17 V at 34 A (8/20 µs), leakage 20 µA max. Data sheet, A p. 2.
- 12 V direction (pins 1, 2 positive): stand-off 12.0 V, breakdown 13.3 V min, clamp 19.0 V
  max at 1 A, 30 V at 30 A (8/20 µs), leakage 1 µA max. Data sheet, A p. 2. (30 V × 30 A is
  900 W, more than the 600 W headline: the sheet is inconsistent with itself here.)
- Capacitance 75 pF typ per line at 0 V, 1 MHz. Data sheet, A p. 2.

### 6. SMBJ58A, SMAJ12A, SMAJ15A

Sources:
A = Diodes Inc. SMBJ5.0(C)A – SMBJ200A, DS19002 Rev. 20-2 (May 2017), LCSC copy, https://datasheet.lcsc.com/datasheet/pdf/a98dcba2e58a9f9a1a005c1c0c468785.pdf?productCode=C135085
B = MDD SMAJ series, Rev. 2025A6, LCSC copy, https://datasheet.lcsc.com/datasheet/pdf/57d80c866df506764ddd60be335ccdff.pdf?productCode=C113957
C = this repo, `review/2026-12-23/bom/bom_verdicts.csv` (net voltages)

- SMBJ58A (D2, on +24 V): V_RWM 58 V; V_BR 64.4 V min, 74.6 V max at 1 mA; leakage 5 µA;
  **V_C 93.6 V at I_PP 6.4 A**; 600 W peak, 10/1000 µs waveform. Data sheet, A pp. 1, 3. Net:
  24 V nominal, 30 V maximum (C), so the stand-off margin is 28 V.
- SMAJ12A (D10, on AOUT): V_RWM 12 V; V_BR 13.3 to 14.7 V at 1 mA; **V_C 19.9 V at I_PP
  20.1 A**; leakage 1 µA; 400 W at 10/1000 µs. Data sheet, B pp. 1-2. Net: 0 to 10.03 V (C).
- SMAJ15A (D11, on GATE_OUT): V_RWM 15 V; V_BR 16.7 to 18.5 V; **V_C 24.4 V at I_PP 16.4 A**;
  leakage 1 µA. Data sheet, B p. 2. Net: 12.3 to 13.5 V (C), so 1.5 V of stand-off margin at
  light load.
- MDD claims IEC 61000-4-2 30 kV air and contact for the SMAJ series. Data sheet, B p. 1.

### 7. TI UCC27517

Sources:
A = TI UCC27516/UCC27517 data sheet, SLUSAY4D (rev. Dec 2014), https://www.ti.com/lit/ds/symlink/ucc27517.pdf
B = TI E2E threads, https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/487098/ucc27517-input-minimum-pulse-width and https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/639820/ucc27517-regarding-pulse-width-restriction (read through a search summary only; the pages blocked the runner)

- Input thresholds (IN+ and IN−, independent of V_DD): V_IN_H typ 2.2 V, **max 2.4 V**;
  V_IN_L **min 1.0 V**, typ 1.2 V; hysteresis typ 1.0 V. V_DD 12 V, −40 to 140 °C. Data
  sheet, A p. 6.
- Internal resistors: **IN+ has a 230 kΩ pull-down to GND; IN− has a 200 kΩ pull-up to V_DD.**
  Data sheet, A p. 13 Fig. 20 (read from the block diagram).
- Floating inputs: the output is held low whenever either input floats. Truth table: OUT is
  high only for IN+ high and IN− low. Data sheet, A pp. 12, 14, 16 (Table 3).
- UVLO: start threshold typ 4.20 V (3.91 to 4.5 V at 25 °C; 3.70 to 4.65 V over temperature);
  stop typ 3.9 V (3.45 to 4.35 V); hysteresis typ 0.3 V. Output is held low in UVLO. Data
  sheet, A pp. 6, 13.
- Propagation delay IN+ to OUT at V_DD 12 V, 1.8 nF: 4 min, **13 typ, 23 ns max**; IN− to OUT
  the same; fall time 7 typ, 11 ns max. Data sheet, A p. 7.
- Peak output current ±4 A (C_LOAD 0.22 µF, 1 kHz); continuous 0.3 A; pulsed 4 A (0.5 µs).
  Data sheet, A pp. 5, 6.
- Absolute maximum: V_DD −0.3 to 20 V; **OUT −0.3 to V_DD + 0.3 V DC, and −2 V to
  V_DD + 0.3 V for repetitive pulses under 200 ns**; IN+ and IN− −0.3 to 20 V, not limited by
  V_DD; T_J 150 °C. Recommended V_DD 4.5 to 18 V; inputs 0 to 18 V. Data sheet, A p. 5.
- ESD: HBM ±4000 V, CDM ±1000 V. R_θJA 217.6 °C/W (SOT-23). Data sheet, A p. 5.
- Minimum input pulse width that passes: **not in the data sheet.** Two TI E2E threads are
  reported to say that the part has no such parameter and that the response is bounded by
  the propagation delay (23 to 30 ns max). Forum/other, B (search summary only). No
  measured value was found.

### 8. TI LM5164; B0505S-1WR3 and B0512S-1WR3 (Mornsun, RLT, EVISUN)

Sources:
A = TI LM5164 data sheet, SNVSAU4D (rev. Feb 2026), https://www.ti.com/lit/ds/symlink/lm5164.pdf
B = Mornsun B_S-1WR3 series, 2026.09.07-A/7, https://www.mornsun-power.com/public/uploads/pdf/B_S-1WR3.pdf
C = RLT B-S-1WR3 series (Chinese, "A1" edition), LCSC copy for C512048, https://datasheet.lcsc.com/datasheet/pdf/2aabaa2065130a0ea17c22b8bc16f04b.pdf?productCode=C512048
D = EVISUN B_S-1WR3 series (Chinese, V1.0), LCSC copy for C7465188, https://datasheet.lcsc.com/datasheet/pdf/c319f7eb60cbe36257d5851eb6174fa0.pdf?productCode=C7465188

- LM5164 absolute maximum: **V_IN to GND −0.3 to 100 V; EN to GND −0.3 to 100 V.** Data
  sheet, A section 5.1 (p. 4).
- LM5164 thermal shutdown 175 °C typ (T_J rising), hysteresis 10 °C. Enable threshold 1.5 V
  rising, 1.4 V falling. ESD HBM ±2000 V, CDM ±500 V. Data sheet, A sections 5.2 and 5.5.
- Mornsun: isolation capacitance **20 pF typ** (100 kHz, 0.1 V); isolation 1500 VDC for 1 min
  (3000 VDC for 1 s on 5 V-input types); insulation resistance 1000 MΩ min. Data sheet, B p. 3.
- Mornsun: operating −40 to +105 °C, **derating above 85 °C** for 5 V-input types; the curve
  is flat at 100 % to 85 °C and falls to about 80 % at 105 °C *(read from plot)*. Case
  temperature rise 25 °C typ at 25 °C ambient. Data sheet, B p. 3 and p. 4 Fig. 2.
- Mornsun: MTBF 3500 k hours min (MIL-HDBK-217F at 25 °C); short-circuit protection
  continuous, self-recovering; switching frequency 270 kHz typ (5 V input, full load). Data
  sheet, B pp. 2-3.
- Mornsun: maximum capacitive load 2400 µF (B0505S), 560 µF (B0512S); output current range
  200/20 mA and 84/9 mA, that is a **10 % minimum load**; note 2 says performance is not
  guaranteed outside the load range. Ripple and noise 30 typ, 75 mVp-p max (20 MHz). EMC:
  CISPR 32 class B with the recommended circuit; ESD ±8 kV air, ±6 kV contact, criterion B.
  Data sheet, B pp. 1-3, 6.
- **RLT (the PS1 actually fitted):** isolation 1000 VDC for 1 min; insulation resistance
  1000 MΩ; MTBF "≥ 2 million hours" with no method stated; operating −40 to +85 °C (the
  feature list says −45 °C); switching frequency 100 kHz; case rise 15 °C typ, 25 °C max;
  sustained output short-circuit protection with self-recovery; no-load power about 10 %
  of rating; load regulation ±10 % typ, ±15 % max (10 to 100 % load); ripple 75 typ,
  100 mVp-p max; B0505S current 20 to 200 mA. Its table also swaps the 12 V and 15 V rows.
  Data sheet, C pp. 1-2.
- RLT application notes: avoid running below 10 % load (fit a dummy load of 5 to 10 % of
  rated power); the output has **no overload protection** in normal use, and RLT suggests
  a self-resetting fuse at the input; the output capacitor must not be too large or the
  module may over-current or fail to start, and the capacitive-load table gives **10 µF**
  for a 3.3 V or 5 V output and 4.7 µF at a 3.3 V or 5 V input; tantalum capacitors can
  damage the module. Data sheet, C p. 3. (The no-overload-protection note sits oddly with
  the short-circuit claim on p. 1; the sheet does not reconcile them.)
- RLT **isolation capacitance: not stated.** A temperature-derating figure is printed
  (100 % up to a knee, then a steep fall to zero), but its temperature axis carries no
  numbers in the copy read, so the knee temperature is **not found**. Data sheet, C p. 2.
- **EVISUN (the PS2 actually fitted):** isolation 1500 VDC for 1 min, 3000 VDC for 1 s;
  isolation capacitance 20 pF typ; MTBF 3500 k hours min (MIL-HDBK-217F, 25 °C); operating
  −40 to +105 °C with derating above 85 °C; B0512S 84/8.4 mA, maximum capacitive load 560 µF;
  no-load power about 10 % of rating, with a dummy load of 5 to 10 % of rated power advised
  below 10 % load; switching frequency 200 to 340 kHz; hot-plugging not supported; ESD
  ±8 kV air, ±4 kV contact, criterion B. Data sheet, D pp. 1-3 and 5.

### 9. 74LVC1G123 (Nexperia) and SN74LVC1G08/11/175/02 (TI)

Sources:
A = Nexperia 74LVC1G123 Rev. 8 (14 Aug 2023), LCSC copy, https://datasheet.lcsc.com/datasheet/pdf/caeb75ee05f2aab34d56b6ad408f22ca.pdf?productCode=C77273
B = TI SN74LVC1G08, SCES217AA, https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf
C = TI SN74LVC1G11, SCES487J, https://www.ti.com/lit/ds/symlink/sn74lvc1g11.pdf
D = TI SN74LVC1G175, SCES560H, https://www.ti.com/lit/ds/symlink/sn74lvc1g175.pdf
E = TI SN74LVC1G02, SCES213Y, https://www.ti.com/lit/ds/symlink/sn74lvc1g02.pdf

- 74LVC1G123 input transition rate Δt/ΔV: **1 ms/V max** for V_CC 1.65 to 5.5 V; its A, B
  and CLR inputs are Schmitt triggers, described as tolerant of slow input edges. Data
  sheet, A p. 1 and Table 6.
- 74LVC1G123 thresholds at V_CC 3.0 to 3.6 V (−40 to 85 °C): V_T+ 1.20 min, 1.58 typ,
  1.90 V max; V_T− 1.08 min, 1.40 typ, 1.70 V max; hysteresis 40 mV min, 183 mV typ,
  319 mV max. Data sheet, A Table 8.
- 74LVC1G123 ESD: HBM exceeds 2000 V (JS-001 class 2), CDM exceeds 1000 V (JS-002 class C3).
  Input leakage ±2 µA max (−40 to 85 °C), ±10 µA max (to 125 °C), V_I = 5.5 V or GND.
  Ambient −40 to +125 °C; inputs tolerate 5.5 V. Data sheet, A p. 1 and Tables 6, 7.
- TI 1G08, 1G11, 1G175, 1G02: input transition rate Δt/Δv **10 ns/V max at V_CC 3.3 ± 0.3 V**
  (20 ns/V at 1.8 and 2.5 V; 5 ns/V at 5 V). These are not Schmitt inputs. Data sheets, B-E
  recommended operating conditions.
- TI V_IH 2 V min and V_IL 0.8 V max at V_CC 3 to 3.6 V. Data sheets, B-E recommended
  operating conditions.
- TI ESD: HBM 2000 V, CDM 1000 V. Input leakage ±5 µA max (1G08, 1G11, 1G02) and ±1 µA
  (1G175) at V_I 5.5 V or GND. Data sheets, B-E ESD ratings and electrical characteristics.
- Nexperia's own 74LVC1G08/11/175/02 sheets: **not read** (assets.nexperia.com denied access);
  the BOM does not use them.

### 10. Electrolytic capacitor C1 (C45162, RVT2A330M1010)

Source: A = Honor Elec (HONORCAP) "RVT chip type aluminum electrolytic capacitors", LCSC copy (scanned, read as images), https://datasheet.lcsc.com/datasheet/pdf/4ec4cfc2b89f173d2532ed891957b1a7.pdf?productCode=C45162

- Maker Honor Elec, series RVT, −55 to +105 °C. Data sheet, A p. 1.
- Rated life: **2000 h at 105 °C** with rated voltage and maximum ripple current applied. End
  of life: capacitance change within ±30 % of initial, dissipation factor not more than 200 %
  of the specified value, leakage within specification. Data sheet, A p. 1.
- Shelf life: 1000 h at 105 °C without voltage. Data sheet, A p. 1.
- Ripple current of 33 µF, 100 V, 10 × 10.2 mm: **136 mA rms at 105 °C, 120 Hz.** Frequency
  multipliers: 0.70 (50 Hz), 1.00 (120 Hz), 1.17 (300 Hz), 1.36 (1 kHz), 1.50 (≥ 10 kHz).
  Data sheet, A pp. 2-3. *Inference:* 136 mA × 1.50 = 204 mA rms at 10 kHz and above.
- Dissipation factor 0.14 max at 100 V (20 °C, 120 Hz); leakage 0.01 CV or 3 µA after 2 min;
  impedance ratio at 100 V: 2 (−25 °C/20 °C) and 3 (−40 °C/20 °C). Data sheet, A p. 1.
- The maker's life formula: **not found** (the sheet gives none). A generic maker's formula is
  in section 20.

### 11. Raspberry Pi Pico 2 and RP2350

Sources:
A = Raspberry Pi Pico 2 Datasheet, Release 5, https://datasheets.raspberrypi.com/pico/pico-2-datasheet.pdf
B = RP2350 Datasheet, Release 9 (build 19/11/2026), https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf
C = Hardware design with RP2350, Release 3, https://datasheets.raspberrypi.com/rp2350/hardware-design-with-rp2350.pdf

- Pico 2 operating temperature: **−20 °C minimum, 85 °C maximum "including self-heating"**;
  "recommended maximum ambient temperature of operation is 70 °C". VBUS 5 V ± 10 %; VSYS 1.8
  to 5.5 V. Data sheet, A "Recommended operating conditions".
- RP2350 absolute maximum: junction −40 to 125 °C; IOVDD 3.63 V; fault-tolerant GPIO pins up
  to 5.5 V only while IOVDD is 3.3 V (3.63 V when IOVDD is 0 V). Data sheet, B Table 1680.
- RP2350 ESD: HBM 2 kV all pins (4 kV on the digital fault-tolerant pins); CDM 500 V. Data
  sheet, B Table 1681.
- **RP2350-E9** (affects stepping A2): with the pad input enabled and the output disabled, a
  Bank 0 GPIO whose voltage is between V_IL and V_IH sources extra leakage, "typically around
  120 µA" at IOVDD 3.3 V, which holds the pad near 2.2 V. The internal pull-down is much
  weaker than this and cannot pull the pad low. Driving or pulling low through **8.2 kΩ or
  less** overcomes it. The pull-up still works. Circuits that rely on floating pins or on the
  internal pull-down are affected. The pull-down works normally straight after reset, while
  the input enable is still clear. QSPI and USB pins are not affected; SWD pads are, but are
  pulled up. Data sheet, B appendix D.5.1 (pp. 1358-1359).
- E9 workaround: keep the input enable clear when pull-down behavior is needed, and enable it
  only around a read; or fit an external pull-down of 8.2 kΩ or less. PIO programs cannot
  toggle the pad controls, so pins read by PIO may need the external resistor. Data sheet,
  B appendix D.5.1.
- E9 is listed as fixed in stepping A3 ("the pad circuit is modified to eliminate the
  erroneous leakage path"). Data sheet, B appendix C.2.1. Which stepping LCSC's Pico 2 stock
  carries: **not found.**
- *Inference:* 120 µA through an external 100 kΩ pull-down would be 12 V, so on an A2 chip a
  100 kΩ pull-down cannot bring an input out of the leakage region once it is in it; the pad
  would sit near 2.2 V, above the 0.8 V V_IL. The erratum's own limit is 8.2 kΩ.
- USB ESD protection on the Pico 2: the schematic shows the micro-USB data pins going
  through **27 Ω series resistors** to the RP2350, with **no TVS or ESD device and no
  common-mode choke** on D+, D− or VBUS; the connector shell is tied to GND. Data sheet, A
  appendix B (read from the schematic image).
- Power OR-ing: VBUS feeds VSYS through Schottky diode D1 (marked PMEG6010ELR, as read from
  the schematic image); a second supply is added "via another Schottky diode" into VSYS, or
  through a P-channel MOSFET for lower drop. If USB is the only source, VBUS and VSYS may be
  shorted. Data sheet, A sections 5.4 and 5.5, and the appendix B schematic.
- 3.3 V regulator: RT6150 buck-boost; GPIO23 low (default) is PFM mode, high forces PWM,
  which "reduces the output ripple considerably at light loads". 3V3_EN is pulled to VSYS by
  100 kΩ. Data sheet, A section 5.4 and the pin description.
- USB in the hardware design guide: RP2350 USB is full speed (12 Mbps) or low speed; 27 Ω
  series resistors close to the chip; aim for 90 Ω differential tracks over unbroken ground.
  The guide says nothing about ESD protection or operation in electrical noise. Application
  note, C section 5.1.

### 12. Hammond 1590D

Sources:
A = Hammond drawing 1590D, https://www.hammfg.com/files/parts/pdf/1590D.pdf
B = Hammond 1590 series page (a PDF print of hammfg.com/electronics/small-case/diecast/1590, made in early 2026), Farnell-hosted, https://www.farnell.com/datasheets/4725914.pdf
C = Engineering Toolbox emissivity table, https://www.engineeringtoolbox.com/emissivity-coefficients-d_447.html

- IP rating as sold: "standard versions are designed to meet **IP54**", from the lap joint
  between lid and box, with no gasket. Watertight versions (1590WD, 1590WDBK) "are designed
  to meet IP65 and include a gasket", supplied loose. A gasket kit upgrades a standard box to
  IP65. Data sheet, B p. 1; part numbers on A.
- Material: "diecast aluminum alloy" for box and lid. The alloy designation (A380, ADC12 or
  other): **not found.** Data sheet, A and B.
- Finish: 1590D is natural, "vibra finished"; 1590DBK is textured black "polyester powder
  paint". Data sheet, B p. 1; A.
- Gasket: silicone, rated −40 to 150 °C. Six 6-32 lid screws; torque 50 to 55 cN·m, or 25 to
  30 cN·m with a gasket. Lid height 4 mm. Data sheet, B pp. 1-2; A.
- Size: 187.75 × 119.50 × 56 mm outside; side-wall draft 2° or less. Data sheet, A; B p. 1.
- Tolerance on cast dimensions: **not found.** The drawing warns only that part-number text
  on the casting should not be used as a locating reference.
- Maker's note on emissivity: **not found.** General values are in section 21.

---

## B. The machines it connects to

### 13. IPG YLR-series laser interface

Sources:
A = IPG "YLR-Series User Guide", part number P21-010106, YLR-Series SLED 3.0, Revision B (April 2015), reseller-hosted, https://www.artisantg.com/info/ipg_photonics_ylr_200_sm_eos_manual_2026310131237.pdf
B = IPG YLR-1070 series data sheet, https://www.ipgphotonics.com/jp/180/FileAttachment/YLR-1070+Series+Datasheet.pdf (the link served a contact page to the runner; the value below comes from a search-engine summary)

- Control connector: a **24-pin Harting** "hardwiring interface" on the rear panel, plus a
  7-pin Harting connector that only reports the front-panel emergency stop (two contact
  pairs) and an isolated power-supply-active signal. DB-25, DA-15 and BNC inputs: **not
  found in this guide.** Data sheet, A Tables 2-4, 2-5, 2-6, 2-8 and p. 2-28.
- **Modulation input:** pin 15 "Modulation +", pin 16 "Modulation −" (return). Digital input,
  **5 to 24 VDC, 6 mA (sink), typical response time 20 µs.** Data sheet, A Table 2-6
  (p. 2-19).
- The modulation pair is "differential" and "isolated". Data sheet, A p. 2-26.
- Modulation mode must be enabled; the user is told to "review the product specification for
  allowable modulation settings". The signal "is not intended to be used for functional
  safety". Data sheet, A Table 2-7 (p. 2-21).
- Maximum modulation frequency, rise and fall times, minimum pulse width for the EOS
  variants: **not found in the guide.** IPG's YLR-1070 series data sheet is reported to list
  0 to 50 kHz modulation. Forum/other, B (not read directly). A model-specific IPG
  specification sheet for a 500 W water-cooled YLR is hosted on a university server, but it
  carries an IPG confidentiality notice, so neither its numbers nor its link are recorded in
  this public file.
- **Analog power input:** pin 12 "Analog Input to Control Current", **1 to 10 VDC = 10 to
  100 % setpoint, 1 mA (sink), typical response 20 µs**; return on pin 14 "Isolated Analog
  Com". Data sheet, A Table 2-6.
- *Inference:* 1 mA at 10 V is about 10 kΩ of input resistance. The guide gives no impedance.
- Below 1 V: **not stated.** IPG "recommends the integrator sets the voltage on this pin to
  zero volts" when emission, the laser supply or mains is off, and asks for a "clean/stable"
  source. Data sheet, A Table 2-7 (p. 2-21).
- Analog power monitor: pin 13, 0 to 5 VDC range, 0 to 4 VDC = 0 to nominal power, 11 mA
  source, 20 µs. Data sheet, A Table 2-6.
- **Isolation of the signal groups:** RS-232 (pins 5, 6, return 7) isolated; analog pins 12
  and 13 isolated, referenced to pin 14; modulation pins 15, 16 isolated; control and status
  pins 17-19 and 21-24 isolated, referenced to pin 20 "System Common". Data sheet, A p. 2-26.
  Whether any common is tied to chassis or PE inside the laser: **not stated.**
- **Interlock:** dual channel, pin 1 to pin 4 and pin 2 to pin 3, potential-free contacts
  only, rated above 1 A at 24 VDC. Response under 500 ms (CW), under 1.2 s (QCW). Stated as
  ISO 13849-1 Cat. 3 PL d. Both pairs must open and re-close before the supply can restart.
  Data sheet, A pp. 2-18 to 2-20 and Table 2-6 notes a, b.
- **Emission enable:** pin 18, 5 to 24 VDC, 6 mA sink, 120 ms; a positive edge starts
  emission in remote mode; needs external emission control enabled (ELE command) and
  "Hardware Control" enabled in the web interface; not a safety function. Data sheet, A
  Tables 2-6 (note d) and 2-7.
- Other pins: remote key switch 8-9 (contact closure, 5 s), remote start 10-11 (momentary,
  1 s), guide laser 17, error reset 21, and 24 VDC, 100 mA sourcing outputs Error/Ready 19,
  Power On 22, Power Supply Active 23, Emission ON 24 (120 ms). Data sheet, A Table 2-6.
- Operating sub-modes: in modulation mode emission is switched by pins 15-16; in gate mode
  the same pins start and stop internally generated pulses; with external analog control the
  pump current follows the voltage between pins 12 and 14. Data sheet, A p. 2-32.
- **Cable guidance:** minimum 18 AWG at 15 m, 30 m maximum; the cable "must have an overall
  shield" covering all conductors, terminated at the unit where the conductors enter. The
  connector housing "is EMC rated and is the intended connection point for the shielding".
  Data sheet, A p. 2-17 and the note under Table 2-6.
- External circuits other than mains are PELV (IEC 61140); connected equipment should be PELV
  or SELV. Data sheet, A p. 2-17.
- Environment: do not expose to more than 95 % humidity; water-cooled units must not run
  below the ambient dew point (Table 1-3). Data sheet, A pp. 1-16 to 1-17.

### 14. SCANLAB hurrySCAN 25

Sources:
A = SCANLAB "hurrySCAN 20, 25, 30 Standard Connector Positions and Pin-Outs" (2021), https://www.scanlab.de/sites/default/files/2020-10/pin-out-hurrySCAN-20-30mm.pdf
B = SCANLAB "Installation Tips", https://scanlab.de/en/service/installation-tips

- XY2-100 "DIGITAL IN", 25-pin female D-sub on the head: pin 1 CLOCK−, 14 CLOCK+; 2 SYNC−,
  15 SYNC+; 3 CHAN1−, 16 CHAN1+; 4 CHAN2−, 17 CHAN2+; 5 CHAN3−, 18 CHAN3+ (only with the
  optional z-out, otherwise do not connect); 6 STATUS−, 19 STATUS+; pins 7 to 13 and 20 to
  25 "DO NOT CONNECT". Data sheet, A p. 1.
- Power in, 9-pin male D-sub: pins 1, 2, 6 = −15 V; pins 3, 7, 8 = GND; pins 4, 5, 9 = +15 V.
  Data sheet, A p. 1.
- The pin-out sheet names **no shield or housing pin** and says nothing about whether supply
  ground is tied to the housing. Data sheet, A.
- SCANLAB's general advice: scan systems need ±15 V, 30 V or ±24 V depending on model, with
  maximum current draw of 1.5 to 6 A; choose "appropriate cable lengths, cross sections and
  shielding"; electronics outside a shielded housing must be shielded and protected from
  moisture and contamination; observe ESD rules. Application note, B.
- Cable type, maximum length, shield termination, ±15 V current and ripple for the
  hurrySCAN 25, supply sequencing, the status word's bit layout, operating temperature and
  humidity: **not found.** The installation manual was not found on SCANLAB's public site; a
  third-party copy of a hurrySCAN manual (manualshive.com) sits behind a bot wall, and the
  series data sheet link
  (https://www.scanlab.de/sites/default/files/2025-06/SCANLAB-hurrySCAN-Series-EN.pdf)
  returned an HTML page. A search summary reported 25 °C ± 10 °C operating temperature from
  that data sheet; unconfirmed. The hurrySCAN 25 manual has to come from SCANLAB.

### 15. Alpha Omega Instruments Series 3000 and dry-circuit switching

Sources:
A = Alpha Omega Series 3000 data sheet, https://core.instrumart.com/assets/Alpha-Omega-Series-3000-Datasheet.pdf
B = Alpha Omega Series 3000 manual, https://core.instrumart.com/assets/Alpha-Omega-Series-3000-Manual.pdf
C = Finder, "Relay contact materials: does it matter?", https://www.findernet.com/en/uk/news/relay-contact-materials-does-it-matter/
D = TE Connectivity, "Relay contact life", https://www.te.com/en/products/relays-and-contactors/electromechanical-relays/intersection/relay-contact-life.html
E = TE Connectivity, "Contact arc phenomenon", https://www.te.com/en/products/relays-and-contactors/electromechanical-relays/intersection/contact-arc-phenomenon.html

- Four relays: three oxygen alarms and one instrument status alarm. All **SPDT (Form C),
  rated 10 A at 30 VDC and 115/230 VAC.** Data sheet, A p. 2; B section 2.2.3.
- Fail-safe is user selectable per relay by switches 1 to 4 of DIP bank SW6 (ON = fail-safe);
  the factory setting is OFF (not fail-safe). In fail-safe mode a relay also changes state
  on loss of AC power. With switch 8 ON (the default) the analyzer ignores the switches and
  uses its stored configuration. Data sheet, B sections 3.3 and 3.3.1.
- Which contacts close on alarm: with fail-safe ON, NC to COM (for alarm 1, terminals 28 and
  26); with fail-safe OFF, NO to COM (27 and 26). Data sheet, B Table 1.0.
- Terminals: alarm 1 = 26 common, 27 NO, 28 NC; alarm 2 = 23, 24, 25; alarm 3 = 20, 21, 22;
  status = 17, 18, 19. Data sheet, B section 2.2.3.
- Analyzer operating temperature 5 to 40 °C. Data sheet, A p. 2.
- **Minimum load or contact material: not stated** in the data sheet or the manual.
- Finder: a 16 A power relay typically has a minimum switching load of 10 V / 10 mA / 1000 mW
  (all three must be met); a 7 A silver-nickel relay 5 V / 5 mA / 300 mW; the same relay with
  gold plating 5 V / 2 mA / 50 mW; two gold contacts in parallel reach 0.1 V / 1 mA / 1 mW.
  Application note, C.
- TE: fine silver and silver-alloy contacts are meant for circuits of about 12 V and 0.4 A
  or more; sulfide films on silver raise contact resistance and can stop a low-level
  circuit from closing electrically; gold overlay and bifurcated contacts are the usual
  choice for dry and low-level circuits. Application note, D.
- TE: minimum arc voltages are about 12 V for fine silver, 10 V for cadmium, 15 V for gold
  and palladium. Application note, E.
- *Inference:* a 10 A relay is almost certainly a silver-alloy power relay. The board's field
  inputs draw 3.4 to 5.6 mA (BOM), below Finder's 10 mA figure for a 16 A relay and far below
  TE's 0.4 A. Ask Alpha Omega for the relay type.

### 16. Mean Well supplies, TEYU CW-6000, Zaber PS14S-48V37

Sources:
A = Mean Well HRP-600 specification, https://www.meanwell.com/Upload/PDF/HRP-600/HRP-600-SPEC.PDF
B = Mean Well SDR-240 specification, https://www.meanwell.com/Upload/PDF/SDR-240/SDR-240-SPEC.PDF
C = Mean Well HDR-150 specification, https://www.meanwell.com/Upload/PDF/HDR-150/HDR-150-SPEC.PDF
D = Mean Well HDR-60 specification, https://www.meanwell.com/Upload/PDF/HDR-60/HDR-60-SPEC.PDF
E = TEYU CW-6000 product page, https://www.teyuchiller.com/industrial-chiller-system-cw-6000-3kw-cooling-capacity_in1
F = Zaber PS14S-48V37 product page, https://www.zaber.com/products/accessories/PS14S-48V37

- **HRP-600-24:** 24 V, 27 A, 648 W; efficiency 88 % typ; ripple and noise 150 mVp-p max
  (20 MHz); leakage current under 1.2 mA at 240 VAC; inrush 35 A (115 V), 70 A (230 V).
  Withstand: input-output 3 kVAC, input-FG 2 kVAC, **output-FG 0.5 kVAC**; isolation
  resistance 100 MΩ at 500 VDC. Working temperature −40 to +70 °C with a derating curve.
  **It has a fan:** "Load 35 ± 15 % or RTH2 ≥ 50 °C fan on". Emission EN 55032 class B;
  immunity EN 61000-4-2, 3, 4, 5, 6, 8, 11 and EN 61000-6-2 "heavy industry level" (levels
  not itemized). MTBF 1333.6 k h (Telcordia SR-332), 140.7 k h (MIL-HDBK-217F, 25 °C). Data
  sheet, A p. 1.
- HRP-600 note 4: EMC tests were run with the supply on a 360 × 360 × 1 mm metal plate, and
  the final equipment "must be re-confirmed". Data sheet, A p. 1.
- **SDR-240-24:** 24 V, 10 A; efficiency 94 % typ; ripple 50 mVp-p max; leakage under 1 mA at
  240 VAC; peak 360 W for 3 s. Withstand: input-output 3 kVAC, input-FG 2 kVAC, **output-FG
  0.5 kVAC**. Working temperature −25 to +70 °C with derating. Over-temperature trip
  95 ± 5 °C on the heat sink. Emission EN 55032 and EN 61204-3 class B; immunity
  EN 61000-4-2, 3, 4, 5, 6, 8, 11, EN 61000-6-2, "heavy industry level", SEMI F47. DC-OK
  relay contact 60 VDC / 0.3 A, 30 VDC / 1 A, 30 VAC / 0.5 A (resistive). MTBF 1160.3 k h (Telcordia), 169.3 k h (MIL-217F). Data sheet,
  B p. 1.
- **HDR-150-15:** 15 V, 8.55 A at 115 VAC or 9.5 A at 230 VAC; efficiency 89.5 % typ; ripple
  120 mVp-p max; free-air convection; working temperature −30 to +70 °C with derating.
  Withstand input-output 4 kVAC; no FG ratings are listed. Emission EN 55032 class B
  conducted; radiated is class B at 230 VAC input but **class A at 110 VAC input** (note 5).
  Immunity itemized: ESD level 3 (8 kV air), level 2 (4 kV contact); EFT level 3; surge level
  4 (2 kV line-neutral); conducted level 3; all criterion A. MTBF 3046.3 k h (Telcordia),
  535.9 k h (MIL-217F). Data sheet, C pp. 1-2.
- **HDR-60-5:** 5 V, 6.5 A; efficiency 85 % typ; ripple 80 mVp-p max; free-air convection;
  −30 to +70 °C; input-output 4 kVAC; same EMC levels as the HDR-150. MTBF 3524.8 k h
  (Telcordia), 927.6 k h (MIL-217F). Data sheet, D pp. 1-2.
- Output floating or bonded: the HRP and SDR sheets rate output-to-FG at 0.5 kVAC and
  100 MΩ, so the output is not bonded to frame ground inside the supply. Whether the machine
  bonds 0 V to PE is an installation choice the sheets do not cover. Data sheets, A and B.
- Leakage current for the HDR-150 and HDR-60, and the derating break points of all four:
  **not extracted** (curves only; read them on the PDFs).
- **TEYU CW-6000:** nominal cooling capacity 3.14 kW (10,713 Btu/h); maximum power
  consumption 1.13 to 1.69 kW depending on variant; compressor 0.97 to 1.15 kW; temperature
  stability ±0.5 °C; control range 5 to 35 °C. Data sheet, E.
- *Inference:* heat rejected to the room is the heat removed from the water plus the
  electrical input, so up to about 3.14 + 1.3 to 1.7 kW at full capacity.
- Where the CW-6000 exhausts its air: **not found.**
- **Zaber PS14S-48V37:** "regulated, isolated", 100 to 240 VAC input, 48 VDC, 3.75 A, 2-pin
  5 mm terminal block. Data sheet, F. Maker of the supply inside, ripple, EMC class and
  leakage current: **not found.**

---

## C. Standards and practice

### 17. Immunity test levels and real switching transients

Sources:
A = IEC 61000-4-2:2008 (Ed. 2.0), full text hosted by the ITU, https://www.itu.int/en/ITU-D/Technology/Documents/Events2016/CI_Training_ARB_Tunis_April16/Session8/IEC_61000-4-2_2008.pdf
B = IEC 61000-4-4:2012 (Ed. 3.0), full text hosted by the ITU, https://www.itu.int/en/ITU-D/Technology/Documents/Events2016/CI_Training_ARB_Tunis_April16/Session8/IEC_61000-4-4_2012.pdf
C = IEC 61000-6-2:2005, as Indian Standard IS 14700 (Part 6/Sec 2):2008 (identical text), https://law.resource.org/pub/in/bis/S04/is.14700.6.2.2008.pdf
D = IEC 61000-6-2:2016 sample pages, https://cdn.standards.iteh.ai/samples/21312/3d5f0e0b2dc84c58ac75ade299891aee/IEC-61000-6-2-2016.pdf
E = Wikipedia, "IEC 61000-4-5", https://en.wikipedia.org/wiki/IEC_61000-4-5
F = TI SLVA711, "IEC 61000-4-x Tests for TI's Protection Devices", https://www.ti.com/lit/pdf/SLVA711
G = P. Zych, R. Roszczyk, J. Sroka and K. Kawamata, "The Phenomena of Bursts by Opening Low-Voltage Relay", Energies 15 (2022) 6155, doi:10.3390/en15176155, https://www.mdpi.com/1996-1073/15/17/6155

- **ESD test levels:** contact 2, 4, 6, 8 kV (levels 1 to 4); air 2, 4, 8, 15 kV. Contact
  discharge is the preferred method. Standard, A Table 1 (p. 10).
- **ESD contact waveform:**

  | Level | Voltage | First peak (±15 %) | Rise time (±25 %) | At 30 ns (±30 %) | At 60 ns (±30 %) |
  |---|---|---|---|---|---|
  | 1 | 2 kV | 7.5 A | 0.8 ns | 4 A | 2 A |
  | 2 | 4 kV | 15 A | 0.8 ns | 8 A | 4 A |
  | 3 | 6 kV | 22.5 A | 0.8 ns | 12 A | 6 A |
  | 4 | 8 kV | 30 A | 0.8 ns | 16 A | 8 A |

  Rise time is 10 to 90 % of the first peak, so 0.6 to 1.0 ns with tolerance. The generator
  is typically 150 pF discharged through 330 Ω. Standard, A Table 3 (p. 12) and the notes to
  Fig. 1.
- **EFT/burst test levels** (open-circuit peak, 5 or 100 kHz repetition):

  | Level | Power and earth ports | Signal and control ports |
  |---|---|---|
  | 1 | 0.5 kV | 0.25 kV |
  | 2 | 1 kV | 0.5 kV |
  | 3 | 2 kV | 1 kV |
  | 4 | 4 kV | 2 kV |

  "5 kHz repetition frequency is traditional, however, 100 kHz is closer to reality."
  Standard, B Table 1.
- **EFT pulse and burst:** rise time 5 ns ± 30 % and width 50 ns ± 30 % into 50 Ω; burst
  15 ms at 5 kHz or 0.75 ms at 100 kHz (75 pulses either way); burst period 300 ms;
  repetition frequency and peak voltage ± 20 %. Standard, B clause 6.2.2 and annex A.6.
- **Coupling:** onto power lines through 33 nF capacitors; onto signal and control cables
  with the capacitive clamp, the preferred method. The clamp's coupling capacitance depends
  on the cable; **the 2012 edition gives no number for it.** For in situ tests where the
  clamp cannot be used, it allows discrete **(100 ± 20) pF** capacitors onto the terminals.
  Standard, B clauses 6.3, 6.4.1 and 7.4.3.
- **Environment classes for EFT:** level 2 "protected" (partial suppression, circuits
  switched only by relays); level 3 "typical industrial" (no suppression, relays only, poor
  separation of cables); level 4 "severe industrial" (no suppression, relays **and
  contactors**, no cable separation, shared multi-core cables). Standard, B annex B.
- **What real switching produces:** the burst comes from switching inductive loads; spike
  amplitude on a conductor galvanically connected to the contact can equal the level at the
  contact, and within about 1 m an induced fraction appears on other circuits; the true rise
  time at the source, for 500 V to 4 kV or more, "is very close to the rise time of an
  electrostatic discharge" (the 5 ns test value is a compromise for propagation); repetition
  rate varies over a decade or more; most measured bursts last close to 2 ms. Standard, B
  annex A.
- The standard adds that a shorter rise time, for example 1 ns, would be a more severe test,
  and matters mainly for equipment with short connections to the burst source. Standard, B
  annex A.3.
- A measurement paper describes the showering arc as repeated arcs when a relay opens an
  inductive load, with a measured rise time comparable to the standard's and arc phases
  longer than the standard assumes. Forum/other (journal paper), G. A relay maker's note
  with amplitudes in kV for showering arcs: **not found.**
- **Generic industrial immunity, IEC 61000-6-2:2005:**
  - Enclosure: ESD ±4 kV contact, ±8 kV air, criterion B. Standard, C Table 1 (the 2016
    edition keeps these values: D Table 1).
  - Signal ports: fast transients **±1 kV**, 5/50 ns, 5 kHz, capacitive clamp, criterion B,
    only for cables that may exceed 3 m; conducted RF 10 V, 0.15 to 80 MHz, criterion A;
    surge 1.2/50 (8/20) µs **±1 kV line-to-earth**, criterion B, **only for cables that may
    exceed 30 m.** Standard, C Table 2 and its footnotes (footnote letters are garbled in
    the scan).
  - DC power ports: fast transients **±2 kV**, criterion B, for ports permanently connected
    to cables longer than 3 m; surge **±0.5 kV line-to-earth and ±0.5 kV line-to-line**,
    criterion B; conducted RF 10 V. Not applied to battery inputs. "DC ports, which are not
    intended to be connected to a DC distribution network are treated as signal ports."
    Standard, C Table 3 and its footnotes.
  - The 2016 edition defines "long distance lines" as lines on a signal/control port that
    are longer than 30 m inside a building or that leave the building. Standard, D
    clause 3.5.
- **Surge, IEC 61000-4-5:** combination wave 1.2/50 µs open-circuit voltage, 8/20 µs
  short-circuit current; classes 0.5, 1, 2, 4 kV with 250, 500, 1000, 2000 A into 2 Ω.
  Forum/other, E (the standard itself was not read).
- TI: 2 kV is "typically specified for industrial data/signal lines" in EFT testing.
  Application note, F section 2.2.
- **IEC 61326-1 test levels: not found** (the standard's tables are not publicly readable).

### 18. What an optocoupler or isolator does when dV/dt exceeds its CMTI

Sources:
A = Avago Application Note 1043, "Common-Mode Noise: Sources and Solutions" (AV02-3698EN), https://docs.broadcom.com/doc/AV02-3698EN
B = NVE Application Bulletin AB-22, https://www.nve.com/Downloads/ab22.pdf
C = TI "Digital Isolator Design Guide", SLLA284, https://www.ti.com/lit/pdf/SLLA284
D = TI Analog Applications Journal SLYT648, https://www.ti.com/lit/an/slyt648/slyt648.pdf

- Mechanism: a fast common-mode edge drives a current through the input-to-output coupling
  capacitance into the detector, where the output stage amplifies it. Both the slope and
  the amplitude matter: "10 kV/µs at 1 kV ... is much worse than ... 10 kV/µs at 10 V".
  Application note, A.
- Effect: interference beyond the rating "might result in abnormal voltage transitions" or
  excess noise on the output. In the note's Fig. 6 example the coupled transient is
  amplified by the output stage and tends to turn the output on when it should be off.
  Application note, A.
- An unshielded optocoupler might be rated 10 or 50 V peak at 1000 V/µs; an internal shield
  cuts the coupling capacitance by at least a factor of ten. Application note, A.
- For digital isolators the spurious output pulses at very high dV/dt "tend to be very
  short and can be easily deglitched"; a transient that lands on an input edge shows up as
  pulse-width distortion instead. Application note, B.
- TI defines CMTI as tolerating fast common-mode change "without causing bit errors", and
  notes that an integrated glitch filter trades delay for noise immunity. Application note,
  C section on CMTI. High CMTI "ensures there is no false fault or false output toggle".
  Application note, D.
- A source that gives the glitch duration as a formula (edge time plus recovery): **not
  found.** The test definitions (section 1) only say the output must stay above 2.0 V or
  below 0.8 V.

### 19. USB in industrial noise

Sources:
A = TI application brief SLLA580, https://www.ti.com/lit/pdf/SLLA580
B = US patent 8,020,049, https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8020049 (via search summary)
C = Würth Elektronik ANP002, "The protection of USB 2.0 applications", https://www.we-online.com/components/media/o109030v410%20ANP002d_The%20protection%20of%20USB%202.0%20applications.pdf
D = Hardware design with RP2350 (section 11, source C)

- USB "was primarily defined as a consumer electronics interface", so it is not inherently
  able to handle the noise, ground bounce and ground potential differences of industrial
  sites; ESD on the exposed connector can interfere with the equipment. Application note, A
  p. 1.
- Isolating repeaters: TI ISOUSB111 for full and low speed, ISOUSB211 for high, full and low
  speed, up to 5.7 kVrms. Application note, A.
- A burst on the host supply can couple onto D+ and D−, and the device can be left suspended
  until someone unplugs and re-plugs it. Forum/other (patent), B.
- Protection for USB 2.0 lines, following Intel's platform guidelines: a common-mode choke
  plus ESD suppressors of very low capacitance (under 2 pF) on the data lines; the supply
  line does not need a low-capacitance part. Application note, C.
- RP2350 USB is full speed or low speed only. Application note, D section 5.1.
- ADuM3160/ADuM4160 data (speeds, ratings): **not read** (analog.com did not answer the
  runner). Cable length and shield practice from a USB-specific source: **not found.**

### 20. Aluminum electrolytic life

Source: A = Nichicon, "General Description of Aluminum Electrolytic Capacitors", Technical Notes CAT.8101H, https://www.nichicon.co.jp/english/products/pdf/aluminum.pdf

- Temperature: between the maximum operating temperature and a minimum of 40 °C, life "can
  be calculated according to Arrhenius theory in which the life doubles for each 10 °C drop
  in temperature". Application note, A section 2-9-3 and Fig. 2-15.
- Formula 2-19 (large can type), as extracted from the text:
  L_n = L_o × 2^((T_0 − T_n)/10) × 2^(1 − Δt_n/K), with Δt_n = Δt_0 × (I_n/I_m)².
  L_o is the specified life at maximum temperature T_0 with rated ripple I_m; T_n is the
  ambient; Δt_n is the internal rise with the applied ripple I_n; K is an acceleration
  coefficient taken from the note's Fig. 2-18. Check the typeset formula on the PDF before
  use. Application note, A section 2-9-6.
- The ripple currents must be compared at the same frequency, using the catalog's frequency
  coefficients. Application note, A section 2-9-6.
- Fifteen years is "generally considered to be the maximum" estimated life from the formula.
  Application note, A section 2-9-6.
- Voltage: below rated voltage, the effect of applied voltage on life "is small" compared
  with temperature and ripple. Application note, A section 2-9-4.
- Rubycon and Chemi-Con notes: **not read** (links returned HTML).

### 21. Metal powder, enclosures, creepage, emissivity

Sources:
A = TI Power Supply Design Seminar SLUP421, "Demystifying clearance and creepage distance for high-voltage end equipment", https://www.ti.com/lit/pdf/SLUP421
B = NASA Reference Publication 1121 (1984), "Solar Absorptance and Thermal Emittance of Some Common Spacecraft Thermal-Control Coatings", https://ntrs.nasa.gov/api/citations/19840015630/downloads/19840015630.pdf
C = Engineering Toolbox emissivity table, https://www.engineeringtoolbox.com/emissivity-coefficients-d_447.html
D = Hammond 1590 series data sheet (section 12, source B)

- Pollution degrees: 1 = none, or dry non-conductive (sealed or coated parts, clean room);
  2 = temporarily conductive from occasional condensation (lab, office); **3 = "subject to
  conductive pollution"**, or non-conductive pollution made conductive by expected
  condensation (industrial, unheated factory rooms); **4 = continuous conductivity from
  "conductive dust, rain or other wet conditions"** (outdoor). Application note, A slide 7,
  after IEC 60664-1.
- Creepage, IEC 60664-1 Table F.4 as quoted by TI, at 63 V rms: pollution degree 1 0.20 mm;
  pollution degree 2 0.63 mm (material group I), 0.90 mm (II), 1.25 mm (III). Application
  note, A (creepage slide).
- TI's PCB spacing slide lists an IEC 60664-1 value of 0.04 mm at 20 V and 32 V and 0.063 mm
  at 63 V beside the IPC-2221B and IPC-9592B figures; the slide does not say which pollution
  degree. Application note, A (PCB spacing slide).
- Clearance, IEC 60664-1 Table F.2 as quoted by TI, for a 0.5 kV transient: 0.04 mm
  (degree 1), 0.2 mm (degree 2), **0.8 mm (degree 3)**. Application note, A (clearance slide).
- A coated board can be treated as pollution degree 1 (IEC 60664-3). Application note, A.
- **Creepage for ≤ 50 V at pollution degree 3: not found** in a source that could be read;
  the standard is paywalled. Do not quote a figure without the table.
- Enclosure: the Hammond 1590D is "designed to meet IP54" as sold and IP65 with the gasket.
  Data sheet, D. Definitions of IP5x and IP6x and of NEMA 12 from the standards: **not
  read** (the pages were blocked).
- NFPA 484 and NFPA 652 on electrical enclosures near combustible metal dust: **not found**
  (the texts are not openly readable). A search summary notes that the US electrical code
  puts aluminum and magnesium dusts in Class II Group E; treat that as a pointer only.
- Emittance and solar absorptance, NASA: black paints α 0.94 to 0.98, ε 0.84 to 0.94 (for
  example Chemglaze Z306 0.96 / 0.91); **white paints α 0.09 to 0.39 new (most 0.17 to 0.36), ε 0.82 to 0.92**
  (Z-93 0.17 / 0.92; S-13G 0.20 / 0.90; Hughson A-276 0.26 / 0.88, rising to α 0.44 after
  about 1000 equivalent sun hours of UV); black anodize 0.88 / 0.88; aluminum foil α 0.14 to
  0.21, ε 0.03. Forum/other (NASA reference publication), B tables of black and white coatings.
  So white and black paint emit about equally in the infrared and differ in sunlight.
- Emissivity, general table: aluminum commercial sheet 0.09; rough 0.07; heavily oxidized
  0.2 to 0.31; highly polished 0.039 to 0.057; anodized 0.77; black anodize 0.88; black
  epoxy paint 0.89; black enamel 0.80. Forum/other, C. A value for bare die-cast, vibratory
  finished aluminum or for polyester powder coat: **not found.**

### 22. Argon and electronics

Sources:
A = Engineering Toolbox, thermal conductivity table, https://www.engineeringtoolbox.com/thermal-conductivity-d_429.html
B = Wikipedia, "Paschen's law", https://en.wikipedia.org/wiki/Paschen%27s_law

- Thermal conductivity at 25 °C: argon 0.016 W/(m·K); air 0.0262 W/(m·K). Forum/other, A.
  *Inference:* argon conducts about 0.6 times as well as air, so a purged box cools less
  well by conduction and natural convection.
- Paschen minimum: air 327 V at 7.5 µm at one atmosphere; **argon 137 V at 12 µm.**
  Forum/other, B. *Inference:* every rail on this board (up to 30 V, clamped below 94 V) is
  under the argon minimum.
