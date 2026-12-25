# Parts: footprint, pin 1, polarity and rotation of every fitted part

Item 3 of the round 2 layout review (PR 653). The board is round 2 (`../../../round2/round2.kicad_pcb` and
`rev-a1-round2-gerbers.zip` beside it). The BOM and CPL are rev A's released files
(`../../../../kicad/out/jlc/scan-controller-bom.csv` and `scan-controller-cpl.csv`). That is 190 fitted parts on 84 BOM
lines with 77 LCSC numbers. Checked on 2026-12-25.

**Nothing found here should stop an order.** No part is turned, reversed or off its pads. Every pin table read from
a maker's data sheet agrees with the schematic. Round 2's connector holes match the maker's drawings and are in the
order files.

Each statement below is marked **[verified]** (measured or read in this run; the method is named) or **[suspected]**
(a judgment that was not measured).

## What was checked

| # | Check | Result |
|---|---|---|
| 0 | Board pad nets against a fresh netlist of rev A's schematic (kicad-cli 9.0.8) | Pass. 226 of 226 footprints, no pad on a different net |
| 1 | Rev A's board against round 2's board, footprint by footprint | Pass. No footprint moved, turned or changed. The only pad changes are J1, J3 and J4 (hole and pad size) and A1's TP2 and TP3 (paste removed). So rev A's CPL still fits round 2 |
| 2 | JLC's library footprint for each LCSC number, placed from its CPL row | Pass. 190 of 190 land on their pads. 186 have the same pad numbers as ours. The other 4 differ in pad names only (A1, J2, SW2, U30) |
| 3 | Where JLC's pad 1, and JLC's cathode or "+" pad, land | Pass. Pad 1 lands on our pad 1 for 187 parts. D5, D6 and D9 are explained below. The cathode or "+" lands on the right pad and net for all 22 two-pad polarized parts |
| 4 | Maker's data sheet pin table against our symbol's pin names and nets, pin by pin | Pass. 65 parts (34 LCSC numbers) agree. Nine more (the seven connectors, SW2 and L1) agree with the maker's drawing. No net has two push-pull outputs. No input is left open |
| 5 | The pin names in JLC's own library symbol against ours and the data sheet's, pad by pad | Pass. 241 pins on 28 part types. 184 names are the same, and 57 differ in wording only (`lib_pin_names.csv`) |
| 6 | Silkscreen marks on round 2 | Pass. All 72 marked parts have the mark at pad 1, and no mark is within 0.15 mm of a pad. A1 has no mark |
| 7 | JLC's pads from the CPL against the mask and paste openings in the order Gerbers | Pass. 184 parts within 0.3 mm. The other 6 are land-pattern differences (finding 3) |
| 8 | JLC's library body outline against our body outline | Pass. Same side of the pads for all 190. No body is turned 180° relative to ours |
| 9 | Round 2's own changes against the makers' drawings and the order files | Pass. See "Round 2's own changes" |

How each check works:

- **Check 2** uses JLC's rule: the CPL's Mid X and Mid Y are where the library footprint's origin goes, and Rotation
  turns it counterclockwise, seen from the top, from the orientation drawn in JLC's library. Each library pad must
  fall on our pad of the same number. "Lands" means our pad covers at least half of JLC's pad rectangle, or, for a
  through-hole pad, the hole centers are within 0.15 mm. The lowest cover on a surface-mount pad is 0.70, and all
  through-hole centers match to 0.00 mm.
- **Other rotations:** the script also tries the other three. Judged by pad number, no other rotation fits any part,
  except that D5, D6 and D9 fit at a half turn. That is finding 1.
- **The convention itself** is taken from JLC's documentation, which the Dec 23 placement review cites. This run did
  not read that page again. Two things support it. The differences between CPL and board rotation come out as the
  usual ones by package: 0 for two-pad parts, 180 for the SOT families, 270 for SOIC, the optocouplers and the Pico
  (144 parts at 0, 23 at 180, 23 at 270). And JLC's body outlines land on our body outlines (check 8).
- **Check 4** uses pin tables typed in from each data sheet (`scripts/datasheet_pins.py`, with the page or figure
  named). Ground pins must sit on a ground net, supply pins on a supply net, and the symbol's pin name must mean the
  same as the data sheet's.
- **Check 7** cannot use pad names, because the Gerbers carry no pad attributes. It compares positions only.

## Findings

None of these needs a change before ordering.

1. **D5 and D9 (red) and D6 (yellow): JLC numbers these LEDs the other way round.** [verified]
   - **Where:** D5 at (100.7, 41.0) mm, D6 at (86.1, 11.2), D9 at (91.5, 79.1), in KiCad's coordinates.
   - **What:** JLC's library has pad 1 as the anode for C2286 and C2287. KiCad has pad 1 as the cathode. For the green
     LED (C12624), JLC's pad 1 is the cathode, as in KiCad.
   - **The CPL is right.** JLC's cathode pad lands on our cathode pad: `GND` for D5 and D6, `GND_L` for D9. This was
     checked three ways: the pin names in JLC's symbol, the "+" and "−" drawn in JLC's footprint, and KENTO's drawing
     (terminal 1 is "+", and the green mark is the cathode).
   - **Read again by the reviewer** from JLC's library records: for C2286 and C2287, pad 1 is at +0.75 mm and its
     symbol pin is named A, pad 2 is at −0.75 mm and named K. For C12624, pad 1 is at −0.75 mm and named K. So all
     three are drawn with the cathode on the left, as KiCad's footprint is, and a CPL rotation equal to the board
     rotation puts the cathode on our pad 1.
   - **What could go wrong:** JLC's pin-1 dot is at the anode end for these three, the opposite end from the other
     nine LEDs and from our silkscreen bracket. Someone reading the placement preview could take the dot for a
     cathode mark.
   - **Smallest fix:** none on the board. If JLC offers to turn D5, D6 or D9, decline. See `fig/D5.png`.
   - **How sure:** high that the CPL is right. [suspected] A reversed indicator LED would only stay dark.
2. **A1 (Pico 2) has no pin-1 or USB-end mark on the silkscreen.** [verified]
   - Its orientation comes from the CPL and JLC's library. JLC's pad 1 lands on our pad 1 (`PERMIT_RB`, GP0), and
     the USB end points to the board's right edge (x = 166 mm).
   - **Smallest fix:** none needed for assembly. A mark could be added in the next revision.
3. **Land patterns differ in a few places. No joint moves.** [verified]
   - **U22** (SOT-89): JLC's pads are covered 0.78 or more by ours. Our tab is part of pad 2, and JLC draws a
     separate pad, so the centers differ by 2.5 mm while the copper overlaps.
   - **U30** (SOT-223): JLC calls the tab pad 4, and ours is pad 2. Both are VOUT, as the AMS1117 data sheet says.
   - **A1:** JLC's castellation pads reach about 0.4 mm further out than ours. JLC calls the three SWD pads 41 to 43,
     and ours are D1 to D3. Ours also has the four USB-shell pads that the Pico 2 data sheet asks for. JLC's has none.
   - **J2:** JLC calls the two board-lock pads 26 and 27, and ours are both "0".
   - **SW2:** JLC numbers the pads 1 to 4, and ours are 1, 1, 2, 2 (see "Other parts named in the request").
   - **U1, U25, C1:** different pad lengths, or a split paste pattern on U1's exposed pad. Cover is 0.78 or more.
4. **Some CPL points are not at the KiCad footprint's origin, on purpose.** [verified]
   - JLC's library origin is not always KiCad's. The CPL gives JLC's: U22 is 0.72 mm off KiCad's origin, A1 0.31 mm,
     U30 0.18 mm, U25 0.10 mm. That is why the pads land. Do not "correct" these rows.

## Round 2's own changes

### J1, J3 and J4: holes and pads

| | Maker's drawing (KEFA) | Round 2 | Rev A | JLC's library |
|---|---|---|---|---|
| J1, KF2EDGR-5.08-2P | pitch 5.08 ± 0.03, hole Ø1.60 +0.10/−0, pin 1.00 wide and 4.10 ± 0.30 long | pitch 5.08, hole 1.60, pad 2.4 × 3.6 | hole 1.40, pad 2.08 × 3.6 | pitch 5.08, hole 1.6, pad Ø2.5 |
| J3, KF2EDGR-3.81-4P | pitch 3.81 ± 0.03, hole Ø1.40 +0.10/−0, pin 0.80 × 0.80 and 3.70 ± 0.30 long | pitch 3.81, hole 1.40, pad 2.1 × 3.6 | hole 1.20, pad 1.8 × 3.6 | pitch 3.81, hole 1.3, pad Ø2.4 |
| J4, KF2EDGR-3.81-5P | same drawing as J3 | pitch 3.81, hole 1.40, pad 2.1 × 3.6 | hole 1.20, pad 1.8 × 3.6 | pitch 3.81, hole 1.6, pad Ø2.4 |

All of this is [verified]. The maker's drawings were read as images from the data sheets linked in the table at the
end, and read a second time by the reviewer (the "PCB layout" views give Ø1.60 +0.10/−0 at 5.08 mm and Ø1.40 +0.10/−0
at 3.81 mm, and the data tables give "PCB hole diameter" 1.6 and 1.4). The board numbers come from the KiCad board,
and `order_files.txt` shows the same numbers in the order files.

- **Hole:** round 2 drills the maker's nominal size for all three.
- **Pin in hole:** J3's and J4's pin is 0.80 mm square, 1.13 mm across its corners. The 1.40 mm hole leaves 0.27 mm.
  Rev A's 1.20 mm hole left 0.07 mm. J1's pin is 1.00 mm wide. If it is square (the usual form, not read from the
  drawing), it is 1.41 mm across its corners: the 1.60 mm hole leaves 0.19 mm, and rev A's 1.40 mm hole was smaller
  than the pin.
- **Ring:** 0.40 mm (J1) and 0.35 mm (J3, J4) across the narrow side, and 1.0 or 1.1 mm along the long side. Rev A
  had 0.34 and 0.30 mm.
- **Gap between neighboring pads:** 2.68 mm (J1) and 1.71 mm (J3, J4). Rev A had 3.00 and 2.01 mm.
- **Nearest copper on another net** (`conn_clearance.csv`, all four layers): 0.60 mm from J1's `+24V_IN` pad to the
  `GND` pour, and 0.30 mm from J3's and J4's signal pads to their own ground pour (`GND_L`, `0V_F`). These are the
  same as rev A, because the pours were refilled around the larger pads.
- **Other nets within 5 mm** (`conn_neighbors.csv`): for J1, `CHASSIS_E` (mounting hole MH3, 3.9 mm) and `+24V_F`
  (F1, 4.5 mm). For J3, none. For J4, `FA1` to `FA3` and `FL4` (4.35 mm), which are its own field side. So no copper
  of another isolated side is within 5 mm of these pads, and the larger pads change no isolation gap.
- **JLC's library** agrees for J1. For the 3.81 mm parts it is not consistent (1.3 mm for the 4-pin, 1.6 mm for the
  5-pin). Round 2 follows the maker.
- **In the order files:** the plated drill file has 1.6 mm × 2 and 1.4 mm × 9, at the pad centers. All four copper
  layers and both mask layers flash 2.4 × 3.6 mm and 2.1 × 3.6 mm ovals there.
- **Pin 1:** JLC's pad 1 lands on our pad 1 for all three, and the body is on the same side of the pins as ours.

One line outside this check: KEFA's 5.08 mm body is 12.2 mm deep with the pin row 1.3 mm from its back. Its front is
0.9 mm (maker's drawing) to 1.2 mm (JLC's library body) past our Phoenix outline, which ends at the board edge. That is
a fit question for the enclosure, not for assembly.

### A1: the Pico's test pads

- [verified] KiCad's footprint follows Figure 5 of the Pico 2 data sheet (section 3.2): test pads TP1 to TP6, four
  USB-shell pads, and paste at 163 % of the pad area.
- [verified] TP2 and TP3 are USB DM and DP (the test-point list in section 3.1). On our board they are 1.5 mm pads,
  0.5 mm apart, with no net.
- [verified] Round 2 removed their paste. The order's paste Gerber has no opening at TP2 or TP3, and one each at
  TP1, TP4, TP5 and TP6 (`order_files.txt`).
- [verified] The data sheet does not ask for these to be soldered: "For test points that are not used, it is
  acceptable to void any copper under these (with suitable clearance) on the carrier board." **So leaving TP2 and
  TP3 unsoldered is right.**
- Left over, not urgent: TP2 and TP3 are still bare copper pads. With no paste there is nothing to bridge them. In
  the next revision, delete the two pads or cover them with mask.
- TP1, TP4, TP5 and TP6 still get paste. Their pads have no net and are 1.0 mm or more apart. [suspected] Harmless.

### Other parts named in the request

- **J2 (DB-25):** [verified] JLC's pins 1 to 25 land on ours by number, hole centers to 0.00 mm. CONNFLY's layout
  (2.77 × 2.84 mm grid, 1.0 mm holes, 3.2 mm board-lock holes) is what the board has. The nets match the XY2-100
  pin-out in `../../../../design/spec.md`: clock 1−/14+, sync 2−/15+, X 3−/16+, Y 4−/17+, Z 5−/18+, status 6−/19+,
  all other pins open, shell on `CHASSIS`. The silkscreen has a pin-1 arrow above pin 1. It is only 0.5 mm wide, but
  it is in the silkscreen Gerber (`fig/J2_pin-1-end.png`). JLC's body outline is 18.3 mm deep against 21.1 mm in our
  footprint. That is the flange offset the Dec 23 review reported: the footprint is the variant with the pin rows
  9.90 mm behind the flange, and CONNFLY's part has 7.2 mm. The holes are the same, so it solders, but the flange's
  front face lands 1.16 mm inside the board edge, 2.2 mm short of where the box model has it. Confirmed later in this
  review from the drill file and CONNFLY's drawing: the main report's finding 13.
- **PS1** (rlt B0505S-1WR3) and **PS2** (EVISUN B0512S-1WR3): [verified] each maker's sheet gives 1 = input ground,
  2 = +Vin, 3 = 0 V out, 4 = +Vo. Ours are `GND`, `+5V`, `GND_H`, `+5V_H` (PS1) and `GND`, `+5V`, `GND_L`,
  `+12V_L` (PS2). JLC's pin 1 lands on our pad 1, the body is on the same side of the pins as ours, the holes are
  1.0 mm, and the silkscreen's cut corner is at pin 1 (`fig/PS1.png`).
- **C1:** [verified] "+" is on pad 1 (`+24V`). Three sources agree: the "+" and cut corners in JLC's footprint, the
  maker's drawing (positive terminal at the cut end of the base), and our silkscreen (`fig/C1.png`).
- **SW2:** [verified] XKB's drawing joins A to B and C to D, with the switch between the two pairs. JLC's pads A and
  B land on our two `BTN_RC` pads, and C and D on our two `GND` pads. A half turn gives the same circuit. The pads are
  where XKB's layout puts them (`fig/SW2.png`).
- **L1:** [verified] our pads (two of 1.7 × 5.7 mm, 2.8 mm apart) are Sunlord's recommended land pattern. It has no
  polarity.
- **Test points:** [verified] 24 bare 1.5 mm pads with copper and mask only, no paste. They are not in the BOM or the
  CPL, so nothing is placed on them.

## Not confirmed

1. **How JLC's feeders present each reel.** That cannot be seen from outside JLC. This check takes JLC's library
   footprint as JLC's reference for rotation, which is what JLC documents. JLC's own placement preview is the last
   check.
2. **J2's pin-out against the scan head's manual.** The board matches the pin-out written in `design/spec.md`, which
   cites SCANLAB and issue 549. The manual itself was not read in this run.
3. **Whether J1's pin is square.** Only its 1.00 mm width was read from KEFA's drawing. The hole is the maker's own
   figure either way.
4. **Pad names in the Gerbers.** The Gerbers carry no pad attributes, so the Gerber cross-check (check 7) compares
   positions only.
5. **Typing errors in the pin tables.** The tables were typed by hand from the data sheets. Two cross-checks cover
   this: JLC's own symbol names (check 5), and the Dec 23 reviews, which read the same data sheets on their own.
6. **Values and ratings.** The 117 two-pad parts with no polarity were checked for landing and size only.

## Compared with the Dec 23 reviews

These were read only after the checks above (`../../../../review/2026-12-23/pinouts-critical/`, `pinouts-rest/` and
`placement/`).

- **Same verdicts for every part.** That includes the LED numbering (finding 1), U22's and U30's tabs, A1's 0.31 mm
  origin offset, SW2, C1, PS1 and PS2.
- **Two of their findings are fixed in round 2,** and this run confirms both in the order files: the J1, J3 and J4
  holes, and the paste on A1's TP2 and TP3.
- **One difference:** their placement report says J2 has no silkscreen pin-1 mark. It has a small arrow above pin 1,
  in rev A and in round 2.
- **Their inductor data sheet** is the one used here for L1, because LCSC's own link returns a web page instead of
  the PDF.
- **Their bench checks still stand:** check D5, D6 and D9 with a meter in diode mode, and check that SW2 reads open
  between `BTN_RC` and `GND` before the first power-up.

## Table: one row per BOM line

Codes in the "How" column:

- **L**: JLC's library footprint, placed from the CPL row, lands on our pads. "Pads covered 0.87 or more" is the
  smallest share of any JLC pad that our pad covers.
- **T**: the maker's data sheet pin table agrees with our symbol's pin names and nets.
- **K**: JLC's library cathode or "+" pad lands on our cathode or "+" pad.
- **S**: the silkscreen mark is at pad 1.
- **G**: JLC's pads sit over the mask and paste openings in the order Gerbers.
- **B**: JLC's body outline is on the same side of the pads as ours.

"CPL - board" is the CPL rotation minus KiCad's rotation, in degrees. `parts_check.csv` has the same results with one
row per part, including every pin and its net.

| Refs | LCSC | Maker part | Our footprint / JLC's package | Pin 1 or polarity | Rotation | How | Data sheet |
|---|---|---|---|---|---|---|---|
| A1 | C41407547 | Raspberry Pi Pico 2 (Raspberry Pi) | RaspberryPi_Pico_SMD / COMM-SMD_L51.0-W21.0-P2.54_SC0916 | OK: pin 1 on our pad 1; pin table agrees; no silkscreen mark | OK: CPL - board = 270, pads covered 0.87 or more | L T G B | [link](https://datasheets.raspberrypi.com/pico/pico-2-datasheet.pdf): Figure 2 (pinout) and the test-point list in section 3.1; Figure 5 (SMT footprint) in section 3.2 |
| C1 | C45162 | RVT2A330M1010 (Honor Elec) | CP_Elec_10x10 / CAP-SMD_BD10.0-L10.3-W10.3-LS11.3-FD | OK: + on our pad 1 (+24V) | OK: CPL - board = 0, pads covered 0.83 or more | L T K S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/4ec4cfc2b89f173d2532ed891957b1a7.pdf?productCode=C45162): Dimensions Fig. 1: positive terminal at the chamfered end of the base |
| C2, C3 | C55151 | CL32B225KCJSNNE (Samsung Electro-Mechanics) | C_1210_3225Metric / C1210 | no polarity | OK: CPL - board = 0, pads covered 0.70 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C55151) |
| C4, C5, C20 | C12891 | CL31A226KAHNNNE (Samsung Electro-Mechanics) | C_1206_3216Metric / C1206 | no polarity | OK: CPL - board = 0, pads covered 0.77 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C12891) |
| C6 | C1604 | 0603B222K500NT (FH) | C_0603_1608Metric / C0603 | no polarity | OK: CPL - board = 0, pads covered 0.97 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/09fe2daf22580a99fa7fea93ccb20fb7.pdf?productCode=C1604) |
| C7 | C1613 | CL10B332KB8NNNC (Samsung Electro-Mechanics) | C_0603_1608Metric / C0603 | no polarity | OK: CPL - board = 0, pads covered 0.97 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C1613) |
| C8, C15-C17, C22-C31, C37-C39, C42, C45, C47, C48, C50, C53, C54, C64-C72 | C14663 | CC0603KRX7R9BB104 (YAGEO) | C_0603_1608Metric / C0603 | no polarity | OK: CPL - board = 0, pads covered 0.97 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/23ccee80ee542e7cf156a772bb589942.pdf?productCode=C14663) |
| C10, C18, C19, C33, C36 | C15850 | CL21A106KAYNNNE (Samsung Electro-Mechanics) | C_0805_2012Metric / C0805 | no polarity | OK: CPL - board = 0, pads covered 0.71 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C15850) |
| C14, C43, C63 | C106246 | CC0603JRNPO9BN102 (YAGEO) | C_0603_1608Metric / C0603 | no polarity | OK: CPL - board = 0, pads covered 0.97 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/4eca2bb4b507f1633db47e922d632b95.pdf?productCode=C106246) |
| C32 | C9192 | 1206B472K102NT (FH) | C_1206_3216Metric / C1206 | no polarity | OK: CPL - board = 0, pads covered 0.77 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/09fe2daf22580a99fa7fea93ccb20fb7.pdf?productCode=C9192) |
| C34 | C15850 | CL21A106KAYNNNE (Samsung Electro-Mechanics) | C_0805_2012Metric / C0805 | no polarity | OK: CPL - board = 0, pads covered 0.71 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C15850) |
| C35, C40, C41 | C28323 | CL21B105KBFNNNE (Samsung Electro-Mechanics) | C_0805_2012Metric / C0805 | no polarity | OK: CPL - board = 0, pads covered 0.71 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C28323) |
| C44 | C1653 | CL10C220JB8NNNC (Samsung Electro-Mechanics) | C_0603_1608Metric / C0603 | no polarity | OK: CPL - board = 0, pads covered 0.97 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C1653) |
| C46, C49 | C28323 | CL21B105KBFNNNE (Samsung Electro-Mechanics) | C_0805_2012Metric / C0805 | no polarity | OK: CPL - board = 0, pads covered 0.71 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C28323) |
| C52 | C14663 | CC0603KRX7R9BB104 (YAGEO) | C_0603_1608Metric / C0603 | no polarity | OK: CPL - board = 0, pads covered 0.97 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/23ccee80ee542e7cf156a772bb589942.pdf?productCode=C14663) |
| C60, C61 | C1848 | CL31B105KBHNNNE (Samsung Electro-Mechanics) | C_1206_3216Metric / C1206 | no polarity | OK: CPL - board = 0, pads covered 0.77 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C1848) |
| C62 | C342695 | C3216X7R1H335KT000E (TDK) | C_1206_3216Metric / C1206 | no polarity | OK: CPL - board = 0, pads covered 0.77 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/bb3d2ab11e6dac3845bd944f7b6950aa.pdf?productCode=C342695) |
| D1 | C14996 | SS210 (MDD) | D_SMA / SMA_L4.3-W2.6-LS5.2-RD | OK: cathode on our pad 1 | OK: CPL - board = 0, pads covered 0.90 or more | L T K S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/78d8cef4ab1bd9d0cc29c4349be0cd89.pdf?productCode=C14996): Color band denotes cathode end |
| D2 | C135085 | SMBJ58A-13-F (Diodes Incorporated) | D_SMB / SMB_L4.6-W3.6-LS5.3-RD | OK: cathode on our pad 1 | OK: CPL - board = 0, pads covered 1.00 or more | L T K S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/a98dcba2e58a9f9a1a005c1c0c468785.pdf?productCode=C135085): Marking: cathode band, uni-directional |
| D3 | C8598 | B5819W SL (JSCJ) | D_SOD-123 / SOD-123_L2.7-W1.6-LS3.7-RD-1 | OK: cathode on our pad 1 | OK: CPL - board = 0, pads covered 0.75 or more | L T K S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/4ac2c059be7c462694ab0715ce987a85.pdf?productCode=C8598): The marking bar indicates the cathode |
| D4, D7, D8, D41-D43, D60-D62 | C12624 | KT-0603G (Hubei KENTO Elec) | LED_0603_1608Metric / LED0603-RD | OK: cathode on our pad 1 | OK: CPL - board = 0, pads covered 1.00 or more | L T K S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/8d9a5978c65a41f9aa8608494a1f3063.pdf?productCode=C12624): Package profile: terminal 2 is the cathode (green mark) |
| D5, D9 | C2286 | KT-0603R (Hubei KENTO Elec) | LED_0603_1608Metric / LED-SMD_L1.6-W0.8-R-RD | OK: cathode on our pad 1; JLC numbers the anode 1 | OK: CPL - board = 0, pads covered 1.00 or more | L T K S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/011ec3e8cb1e825f6961d29bc4db4c7a.pdf?productCode=C2286): Package profile: terminal 1 +, terminal 2 - (green mark) |
| D6 | C2287 | KT-0603Y (Hubei KENTO Elec) | LED_0603_1608Metric / LED0603-R-RD | OK: cathode on our pad 1; JLC numbers the anode 1 | OK: CPL - board = 0, pads covered 1.00 or more | L T K S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/ba7b73648918210433b88ee1f2fd7ebf.pdf?productCode=C2287): Package profile: terminal 2 is the cathode |
| D10 | C113957 | SMAJ12A (MDD) | D_SMA / SMA_L4.4-W2.6-LS5.0-RD | OK: cathode on our pad 1 | OK: CPL - board = 0, pads covered 1.00 or more | L T K S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/57d80c866df506764ddd60be335ccdff.pdf?productCode=C113957): Cathode band, uni-directional |
| D11 | C113958 | SMAJ15A (MDD) | D_SMA / SMA_L4.4-W2.6-LS5.0-RD | OK: cathode on our pad 1 (by JLC's footprint mark; its symbol has no pin names) | OK: CPL - board = 0, pads covered 1.00 or more | L T K S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/57d80c866df506764ddd60be335ccdff.pdf?productCode=C113958): Cathode band, uni-directional |
| D20-D23, D25 | C32677 | PSM712-LF-T7 (ProTek Devices) | SOT-23 / SOT-23-3_L3.0-W1.7-P0.95-LS2.9-BR | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 180, pads covered 1.00 or more | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/c2ed56a8cad54293a14003751ad8d348.pdf?productCode=C32677): Electrical table: pins 1 and 2 are the lines, pin 3 the common |
| D51-D54 | C81598 | 1N4148W (ST(Semtech)) | D_SOD-123 / SOD-123F_L2.7-W1.6-LS3.8-RD | OK: cathode on our pad 1 | OK: CPL - board = 0, pads covered 0.82 or more | L T K S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/8abd7fc00ebe41ffb03ad1383c10753b.pdf?productCode=C81598): Pin list: 1 cathode, 2 anode |
| F1 | C151135 | 0466001.NRHF (Littelfuse) | Fuse_1206_3216Metric / F1206 | no polarity | OK: CPL - board = 0, pads covered 0.99 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0bcfbc78ab5946639ddffe2b4625af7e.pdf?productCode=C151135) |
| J1 | C441204 | KF2EDGR-5.08-2P (Cixi Kefa Elec) | PhoenixContact_MSTBA_2,5_2-G-5,08_1x02_P5.08mm_Horizontal / CONN-TH_2P-P5.08_KF2EDGR-5.08-2P | OK: pin 1 on our pad 1 | OK: CPL - board = 0, holes within 0.00 mm | L S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/50dc2d683fb501b638dea6cde12ab25d.pdf?productCode=C441204): maker's drawing gives 5.08 mm pitch and a 1.6 mm hole |
| J2 | C77838 | DS1037-25FNAKT74-0CC (CONNFLY Elec) | DSUB-25_Socket_Horizontal_P2.77x2.84mm_EdgePinOffset9.90mm_Housed_MountingHolesOffset11.32mm / DSUB-TH_DS1037-25FNAKT74-0CC | OK: pin 1 on our pad 1 | OK: CPL - board = 0, holes within 0.00 mm | L S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/c4cb10194f6aa70c266152eda573acf9.pdf?productCode=C77838): maker's layout gives 2.77 x 2.84 mm, 1.0 mm holes, 47.04 mm between 3.2 mm mounting holes |
| J3 | C441184 | KF2EDGR-3.81-4P (Cixi Kefa Elec) | PhoenixContact_MC_1,5_4-G-3.81_1x04_P3.81mm_Horizontal / CONN-TH_4P-P3.81_KF2EDGR-3.81-4P | OK: pin 1 on our pad 1 | OK: CPL - board = 0, holes within 0.00 mm | L S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/11686e49efb193cb1c7cfe22ba6039ad.pdf?productCode=C441184): maker's drawing gives 3.81 mm pitch and a 1.4 mm hole |
| J4 | C441185 | KF2EDGR-3.81-5P (Cixi Kefa Elec) | PhoenixContact_MC_1,5_5-G-3.81_1x05_P3.81mm_Horizontal / CONN-TH_5P-P3.81_KF2EDGR-3.81-5P | OK: pin 1 on our pad 1 | OK: CPL - board = 0, holes within 0.00 mm | L S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/11686e49efb193cb1c7cfe22ba6039ad.pdf?productCode=C441185): maker's drawing gives 3.81 mm pitch and a 1.4 mm hole |
| J9 | C492401 | PZ254V-11-02P (XFCN) | PinHeader_1x02_P2.54mm_Vertical / HDR-TH_2P-P2.54-V-M | OK: pin 1 on our pad 1 | OK: CPL - board = 270, holes within 0.00 mm | L S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/3b85a1cdf6ed945f2e278f00c1e42442.pdf?productCode=C492401): 2.54 mm pitch, 0.64 mm square pin in a 1.0 mm hole; no polarity |
| JP1 | C492401 | PZ254V-11-02P (XFCN) | PinHeader_1x02_P2.54mm_Vertical / HDR-TH_2P-P2.54-V-M | OK: pin 1 on our pad 1 | OK: CPL - board = 270, holes within 0.00 mm | L S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/3b85a1cdf6ed945f2e278f00c1e42442.pdf?productCode=C492401): 2.54 mm pitch, 0.64 mm square pin in a 1.0 mm hole; no polarity |
| JP2 | C492401 | PZ254V-11-02P (XFCN) | PinHeader_1x02_P2.54mm_Vertical / HDR-TH_2P-P2.54-V-M | OK: pin 1 on our pad 1 | OK: CPL - board = 270, holes within 0.00 mm | L S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/3b85a1cdf6ed945f2e278f00c1e42442.pdf?productCode=C492401): 2.54 mm pitch, 0.64 mm square pin in a 1.0 mm hole; no polarity |
| L1 | C83451 | SWPA6045S330MT (Sunlord) | L_Sunlord_SWPA6045S / IND-SMD_L6.0-W6.0 | no polarity | OK: CPL - board = 0, pads covered 0.77 or more | L G B | [link](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/SWPA6045-Series.pdf): maker's land pattern (two 1.7 x 5.7 mm pads, 2.8 mm apart) is the board's; no polarity |
| PS1 | C512048 | B0505S-1WR3 (rlt) | SIP-4_B05xxS-1WR3 / PWRM-TH_BXXXXS-1WR3 | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 270, holes within 0.00 mm | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/2aabaa2065130a0ea17c22b8bc16f04b.pdf?productCode=C512048): Pin definition table, page 3 |
| PS2 | C7465188 | B0512S-1WR3 (EVISUN) | SIP-4_B05xxS-1WR3 / PWRM-TH_B0512S-1WR3_C3019592 | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 270, holes within 0.00 mm | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/c319f7eb60cbe36257d5851eb6174fa0.pdf?productCode=C7465188): Pin drawing, page 4 |
| Q1, Q2 | C8545 | 2N7002 (JSCJ) | SOT-23 / SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 180, pads covered 0.92 or more | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/a141b8bd86b14475955ac8c4d3eea0a8.pdf?productCode=C8545): SOT-23 pin list, page 1 |
| R1, R3 | C25967 | 0603WAF3162T5E (UNI-ROYAL) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C25967) |
| R2 | C25804 | 0603WAF1002T5E (UNI-ROYAL) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C25804) |
| R4, R61 | C25803 | 0603WAF1003T5E (UNI-ROYAL) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C25803) |
| R5 | C2930064 | FRC0603F1372TS (FOJAN) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/10b101aabc31b8d52f24ab595abb1b9f.pdf?productCode=C2930064) |
| R6, R8, R9, R30 | C25803 | 0603WAF1003T5E (UNI-ROYAL) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C25803) |
| R7, R24 | C4190 | 0603WAF2201T5E (UNI-ROYAL) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C4190) |
| R10 | C137745 | RC0603FR-0730K1L (YAGEO) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/b426be3ce22c6de3e0c3a2248e49159e.pdf?productCode=C137745) |
| R11, R33, R35, R51-R54, R63, R66 | C25804 | 0603WAF1002T5E (UNI-ROYAL) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C25804) |
| R12, R13 | C22808 | 0603WAF1500T5E (UNI-ROYAL) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C22808) |
| R14, R15, R18, R19, R31, R32, R62, R64, R65, R67-R69 | C21190 | 0603WAF1001T5E (UNI-ROYAL) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C21190) |
| R16, R17 | C23182 | 0603WAF470JT5E (UNI-ROYAL) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C23182) |
| R20 | C22787 | 0603WAF1200T5E (UNI-ROYAL) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C22787) |
| R21, R22 | C23228 | 0603WAF6800T5E (UNI-ROYAL) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C23228) |
| R23 | C17514 | 0805W8F1004T5E (UNI-ROYAL) | R_0805_2012Metric / R0805 | no polarity | OK: CPL - board = 0, pads covered 0.88 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C17514) |
| R26 | C110776 | RT0603BRD071KL (YAGEO) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/46d7760c582640714d605308a25a220a.pdf?productCode=C110776) |
| R27 | C705764 | RT0603BRD0730K1L (YAGEO) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/46d7760c582640714d605308a25a220a.pdf?productCode=C705764) |
| R28 | C95204 | RT0603BRD0710KL (YAGEO) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/46d7760c582640714d605308a25a220a.pdf?productCode=C95204) |
| R29 | C23185 | 0603WAF499JT5E (UNI-ROYAL) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C23185) |
| R34 | C22775 | 0603WAF1000T5E (UNI-ROYAL) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C22775) |
| R36 | C23162 | 0603WAF4701T5E (UNI-ROYAL) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C23162) |
| R37 | C17477 | 0805W8F0000T5E (UNI-ROYAL) | R_0805_2012Metric / R0805 | no polarity | OK: CPL - board = 0, pads covered 0.88 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C17477) |
| R38 | C23184 | 0603WAF4992T5E (UNI-ROYAL) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C23184) |
| R41-R43 | C17936 | 1206W4F4701T5E (UNI-ROYAL) | R_1206_3216Metric / R1206 | no polarity | OK: CPL - board = 0, pads covered 0.93 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C17936) |
| R44 | C114945 | RC1206FR-07470RL (YAGEO) | R_1206_3216Metric / R1206 | no polarity | OK: CPL - board = 0, pads covered 0.93 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/b426be3ce22c6de3e0c3a2248e49159e.pdf?productCode=C114945) |
| R60 | C2933177 | FRC0603F2493TS (FOJAN) | R_0603_1608Metric / R0603 | no polarity | OK: CPL - board = 0, pads covered 0.91 or more | L G B | [link](https://datasheet.lcsc.com/datasheet/pdf/10b101aabc31b8d52f24ab595abb1b9f.pdf?productCode=C2933177) |
| SW2 | C318884 | TS-1187A-B-A-B (XKB Connection) | SW_Push_1P1T_XKB_TS-1187A / SW-SMD_4P-L5.1-W5.1-P3.70-LS6.5-TL_H1.5 | OK: A-B on BTN_RC, C-D on GND; a half turn is the same circuit | OK: CPL - board = 0, pads covered 0.97 or more | L S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/56c8799ae5193945a16a1ffbe378246a.pdf?productCode=C318884): maker's circuit joins A-B and C-D; our pads 1,1 (top row) and 2,2 (bottom row) match |
| U1 | C477928 | LM5164DDAR (Texas Instruments) | HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.1mm / SO-8_L4.9-W3.9-P1.27-LS6.0-BL-EP | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 270, pads covered 0.78 or more | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/0adc8e389ed3e6197be57b9940aa6370.pdf?productCode=C477928): Pin Functions table, DDA package |
| U10, U12, U51, U52 | C77273 | 74LVC1G123DC,125 (Nexperia) | VSSOP-8_2.3x2mm_P0.5mm / VSSOP-8_L2.4-W2.1-P0.50-LS3.2-BR | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 180, pads covered 1.00 or more | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/caeb75ee05f2aab34d56b6ad408f22ca.pdf?productCode=C77273): Table 3, pin description |
| U11, U13, U54 | C7666 | SN74LVC1G08DBVR (Texas Instruments) | SOT-23-5 / SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 180, pads covered 0.92 or more | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/e2f1087e6f7247829c67fb7d8225c4dc.pdf?productCode=C7666): Pin Functions table, DBV |
| U20, U21 | C16496 | 6N137S(TA) (Everlight Elec) | SMDIP-8_W9.53mm / SMD-8_L9.8-W6.6-P2.54-LS10.3-BL | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 270, pads covered 0.77 or more | L T S G B | [link](https://www.everlighteurope.com/custom/files/datasheets/DPC-0000120.pdf): Pin Configuration, page 1 |
| U22 | C347258 | 78L05 (UMW) | SOT-89-3 / SOT-89-3_L4.5-W2.5-P1.50-LS4.2-BR | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 180, pads covered 0.78 or more | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/abf0a8625cd1e343baabba40c4ec674c.pdf?productCode=C347258): Pinning information, SOT-89 drawing |
| U23 | C428891 | CA-IS3741LW (Chipanalog) | SOIC-16W_7.5x10.3mm_P1.27mm / SOIC-16_L10.3-W7.5-P1.27-LS10.3-BL | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 270, pads covered 0.85 or more | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/a47611d83f8b8be5a0525e8630cfd482.pdf?productCode=C428891): Figure 6-1 and Table 6-1 (CA-IS3741) |
| U24 | C524800 | DAC8551IADGKR (Texas Instruments) | VSSOP-8_3x3mm_P0.65mm / VSSOP-8_L3.0-W3.0-P0.65-LS5.0-BL | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 270, pads covered 0.98 or more | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/5d3cd469a9ed771ddd951a0d683b759b.pdf?productCode=C524800): Pin Functions table, DGK |
| U25 | C11334 | REF3025AIDBZR (Texas Instruments) | SOT-23 / SOT-23-3_L2.9-W1.6-P1.90-LS2.8-BR | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 180, pads covered 0.82 or more | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/83cb04ab27884d1fa99fa603d62ed3e3.pdf?productCode=C11334): SOT23-3 drawing, page 1 |
| U26 | C79274 | OPA197IDR (Texas Instruments) | SOIC-8_3.9x4.9mm_P1.27mm / SOIC-8_L4.9-W3.9-P1.27-LS6.0-BL | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 270, pads covered 0.97 or more | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/660febefc1f04c638aadbddc141218db.pdf?productCode=C79274): Pin Functions: OPA197, D package |
| U27 | C99395 | UCC27517DBVR (Texas Instruments) | SOT-23-5 / SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 180, pads covered 0.92 or more | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/9db86598b797ffb116b3608c5b760411.pdf?productCode=C99395): Pin Functions - UCC27517 |
| U30 | C6186 | AMS1117-3.3 (Advanced Monolithic Systems) | SOT-223-3_TabPin2 / SOT-223-3_L6.5-W3.4-P2.30-LS7.0-BR | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 180, pads covered 0.77 or more | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/e6935943fc6b1bbf350a1a0f3e90dc4a.pdf?productCode=C6186): Pin Connections, SOT-223 top view; the tab is VOUT |
| U31 | C528653 | CA-IS3740HW (Chipanalog) | SOIC-16W_7.5x10.3mm_P1.27mm / SOIC-16_L10.3-W7.5-P1.27-LS10.3-BL | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 270, pads covered 0.85 or more | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/a47611d83f8b8be5a0525e8630cfd482.pdf?productCode=C528653): Figure 6-1 and Table 6-1 (CA-IS3740) |
| U32 | C428879 | CA-IS3722HS (Chipanalog) | SOIC-8_3.9x4.9mm_P1.27mm / SOIC-8_L4.9-W3.9-P1.27-LS6.0-BL | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 270, pads covered 0.97 or more | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/7a41728767d8cfd8a0e142f700d570d7.pdf?productCode=C428879): Table 6-2, SOIC-8 (CA-IS3722) |
| U33-U36, U38 | C8963 | SP3485EN-L/TR (MaxLinear) | SOIC-8_3.9x4.9mm_P1.27mm / SOIC-8_L5.0-W4.0-P1.27-LS6.0-BL | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 270, pads covered 0.88 or more | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/621d20e6d635fc4ea92a536db4271ee0.pdf?productCode=C8963): Pin Function list |
| U41-U44 | C359074 | EL357N(A)(TA)-VG (Everlight Elec) | SO-4_4.4x3.6mm_P2.54mm / OPTO-SMD-4_L4.4-W4.1-P2.54-LS7.0-BL | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 270, pads covered 1.00 or more | L T S G B | [link](https://www.everlighteurope.com/custom/files/datasheets/DPC-0000014.pdf): Pin Configuration, page 1 |
| U50 | C16360 | SN74LVC1G02DBVR (Texas Instruments) | SOT-23-5 / SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 180, pads covered 0.92 or more | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/e7ab8e4fab1842bcaf56aac43ecc7afd.pdf?productCode=C16360): Pin Functions table, DBV |
| U53 | C98856 | SN74LVC3G14DCUR (Texas Instruments) | VSSOP-8_2.3x2mm_P0.5mm / VSSOP-8_L2.3-W2.0-P0.50-LS3.1-BR | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 180, pads covered 1.00 or more | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/34d5658a71d06d9358d801a6099d1893.pdf?productCode=C98856): DCU package drawing, top view |
| U55, U57 | C22046 | SN74LVC1G11DBVR (Texas Instruments) | SOT-23-6 / SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 180, pads covered 0.91 or more | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/f9fe4b60fb92429ca2433ed3303bc81b.pdf?productCode=C22046): DBV package drawing, top view |
| U56 | C128412 | SN74LVC1G175DBVR (Texas Instruments) | SOT-23-6 / SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR | OK: pin 1 on our pad 1; pin table agrees | OK: CPL - board = 180, pads covered 0.91 or more | L T S G B | [link](https://datasheet.lcsc.com/datasheet/pdf/b028f35685ef49879c89608b0f5f020f.pdf?productCode=C128412): Pin Functions table, DBV |

## Close-ups

Gray is our pad (pad 1 dark), red is JLC's library pad placed from the CPL with its number at the corner, the red dot
is JLC's pin-1 mark, green is our silkscreen, and blue circles are our holes.

- `fig/D5.png`, `fig/D6.png`, `fig/D9.png`: the three LEDs that JLC numbers anode-first. `fig/D4.png` is a green one
  for comparison.
- `fig/J1.png`, `fig/J3.png`, `fig/J4.png`: round 2's holes against JLC's library holes.
- `fig/A1.png`, `fig/A1_usb-end.png`: the Pico and its test pads.
- `fig/J2_pin-1-end.png`, `fig/PS1.png`, `fig/C1.png`, `fig/SW2.png`.
- `fig/U1.png`, `fig/U22.png`, `fig/U25.png`, `fig/U30.png`: the land-pattern differences in finding 3.

## Files, and how to run it again

- `parts_check.csv`: one row per fitted part.
- `lib_pin_names.csv`: check 5.
- `body_side.csv`: check 8.
- `conn_clearance.csv`, `conn_neighbors.csv`: copper around J1, J3 and J4, with rev A beside round 2.
- `order_files.txt`: drill sizes, connector pad apertures and the Pico's test-pad paste, read from the Gerber zip.
- `scripts/`: everything above.

JLC's and LCSC's records and the data sheet PDFs are not in the repo. They are fetched into a scratch folder, and the
table links each data sheet. From the repository root, with KiCad 9 installed:

```bash
SC=desktop-lpbf/fast-track/control/scan-controller; L=$SC/study-rev-a1/review/layout; P=$L/footprints/scripts; T=/tmp/parts
BOM=$SC/kicad/out/jlc/scan-controller-bom.csv; CPL=$SC/kicad/out/jlc/scan-controller-cpl.csv
mkdir -p $T/gerbers $T/out
python3 $L/scripts/dump_board.py $SC/study-rev-a1/round2/round2.kicad_pcb $T/r2.json
python3 $L/scripts/dump_board.py $SC/kicad/scan-controller.kicad_pcb $T/revA.json
unzip -o $SC/study-rev-a1/round2/rev-a1-round2-gerbers.zip -d $T/gerbers
kicad-cli sch export netlist --format kicadsexpr -o $T/sch.net $SC/kicad/scan-controller.kicad_sch
python3 $P/fetch_lib.py $BOM $T
python3 $P/prep_inputs.py $T/sch.net $BOM $T $T/out --datasheets
python3 $P/check_parts.py $T/r2.json $BOM $CPL $T/easyeda $T/out/sch_pins.json $T/out/bom_lines.json \
    $T/gerbers/round2-F_Mask.gts $T/gerbers/round2-F_Paste.gtp $T/out
python3 $P/lib_pin_names.py $BOM $T/easyeda $T/out/sch_pins.json $T/out
python3 $P/body_side.py $T/r2.json $BOM $CPL $T/easyeda $T/out
python3 $P/conn_clearance.py $T/r2.json $T/revA.json $T/out
python3 $P/order_files.py $T/r2.json $T/gerbers > $T/out/order_files.txt
python3 $P/closeups.py $T/r2.json $BOM $CPL $T/easyeda $T/out/fig
python3 $P/report_table.py $T/out/parts_check.csv $BOM
```
