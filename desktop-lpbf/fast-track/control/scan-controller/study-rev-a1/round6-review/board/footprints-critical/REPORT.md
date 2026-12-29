# Round 6: the parts that would ruin the board, against their makers' drawings

A helper's report for the fresh board review (`../README.md`), written cold on 2026-12-26 from `round6/`'s board,
`design.py`, BOM and placement file and from the makers' data sheets. It did not open `ROUNDS.md` or any earlier
review. The reviewer saved this text as the helper returned it; `results.json` and `scripts/` are the helper's own.

**No finding stops assembly or makes the board not work.**

All lengths are in mm, board frame (origin top-left, y down, connector edge y = 100, right edge x = 166).

## Findings, worst first

All five are verified by measurement on the files plus the maker's data sheet; none is a suspicion.

1. **J2 (DB-25) sits 2.2 further in than the KiCad footprint draws it.**
   - **Measured:** CONNFLY's flange face is 8.10 in front of the front pin row, so it is at y = 98.84 (1.16 inside the
     board edge). The shell ends at y = 104.74 (4.74 outside the edge). The boardlock holes give the same flange
     position (89.32 + 9.52).
   - **KiCad drawing:** the stock footprint is a 9.90 mm type. It shows the flange at y = 100.64 to 101.04 and the
     shell end at 107.21.
   - **Cross-check:** JLCPCB's own library outline, placed by the CPL, puts the flange at y = 98.7 to 98.9.
   - **Consequence:** it can be assembled and works on the bench. It works but is marginal at the enclosure: a plug
     travels about 5.9 over the shell and only 4.74 of shell is outside the board edge. A wall in front of the edge
     must let the plug's own shell through, or the plug stops short.
   - **Smallest fix:** none on the board to build it. Check the wall against 98.84, jackscrew tops 103.64 and shell
     end 104.74. If the wall was laid out from the KiCad model, moving J2 by 2.2 toward the edge puts the real flange
     where the model shows it.

2. **PS1 (C512048) is RLT's B0505S-1WR3, rated 1000 VDC isolation; `design.py` notes 1.5 kVDC.**
   - **Source:** RLT data sheet and LCSC's "1kV" parameter. PS2 (EVISUN, C7465188) does state 1500 VDC.
   - **Consequence:** works; the LOGIC to HEAD supply has a 1 kV test rating, not 1.5 kV.
   - **Smallest fix:** correct the note, or order EVISUN's B0505S-1WR3 (same series data sheet as PS2, 1500 VDC, same
     pinout and holes). Its LCSC number was not looked up.

3. **The barrier's smallest copper distance is 0.94, at PS1 and PS2.**
   - **Measured:** pad 2 (+5V) to pad 3 (GND_H or GND_L) is 0.94 copper to copper, 1.54 hole to hole. All four pins of
     the part are on one 2.54 row.
   - **Elsewhere:** U32 is 3.0 pad to pad (narrow SOIC-8). U20, U21, U23, U31 and U41 to U44 have a 3.55 copper-free
     band under the body.
   - **Consequence:** works; the 3.5 barrier does not hold at the two converters.
   - **Smallest fix:** none needed for function. A 1.3 wide oval on pads 2 and 3 would give 1.24; otherwise state 0.94
     as the barrier's smallest distance.

4. **U20 (C2878299) had 130 in stock at JLCPCB (125 orderable), the lowest of all 78 lines.**
   - **Next lowest:** J2 404 (220 orderable), U50 479 (394), L1 904 (783), A1 994 (977).
   - **Source:** JLCPCB public part pages, 2026-12-26 09:04 UTC, a snapshot.
   - **Consequence:** could be stopped at the assembler if the stock goes before ordering.
   - **Smallest fix:** check again at order time and pre-order U20 if it has dropped.

5. **J1's real front face is at y = 100.90, which is 0.90 past the board edge.**
   - **Source:** KEFA gives 12.20 depth with pins 1.30 from the rear; the pin row is at y = 90.00. KiCad draws 100.05.
     J3 and J4 end 0.10 inside the edge.
   - **Consequence:** cosmetic, unless a wall or panel rail is within 0.9 of the edge between x = 144.4 and 156.6.
   - **Smallest fix:** none; count J1 (0.90) and J2 (4.74) as overhanging when choosing edge rails.

Seen, no action needed:

- **U20 land:** pads are 1.8 x 0.6 at 10.65 center to center; TI's is the same pad at 10.9. That is 0.125 per side
  inboard, with toe 0.35 to 0.60 and heel 0.20 to 0.95, so it solders.
- **U41 to U44 body:** 4.10 long against 3.6 drawn; 1.2 or more remains between bodies.
- **A1 library origin:** JLCPCB's origin is 0.31 off the module center along the rows. The CPL row (Mid X 138.888
  against KiCad 139.2) already allows for it.
- **Pico 2's TP7:** no land, which is right, and no front copper within 1.05 of it.
- **A1's other lands:** D1 to D3, TP1 and TP4 to TP6 are pasted but carry no net, so they solder to isolated pads.
- **Numbering differences that land right:** D5, D6, D9, SW2, U30's tab, J2's boardlocks, A1's debug pads and U22's
  tab.
- **Assembly mode:** J1 to J4, J9, JP1, JP2, PS1 and PS2 are listed as hand-soldered; everything else, A1 included,
  is machine-placed.

## Not confirmed, and why

- **A1's height above the board with its USB socket:** the Pico 2 data sheet gives no component height and no 3D model
  is installed.
- **Enclosure fit of J2, J1 and the USB socket:** the design folders were not read (cold rule), so where the wall is
  was not known.
- **JLCPCB's placement preview:** the convention is verified against JLCPCB's library data on all 192 rows, not
  against the preview drawn after upload, which needs a sign-in. A reel oriented differently from its library drawing
  would not show.
- **Makers' own copies of the data sheets:** only TI's, Raspberry Pi's and Everlight's came from the makers' sites.
  The others are the makers' PDFs as stored by LCSC (Sunlord's by JLCPCB), so a newer revision may exist.
- **L1 at LCSC:** the record for C83451 comes back empty; identity rests on JLCPCB's library and part page.
- **A second library fetch:** the first (08:45 UTC) returned 78 of 78. A test of `fetch_jlc.py` at 09:12 got
  "403 Request blocked" from easyeda.com and was not retried. Its other two sources were re-tested and work.
- **Not checked:** mating plugs (not in the BOM), and whether the +5V_H load meets RLT's 10 % minimum (20 mA), which
  is a circuit question.
- **One line on downloaded data:** JLCPCB's library JSON carries a copyright notice in `head.license` addressed to AI
  tools. It was treated as data: the source is cited, the files stayed under `/tmp`, and nothing else was done with it.

## How the checks were made

1. **Pads.** `board_pads.py` (KiCad 9.0.8 `pcbnew`) agrees with `round6-review/board/out/round6_pads.csv` on all 785
   pads (position, size, drill, net).
2. **Pin nets.** `pins_vs_board.py` compares `design.py` with the board: 229 parts, 688 pins, no mismatch and no
   footprint-name or DNP difference. Pin functions were read from each maker's pin table or figure.
3. **Identity.** `identity.py`: all 78 LCSC numbers equal `design.py`'s, and maker and part number agree with the BOM.
4. **Placement.** `jlc_landing.py` places each JLCPCB library footprint with its CPL row. The convention is: footprint
   as drawn in the library, canvas origin at (Mid X, -Mid Y), turned counterclockwise by Rotation seen from the top.
   - With it, 184 of 192 rows land pad N on pad N within 0.50 (largest: C1 0.50, U25 0.40, U1 0.35).
   - The other 8 rows are the numbering differences above, checked by net and function by hand.
   - The alternative origin (pad bounding-box center) misses on A1, J2, the headers, U22 and U30, so the canvas origin
     is the right one.
5. **Drawings.** Each was rendered to an image and read by eye; the values are typed into `collect_results.py`.
6. **Copper under isolating parts.** `under_body.py`, every layer, 0.05 grid.

## Per part

Every pin-function row below matches `design.py` and the board nets.

**1. A1, Pico 2 (C41407547)**: stock `Module:RaspberryPi_Pico_SMD`, only TP2 and TP3 paste removed.

| Item | Raspberry Pi | Board | Verdict |
|---|---|---|---|
| Module, pitch, row spacing | 51 x 21, 2.54, 17.78 | same | matches |
| Land | 1.6 x 3.2, outer 22.58, inner 16.18 | same (pad centers y = 5.81, 25.19) | matches |
| Paste | 3.80 x 2.20 | 3.8 x 2.2, centered on the pad | matches |
| TP1 to TP6, shell lands A to D | figure 5 | same sizes and positions, no net | matches |
| USB overhang | 1.3 | module end x = 164.7, socket front 166.0: flush with the edge | matches |
| Pin 1 | USB end | (163.33, 5.81); pin 20 (115.07, 5.81); pin 21 (115.07, 25.19); pin 40 (163.33, 25.19) | matches |
| Height | not given | not measured | could not confirm |

- **Pins:** GND on 3, 8, 13, 18, 23, 28, 38 and AGND 33. Pin 36 is +3V3 and 39 is VSYS. Pins 30, 35, 37, 40 are open;
  the rest are GPIO.
- **JLCPCB:** CPL (138.888, 15.498, 180); library pin 1 lands at (163.333, 5.411), 0.40 off and inside the pad; all 40
  are on their own number.

**2. U20, UCC5304DWVR (C2878299)**: stock `SOIC-8_7.5x5.85mm_P1.27mm`, unchanged.

| Item | TI DWV0008A | Board | Verdict |
|---|---|---|---|
| Lead span 11.5 ± 0.25, foot 0.5 to 1.0 | | outer 12.45, inner 8.85: toe 0.35 to 0.60, heel 0.20 to 0.95 | matches |
| Land | 1.8 x 0.6 at 10.9 | 1.8 x 0.6 at 10.65 | differs 0.125 per side, solders |
| Pitch, lead width, height | 1.27, 0.31 to 0.51, 2.8 max | 1.27, pad 0.6 | matches |
| Creepage | above 8.5 (package) | pad to pad 8.85; copper-free band under body 3.55 | the board's barrier is the limit |
| Pins | 1 IN, 2 and 3 VCCI (3 to 5.5 V), 4 GND, 5 and 6 VSS, 7 OUT, 8 VDD (6 to 18 V) | GATE_IN, +3V3, +3V3, GND, GND_L, GND_L, GATE_ISO_OUT, +12V_L | matches |

- **Pin 1:** (103.805, 44.675); pins 1 to 4 are on the logic side, 5 to 8 on the laser side.
- **JLCPCB:** CPL rotation 180, all 8 on their own number, 0.125 off. The symbol names agree with TI.

**3. U21, 6N137S-TA1-L (C92651)**: stock `SMDIP-8_W9.53mm`.

- **Land:** span 10.16 ± 0.3 against outer 11.53 gives toe 0.54 to 0.84. Foot 1.0 ± 0.25 against inner 7.53 gives heel
  0.32 nominal (-0.09 to 0.72 at the extremes). Lite-On's own pad inner gap is 7.5. Matches.
- **Pins:** 2 anode, 3 cathode, 5 GND, 6 Vo, 7 VE, 8 VCC go to OPTO_A_A, GND, GND_L, NARM, +5V_L, +5V_L. Matches.
- **Placement:** pin 1 at (83.91, 45.235); JLCPCB 0.22 off, on number.

**4. U23 (C428891), U31 (C528653), U32 (C428879)**

- **U23, U31:** SOIC16-WB span 10.10 to 10.50, land 0.60 x 2.00 at 9.30. Board is 0.6 x 2.05 at 9.30, toe 0.43 to
  0.63. Matches.
- **U32:** SOIC8 span 5.80 to 6.20. Board is 0.6 x 1.95 at 4.95 (stock KiCad), toe 0.35 to 0.55. Matches.
- **Pins:** match on all three. The CA-IS372x text table calls pin 7 an A-side pin; its figure, the JLCPCB symbol and
  the board put it on side B.
- **Pin 1:** (95.445, 45.35), (38.445, 45.35), (51.905, 47.525), all on the logic side.

**5. U41 to U44, EL357N (C359074)**: stock `SO-4_4.4x3.6mm_P2.54mm`.

- **Land:** span 7.00 ± 0.30 against outer 8.30 gives toe 0.50 to 0.80. Matches.
- **Body:** 4.10 ± 0.20 against 3.6 drawn; differs in the drawing only.
- **Pins:** 1 anode, 2 cathode, 3 emitter, 4 collector go to FLn, 0V_F, GND, INn. Matches.
- **JLCPCB:** 0.0 off.

**6. PS1, PS2**: custom `SIP-4_B05xxS-1WR3`, which cites Mornsun; both actual makers were checked.

| Item | RLT (PS1) | EVISUN (PS2) | Board | Verdict |
|---|---|---|---|---|
| Pitch | 2.54 | 2.54 | pads y = 46.19, 48.73, 51.27, 53.81 | matches |
| Pin, hole | 0.50 x 0.30, 1.00 | same | drill 1.0, pad 1.6 | matches |
| Body | 11.60 x 6.00 x 10.0 | 11.68 x 6.00 x 10.20 | 11.6 x 6.0, pins 0.9 from the face | matches |
| Pins | -Vin, +Vin, 0V, +Vo | -Vin, +Vin, -Vout, +Vout | GND, +5V, GND_H or GND_L, +5V_H or +12V_L | matches |
| Isolation | 1000 VDC | 1500 VDC | note says 1.5 kVDC | PS1 differs (finding 2) |

- **JLCPCB:** rotation 270, all four pads at 0.0, body on the +x side as drawn.

**7. U1 LM5164DDAR (C477928), L1 SWPA6045S330MT (C83451)**

- **U1 land:** TI's is 1.55 x 0.6 at 5.4, thermal opening 2.71 x 3.4. Board is 1.6 x 0.6 at 5.3, thermal pad
  2.41 x 3.1 on GND. Matches.
- **U1 pins:** 1 GND, 2 VIN, 3 EN/UVLO, 4 RON, 5 FB, 6 PGOOD, 7 BST, 8 SW. Matches.
- **L1:** Sunlord's land is gap 2.8 with pads 1.7 x 5.7; the board is the same. Matches exactly.

**8. J2**: pitch 2.77, rows 2.84, offset 1.385, holes 1.00 and 3.20: all match.

- **Boardlocks:** 47.04 ± 0.2 against 47.10 on the board.
- **Numbering:** pin 1 at (53.62, 87.90), the +x end of the rear row. That is right for a socket seen from outside the
  edge.
- **Clash check:** the flange is 12.5 high with its lower edge level with the seating plane, so it does not hit the
  board that runs 1.16 past it.
- **JLCPCB:** all 25 pads at 0.0.

**9. J1, J3, J4**: KiCad Phoenix MSTBA and MC footprints with drill and pad enlarged.

- **J1:** pitch 5.08, drill 1.6 (KEFA 1.60 +0.10/0; stock was 1.4). Matches.
- **J3, J4:** pitch 3.81, drill 1.4 (KEFA 1.40 +0.10/0; stock was 1.2). Matches.
- **Pin 1:** J1 at (147.96, 90.0) on +24V_IN; J3 at (93.285, 92.0) on GATE_OUT; J4 at (120.88, 92.0) on FIN1.
- **JLCPCB:** 0.0 off.

**10. Headers, SW2, C1, F1**

- **J9, JP1, JP2:** pin 0.64 square (0.905 across corners), XFCN hole 1.02, board 1.0. Matches.
- **SW2 land:** XKB gives outer 7.0, inner 5.0 by outer 4.5, inner 3.0. Board pads are 1.0 x 0.75 at
  (± 3.0, ± 1.875). Matches exactly.
- **SW2 circuit:** XKB joins A to B on one long side and C to D on the other, with the switch between. Board pads "1"
  (BTN_RC) are the two at y = 33.125 and pads "2" (GND) the two at y = 36.875, so it is not shorted. The 6.0 x 3.75
  pattern cannot take a quarter turn.
- **C1 land:** Honor gives base 10.3, height 10.2 ± 0.5, lead span 11.1 ± 0.2, lead gap 4.5. Board has inner 4.0,
  outer 12.0: toe 0.35 to 0.55, heel 0.25. Matches.
- **C1 polarity:** Honor cuts the base corners on the positive side. In JLCPCB's library pad 1 is positive: the "+"
  silk and the cut corners are on the pad 1 side, and the symbol has "+" at pin 1. With CPL (141.1, 36.365, 180) it
  lands at (145.6, 36.365), on board pad 1, which is +24V. The positive lead goes to +24V.
- **F1:** Littelfuse reflow land is 1.14 x 2.03, gap 1.52, outer 3.81. Board is 1.25 x 1.75, gap 1.55, outer 4.05.
  Matches.
- **Other polarized parts:** D1 to D4, D10, U22 and U30 land right by library pin name against board net.

**Heights for the enclosure check:** J2 flange 12.5; C1 10.7 max; PS2 10.2; PS1 10.0; headers 8.6; J1 8.4; J3 and J4
7.0; U21 about 4.6; L1 4.5; U20 2.8; A1 not confirmed.

## Sources

| Part | Document, revision, pages | URL | sha256 |
|---|---|---|---|
| A1 | Pico 2 data sheet, release 5 (03/07/2026); PDF pages 8, 11, 12 | https://datasheets.raspberrypi.com/pico/pico-2-datasheet.pdf | `cbcfaf881018c686495a2e53c7bd281e7e0a8217d79447d73eda7c8f74b7f675` |
| U20 | TI SLUSDV5B; pages 3, 25, 26; drawing 4218796/A | https://www.ti.com/lit/ds/symlink/ucc5304.pdf | `5b684c186a82ca1661dbe498c3c0943dc536cc3ea4f2c1e3f14d49b5218556c7` |
| U1 | TI SNVSAU4D; pages 3, 28, 29; drawing 4214849/B | https://www.ti.com/lit/ds/symlink/lm5164.pdf | `cce03619fbe13951eea47458cd45e140361637d8fef32ae143b82b16d597e32d` |
| U21 | Lite-On DS70-2008-0035 Rev D; pages 2, 18, 19 of 19 | https://datasheet.lcsc.com/datasheet/pdf/f541986eeb246b02868979a29d3adc38.pdf?productCode=C92651 | `2bb83ca36546747cf463aaf8d9b0bc6e11245b2c13b6533e37764280e7c6bbdc` |
| U23, U31 | Chipanalog CA-IS374x v1.05; pages 4, 20 | https://datasheet.lcsc.com/datasheet/pdf/a47611d83f8b8be5a0525e8630cfd482.pdf?productCode=C428891 | `fd7bb5373a55db4c54b01da61abab0454bb6841799568b9fc51f3210bc4042fb` |
| U32 | Chipanalog CA-IS371x/2x rev C; pages 5, 21 | https://datasheet.lcsc.com/datasheet/pdf/7a41728767d8cfd8a0e142f700d570d7.pdf?productCode=C428879 | `e0570f476c6a89dd066427feaa2feb157c942b1a73c2f74405c89c366f0f8d16` |
| U41 to U44 | Everlight DPC-0000014 Rev. 10; page 7 | https://www.everlighteurope.com/custom/files/datasheets/DPC-0000014.pdf | `06636ecb37b8f2ad1ece218165315c9f458a620ed19e8679eddc213e26cdbc3e` |
| PS1 | RLT B-S-1WR3 rev A1; page 3 | https://datasheet.lcsc.com/datasheet/pdf/2aabaa2065130a0ea17c22b8bc16f04b.pdf?productCode=C512048 | `a5461bd8ca1ff6efc7870fe44904494e77d1f8b03f1b4e2029a983daf736d387` |
| PS2 | EVISUN B_S-1WR3 V1.0; page 4 | https://datasheet.lcsc.com/datasheet/pdf/c319f7eb60cbe36257d5851eb6174fa0.pdf?productCode=C7465188 | `8de05359b350dbea96135a17e68edb03c15a7522e9f331e38be8a34f3ce023d5` |
| L1 | Sunlord SWPA catalog (PDF dated 2025-05-12); page 2 | linked from https://jlcpcb.com/partdetail/C83451 | `11a724088069e1fecf42943e5609b675cb1f8455afb09d433ea21f6e2bbb12d1` |
| J2 | CONNFLY C-DS1037-XXXXXXXX-XXX-H, rev H | https://datasheet.lcsc.com/datasheet/pdf/c4cb10194f6aa70c266152eda573acf9.pdf?productCode=C77838 | `f18e7763714fac2c6b530d217d7561951e051019912adeff99faff3de049a3a4` |
| J1 | KEFA KF2EDGR-5.08 rev A | https://datasheet.lcsc.com/datasheet/pdf/50dc2d683fb501b638dea6cde12ab25d.pdf?productCode=C441204 | `f961c280b58efa5b3c4603cf825e0b9e6cc986706f559dc430db8743ebcc43c8` |
| J3, J4 | KEFA KF2EDGR-3.81 rev A | https://datasheet.lcsc.com/datasheet/pdf/11686e49efb193cb1c7cfe22ba6039ad.pdf?productCode=C441184 | `78e29bea78fe561ceae5c1d91782dbb4b95485d5b45d5577a67969194662b30f` |
| Headers | XFCN PZ254V-11-XX rev A1 | https://datasheet.lcsc.com/datasheet/pdf/3b85a1cdf6ed945f2e278f00c1e42442.pdf?productCode=C492401 | `d4cb67e0fd15267bd26f8e782f79b44bc2c8e05fd2ac63c5a88712860c9aacd0` |
| SW2 | XKB TS-1187A-X-X-X rev A0 | https://datasheet.lcsc.com/datasheet/pdf/56c8799ae5193945a16a1ffbe378246a.pdf?productCode=C318884 | `64b75233cadaceb75ab3f3e33b532af8d04de98821c910ea13eb76c5fd1eed34` |
| C1 | Honor RVT series (PDF 2021-12-06); page 2 | https://datasheet.lcsc.com/datasheet/pdf/4ec4cfc2b89f173d2532ed891957b1a7.pdf?productCode=C45162 | `285ae57abc097a56fae89388feef643b79f8d7c2901d6457de4bc00a5f91ce1b` |
| F1 | Littelfuse 466 series, revised 05/18/15; page 3 | https://datasheet.lcsc.com/datasheet/pdf/0bcfbc78ab5946639ddffe2b4625af7e.pdf?productCode=C151135 | `c08f5686d773c27b9e2bdb432263b02dcbf3b910c988eb5c39aa60229c258a5f` |

Part data came from three public endpoints, fetched 08:45 to 09:04 UTC with no sign-in:

- JLCPCB's library: `https://easyeda.com/api/products/<C number>/components?version=6.4.19.5`
- LCSC's records: `https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=<C number>`
- JLCPCB's part pages: `https://jlcpcb.com/partdetail/<C number>`

No data sheet is committed; each is linked above with the sha256 of the copy that was read.

## Running it again

`S` is the `study-rev-a1` folder and `T` a scratch folder outside the repository. `board_pads.py` and `under_body.py`
need KiCad 9's `pcbnew`.

```bash
python3 -I scripts/fetch_jlc.py $S/round6/order/jlc/scan-controller-bom.csv $T/jlc $T/jlcpage
python3 -I scripts/identity.py $S/round6/design.py $S/round6/order/jlc/scan-controller-bom.csv $T/jlc $T/identity.json
/usr/bin/python3 -I scripts/board_pads.py $S/round6/scan-controller.kicad_pcb /usr/share/kicad/footprints $S/round6/lib/scan_controller.pretty $T/board_pads.json $S/round6-review/board/out/round6_pads.csv
python3 -I scripts/jlc_landing.py $T/board_pads.json $S/round6/order/jlc/scan-controller-bom.csv $S/round6/order/jlc/scan-controller-cpl.csv $T/jlc $T/jlc_landing.json
python3 -I scripts/jlc_stock.py $S/round6/order/jlc/scan-controller-bom.csv $T/jlcpage $T/jlc_stock.json
python3 -I scripts/pins_vs_board.py $S/round6/design.py $T/board_pads.json $T/pins_vs_board.json
/usr/bin/python3 -I scripts/under_body.py $S/round6/scan-controller.kicad_pcb $T/under_body.json U20 U21 U23 U31 U32 U41 U42 U43 U44 PS1 PS2
python3 -I scripts/collect_results.py $T/board_pads.json $T/jlc_landing.json $T/identity.json $T/jlc_stock.json $T/pins_vs_board.json $T/under_body.json results.json
```
