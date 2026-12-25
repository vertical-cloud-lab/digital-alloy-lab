# Helper A: footprints against the makers' drawings (cold pass)

Parts: A1, U23/U31/U32, PS1/PS2, U1, L1, C1, J1-J4, U20/U21, U41-U44, SW2, J9/JP1/JP2, F1 (18 LCSC numbers).
First pass on disk 15:21 UTC, second pass finished 15:55 UTC, Dec 25. This is the helper's own summary, saved by the
reviewer because the helper's session could not write report files. The per-part record is in
[`parts.json`](parts.json): maker, part number, data sheet URL, pages and sha256, pad-by-pad pin map, land-pattern
numbers, holes, body, verdicts, `_findings` and `_could_not_check`. Its scripts are in [`scripts/`](scripts/).
No data sheet is committed: each is named by URL and page.

**Result: no class A finding (wrong pin, wrong polarity, pad that takes no pin), one class B (J2 sits 2.2 mm further
back than the footprint draws), six class C notes.**

Tags: DS = maker's data sheet, FILE = measured on the board file, CALC = calculated, SCALED = scaled off a drawing,
SUSPECTED = not confirmed.

## A findings

None. Every pin map, pin 1 / polarity and land pattern compared agrees with the maker's drawing, and every hole takes
its pin.

## B1. J2 (C77838, Connfly DS1037-25FNAKT74-0CC): the real body sits 2.20 mm further from the board edge than the footprint draws

- **DS** (https://datasheet.lcsc.com/datasheet/pdf/c4cb10194f6aa70c266152eda573acf9.pdf, single sheet rev. H,
  [Female] side view): the flange's front face is 8.10 mm from the front pin row, 9.52 mm from the board locks and
  10.94 mm from the rear row. The shell is 5.9 mm ahead of the flange.
- **FILE:** the `...EdgePinOffset9.90mm...` footprint draws the flange 12.74 to 13.14 mm from pad 1's row, which is
  y 100.64 to 101.04. The board edge is y 100.
- **CALC:** the real flange front is at 87.90 + 10.94 = 98.84, so 1.16 mm inside the board edge (drawn 1.04 mm
  outside). The mating face is at 104.74, which is 4.74 mm past the edge.
- **Effect:** soldering is unaffected and a cable still mates. A panel cannot sit on the flange, because the board
  edge is 1.16 mm proud of it. The plug shell passes about 1.6 to 2 mm above the board (CALC, shell assumed centered
  in the 12.5 mm flange).
- **Two other ways agree:** the JLCPCB library outline for C77838 has the flange 8.08 mm from the front row; and
  KiCad's own `DSUB-25_Socket_Horizontal_P2.77x2.84mm_EdgePinOffset7.70mm_Housed_MountingHolesOffset9.12mm` draws the
  flange front at exactly 10.94 mm, with identical pads.
- **Smallest fix:** move J2 2.2 mm toward the edge (at least 1.2 mm) and switch to the 7.70 variant, or accept it and
  design the panel to the real numbers.
- **The rest of J2 is fine:** pitch 2.77, rows 2.84, offset 1.385, pin holes 1.00, board-lock holes 3.20 at 47.04
  (FILE 47.10). Numbering is not mirrored: the 13-way row is the upper row and takes the rear holes, pad 1 is top
  right seen from the mating face, and at the +x end of the rear row seen from above. Height 12.5 mm; jack screws are
  fitted (code A, 4-40, 4.8 mm high).

## C notes (details in `parts.json`, `_findings`)

- **C1, connector fronts are not in one plane (CALC):** J1's body front is 0.90 mm past the edge; J3 and J4 are
  0.10 mm inside; J2's flange is 1.16 mm inside; the USB socket is flush with the right edge. The 3.81 mm plug drops
  about 3.5 mm below the board top in front of J3/J4 (SCALED), so the board edge is nominally the stop and the plug
  seats about 0.1 mm short.
- **C2, L1 against U1's current limit:** Isat is 1.65 A and Irms 1.45 A (DS, Sunlord). The LM5164's peak limit is
  1.25 / 1.5 / 1.75 A, and TI asks for saturation "well above the current limit" (DS p. 6, p. 18). The normal peak is
  load + 0.15 A (CALC), so this only matters in overload.
- **C3, parts close to the SIP-4 bodies:** C33's pad is 0.71 mm from PS2's body end (0.21 mm at EVISUN's
  2.03 +/- 0.50 tolerance). D7's and R68's pads are about 0.6 mm from PS1's corners. No overlap even at worst case.
  The body end can pass the custom courtyard by up to 0.54 mm.
- **C4, A1 paste:** KiCad's footprint pastes TP1, TP4-TP6, the shell pads and the SWD pads; Raspberry Pi's Fig. 6
  pastes only the 40 edge pads. Harmless here, since none of those pads has a net.
- **C5, U41-U44 drawn body:** drawn 3.6 mm long, real 4.10 +/- 0.20 mm. The pads are right.
- **C6, PS1's isolation rating:** the part behind C512048 is RLT's, rated 1000 VDC for 1 minute (DS p. 1-2; LCSC
  says 1 kV). Mornsun's B0505S-1WR3 (https://www.mornsun-power.com/public/uploads/pdf/B_S-1WR3.pdf p. 3) and PS2's
  EVISUN part are 1500 VDC. Any text claiming 1.5 kV for the head barrier's supply should say 1 kV.

## What passed, part by part

- **A1, Pico 2:** all 40 pads match DS Fig. 2. Pad 1 is at the USB end, same hand as Fig. 4. Pads are 3.2 x 1.6 mm at
  +/- 9.69 mm, exactly Fig. 5. TP1-TP6 positions are exact and TP7 ("do not use") has no pad. The four ovals are
  Raspberry Pi's "USB connector shell ground pads": solder at the socket's pins can stop the module sitting flat, and
  the pads let it reflow. The SWD pads are SWCLK/GND/SWDIO, with no net. On the board the USB faces the right edge;
  the Pico's end is 1.30 mm from it and the socket overhangs 1.3 mm typ (DS Fig. 3), so the socket is flush and a
  cable plugs in.
- **U23, CA-IS3741LW:** 3, 4, 5 in to 14, 13, 12 out; 11 in (tied to +5V_L) to 6 out (LASER_PG); ENA 7, ENB 10;
  default low; wide body.
- **U31, CA-IS3740HW:** 3-6 in to 14-11 out; 7 NC; ENB 10; default high.
- **U32, CA-IS3722HS:** 2 is an A-side output (XY_STATUS), 3 an A-side input (XY_Z), 6 a B-side output, 7 a B-side
  input. The CA-IS3721 would be reversed.
- **Isolator lands:** DS 0.60 x 2.00 mm at 9.30 mm (SOIC16-WB) equals FILE; the SOIC-8 toe is 0.35 to 0.55 mm (CALC).
- **PS1 is RLT's, PS2 is EVISUN's (neither is Mornsun's):** pins 1 -Vin, 2 +Vin, 3 0V, 4 +Vo. Pitch 2.54 mm; pin
  0.50 x 0.30 mm in 1.0 mm holes (the makers' hole is 1.00 mm). The body is 0.9 mm on one side of the row and 5.1 mm
  on the other, same hand as the footprint (the JLCPCB library body agrees). Body 11.60 / 11.68 x 6.00 mm; height
  10.25 / 10.45 mm max.
- **U1:** the pin map matches; the exposed pad (no internal connection) is on GND. The DDA exposed pad is at most
  2.40 x 3.10 mm and the footprint is 2.41 x 3.10 mm; the toe is at least 0.35 mm.
- **L1:** Sunlord SWPA6045S330MT. The recommended land of 1.7 x 5.7 mm at +/- 2.25 mm equals the footprint.
- **C1:** Honor RVT2A330M1010, can 10 x 10.2 +/- 0.5 mm, base 10.3 mm. The positive terminal is at the chamfered
  side, which is KiCad pad 1, on +24V.
- **J1/J3/J4:** Kefa KF2EDGR-5.08-2P / -3.81-4P / -3.81-5P (not Phoenix). Pins 1.00 and 0.80 mm square in 1.6 and
  1.4 mm holes (the maker's 1.60 and 1.40, +0.10/-0). The pin row is 1.30 mm from the back; the bodies are 12.20 and
  9.20 mm deep, 8.40 and 7.00 mm high. Pad 1 is the left pole looking into the opening. Plugs: KF2EDGK-3.81-4P
  (C440860), -5P (C440861), KF2EDGK-5.08-2P (LCSC C440880 carries an -AA suffix). Wires enter from the front; the
  screws are on top.
- **U20/U21, 6N137S:** 2 anode, 3 cathode, 5 GND, 6 Vo, 7 VE, 8 VCC. Over leads 10.16 +/- 0.3 mm on pads spanning
  3.765 to 5.765 mm from the center; height 4.6 mm max.
- **U41-U44, EL357N:** 1 A, 2 K, 3 E, 4 C. The footprint pads cover Everlight's recommended pads.
- **SW2:** the top pair is joined and the bottom pair is joined, matching nets 1,1 / 2,2. The pads equal the maker's
  layout.
- **J9/JP1/JP2:** 0.64 mm square pins (diagonal 0.905 mm) in 1.0 mm holes (the maker's 1.02 mm); 8.6 mm above the
  board.
- **F1:** 0466001.NRHF, 1 A, 63 V, 50 A interrupting, very fast-acting.
- **Orientation as placed (`scripts/cpl_check.py`):** each JLCPCB library footprint, turned by the placement file's
  rotation, lands every numbered pad on the same-numbered board pad (worst 0.50 mm, from pad length). SW2 differs in
  numbering only and is symmetric.
- **Re-export at 15:31 UTC:** A1's paste is unchanged on the new board file.

## Could not check, and claims that rest on one reading

- **C83451 (L1):** LCSC has no record or data sheet today. The Sunlord specification came from a copy on e2e.ti.com.
- **Stock:** JLCPCB's stock was not read reliably.
- **J2:** the Connfly drawing prints no contact numbers and no pin size. The numbering rests on the D-sub convention
  plus the JLCPCB footprint.
- **Plugs:** which way up they go and the 3.5 mm drop below the board are read and scaled from two Kefa drawings, not
  printed dimensions.
- **USB flush with the edge:** rests on the "1.3 (typ)" in Fig. 3 alone.
- **PS1:** RLT does not dimension pin 1 from the body end, so the body is assumed centered.
- **PS2:** EVISUN's layout is not labeled "top view"; it was matched to its own bottom, front and side views.
- **Pico 2 height:** the data sheet gives only the 1 mm board thickness.
- **Outside the brief, noticed and not checked:** J2 has no ground contact wired (SUSPECTED: common XY2-100
  assignments put GND on 11, 23, 24). F1's melting I2t is 0.0423 A2s (DS), against about 0.0095/R A2s to charge C1 on
  hot-plug (CALC, R unknown).
