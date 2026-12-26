# Far-end documents: what the board's connectors meet (round 5 circuit review, Part B)

Extraction only: numbers and quotes from public documents, with page numbers. Nothing here judges
the board.

Read on 2026-12-25. PDFs were downloaded to `/tmp/ds2/<name>/` (outside the repo, not committed)
and read with `pdftotext -layout`; some pages were rendered to check tables against the text.

Labels on every entry:

- **[EXACT]**: the document is for the exact model FT-1 uses.
- **[SIBLING]**: same maker, another model, or a generic series document.
- **[OTHER MAKER]**: another maker's description of the same interface. It is not a statement
  about the SCANLAB head or the IPG laser.
- **[VIEWER]**: the PDF itself could not be downloaded. The pages were read through a web manual
  viewer by an automated page reader. Quoted fragments are that reader's quotes, tables are
  reconstructed, and page numbers are the viewer's. Less certain than a PDF reading.

"Not stated" means the document was searched and does not give the value. "Not found" means no
public document giving it was found.

## Index: the questions asked, and where each answer is (or that none was found)

| Question | What the documents give | Where |
|---|---|---|
| XY2-100 electrical levels at the head | **SCANLAB: not found.** Novanta (other maker): "differential 3.3-5V TIA/EIA-422-B". RAYLASE heads (other maker): inputs 0 to 5 V, threshold ±200 mV | B1.8, B1.10, B1.11, B1.13 |
| Termination at the head | **SCANLAB: not found.** RAYLASE heads: input impedance 120 Ω | B1.10, B1.11, B1.13 |
| Maximum cable length | SCANLAB manuals (viewer readings): "should not be longer than 10 m"; up to 20 m with a timing adjustment. Novanta's figure: 1 m to 100 m | B1.4, B1.5, B1.7, B1.8 |
| Clock rate | 2 MHz (Novanta, Newson). SCANLAB sibling manual: three 20-bit words every 10 µs | B1.7, B1.8, B1.9 |
| Edge on which data is sampled | Falling clock edge; data changes on the rising edge (Novanta, Newson, ScannerMAX). SCANLAB: not stated in the documents read | B1.8, B1.9, B1.12 |
| Edge and delay of STATUS | **SCANLAB: not found.** Novanta's controller latches status on the falling edge and draws two timing variants about half a clock apart, with no number | B1.8, B1.13 |
| DB-25 pin-out; supply and ground pins | SCANLAB exact-model sheet: CLOCK 1/14, SYNC 2/15, CHAN1 3/16, CHAN2 4/17, CHAN3 5/18 (only with the z-out option), STATUS 6/19 (− / +); every other pin DO NOT CONNECT; no supply and no GND on the DB-25; ±15 V and GND on a separate 9-pin POWER IN | B1.1 |
| Which channel is X, Y, Z | Exact-model sheet: not stated. Sibling hurrySCAN 10 manual (viewer): CHAN1 = Y, CHAN2 = X | B1.1, B1.7 |
| Head behavior with no clock or an undriven line | **Not found for SCANLAB** | B1.13 |
| Status word | Fixed bits 1 and 0, PosAck X and Y, temperature, power; low byte repeats the high byte | B1.4, B1.5, B1.8 |
| The laser model's own interface document | **Not found** (YLR-400-SM-EOS). All laser documents here are siblings | B2.0, B2.5 |
| Modulation (gate) input: level | "CMOS to 24 VDC", "5 -24 VDC Input" (generic YLR guide) | B2.1 |
| Modulation input: threshold, input resistance | **Not stated.** Only "6 mA (sink)" | B2.1 |
| Modulation: rise/fall response | "TYPICAL RESPONSE TIME" 20 µs. No optical rise or fall time in any IPG document read. Data sheets: 0 to 50 kHz (5 kHz for some larger models) | B2.1, B2.4 |
| Analog input: range | "1-10 VDC = 10 – 100% Setpoint" | B2.1, B2.3 |
| Analog input: resistance, accuracy | **Not stated.** Only "1 mA (sink)" | B2.1 |
| Analog input: response time | 100 µs typical | B2.1 |
| Analog input open or at 0 V | **Not stated** in any document read | B2.5 |
| Control inputs isolated from the chassis? | Only the pin name "Isolated Analog Com", separate return pins for modulation and analog, and a sentence about the interlock. No isolation voltage; nothing explicit for the modulation input | B2.1 |
| O2 analyzer relay minimum load | Analyzer manual: not stated (10 A Form C contacts). Typical relays: table | B3 |
| Mean Well SDR-240-24 overload | 110 to 150 % of rated power: more than 3 s, then shutdown with auto-recovery. Above 150 %: constant current limiting | B4 |

## B1. Scan head: SCANLAB hurrySCAN 25, XY2-100 interface

### B1.1 [EXACT] SCANLAB pin-out sheet for hurrySCAN 20, 25, 30

- Maker: SCANLAB GmbH.
- Document: "hurrySCAN 20, 25, 30 Standard Connector Positions and Pin-Outs", © SCANLAB GmbH
  2021, 2 pages (PDF modified 2021-03-03).
- URL: https://www.scanlab.de/sites/default/files/2020-10/pin-out-hurrySCAN-20-30mm.pdf
- Read from the PDF; page 1 was also rendered and matches the text.

Page 1, "XY2-100 interface (optionally with z-out)", connector DIGITAL IN, 25-pin female D-SUB:

| Pin | Signal | Pin | Signal | Page |
|---|---|---|---|---|
| 1 | CLOCK− | 14 | CLOCK+ | 1 |
| 2 | SYNC− | 15 | SYNC+ | 1 |
| 3 | CHAN1− | 16 | CHAN1+ | 1 |
| 4 | CHAN2− | 17 | CHAN2+ | 1 |
| 5 | CHAN3− * | 18 | CHAN3+ * | 1 |
| 6 | STATUS− | 19 | STATUS+ | 1 |
| 7 to 13 | DO NOT CONNECT | 20 to 25 | DO NOT CONNECT | 1 |

- Quote (p. 1): "* Only with optional z-out connector, otherwise: DO NOT CONNECT."
- The sheet shows **no GND pin and no supply pin on DIGITAL IN**. Every pin other than the six
  pairs above is marked "DO NOT CONNECT".
- The sheet names the channels CHAN1, CHAN2, CHAN3. It does not say which is X, Y or Z (see B1.7
  for the sibling manual's statement).

Page 1, connector POWER IN, 9-pin male D-SUB:

| Pin | Signal | Page |
|---|---|---|
| 1, 2, 6 | −15 V | 1 |
| 3, 7, 8 | GND | 1 |
| 4, 5, 9 | +15 V | 1 |

Page 1, connector Z-OUT (optional), 15-pin female D-SUB: SIG+Z on pin 10, SIG−Z on pin 9; pins
5, 12, 13 RESERVED; all others DO NOT CONNECT.

Page 1, SL2-100 variant (not the XY2-100 one), 9-pin female D-SUB: (1) DATA IN+, (6) DATA IN−,
(5) DATA OUT+, (9) DATA OUT−, (7) and (8) GND, (2) and (3) DO NOT CONNECT, (4) "+3.3 V (DO NOT
CONNECT)" (for a fiber converter). POWER IN on that variant is a 3-pin connector: (1) −15 V,
(2) GND, (3) +15 V.

Page 2, analog-interface variant (not XY2-100): POSACK_1/2, TEMPOK_1/2, PWROK_1/2, SIG±IN and GND
pins. Not extracted further.

Not stated in this sheet: electrical levels, termination, thresholds, clock rate, timing, cable
length, supply current, status word.

### B1.2 [SIBLING] SCANLAB pin-out sheet for the 7 to 14 mm heads

- Maker: SCANLAB GmbH.
- Document: "hurrySCAN, hurrySCAN II, SCANgine (7–14 mm) Standard Connector Positions and
  Pin-Outs", © SCANLAB GmbH 2021.
- URL: https://www.scanlab.de/sites/default/files/2020-10/pin-out-hurrySCAN-7-14mm.pdf
- Read from the PDF.

This sheet shows a variant that the 20 to 30 mm sheet does not: a combined "DIGITAL POWER IN"
25-pin connector that carries the supply on the pins the 20 to 30 mm sheet marks DO NOT CONNECT.

| Pins (combined DIGITAL POWER IN variant, 7 to 14 mm heads only) | Signal | Page |
|---|---|---|
| 1/14, 2/15, 3/16, 4/17, 6/19 | CLOCK, SYNC, CHAN1, CHAN2, STATUS (− / +) | 1 |
| 9, 10, 22 | +15 V | 1 |
| 11, 23, 24 | GND | 1 |
| 12, 13, 25 | −15 V | 1 |
| 5/18, 7/20, 8/21 | DO NOT CONNECT | 1 |

The separate-connector variants on this sheet are the same as on the 20 to 30 mm sheet.

### B1.3 [SIBLING, controller side] SCANLAB XY2-100 converter pin-out sheet

- Maker: SCANLAB GmbH.
- Document: "XY2-100 Converter (SL2-100 => XY2-100) Dimensions and Pinout", © SCANLAB GmbH 2017
  (file title dated 2013-09-13, "125377_PinOut_e"), one drawing sheet.
- URL (distributor-hosted copy): https://cdn.casmart.com.cn/file/20220117/3810e78a3b25488eb3abdc20d7d4d7dd.pdf
- Read from the PDF.

This is the SCANLAB device that sits between an RTC5/RTC6 card and an XY2-100 head, so it shows
what SCANLAB itself drives into the head's DIGITAL IN.

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | CLOCK− | 14 | CLOCK+ |
| 2 | SYNC− | 15 | SYNC+ |
| 3 | CHAN1− | 16 | CHAN1+ |
| 4 | CHAN2− | 17 | CHAN2+ |
| 5 | NOT CONNECTED | 18 | NOT CONNECTED |
| 6 | STATUS− * | 19 | STATUS+ * |
| 8 | STATUS1− * | 21 | STATUS1+ * |
| others | NOT CONNECTED | | |

- Quote: "For other scan systems, the STATUS1± channel can not be used" (STATUS1 is for iDRIVE
  systems only).
- Quote: "** Pins 11, 23 and 24 are interconnected."
- 9-pin male side (SL2-100): (1) DATA OUT+, (6) DATA OUT−, (5) DATA IN+, (9) DATA IN−, (2) and
  (4) 3.3 V, (7) and (8) GND, (3) NC.

Not stated: levels, termination, timing.

### B1.4 [SIBLING, controller side] [VIEWER] SCANLAB RTC4 manual

- Maker: SCANLAB.
- Document: "RTC 4 PC Interface Board", Rev. 1.3 e, 136 pages (a search result dated it
  2006-07-07).
- URL (viewer): https://www.manualslib.com/manual/1581336/Scanlab-Rtc-4.html?page=N
- Viewer reading only.

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Data cable length | | | 10 m ("should not be longer than") | standard timing | 55 |
| Data cable length | | | 20 m ("must not exceed") | timing adjusted with `set_piso_control` | 55 |
| Cable length from which `set_piso_control` "should be used" | about 12 m | | | "and if the Status Signal from the scan head is to be evaluated" | 111 |
| "maximum length for the data cable" in the `set_piso_control` entry | | | 75 m | conflicts with the 20 m of p. 55; both are in the manual | 111 |
| Position update period | | 10 µs | | | 130 |
| Electrical levels, termination, thresholds | | | | **not stated anywhere found** | |

- Section 6.3 "Primary Scan Head Connector" (p. 54): 25-pin female D-SUB, "compatible with most
  scan heads which use the XY2-100 standard". Pins readable in the viewer: 14 CLOCK+, 15 SYNC+,
  16 CHAN1+, 17 CHAN2+, 18 (optional) CHAN3+, 19 STATUS+, 21 STATUS1+ (intelliSCAN only),
  **23 GND, 24 GND**, 20, 22, 25 DO NOT CONNECT. Pins 1 to 13 were not readable in the viewer text.
  So the controller card has GND on 23 and 24, while the hurrySCAN sheet (B1.1) marks 23 and 24
  DO NOT CONNECT.
- Section 6.5 "Data Cable" (p. 55): identical 25-pin male D-SUB at both ends; "six twisted cable
  pairs" for SYNC±, CHAN1±, CHAN2±, CHAN3±, STATUS±, CLOCK±.
  - "The data cable must have coaxial copper braided shielding."
  - "The data cable should not be longer than 10 m."
  - "The cable length must not exceed 20 m."
  - "The D-SUB connectors must have fully shielded metal housings."
  - The shield "should not be implemented as a wire"; it is bonded coaxially through shielded
    clamps.
  - "The data cable's controller end must be fitted with a ferrit ring (e.g. Würth WE 742 711 32)."
  - Figure 27 wires only pins 1 to 6 and 14 to 19. Pins 7 to 13 and 20 to 25 are blank: **no
    ground conductor is drawn between controller and head**.
- `set_piso_control(L1, L2)` (p. 111): the arguments are cable lengths in meters; p. 55 says that
  for cables over 10 m the timing must be adjusted with this command. "should be used if the data
  cable is longer than approximately 12 m (and if the Status Signal from the scan head is to be
  evaluated)."
- `get_head_status` (p. 82): "returns the scan head status signals according to the XY2-100 or
  XY2-100-O protocol". 16-bit word as the reader reconstructed it:

| Bit | Meaning | Page |
|---|---|---|
| 15 | Power Status, 1 = OK | 82 |
| 14 | Temperature Status, 1 = OK | 82 |
| 13 | reserved | 82 |
| 12 | Position Acknowledge Y | 82 |
| 11 | Position Acknowledge X | 82 |
| 10 | reserved | 82 |
| 9 | 0 (fixed) | 82 |
| 8 | 1 (fixed) | 82 |
| 7 to 0 | identical to bits 15 to 8 | 82 |

  (The reader said the bit mapping was inferred from the page layout.)
- P. 38 (intelliSCAN, a different head family): "Five seconds after every reboot or reset, a
  status word compliant with the XY2-100 protocol is transmitted"; the status channel "transmits
  data to the controller board every 10 µs".
- P. 130: "Scan head signal protocol: XY2-100 or XY2-100-O".
- P. 56: optical variant XY2-100-O over plastic fiber, 30 m maximum.

### B1.5 [SIBLING, controller side] [VIEWER] SCANLAB RTC5 manual

- Maker: SCANLAB.
- Document: "RTC 5 PC Interface Board", Rev. 1.9 e, 622 pages.
- URL (viewer): https://www.manualslib.com/manual/2909604/Scanlab-Rtc-5.html?page=N
- Viewer reading only.

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| XY2-100 data cable length | | | 10 m ("should not be longer than") | converter with standard jumper setting | 44 |
| Converter jumper JP1 closed (default) | 0 m | | 20 m | cable length range, as the reader extracted it | 43 |
| Converter jumper JP2 closed | 20 m | | 40 m | as the reader extracted it; the same page says "cable lengths above 25 m are not recommended" | 43 |
| Latency added by the converter | | 10 µs | | "introduces a 10 µs runtime latency" | 42 |
| SL2-100 cable (card to converter) | | 110 Ω recommended | 25 m | | 44 |
| Electrical levels, termination, thresholds of XY2-100 | | | | **not stated anywhere found** | |

- P. 42: the converter turns SL2-100 (20 bit) into XY2-100 (16 bit) and passes the status back.
- P. 43: converter 25-pin pin-out as in B1.3; pins 5, 7, 9 to 13, 18, 20, 22 to 25 "DO NOT
  CONNECT"; STATUS1 on 8/21 for iDRIVE. Solder jumpers JP1/JP2 configure "the synchronization of
  bidirectional communication" for very long cables. "Other jumper settings as well as cable
  lengths above 25 m are not recommended."
- P. 44, section 4.3.3 (XY2-100 data cable): twisted pairs, coaxial copper braided shield, metal
  connector housings, ferrite ring at the controller end.
- P. 45, Figure 9: wires 1/14, 2/15, 3/16, 4/17, 6/19 and 8/21 only. No ground conductor drawn.
- `get_head_status` (p. 266), low byte of the returned word:

| Bit | Meaning | Page |
|---|---|---|
| 0 | 1 (constant) | 266 |
| 1 | 0 (constant) | 266 |
| 2 | 1 (reserved) | 266 |
| 3 | Position Acknowledge of X axis, 1 = OK | 266 |
| 4 | Position Acknowledge of Y axis, 1 = OK | 266 |
| 5 | 1 (reserved) | 266 |
| 6 | Temperature Status, 1 = OK | 266 |
| 7 | Power Status, 1 = OK | 266 |
| 8 to 15 | same as bits 0 to 7 | 266 |

- P. 266: "If only the XY2-100 converter is connected, then get_head_status returns a 0xFD byte
  ("everything OK")." After a reset, valid status data may take about 5 s. (The status table and
  this sentence were read twice through the viewer, with the same result.)

### B1.6 [SIBLING, controller side] [VIEWER] SCANLAB RTC6 manual

- Maker: SCANLAB.
- Document: RTC6 manual, Doc. Rev. 1.0.21 en-US.
- URL (viewer): easymanua.ls viewer, pages 69 and 183.
- Viewer reading only.
- Same converter pin-out, with pins 5, 7, 9 to 13, 18, 20, 22 to 25 DO NOT CONNECT; 10 µs delay
  through the converter; "the upper 16 bits are identical to the 16-bit status word of the
  XY2-100 protocol".

### B1.7 [SIBLING] [VIEWER] SCANLAB hurrySCAN 10 installation and operation manual

- Maker: SCANLAB.
- Document: "hurrySCAN 10, digital, 1064 nm, f = 254 mm", Rev. 2.6 e, 39 pages (a search snippet
  dated it 2008). **A smaller head of the same family, not the hurrySCAN 25.**
- URL (viewer): https://www.manualslib.com/manual/2601211/Scanlab-Hurryscan-10.html?page=N
- Viewer reading only.

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Word rate | | three 20-bit words every 10 µs | | "3 control bits, 16 data bits, 1 parity bit" | 7 |
| Head supply | | ±15 V | ±(15 + 1.5) V | per pole | 23 |
| Supply current | | | 3 A per pole | hurrySCAN 10 | 23 |
| Supply ripple | | | 10 mVpp | | 23 |
| Potential difference, supply ground to control computer ground | | | ±5 V | "should be no more than" | 23 |
| Data cable length | | | 10 m ("should not be longer than") | | 24 |
| Data cable length | | | 20 m ("must not exceed") | with `set_piso_control` | 24 |
| PosAck window | | | 0.5 % | "PosAck = 1 signifies that the difference between the set value and the real position is less than 0.5%" | 9 to 11 |
| Electrical levels, termination, thresholds | | | | **not stated**; p. 34 gives only "Control: XY2-100 Standard" | 34 |

- P. 7: "Data transmission follows the XY2-100 protocol." "Every 10 µs, three 20-bit words (3
  control bits, 16 data bits, 1 parity bit) are transmitted serially as differential signals."
  The head returns a status signal.
- P. 8: "Scanner 1 deflects the beam in the Y direction," and "Scanner 2 in the X direction"; the
  calibration table's column heads are "Y bit-Value (CHAN1)" and "X bit-Value (CHAN2)". So on
  this sibling head CHAN1 is Y and CHAN2 is X. Two viewer readings agree; the channel-to-axis
  link comes from those column heads. Calibration values 1311 / 32768 / 64225.
- Pp. 9 to 11, the three status signals: PWROK (0 at power-up, 1 after a few seconds; the laser
  must be turned off if it does not switch to 1), TempOK, PosAck. Two-stage temperature
  protection: first TempOK goes to 0; then the output stage switches off and PowerOK goes from 1
  to 0, and "the scanner's position is stationary and no longer under programmatic control";
  automatic restart after cooling.
- P. 23: DIGITAL IN pin table is the same as B1.1 (no GND on DIGITAL IN). Figure 10 caption:
  "Connect the power supply's GND connector and the PC ground to the mains's grounding wire (PE)."
  This caption and the ±5 V limit are the only statements found about how the controller's
  ground and the head's ground are related.
- P. 24, "Data Cable Guidelines": up to six twisted pairs, coaxial copper braided shield, metal
  housings, ferrite ring; lengths as in the table.
- P. 28: switch-on order is PC/controller, then head power supply, then laser; the reverse for
  switch-off. "Otherwise there is the risk that the laser beam might be deflected in an arbitrary
  direction."
- **Not found in this manual: what the head does when the clock stops, when a line is undriven,
  or when frames are invalid.**

### B1.8 [OTHER MAKER] Novanta (Cambridge Technology) ScanMaster Controller manual, Appendix F

- Maker: Novanta / Cambridge Technology. A controller that drives XY2-100 heads; not SCANLAB.
- Document: ScanMaster Controller (SMC) hardware reference manual, document 1040-0011, revision
  history through Rev. K (April 2022), 103 pages. Appendix F "XY2-100 Protocol Interface",
  printed pp. 88 to 91 (PDF pp. 97 to 100).
- URL: https://novantaphotonics.com/wp-content/uploads/2022/04/SMC-Hardware-Reference-Manual.pdf
- Read from the PDF.

| Parameter | Min | Typ | Max | Conditions | Page (printed / PDF) |
|---|---|---|---|---|---|
| Signaling | | "differential 3.3-5V TIA/EIA-422-B" | | | 88 / 97 |
| Setup, sync and data before the falling clock edge | 50 ns | | | "must observe a 50ns setup and 50ns hold" | 88 / 97 |
| Hold, sync and data after the falling clock edge | 50 ns | | | same sentence | 88 / 97 |
| Clock frequency | | 2 MHz nominal | | 20 cycles per frame | 89 / 98 |
| Cable length drawn in the timing figure | 1 m | | 100 m | "XY2-100 Cable 1M – 100M length" | 90 to 91 / 99 to 100 |
| Supply pins on its DB-25 | | | | V+ on 9, 22, 10 ("+15V to +24V (not supplied by SMC)"); GND on 23, 11, 24 ("Common reference for V+ and V-"); V− on 12, 25, 13 | 88 / 97 |
| Termination resistance, receiver threshold, common-mode range for XY2-100 | | | | **not stated in Appendix F** | |

- "Signaling is differential 3.3-5V TIA/EIA-422-B. Sync and data are sampled on the falling edge
  of the clock and must observe a 50ns setup and 50ns hold. The voltage of a logical "1" is
  V+LINE >V-LINE." (88 / 97)
- "The Clock is transmitted by the position data generator, 20 cycles per frame. Its nominal
  frequency is 2MHz." (89 / 98)
- "The frame Sync is a single logical "0" pulse, once per frame, transmitted by the position data
  generator one clock cycle prior to the first bit of the frame." (89 / 98)
- Data word: "3-bit control code, one 16-bit position word (unsigned, MSB first), and a parity
  bit (even parity)". Control code 001 is the only one supported. (89 / 98)
- "Improper control codes, parity error, or a missing sync on the 21st clock cycle will cause the
  position data word for the affected channel to be discarded." (89 / 98) This is Novanta's
  statement of the protocol rule; it is not a SCANLAB statement about the hurrySCAN.
- "The Status Data is a 20-bit serial data stream consisting of a 3-bit control code, one 16-bit
  status word, and a parity bit (even parity). The SMC latches the Status received from the Scan
  Head on the falling edge of the 2MHz CLK." (90 / 99)
- Figure 52 (timing diagram): the STATUS row is drawn twice, labeled "Early timing" and "Legacy
  GSI timing", the second roughly half a clock period later. Caption notes: "Timing shown at the
  Controller card to XY2-100 interface". **No numeric clock-to-status delay is given.**
- Status word, 2-axis format, as Novanta's table gives it (91 / 100):

| Field | Meaning |
|---|---|
| C2 C1 C0 | 0 1 1 |
| S15 | Power Status |
| S14 | Temperature Status |
| S13 | In-field |
| S12 | X Position Acknowledge |
| S11 | Y Position Acknowledge |
| S10 | 1 |
| S9 | 0 |
| S8 | 1 |
| S7 to S0 | repeat of S15 to S8 |
| Par | "x (no parity)" |

  The X and Y Position Acknowledge bits are in the opposite order to SCANLAB's RTC manuals (B1.4,
  B1.5), and S13 is "In-field" here but reserved there.
- A line elsewhere in this manual, "RS-422 differential, 110-ohm termination, optional 887-ohm",
  is about its encoder inputs, not XY2-100. It is not used here.

### B1.9 [OTHER MAKER] Newson XY2-100 technical data sheet

- Maker: Newson (rhothor deflection systems; not SCANLAB).
- Document: "rhothor X7 I/O configuration: XY2-100 Technical Datasheet", "Revision 0703", 2 pages.
- URL: http://www.newson.be/doc.php?id=XY2-100
- Read from the PDF.

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Clock frequency | | 2 MHz | | 2 Mbit/s, 100 kwords/s | 2 |
| Data-in setup time tDS | 50 ns | | | before the falling clock edge | 2 |
| Data-in hold time tDH | 100 ns | | | after the falling clock edge | 2 |
| Levels, termination | | | | not stated | |

- "The clock signal runs at a frequency of 2 MHz. When it goes high, the data bit changes. When
  it goes low, the data bit is sampled by the deflection system." (p. 2)
- "The SYNC bit goes high when the first bit can be sent. It remains high for 19 bits and goes
  low when the parity can be sent." (p. 2)
- "The status bit is sent by the deflection system, it is not synchronised with the SENDCK
  input." (p. 2) This describes Newson's own head.
- Pin 13 on its DB-25: "REF_IO Reference I/O, connect with GND of controller board." (p. 1) On
  the hurrySCAN sheet (B1.1), pin 13 is DO NOT CONNECT.

### B1.10 [OTHER MAKER] RAYLASE MINISCAN III manual

- Maker: RAYLASE GmbH (not SCANLAB).
- Document: MINISCAN III 2-axis deflection unit manual, MN117-en, v1.0.6 (2021/04).
- URL: https://www.raylase.de/_Resources/Persistent/c/c/4/b/cc4b79ce63e94024085765240e8136d720681100/Manual_2_Axis_MS-III_v1.0.6.pdf
- Read from the PDF; Figure 7 on p. 25 was rendered.

"Specifications XY2-100" (p. 23). This is the only kind of document found that gives input
levels and termination for an XY2-100 head.

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Differential inputs: voltage | 0 V | | 5 V | "0 to 5 V" | 23 |
| Differential inputs: threshold | | ±200 mV | | | 23 |
| Differential inputs: hysteresis | | 35 mV | | | 23 |
| Differential inputs: impedance | | 120 Ω | | | 23 |
| Differential inputs: ESD protection | | ±15 kV | | | 23 |
| Differential outputs (status): differential output voltage | 2 V | 2.6 V | 4 V | "at 120 Ω termination" | 23 |
| Differential outputs: common-mode output voltage | | 1.5 V | 2 V | | 23 |
| Differential outputs: ESD protection | | ±15 kV | | | 23 |

- DB-25 on this head (p. 23): 1/14 −/+SENDCLOCK; pins 9, 10, 22 VPOWER; pins 11, 23, 24 "Signal
  GND"; pins 12, 13, 25 "Power GND".
- "The connector housing is connected to the product housing, but not to Power GND or Signal
  GND." (p. 23)
- "Power GND and Signal GND are electrically isolated." (p. 23)
- Figure 7 (p. 25): a SIGNAL GND wire runs between control card and deflection unit; notes "Do
  not connect signal GND to shield", "Galvanic isolation" inside the deflection unit, and "Signal
  GND and shield/case and Power GND are not connected internally".

### B1.11 [OTHER MAKER] RAYLASE SUPERSCAN IV manual

- Maker: RAYLASE GmbH (not SCANLAB).
- Document: SUPERSCAN IV manual, MN105-en, v1.0.12 (2022/10).
- URL (distributor-hosted): https://www.edmundoptics.com/document/download/537665
- Read from the PDF.

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Inputs: voltage | 0 V | | 5 V | | 27 |
| Inputs: threshold | | ±200 mV | | | 27 |
| Inputs: hysteresis | | 150 mV | | | 27 |
| Inputs: impedance | | 120 Ω | | | 27 |
| Inputs: ESD protection | | ±15 kV | | | 27 |
| Outputs: level low | | | 0.6 V | at 40 mA | 27 |
| Outputs: level high | 2 V | | | at 40 mA | 27 |
| Outputs: ESD protection | | ±10 kV | | | 27 |

- Signal GND on pins 11, 23, 24 (p. 27).
- Behavior with a faulty clock (p. 18, LED "Par Err"): "Flashes for each parity error"; "On
  continuously if the clock or sync signals of the interface are faulty." What the mirrors do is
  not stated on that page.

### B1.12 [OTHER MAKER] ScannerMAX Mach-DSP manual

- Maker: ScannerMAX (Pangolin). A servo driver with an XY2-100 input; not SCANLAB.
- Document: "Mach-DSP" user's manual, February 2022, MACH-DSP-9021.
- URL (distributor-hosted): https://edmundoptics.eu/document/download/529258
- Read from the PDF.
- Signals "must change on the low-to-high transition of the clock; signals are observed by the
  Mach-DSP on the high-to-low transitions of the clock." (PDF p. 12, repeated p. 14)
- Frame sync must be low again by the 20th clock, "otherwise a Frame Sync Error will occur, and
  data will not be communicated" (PDF p. 15).
- "great inconsistency among XY2-100-based equipment" on the use and even the presence of the
  Status signal (PDF p. 13).
- Its daughterboard provides "XY2-100-compatible differential signaling with RS-422 voltage
  levels" (PDF p. 17).

### B1.13 What was not found for the hurrySCAN 25 itself

Stated plainly, after reading the SCANLAB documents above:

- **Electrical levels of the head's inputs** (RS-422 or RS-485, input voltage range, threshold,
  common-mode range): not found in any SCANLAB document read. SCANLAB says only "differential
  signals" (B1.7, sibling).
- **Termination resistance inside the head**: not found in any SCANLAB document read. 120 Ω is
  RAYLASE's figure for RAYLASE heads (B1.10, B1.11).
- **STATUS output driver** (type, levels, whether it needs termination at the controller): not
  found for SCANLAB.
- **Which clock edge the head uses to put out STATUS, and the delay**: not found for SCANLAB. The
  only SCANLAB hint is that the controller's status sampling has to be shifted for cables over
  about 12 m (B1.4) or by jumper for cables over 20 m (B1.5). Novanta's controller latches status
  on the falling clock edge and draws two timing variants without a number (B1.8).
- **Behavior with no clock, an undriven line or invalid frames**: not found for SCANLAB. The
  nearest SCANLAB statements are the switch-on order warning (B1.7, p. 28) and the description of
  the over-temperature shutdown (B1.7, pp. 9 to 11). Other makers: frame discarded (B1.8), error
  LED (B1.11), frame sync error (B1.12).
- **The hurrySCAN 25's own manual and data sheet**: not fetched (see the end of this file), so
  supply current, start-up time and any head-specific notes for the 25 mm head are not here. The
  3 A per pole in B1.7 is the hurrySCAN 10's.
- **A signal-ground connection between controller and head**: the exact-model sheet gives none
  on DIGITAL IN (B1.1), and SCANLAB's cable drawings show six pairs plus the braided shield
  (B1.4, B1.5). SCANLAB's sibling manual limits the ground difference to ±5 V and bonds both
  grounds to PE (B1.7). Other makers do provide a signal GND or reference pin (B1.8 to B1.11).

## B2. Laser: IPG YLR-400-SM-EOS

### B2.0 What the repo says the laser is (read-only, branch `study/scan-controller-rev-a1`)

- `desktop-lpbf/fast-track/control/README.md`: the laser is an **IPG YLR-400-SM-EOS** (label
  200-240 V 10 A), "a 2015 EOS OEM laser whose panel shows INTERLOCK, MODULATION INPUT and RESET
  connectors instead, so the guide gives the functions to look for, not the pins". Its section 5
  table gives the gate (modulation) as "5-24 V CMOS, 6 mA sink, 20 µs, ≤ 50 kHz" and the analog
  power input as "1-10 V = 10-100 %, 1 mA, 100 µs; needs EEC". It cites IPG's YLR-series user
  guide (24-pin generation), pp. 43-45 and 56-64 of the copy at
  https://manualedistruzioni.it/ipg/measuring-instrument/ylr-series/user-manual/20cai . It also
  says "NIST measured 50-60 µs on a YLR-1000-SM" (the repo's statement; not checked here).
- `scan-controller/design/spec.md`, section 4: connector J3 carries "GATE+, GATE− (GND_L), AOUT,
  AGND (GND_L) to the laser's BNC MODULATION INPUT and DA-15 ANALOG CONTROL (issue 549)"; gate
  "5-24 V CMOS, 6 mA sink, 20 µs, ≤ 50 kHz"; analog "1-10 V = 10-100 %, 1 mA (≈ 10 kΩ), 100 µs".

**No public interface document for the EOS OEM variant (BNC MODULATION INPUT, DA-15 ANALOG
CONTROL) was found.** Everything below is for sibling lasers with the 24-pin interface. The pin
numbers below therefore do not apply to the FT-1 unit's BNC and DA-15, and whether its inputs
have the same electrical design is not documented publicly.

### B2.1 [SIBLING, generic series] IPG "YLR-SERIES USER GUIDE"

- Maker: IPG Photonics.
- Document: "YLR-SERIES USER GUIDE", P21-010078, REV. A, 02/07/2012, DCO 524, 102 pages.
- URL: http://docshare04.docshare.tips/files/25907/259076862.pdf (a document-sharing copy). The
  repo's manualedistruzioni.it link shows the same document (same number, revision and date).
- Read from the PDF; Table 4 was rendered and matches the text.

Table 4, "24-pin Connector Pinout" (printed p. 30, PDF p. 44). Column heads: PIN, SIGNAL NAME,
SIGNAL TYPE, SIGNAL LEVEL, SIGNAL DRIVE, TYPICAL RESPONSE TIME, DESCRIPTION.

| Parameter | Min | Typ | Max | Conditions | Page (printed / PDF) |
|---|---|---|---|---|---|
| Pin 15 "Modulation +", digital input: signal level | 5 V | | 24 V | level "CMOS to 24 VDC"; description "5 -24 VDC Input" | 30 / 44 |
| Pin 15: signal drive | | 6 mA (sink) | | voltage at which this applies not stated | 30 / 44 |
| Pin 15: typical response time | | 20 µs | | | 30 / 44 |
| Pin 16 "Modulation -" | | | | "Return for signal on pin 15" | 30 / 44 |
| Pin 12 "Analog Input to Control Current": signal level | 1 V | | 10 V | "Analog Input 1-10 VDC = 10 – 100% Setpoint" | 30 / 44 |
| Pin 12: signal drive | | 1 mA (sink) | | voltage at which this applies not stated | 30 / 44 |
| Pin 12: typical response time | | 100 µs | | | 30 / 44 |
| Pin 13 "Analog Output Power Monitor" | 0 V | | 5 V | 11 mA (source), 20 µs; "Analog Output 0-4 VDC = 0 - Pnom" | 30 / 44 |
| Pin 14 "Isolated Analog Com" | | | | "Return for signals on pins 12, 13" | 30 / 44 |
| Pins 17 "Guide Control", 18 "Emission Enable", 21 "Error Reset": digital inputs | | 6 mA (sink) | 24 V | "CMOS to 24 VDC"; 120 ms; positive edge | 30 / 44 |
| Pins 19, 22, 23, 24: digital outputs | | 24 VDC | 100 mA (source) | 120 ms | 30 / 44 |
| Pin 20 "System Common" | | | | "Return for signals on pins 17-19, 21-24" | 30 / 44 |
| Pins 1 to 4, interlock | | 24 VDC | < 1 A | contact closure; < 500 ms | 30 / 44 |
| Interface cable length | | | 30 m | "The minimum wire gage is 18AWG at 15 meters (30 meters maximum regardless of gauge)" | 29 / 43 |

- Interlock (pins 1 to 4): "The 24VDC signal will be isolated from the laser system." (30 / 44)
- Cable (printed p. 29): "the wiring and/or cabling must have an overall shield", terminated at
  the unit.
- Modes (printed pp. 34 to 35): "Modulation Mode ... Laser emission is turned on/off by the
  user-generated "modulation" signal applied to pins 15-16". "External (Analog) Power Control:
  The value of pump LD current value is controlled by the voltage applied between pins 12 and 14".
- Commands (printed pp. 42 to 43): EMOD / DMOD "Enables/Disables the modulation control input";
  EEC / DEC enable/disable the external (analog) control input; ELE / DLE enable/disable hardware
  emission control (pin 18: "To use this pin external emission control must be enabled (ELE
  command)"); EGM / DGM gate mode; EMON / EMOFF emission on/off.
- Status bits from the STA command (printed p. 48): bit 2 emission on or starting; bit 3 high
  back reflection; bit 4 external control mode; bit 12 modulation enabled; bit 15 "Emission is in
  3 second start-up state (in ON position of the keyswitch only)"; bit 18 hardware emission
  control.
- Printed p. 23: the specifications are in the model's own "SPECIFICATION YTTERBIUM FIBER LASER"
  document, which is not public for this model.

**Not stated in this guide** (the text was searched): logic threshold of the modulation input;
its input resistance; its maximum input voltage beyond "to 24 VDC"; its polarity beyond "5 -24
VDC Input"; what the laser does with the modulation input open; optical rise and fall times;
maximum modulation frequency (no "50 kHz" in the guide); input resistance of the analog input;
its accuracy or linearity; its maximum voltage; what the laser does with the analog input open,
at 0 V, or anywhere below 1 V; any isolation voltage, and whether "Modulation -", "Isolated
Analog Com" or "System Common" are connected to the chassis or to each other.

On isolation, what the guide does give: the analog return is named "Isolated Analog Com"; the
modulation input has its own return (pin 16), separate from "System Common" (pin 20); the
interlock sentence quoted above.

### B2.2 [SIBLING, generic series] [VIEWER] newer edition of the IPG YLR-series user guide

- Maker: IPG Photonics.
- Document: YLR-series user guide, a later edition with section-numbered pages, 188 pages.
- URL (viewer): https://www.manualslib.com/manual/1808216/ (viewer pages for Table 2-6).
- Viewer reading only.
- Table 2-6 (pp. 2-19 to 2-20) has the same rows: modulation "5 to 24 VDC", 6 mA (sink).
- Note under the table: "Connector housing is EMC rated and is the intended connection point for
  the shielding of the customer's cabling."
- P. 2-32: sub-modes worded as in B2.1.
- The viewer reading gave 20 µs for the analog input's response time. The 2012 edition's PDF
  (B2.1) says 100 µs. The PDF reading is the firmer one.

### B2.3 [SIBLING, older and smaller model] IPG Laser GmbH YLR-200-AC user's guide

- Maker: IPG Laser GmbH.
- Document: "YLR-200-AC Ytterbium Fiber Laser User's Guide", Rev. Date 08-12-2009, 32 pages.
- URL (forum-hosted copy): https://cdck-file-uploads-europe1.s3.dualstack.eu-west-1.amazonaws.com/arduino/original/4X/c/e/d/cedf75e1465238bce92e097eb50a055160b63a16.pdf
- Read from the PDF.

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Pin 12, analog input to set the current | 1 V | | 10 V | "1 V – 10 % of max. current; 10 V – max. current." | 17 |
| Pin 14 "Analog Common" | | | | "Return for signal on 12." | 17 |
| Pin 15 "Modulation +" | | 24 VDC | | "24 VDC Input." | 18 |
| Pin 16 "Modulation -" | | | | "Return for signal on pin 15." | 18 |
| Pin 18 "Emission Enable" | | 24 VDC | | "24VDC Input. Edge sensitive." | 18 |
| Pin 20 "Common" | | | | return for 18, 23, 24 | 18 |
| RS-232 | | 57600 baud, 8N1 | | | 20 |

- Pins 13, 17, 19, 21, 22 are "Reserved": "Should be disconnected from each other and from other
  pins of the connector." (p. 18)
- Modes (p. 19): Modulation Mode "is intended for pulse operation"; switching the pump current on
  and off "is performed by means of modulation signal", after emission has been enabled by
  command or pin 18. External Control: the current is set by the analog input, and switching on
  and off "is performed as in previous mode".
- "If External Control is selected the Modulation will be automatically enabled." (p. 23)
- Commands EMOD / DMOD, EEC / DEC (p. 22). Status bit 12: "0 = Modulation Disabled, 1 =
  Modulation Enabled" (p. 21).
- Not stated: thresholds, input resistance or current, response times, behavior below 1 V or
  with an input open, isolation.

### B2.4 [SIBLING] IPG data sheets: modulation frequency

| Document | Value | Models | URL |
|---|---|---|---|
| "YLR-SM FIBER LASER 2012 SERIES" (dated 01/12), p. 2 (rendered) | "Max. Modulation Frequency, kHz": 50 | YLR-100/300/500 (AC/WC) | http://download.rockweld.cz/IPG-Laser/PROSPEKT/YLR_SM_Series_IPG.pdf |
| same | 5 | YLR-1000-Y12 | same |
| 2007 YLR-SM sheet (PDF created 2007-08-31) | "Direct Modulation kHz": 0-50 | YLR-50/100/200 | https://www.laser-concierge.com/productsearch/welding/IPG/img/YLR_SM/IPG_YLR_SM.pdf |
| same | 0-5 | YLR-500-SM, YLR-1000-SM | same |
| IPG "YLR Series (Rack Mounted CW Ytterbium Fiber Lasers)" (PDF dated 2016-09-18) | Modulation Frequency 0 – 50 kHz; Power Tunability 10 – 100 % | range includes 400-WC/AC | https://5.imimg.com/data5/AG/KX/MY-64407355/mid-power-laser-sources-ylr-100-watt-2-kw-in-cw.pdf |
| "YLR-1070 Series" (1.6.1 R6 3/18), distributor copy | Modulation Frequency 0-50 kHz; Power Tunability 10-100 % | "Available at 100, 200, 300 or 400 W" | laserlabsource.com copy |

- The 2007 sheet also says "Standard Interfaces: Digital I/O, Analog" and "ability to directly
  modulate laser up to 50kHz".
- **None of these sheets gives optical rise or fall times**, an analog input resistance or an
  accuracy figure. Every sheet lists power tunability as 10 to 100 %, not from 0.
- A web search for rise/fall or switching times of YLR-SM lasers found no IPG YLR document that
  gives them. (One search snippet, not opened and for a different family, a YLS-500, listed
  switching times of 37.2 µs on and 17.2 µs off. Unverified.)

### B2.5 What was not found for the laser

- Any interface document for the **YLR-400-SM-EOS** itself: its BNC MODULATION INPUT levels,
  threshold, input resistance and isolation; its DA-15 ANALOG CONTROL pin-out; whether its analog
  input is 0-10 V or 1-10 V.
- For YLR lasers in general: the modulation input's threshold and input resistance (only "5 -24
  VDC Input", "6 mA (sink)"); the analog input's resistance and accuracy (only "1 mA (sink)");
  optical rise/fall times (only the 20 µs and 100 µs "typical response time" entries, and the
  data sheets' modulation frequency limits); the behavior with the analog input open or at 0 V;
  the behavior with the modulation input open; whether the control inputs are isolated from the
  chassis, and to what voltage (only the pin name "Isolated Analog Com" and the separate returns).

## B3. O2 analyzer alarm relay

### B3.1 [EXACT] Alpha Omega Instruments Series 3000 manual

The repo's `desktop-lpbf/fast-track/control/README.md` names the trace analyzer: Alpha Omega
Series 3000.

- Maker: Alpha Omega Instruments.
- Document: "Series 3000 Trace Oxygen Analyzer User Manual", Rev 4.0619, June 2018, 71 pages.
- URL (distributor-hosted): https://core.instrumart.com/assets/Alpha-Omega-Series-3000-Manual.pdf
- Read from the PDF.

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Alarm relay contact rating | | | 10 A | at 30 VDC and 115/230 VAC; SPDT Form C | printed 8 (section 2.2.3) and the specification table |
| Minimum switching (wetting) current | | | | **not stated**; relay maker and model not named | |

- "four single pole double throw (SPDT) relays with Form C contacts rated at 10 amperes @ 30 VDC
  and 115/230 VAC" (section 2.2.3).
- Specification table: "Three (3) SPDT Form C contacts rated 10 A @ 30 VDC/115/230 VAC. User
  selectable for fail-safe or non fail-safe."
- Terminals: Alarm 1: 26 COM, 27 NO, 28 NC; Alarm 2: 23, 24, 25; Alarm 3: 20, 21, 22; Status:
  17, 18, 19.
- Table 1.0, contacts shorted in alarm: fail-safe ON: NC to COM; fail-safe OFF: NO to COM.
  Section 3.3.1: fail-safe is set by DIP switches; factory setting OFF.

### B3.2 Relay makers' minimum loads for typical PCB relays (not the analyzer's own relay)

One line each, from the makers' data sheets:

| Relay | Rated carry current (Omron) or rated current (Finder) | Minimum load as the maker states it | Document, page | URL |
|---|---|---|---|---|
| Omron G5LE (10 A power relay) | 10 A | "Failure rate (P level) (reference value)": 100 mA at 5 VDC | Cat. No. K100-E1-08, p. 2 | https://omronfs.omron.com/en_US/ecb/products/pdf/en-g5le.pdf |
| Omron G2R, 1-pole standard | 10 A | 100 mA at 5 VDC | Cat. No. K013-E1-20, p. 5 | https://omronfs.omron.com/en_US/ecb/products/pdf/en-g2r.pdf |
| Omron G2R, 2-pole | 5 A | 10 mA at 5 VDC | same, p. 5 | same |
| Omron G2R, 1-pole bifurcated contact | | 1 mA at 5 VDC | same, p. 5 | same |
| Omron G5V-1 (signal relay, "Single crossbar (Au-alloy + Ag)" contact) | not read | 1 mA at 5 VDC | Cat. No. K048-E1-07, p. 2 | https://omronfs.omron.com/en_US/ecb/products/pdf/en-g5v_1.pdf |
| Finder 40.31 / 40.51 (AgNi) | 12 A (footnoted in the sheet) | "Minimum switching load mW (V/mA)": 300 (5/5) | 40 Series, p. 3 | https://cdn.findernet.com/app/uploads/S40EN.pdf |
| Finder 40.52 (AgNi) | 8 A | 300 (5/5) | same, p. 3 | same |
| Finder 40.61 (AgNi) | 16 A | 500 (10/5) | same, p. 3 | same |
| Finder 40.62 (AgNi) | 10 A | 300 (5/5) | same, p. 4 | same |

Omron's figure is a reference value measured at 120 operations per minute (G5LE, p. 2).

## B4. Mean Well SDR-240-24: overload behavior (one line, added on request)

- Maker: MEAN WELL. Document: SDR-240 series specification, footer "File Name:SDR-240-SPEC
  2026-11-30", 4 pages. URL: https://www.meanwell.com/Upload/PDF/SDR-240/SDR-240-SPEC.PDF . Read
  from the PDF, p. 1.

| Parameter | Min | Typ | Max | Conditions | Page |
|---|---|---|---|---|---|
| Rated current, SDR-240-24 | | 10 A | | 24 V, 240 W | 1 |
| Peak current | | | 15 A | peak power "360W (3sec.)", see the sheet's Note 6 (not read) | 1 |
| Overload, 110 to 150 % of rated output power | | | | runs for more than 3 s, then the output shuts down, with auto-recovery | 1 |
| Overload, above 150 % of rated power | | | | constant current limiting, auto-recovery within 2 s; may shut down if over 2 s | 1 |

- "Normally works within 110 ~ 150% rated output power for more than 3 seconds and then shut
  down o/p voltage with auto-recovery" (p. 1, OVERLOAD).
- ">150% rated power, constant current limiting with auto-recovery within 2 seconds and may
  cause to shut down if over 2 seconds" (p. 1, OVERLOAD).
- The sheet does not use the word "hiccup", and gives no current figure other than the
  percentages of rated power (150 % of 240 W is 360 W, 15 A at 24 V, which equals its peak
  current line).

## Not fetched

- SCANLAB hurrySCAN 25 (or hurrySCAN II / 20 / 30) installation and operation manual, and the
  hurrySCAN data sheet and product page: scanlab.de returned 403 or 404 for everything except the
  two pin-out sheets.
- The PDFs of the SCANLAB RTC4, RTC5 and RTC6 manuals and of the hurrySCAN 10 manual: read only
  through web viewers (marked [VIEWER]). Two other manual sites blocked the reader.
- Any interface document for the IPG YLR-400-SM-EOS, and the model's "SPECIFICATION YTTERBIUM
  FIBER LASER" document.
- An IPG specification for a YLR-1000-K seen in search results (a reseller-hosted PDF): not
  opened, for lack of time.
- Two older IPG guides: one host's TLS certificate chain could not be verified (not bypassed),
  the other returned 404.
- A later revision (2023) of the Novanta manual: 404. The 2022 revision was read.
- Two Alpha Omega Series 3000 data sheets and one IPG YLR-200-1030 sheet were downloaded but not
  read.
- A "SCANLAB XY2-100 protocol specification" as such: none was found on the public web. The
  protocol descriptions here come from SCANLAB's controller and head manuals and from other
  makers.
