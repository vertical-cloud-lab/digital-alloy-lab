# Round 2 layout and order files: review before a re-order

Review asked for on PR 653, done on 2026-12-25 from the files in [`../../round2/`](../../round2/) (board
`round2.kicad_pcb`, order zip `rev-a1-round2-gerbers.zip`) with rev A's released BOM and placement file
(`kicad/out/jlc/`). KiCad 9.0.8 on Linux. Nothing in `round2/`, `round3/` or `kicad/` was edited; fixes are patches in
[`fixes/`](fixes/).

Each finding says where it is, what goes wrong, how sure I am and the smallest fix. **Verified** means measured or
read in this review, with the method named. **Suspected** means a judgment that was not measured.

## Answer

**Order round 2 after one named fix: change U50's part number from C16360 to C2859595 in the BOM**
([`fixes/01-u50-part-number.patch`](fixes/01-u50-part-number.patch)). C16360 has no stock, so the order cannot be
placed as the files stand. The board itself needs no change to be ordered: its copper matches the schematic with no
short and no open, and every part lands on its pads the right way round. Against rev A it takes 290 vias out of the
pads. In four places the reroute left something slightly worse than rev A (findings 4, 5, 6 and 12); each is small,
and none is a reason to hold the order. Round 2 is rev A with three repairs (the vias, three connectors' holes, two
paste openings): it has rev A's circuit and placement, and none of the other changes written down for rev A1
(table at the end of section 4).

With the order (none of these changes a file in `round2/`):

- **BOM:** U50's line reads C2859595 (patch 01). The BOM with that one line changed is ready to upload in
  [`fixes/order-round2/`](fixes/order-round2/), beside a table of the three files for the form and their hashes.
  Patch 02 lets `export.py` write the order files. **Patch 01 was
  incomplete until 11:26 UTC** (finding 14): it left `kicad/out/jlc_parts.json` alone, the stored table that
  `export.py` writes the BOM from, so a rerun of the export after the patch put C16360 back. It changes that table
  now. [`fixes/make_order_files.sh`](fixes/make_order_files.sh) runs the whole chain in a scratch copy: on round 2
  the gate passes, the BOM differs from the released one in U50's line only, and the placement file is identical.
  Read U50's and L1's stock again on the day; L1's alternative is C354635. The repo's own stock check does that
  for every line in under a minute: `python3 kicad/jlc_parts.py`. Its stored result is from Dec 17. Run here in
  scratch copies, it raised its error for C16360 without patch 01 at 11:32 UTC ("stock 0 < 40 needed") and none
  with patch 01 at 11:24 and at 11:48 UTC. `RESOLVE=1 bash fixes/make_order_files.sh <board> <work dir>` does the
  read and then the export in one go. On round 2 at 11:48 UTC: no stock flag, the fresh table has the same part
  numbers as the patched stored one, the gate passes, and the BOM and placement file come out byte for byte as
  the ones named in [`fixes/order-round2/`](fixes/order-round2/). At 12:25 UTC, my last read, C16360 was still 0
  at JLC and at LCSC and C2859595 had 583. L1's C83451 had 864, down from 970 at 11:48 UTC; its alternative
  C354635 had 29,406 at 11:49 UTC. J2's C77838 had 385 at 12:44 UTC, down from 460 at 12:25 UTC; that is still
  77 times the five pieces an order takes.
- **Via covering: "Tented"**, not "Plugged" (285 of the 351 vias are within 0.35 mm of a pad opening).
- **Assembly type: Standard.** JLC places the Pico 2 on Standard only, and its part page says X-ray inspection is
  required for it, so expect that line on the quote (the repo's resolver notes both).
- **Board: 4 layers, 1.6 mm, 1 oz outer and 0.5 oz inner copper**, as for rev A. No stackup has to be specified:
  nothing is impedance-controlled (the Dec 23 review's board-settings check, `review/2026-12-23/`). The spec names
  JLC04161H-7628, which the repo's models assume. JLC builds to the form, not to the job file in the zip.
- **Tick all 84 BOM rows**, as in the first order: 13 rows share a part number with another row (counted from
  the BOM: six numbers, on 13 rows). That JLC's form leaves those unticked is from the Dec 23 review; I could not
  see the form.
- **JLCDFM lists four results under U1** (the README's run). They are its thermal vias in the heat pad, and intended.
  JLC paused the first order on Dec 24 to ask about vias in pads (`scan-controller/README.md`). These four are the
  only vias left in a pad, so a line in the order's remark field saying they are intended may save a second pause.
- **If JLC's placement preview offers to turn D5, D6 or D9, decline** (finding 10).
- The surface finish is the round log's item 10, from the best-practices review; this review has nothing against it.

On the built boards:

- **Before first power, a meter across R2:** 7.6 to 10 kΩ, not a few ohms (finding 4; round 2 boards only).
- **Scope the 5 V rail at D3 or L1**, not at TP2 (finding 2; rev A boards too).
- **Lock washers of 6 mm at MH2 and MH3, and none at MH1 and MH4** (finding 11; rev A boards too).

**Better, by a small margin: round 2b in round 2's place.** Findings 3 and 4 are fixed and checked in
[`fixes/round2b/`](fixes/round2b/): round 2 with 28 vias moved and nothing else changed. It passes every check that
round 2 passes. It has not been through JLCDFM, which I did not run, so run its zip through that first. Neither
finding is a reason to hold round 2.

**If the layout is opened for more than that**, that board replaces both. The round log has had it so since
11:22 UTC: round 4 is being built on issue 551 from the placement review's candidate (round 2b with the capacitors
at L1). The candidate exists since 11:05 UTC, passes this review's board checks as round 2b does, and since
11:28 UTC has order files that pass the repo's order gate. **Round 4's own board was pushed at 11:48 UTC** with
the part changes made, again with its silkscreen at 12:03 UTC, and again at 12:16 UTC with Q2's part chosen
(Nexperia BSS138P, C75547; no copper or silkscreen change). I ran this review's check chain on all three, at
11:52, 12:04 and 12:21 UTC, with the same result: KiCad
DRC with parity against its own schematic 0 errors, the netlist rebuilt from its Gerbers 0 shorts and 0 opens,
JLC's limits clean, the repo's signal models as the candidate's, and finding 11 (the mounting pads) fixed
(section 11). The silkscreen answers finding 7. **Since 12:34 UTC it has order files of its own**
([`../../round4/order/`](../../round4/order/), commit `2f9a2604`), written through its order gate. I checked them
at 12:35 UTC as I checked round 2's (section 11): the BOM and the placement file are byte for byte the two files
my dry run of its export had produced at 12:23 UTC; the zip is a plot of its board, line for line; the netlist
rebuilt from the zip alone has no short and no open, two ways; the placement points sit on the paste openings; and
the BOM and placement file name the same 190 parts. Patch 04, which the dry runs needed, is superseded: round 4
made the same three body records itself. What is left for it is JLCDFM on its zip and a person's look at the
silkscreen.

The boards that exist, side by side (12:40 UTC):

| Board | Order files | What it fixes beyond rev A | Findings of this review still in it | Left to do before it is ordered |
|---|---|---|---|---|
| Round 2 ([`../../round2/`](../../round2/)) | Its zip, rev A's placement file, and the BOM in [`fixes/order-round2/`](fixes/order-round2/) (rev A's with U50's line changed) | 290 of the 294 vias in pads, three connectors' holes, two paste openings | 2 to 7 and 11 to 13 | Nothing on the files once that BOM is used. JLCDFM's assembly check has been run on it (the study README: "lead to hole distance", 4 results, all under U1) |
| Round 2b ([`fixes/round2b/`](fixes/round2b/)) | Its own zip; the same BOM and placement file as round 2 | The same, and findings 3 and 4 (28 vias moved away from neighboring pads) | 2, 5 to 7 and 11 to 13 | JLCDFM on its zip |
| The placement review's candidate ([`../placement/out/fix_no1/round2b_no1/`](../placement/out/fix_no1/round2b_no1/)) | Since 11:28 UTC: [`out/candidate_round2b_no1/order_files/`](out/candidate_round2b_no1/order_files/), written by the repo's export through its gate; U50's new number is in its BOM | The same, and finding 2 (C4 and C5 at L1) | 5 to 7 and 11 to 13 | JLCDFM on its zip; a look at D3 and C5 in JLC's preview (both are turned) |
| Round 4 ([`../../round4/`](../../round4/), from the candidate; board at 11:48 UTC, silkscreen at 12:03 UTC, Q2's part at 12:16 UTC, order files at 12:34 UTC) | [`../../round4/order/`](../../round4/order/), written by its own export through its gate; checked here as round 2's were (section 11) | The same, and findings 7 (silkscreen) and 11 (mounting pads); the other reviews' part changes (U20, U21, Q2, R8, R9) | 5, 6, 12 and 13 | JLCDFM on its zip; a person's look at the silkscreen, and at D3 and C5 in JLC's placement preview (both are turned from rev A) |

Findings 8, 9, 10 and 14 are about the order gate, stock, JLC's LED numbering and the export's stored tables, not about a board.

Round 3 on top of round 2 (item 7) is done: it routes with 0 DRC errors and matches round 3's netlist with no
short and no open (section 7). It is not a board to order: the gate review has since advised dropping round 3's
circuit as drawn.

## 1. What stops an order

| # | Where | What goes wrong | How sure | Smallest fix |
|---|---|---|---|---|
| 1 | BOM line 82, U50 = C16360 (TI SN74LVC1G02DBVR) | JLCPCB and LCSC both show 0. JLC cannot quote the assembly with this line | Verified: read from JLC's parts library at 07:17, 07:52, 07:57, 10:15, 11:49 and 12:25 UTC and from LCSC (0 each time); the repo's own stock check raised its error for this line at 11:32 UTC | BOM line to **C2859595** (TI SN74LVC1G02DBVT: the same chip on a 250-piece reel, 583 in stock, minimum 1). The placement row does not change: JLC's library footprint for the new number has pin 1 in the same corner around the same origin, and the repo's own landing check places it right (190 of 190 land). JLC draws the new number's pads 0.2 mm nearer the body and 1.0 mm long instead of 1.1; with the row as it is they lie wholly on the board's pads (read again from both library records at 11:20 UTC). Patch 01 changes the BOM line, `jlc_parts.py`, `jlc_bodies.json` and U50's entry in `kicad/out/jlc_parts.json` (the last added at 11:26 UTC, finding 14) |

Not checked: whether JLC still holds parts from the first order. The Dec 23 review recorded that it would hold them
until about Mon Dec 28 (`review/2026-12-23/README.md`); seeing whether any remain needs the account. If U50's are
still held when the re-order is placed, the line can stay as it is. If not, C2859595.

C7394016 (UMW) is **not a true drop-in**, though it would work here: same pinout and package, but CMOS input
thresholds (0.7 and 0.3 × VCC against TI's 2.0 V and 0.8 V), 85 °C against 125 °C, 7.6 ns against 4.5 ns, and no CDM
rating. Both data sheets were read. [`stock/REPORT.md`](stock/REPORT.md) has the comparison, the ranking of four
candidates and the stock of all 84 BOM lines.

## 2. Findings that do not stop an order

| # | Where | What goes wrong | How sure | Smallest fix |
|---|---|---|---|---|
| 2 | 5 V rail. C4 and C5 (22 µF each) are at (22.6, 24.3) and (26.9, 28.6), beside the unfitted U2. The buck (U1, L1) is at (152, 37) and (160, 38) | The buck has no output capacitor at its inductor. The rail is 0.4 mm track with no pour. Along the copper from L1's output pad, the first capacitor on the rail is C33 at 62 mm, then C18 at 106 mm, and C4 and C5 at 173 and 178 mm. (In a straight line from L1's pad they are 139 and 136 mm away, the figure in the round log.) Only C10 (10 µF) is near, behind diode D3. **Rev A is the same** (171 and 176 mm). A model gives steady switching at about 420 kHz with about 32 mV peak-to-peak at the inductor (21 to 48 mV over the assumptions tried), 10 mV at PS2, 8 mV at PS1 and 2 mV at TP2, against 4 mV everywhere with C4 and C5 at L1 | Distances: verified from the board's tracks on both boards (`scripts/rail_path.py`). Ripple: a model, not a measurement ([`buck/`](buck/), figure [`buck/buck_rail.png`](buck/buck_rail.png)). Cause: verified by reading `gen_pcb.py`: its rule puts a capacitor with no local net beside the nearest IC on the same rail, U1 has no pin on +5V, and L1 counts as a passive part | Not needed for round 2 to work. On the rev A boards, scope the rail at D3 or L1; TP2 is at the quiet end and will look clean. For a re-spin: C4 and C5 next to L1's output pad. There is a free strip 2.4 mm wide right of L1 (x 163.3 to 165.7, y 34.5 to 41.5), enough for one 1206 turned 90°. The placement review has since done it with everything else fixed: C4 and C5 below L1, 3.9 and 6.1 mm of copper from its pad (section 11). For a regenerated board, patch 03 |
| 3 | 18 vias, among them U41.4, U42.4, U43.4, U44.4 (hole 0.102 mm from the pad), U10.8 (0.109), U51.2 (0.122), U12.3 (0.129), and 11 more at 0.15 to 0.16 mm. Close-up: [`img/opto_pin4_vias.png`](img/opto_pin4_vias.png) | The hole is closer to a soldered pad than 0.2 mm; for the first seven the via's ring still lies under the pad's end (they did not move from rev A). The vias are covered by solder mask, and JLC's smallest mask web is 0.10 mm, so there is no margin if the mask is off by its tolerance: a little solder can run into the hole. JLCDFM's assembly check no longer lists them (the README reports 4 results, all under U1) | Verified two ways: from the Gerbers (`scripts/via_pad_distance.py`) and by KiCad's DRC with the rule raised from 0.10 to 0.20 mm (18 hits, the same vias) | Run the via mover once more **on round 2** with `--gap 0.20`: tried, 18 of 18 move, none stuck, and the board passes every check ([`fixes/round2b/`](fixes/round2b/)). Rerunning it from rev A at 0.20 mm is not as clean: one via (A1 pin 9, XY_Z) stays in its pad. Either way, order **tented** vias; JLC's "plugged" option asks for 0.35 mm from mask openings, which most vias here don't have |
| 4 | 11 small parts: R2, R5, R11, R13, R16, R52, R63 (0603) and C10, C12, C18, C41 (0805). Close-up: [`img/r2_fb_via.png`](img/r2_fb_via.png) | The mover put a via in the gap between the part's own two pads, 0.15 to 0.20 mm from the other pad and partly under the body. Rev A had none there (its vias were in the pads). The copper spacing rule is met and the via is under mask, so only a mask flaw or a solder ball could join the two. The one that matters is **R2**: its ground via is 0.16 mm from the feedback pad, and feedback shorted to ground sends the 5 V rail toward the input voltage | Verified from the board files (`scripts/vias_between_pads.py`, `out/vias_between_pads.json`: 0 in rev A, 25 in round 2, 11 of them closer than 0.3 mm to the other pad). Cause verified by reading the mover and by a run: its `--gap` holds for pads of the via's own net, and from another net's pad it keeps only the copper clearance (0.15 mm); told to use 0.32 mm on these vias alone, it put eight of them 0.18 mm from the other pad and left R2's and R5's. The consequence at R2 is from the LM5164's control law, not simulated | [`fixes/move_between_pad_vias.py`](fixes/move_between_pad_vias.py) moves the 10 on fitted parts to 0.30 mm or more from the other net's pad; R2's ground via ends 1.08 mm from the feedback pad. Done and checked in [`fixes/round2b/`](fixes/round2b/); before and after: [`img/round2b_r2_r5.png`](img/round2b_r2_r5.png). If only one is moved, move R2's. The mover (PR 650) should get the same rule. **If round 2 is ordered unchanged, a meter settles this on each built board before first power:** across R2 it should read 7.6 to 10 kΩ (its 10 kΩ, with R1's 31.6 kΩ and the unpowered 5 V rail beside it; no other part gives a path at DC), and a few ohms means the via has bridged; R5, R11, R13, R16, R52, R63, C10, C18 and C41 should likewise not read as a short |
| 5 | Final gate AND, U57. Close-up: [`img/u57.png`](img/u57.png) | The reroute changes which copper sits next to which around the most important gate. New: a +3V3 via under the body, 0.17 mm from the PERMIT pad (pin 6); the GATE_DRV and DWELL_WIN vias side by side, rings 0.20 mm apart; a GATE_FINAL via 0.18 mm from a ground via. All under mask and within the rules. +3V3 to PERMIT is the same pair as pins 5 and 6, so it adds no new fault. GATE_DRV to DWELL_WIN is a new neighbor pair (they are not adjacent pins): bridged, the two gate outputs would fight and the dwell limit could be lost | Verified from the board files (`out/via_other_net.json`: vias within 0.20 mm of another net's pad 28 → 47; other-net via pairs within 0.30 mm 4 → 12). The cause is the mover's rule in finding 4. The effect of a bridge is reasoning, not simulation | For the gate review's fault list. In a re-layout, set the two vias 0.5 mm or more apart. Round 3 redoes this corner anyway |
| 6 | Buck input: C3 (2.2 µF ceramic) to U1 pin 2. Close-up of both boards: [`img/buck.png`](img/buck.png) | The switching current's capacitor reaches the VIN pin through two vias and an inner-layer track: 5.4 mm in rev A, 7.6 mm in round 2, because the +24V via moved from C3's pad to between its pads. The electrolytic C1 is 3.2 mm away on the top layer, but it is the wrong part for fast edges. Expect a little more ringing on the switch node; at 24 V in and under 1 A this is far inside the part's ratings | Path verified (`scripts/rail_path.py`). Ringing suspected, not modeled | None for round 2. On a re-spin, put C3 at U1's pins 1 and 2 on the top layer |
| 7 | Silkscreen | Round 2's silkscreen is rev A's with "rev A1" in the title. None of the rev A1 silkscreen changes now listed in `design/spec.md` are in it (the list was added on the PR's base branch on Dec 25, commit `cfead614`; this branch's copy of the spec is older): no test point carries its signal name (only "TPnn"), J3 and J4 have no pin numbers, the boxes of 48 reference texts overlap another's (28 of them with strokes that touch, 14 pairs), 91 lie more than a fifth inside another part's courtyard, and all 226 are 0.8 mm high with 0.12 mm lines (JLC's page asks 1.0 mm and 0.15 mm) | Verified by script on the board file (`scripts/test_repair.py`); sizes and collisions confirmed by KiCad's own tests and from the silkscreen Gerber (section 8) | Bundle the spec's list into the re-order if the layout is opened. Check legibility on the rev A boards when they arrive: they carry the same text. Round 4's board has it since 12:03 UTC (section 11) |
| 8 | `kicad/assembly_checks.py`, the order gate | It fails round 2 on `paste`: A1's TP2 and TP3 have no paste. That is intended and right (the Pico 2 data sheet lets unused test points stay unconnected), but `export.py` will refuse to write order files | Verified by running the gate on Linux, where its DRC step also runs (and passes) | Patch 02 adds the override with the count pinned at 2. With patches 01 and 02 on a scratch copy, `export.py check` passes for round 2 ([`out/order_gate_round2_patched/`](out/order_gate_round2_patched/ORDER-CHECKS.md)) |
| 9 | A1, Raspberry Pi Pico 2 (C41407547); L1 (C83451) | The Pico 2 was down to 34 at JLC at 07:57 and 09:13 UTC (395 on Dec 17) and **was restocked to 994 by 10:15 UTC** (LCSC 960), so it is no longer short. It needs JLC's Standard assembly, not Economic. L1's part fell 39 % in two days and went from 987 to 970 between 07:57 and 09:13; it was still 970 at 11:48, then 965 at 11:49 and 864 at 12:25 UTC | Verified live: every BOM line read at about 07:30 and again at 10:15 UTC ([`stock/stock_reread.csv`](stock/stock_reread.csv)); these two parts read four and five times | None today. If L1's line shows short at order time, C354635 (CENKER CKCS6045-33uH/M, 29,406 in stock) has the same ratings and the same JLC footprint; the other alternatives are in the stock report |
| 10 | D5, D9 (red), D6 (yellow) | JLC's library numbers these LEDs anode-first, so its pin-1 dot is at the opposite end from the other nine LEDs. The placement file is right: the cathode lands on the ground pad | Verified twice from JLC's library records | None. If JLC offers to turn them, decline |
| 11 | The four mounting holes, MH4 above all. Picture: [`img/mounting_holes.png`](img/mounting_holes.png) | Each mounting pad is 6.4 mm across and the ground pour starts 0.3 mm outside it. At MH4 the XY_SYNC track passes 0.33 mm from the pad on the top layer. An M3 pan head (5.6 mm) or a 6 mm washer stays on the pad. A standard 7 mm washer reaches the pour at all four holes and, with 0.2 mm of play, lies over the edge of the XY_SYNC track. If it cuts through the solder mask, at MH4 the scan head's sync line is shorted to the box, and at MH2 the head's ground is tied hard to chassis, past its 1 MΩ and 4.7 nF. **Rev A is the same**, so this holds for the boards already ordered | Geometry verified two ways on both boards: from the board files (`scripts/mounting_holes.py`, `out/mounting_holes_round2.json`) and by KiCad's rule engine with a 0.5 mm rule around the mounting pads (one hit: XY_SYNC at MH4, 0.327 mm). Whether a washer cuts the mask is suspected, not tested | No board change. The enclosure's parts list (`enclosure/out/enclosure_bom.csv`) puts an M3 external-tooth lock washer under each board screw, type "to select". Select the 6 mm size (DIN 6797 A for M3 is 3.2 × 6 mm in [McMaster's](https://www.mcmaster.com/products/din-6797-lock-washers/) and [RS's](https://uk.rs-online.com/web/p/washers/0276847) listings): with all the play taken up its teeth end at the pad's edge. Not a 7 mm one. At MH1 and MH4 the pads join nothing, so the washer can be left off there, which takes the XY_SYNC risk away entirely; the bonds that matter are MH2 and MH3. Below the board, the standoff the parts list names (Harwin R30-1010802, a 5.5 mm hex in [DigiKey's listing](https://www.digikey.be/en/products/detail/harwin-inc/R30-1010802/2264464)) is 6.35 mm across its corners and stops 0.13 mm short of the bottom pour with full play; a 6 mm hex would reach it. On a re-spin, keep tracks and pour 1 mm off the mounting pads. Round 4's board (11:48 UTC) has the space: 1.0 mm on the outer layers, 0.5 mm inside, and nothing of another net under a 7 mm washer at any hole |
| 12 | Inner layer In2 (52 places) and the bottom layer (12). Close-up: [`img/sharp_corners.png`](img/sharp_corners.png) | Where a track ended at a via that moved, the track still runs to the old spot and a new piece doubles back to the via. That leaves 67 corners sharper than 90° (the sharpest 9°) against 4 in rev A, and 16 short pieces lying on top of another track. No electrical effect: the wedge can only close up with copper of the same net. Some fabricators' checkers list such corners as acid traps | Verified by script on the board files (`scripts/sharp_corners.py`, `out/sharp_corners.json`) and by KiCad's own track-angle rule, pair by pair (section 8). Round 2b has 72: its second step added 5 | None for the order. The mover (PR 650) should cut the track back to meet the via. `fixes/move_between_pad_vias.py --soft-corners` now does that for its own moves. Tried on round 2b in a scratch copy: 66 corners, KiCad DRC 0 / 0 / 0, netlist from the Gerbers 0 shorts and 0 opens. Round 2b as committed was built without the option and is unchanged |
| 13 | J2, the DB-25 (CONNFLY DS1037-25FNAKT74-0CC, C77838), at the connector edge | Its footprint is KiCad's variant with the pin rows 9.90 mm behind the flange. CONNFLY's drawing for the fitted part gives 7.2 mm ("Right Angle (7.2 mm) Type"): 8.10 mm from the flange's front face to the near pin row, where the footprint's model has 10.30 mm. The holes are the same in both, so the part solders. In CONNFLY's drawing the flange's lower edge is level with the seating plane (the board locks start there), so the flange sits over the board and not against its edge; that is read from the drawing, not measured on a part. But the flange's front face lands 1.16 mm inside the board edge, not 1.04 mm beyond it on the box wall where the box model has it: 2.2 mm short. With jack posts on the wall the plug then stops short of full mate (3.4 mm with the real wall, the installed review's figure). **Rev A is the same.** The Dec 23 review listed it for the next revision; round 2 keeps every part where it was, so it is still there | Verified, two readings of each number: the near pin row is 9.26 mm from the edge in the order's drill file (`scripts/j2_flange.py`, [`out/j2_flange.json`](out/j2_flange.json); the Dec 23 review measured the same); 8.10, 9.52 and 10.94 mm to near row, board locks and far row read from CONNFLY's drawing by me, as that review read them. Whether the plug mates is the installed review's analysis, not checked here | None on the board for this order. The installed review's fix needs no board change: a 2.4 mm conductive spacer frame between flange and wall, or J2's own jack screws brought through the wall ([`../installed/fit/FIT.md`](../installed/fit/FIT.md), B1). In a new layout, KiCad's `EdgePinOffset7.70mm` variant of the same footprint, which moves the connector's pins 2.2 mm toward the edge |
| 14 | `kicad/export.py` and its two stored tables, `kicad/out/jlc_parts.json` and `kicad/out/jlc_footprint_check/result.json` | The export writes each BOM line's part number from the first table, and each placement row's rotation and origin from the second. Both were made for rev A and are not refreshed by the export. So after a part number is changed in `jlc_parts.py`, a rerun of the export still writes the old number, and the gate passes it (it has no stock check): the first version of patch 01 did exactly that with U50. And after a part is turned on the board, its placement row keeps the old rotation; the gate does catch that (`cpl_landing`). On the placement review's candidate it refused C5 and D3 until the fit was run again. Neither touches round 2 as long as its BOM is the patched file: round 2 turns no part | Verified by running it, 11:21 to 11:28 UTC: the export on scratch copies of round 2, round 2b and the candidate, before and after each fix (`fixes/make_order_files.sh`) | For this order: patch 01 as it is now. For round 4: `jlc_parts.py`, then `jlc_footprint_check.py` on the new board, then `export.py`. The script does all three when run with `RESOLVE=1` and a cache of library records (without `RESOLVE=1` it relies on patch 01's edit of the stored table, which covers U50 only); the three in a row were run on round 2 at 11:48 UTC. Later: make the export refuse when a stored table is older than `jlc_parts.py` or the board |

## 3. Checked and found fine

| What | How | Result |
|---|---|---|
| The order zip is what the board file plots | Re-plotted `round2.kicad_pcb` with `export.py`'s options and compared all 14 files | Identical apart from the date, the version text and line endings |
| Netlist from the Gerbers and drill files alone | Two independent ways: my own Gerber reader (copper overlap per layer, joined by plated holes), and gerbv bitmaps at 20 µm per pixel with pixel connectivity. Pad positions come from the board file because the Gerbers carry no net or pin attributes; net names come from a fresh netlist of the schematic | 164 nets, 683 pins, **0 shorts, 0 opens** both ways. No copper group without a pad, no plated hole touching no copper. Two planted faults (one open on GATE_OUT, one bridge on U57 pins 4 and 5) were both caught |
| Every difference from rev A | Board files object by object (`scripts/compare_boards.py`), then the two Gerber sets picture by picture (`scripts/gerber_image_diff.py`) | See section 4. Every differing spot in the Gerbers ties to a listed change |
| The BOM and the placement file list the fitted parts and no others | Designators in both files against round 2's board file | 190 in the BOM's 84 lines and 190 placement rows, the same 190 the board marks as fitted; none twice; every row on the top side. The board's other 36 footprints are 8 parts marked not fitted, 24 test pads and 4 mounting holes |
| Each capacitor's rated voltage against the rail it sits on | The rating in JLC's record for the BOM line's part number against the nets of the part's pads in the board file (`scripts/cap_ratings.py`, [`out/cap_ratings.json`](out/cap_ratings.json)) | 61 fitted capacitors, a rating found for each, none rated under twice its voltage. On the 24 V input: 100 V parts (C1, C2, C3). On 12 V: 25 V and 50 V. On 5 V and 3.3 V: 25 V and 50 V. C32 across the chassis bleed: 1 kV |
| All 190 fitted parts: footprint, pin 1, polarity, rotation | JLC's library footprint for each part number placed from its placement row; makers' pin tables against the schematic | 190 of 190 land on their pads. [`footprints/REPORT.md`](footprints/REPORT.md) |
| The placement file and the Gerbers share one coordinate frame | From the order files alone (`scripts/cpl_vs_paste.py`): for each two-pad part, the placement point against the two nearest openings in the paste Gerber | 138 of 138 points lie at the middle of their two openings, within 0.001 mm. A shifted origin, a flipped axis or a mirrored board would fail every one |
| J1, J3, J4 holes | KEFA's drawings, read twice | 1.60 mm and 1.40 mm are the maker's own "PCB hole" figures; the drill file has 1.6 × 2 and 1.4 × 9 |
| The job file in the zip | Read | 4 layers, 1.6 mm, 166.1 × 100.1 mm. It lists KiCad's default stack (three 0.48 mm dielectrics), not the JLC04161H-7628 stack the spec names. JLC builds what the order form says, not the job file. Nothing on this board depends on impedance, and the Dec 23 review's board-settings check found that no stackup has to be specified |
| The order zip is a plot of the board file that was checked | The board plotted afresh on the runner with the order export's options, and each of the zip's 14 files compared with the fresh one line by line, leaving out line endings, the creation date and KiCad's build string (`scripts/zip_vs_fresh_plot.sh`, [`out/zip_vs_fresh_plot_round2.json`](out/zip_vs_fresh_plot_round2.json)) | 0 differing lines in all 14 files: the four copper layers, both masks, pastes and silkscreens, the outline, both drill files and the job file. The zip was plotted on Dec 24 23:47 (−07:00) on another machine and matches. So nothing in the zip is older than `round2.kicad_pcb` or was edited after plotting. Control: one via moved by 0.05 mm in a scratch copy shows as 6 differing lines in 5 files. Round 2b's zip against its board: 0 as well. The zip of the first order had 16 files: these 14 and two drill maps (`-drl_map.gbr`), drawings for a person that JLC does not need. `export.py` run on round 2 writes the same 16, and its 14 shared files match round 2's zip in every line but the header ([`fixes/order-round2/zip_vs_round2_zip.json`](fixes/order-round2/zip_vs_round2_zip.json)) |
| Layer order in the zip | File names, the layer attribute inside each copper Gerber, and the job file | All three agree: `F_Cu.gtl` is L1, `In1_Cu.g1` L2, `In2_Cu.g2` L3, `B_Cu.gbl` L4, and L2 is the layer with the ground planes. The naming is the same as in rev A's zip. The unplated-drill file is empty, which is right: the board has no unplated hole |
| Outline and mounting holes against `design/board_spec.json` | Read from the outline Gerber and the drill file alone | 166 × 100 mm, closed; the notch is an arc of radius 6.000 mm centered at (83, 100.2); four 3.2 mm holes at (5, 5), (5, 93), (106, 5) and (161, 93): all as `board_spec.json` and the enclosure model have them. (`design/spec.md` calls the notch 5.5 mm; the files agree on 6.0.) The other two 3.2 mm holes are the DB-25's board locks |
| No part sits on another | Which tests the project switches off; then every footprint's courtyard from the board file, compared pair by pair with my own geometry code (`scripts/courtyards.py`, [`out/courtyards_round2.json`](out/courtyards_round2.json)) | The project ignores three of KiCad's tests: two that compare footprints with the library, and silkscreen overlap (run separately, finding 7). Courtyard overlap is on and reports none. My count: all 226 footprints have a courtyard and no two overlap; one part moved onto another on purpose was caught. Round 2b is the same, and so are the round 3 layout's 251 footprints |
| The pours were filled after the last track change | Every pour refilled with KiCad's own filler in a scratch copy, and the stored fill compared with the new one point by point (`scripts/refill_check.py`, [`out/refill_check.json`](out/refill_check.json)) | Rev A and round 2b: no pour changes. Round 2: one pour (the logic ground on the top layer) comes back with 2 fewer of its 20,399 points and the same area to 0.0001 mm²; the other 15 are identical. So the Gerbers show the copper KiCad's DRC judged |
| KiCad DRC with schematic parity | `kicad-cli pcb drc --schematic-parity --all-track-errors` | 0 errors, 0 unconnected, 0 parity. 100 warnings: 85 silkscreen over copper, 12 silkscreen near the edge, 2 slivers on In2.Cu, 1 loose track end 0.1 mm long at (81.18, 30.10) |
| Vias in pads | From the Gerbers; then against the paste apertures in the board file, which for the Pico module are 0.3 mm larger all round than its pads (`scripts/via_under_paste.py`, [`out/via_under_paste.json`](out/via_under_paste.json)) | 294 holes in or touching a pad in rev A, 4 in round 2 (U1's thermal vias, intended). Under printed paste: 287 holes in rev A, 4 in round 2 (the same four), and no other hole within 0.10 mm of an aperture. No via is within 0.20 mm of one of the Pico's oversize apertures (the nearest hole is 0.25 mm away). Round 2b and the round 3 layout: the same four |
| Isolation between the four domains | Smallest copper gap per domain pair on each layer, from the Gerbers. Then, from the board file, every piece of track, via or pour of one domain within 3.5 mm of another domain's, on the same layer or a different one (`scripts/through_board.py`, [`out/through_board.json`](out/through_board.json)) | 3.5 mm across every barrier on every layer, and no copper of one domain lies over or under copper of another on a different layer (0 mm² of overlap seen from above, every pair of domains). Closer at three places, each at a part whose pads reach into the barrier band, where the design opens the band's keep-out to 0.2 mm from the pads: the two isolated converters, PS1 and PS2 (0.94 mm between each one's pins 2 and 3, 1.5 mm from pin 3 to the +5V track at pin 2, 2.2 mm from pour to pin), and the narrow-body isolator U32 (3.0 mm between its pad rows, next row). Under U32's logic-side pads one more thing uses that opening: a +5V track on In2 runs 4.9 mm with 0.14 mm of its width inside the band, 3.36 mm from the head's pours on all four layers and 3.39 mm from H_STATUS on In2. It is the only track, via or pour copper in any band that is not inside a bridging part's pad. `design/spec.md` names only the two converters as exceptions to its 3.5 mm; U32 belongs in that sentence too (its data sheet gives the narrow body 3.75 kVrms, the wide bodies 5 kVrms). Nothing here to hold an order: all of it is functional isolation between circuits of 24 V or less, and the track is in solid laminate, farther from the head's copper than U32's own pads are from each other. Identical on rev A, round 2, round 2b and the round 3 layout, item for item. (Corrected Dec 25, 11:10 UTC: this row first said the gaps were closer only at PS1 and PS2. Each pair's smallest gap is at a converter, which hid the spot under U32.) |
| Creepage (the path over the board's surface between two domains) | Every part with pads in two domains, and the smallest gap between two such pads (`scripts/creepage.py`, [`out/creepage.json`](out/creepage.json)). The board has no slot, so over open board the surface path is the copper gap of the row above | 3.5 mm over open board. Under the eleven parts that carry signals or power across a barrier: PS1 and PS2 0.94 mm (pins 2 and 3 of a SIP-4 at 2.54 mm pitch; `design/spec.md` section 8 accepts this for circuits that are all 24 V or less), U32 3.0 mm, U41 to U44 4.3 mm, U23 and U31 7.25 mm, U20 and U21 7.5 mm: each is the pad spacing of the part's own package, so the board takes nothing away from what the part gives. To chassis: R23 0.80 mm (1 MΩ, 0603), C32 1.80 mm (1206, rated 1 kV), the DB-25's shell 4.2 mm from its nearest pin; R37 is the intended 0 Ω bond. Round 2 and rev A are identical here |
| Chassis | The same measurement for the mounting holes and the DB-25 shell | The mounting-hole pads are 0.3 mm from the HEAD pour (at MH2) and the LOGIC pour (at MH4). That is as designed and not a barrier: the head's ground is tied to chassis there by 1 MΩ with 4.7 nF, and logic ground by 0 Ω at MH3 (`design/spec.md`). FIELD and LASER copper stay 17 mm and 8.7 mm from chassis copper. One more close spot, also as in rev A: the chassis track that joins the DB-25's two shell pads runs on the bottom layer between its pin rows, 0.47 mm from the pins' pads (CLK, SYNC, X, Y, Z among them; the Dec 23 review's figure, measured again). The track is under solder mask and the lines have their surge diodes; it is a functional gap like the others here, not a 1 kV gap. Same in rev A |
| Every row of JLCPCB's capability table that geometry can answer (multilayer, 1 oz; read from its page on Dec 25) | Three ways: from the Gerbers (`scripts/copper_checks.py`); KiCad's rule engine with JLC's limits written as its rule file ([`scripts/jlc_limits.kicad_dru`](scripts/jlc_limits.kicad_dru), run by `scripts/jlc_drc.py`); and each row measured from the board file (`scripts/jlc_table.py`, [`out/jlc_table.json`](out/jlc_table.json)) | No row is under JLC's limit on rev A, round 2 or round 2b, and the three boards give the same numbers. Smallest on the board, with JLC's limit in brackets: track 0.20 mm (0.09); different-net copper 0.15 (0.09); pad to track 0.15 (0.10); surface-mount pad to pad 0.15 (0.15: U24's and the five 0.5 mm pitch parts' own pads, the library footprints); via holes 0.265 apart (0.2); component holes 0.55 apart (0.45); via hole to another net's track 0.30 (0.2); component hole to track 0.45 (0.28, 0.35 recommended); on the inner layers, via hole to copper 0.30 (0.2) and component hole to copper 0.45 (0.3); ring of every component hole 0.30 or more (0.15, 0.20 recommended); vias 0.6 mm with a 0.3 mm hole (0.25 and 0.15; no small-hole surcharge); copper to the edge 0.65 (0.2); solder-mask web between pads 0.15 (0.10); no unplated holes. One thing sits at a JLC minimum: the 32 small plated holes inside the four mounting pads (KiCad's M3 pad-with-vias footprint: 0.5 mm holes in 0.8 mm pads) have a 0.15 mm ring on the inner layers, JLC's absolute minimum and under its recommended 0.20 mm. Those inner pads join nothing and the outer ones lie inside the 6.4 mm pad, so a broken ring there costs nothing; rev A is the same. On the order form the via covering has to be "Tented": 285 of round 2's 351 vias lie within 0.35 mm of a pad opening, which JLC's page rules out for "Plugged" |
| Thin copper and slivers | Copper narrower than 0.15 mm and longer than 0.3 mm, each layer | None on either board. KiCad's two "slivers" are wedge tips 0.2 × 0.04 mm |
| Ground plane and return paths | Slots in the In1 plane; track length not over its reference plane | Longest slot that isn't a barrier: 3.7 mm (rev A 6.3). Track not over its reference: top 183 mm of 1532 (rev A 107 of 1184), bottom 304 of 1018 (rev A 255 of 948). More than rev A in step with the added track, no long new run |
| The buck converter's nodes | Length, layers and vias of each net at U1, and what lies under the switch node, on the three boards (`scripts/buck_nodes.py`, [`out/buck_nodes.json`](out/buck_nodes.json)); picture: [`img/buck.png`](img/buck.png) | The switch node is unchanged from rev A: 10.3 mm of track on the top layer, no via, and the ground plane under all of it. The feedback resistors R1 and R2 sit 2.4 and 3.3 mm from pin 5. The feedback net is still 26 mm long (rev A 23 mm) with three vias, because C8, which couples the injected ripple into it, is 13 mm away beyond L1. On its way it passes under L1's switch-node pad on In2 with the ground plane between the two, as in rev A, and no signal runs beside it on any layer. C8 is 100 nF (3.8 Ω at 420 kHz), so at the switching frequency the net sits at the ripple node's impedance, about 115 Ω to the 5 V rail through C7, and not at the divider's 7.6 kΩ. Bootstrap 10.3 → 12.1 mm, the ripple network 9.8 → 13.4 mm. Nothing here to hold an order. Round 2b equals round 2 |
| Decoupling | Distance from every capacitor's ground pad to its ground via | Within 0.45 mm of the pad edge for all but C19 (1.8 mm) and C66 (1.3 mm). The moves added 0.4 to 1.4 mm per pad |
| Thermal relief | The pours' settings in the board file, then measured on the Gerber copper: the share of a thin ring around each pad that is pour (`scripts/thermal_relief.py`) | Spokes (0.4 mm across a 0.3 mm gap) on every pad that meets a pour: 168 surface-mount pads and the 14 through-hole ground pins of J1, J3, J4, J6, J7, J9, JP1, PS1 and PS2 on all four layers. Solid only where it should be: U1's and U22's heat pads. Three ground pins in the middle of a pin row (U11.3, U53.4, U57.2) meet no pour and go to their via by a track. The mounting-hole pads meet no pour at all (finding 11) |
| Neck-downs | Narrowest track per net, both boards | Unchanged except +24V, 0.6 → 0.3 mm on a 1.8 mm stub that feeds only R4 (100 kΩ) |
| Vias per net | Count per net on both boards | No net has fewer vias than in rev A. Seven signal nets have one or two more (ARM, AUX1_RAW, DAC_CS, DAC_MOSI, DAC_SCLK, DWELL_WIN, LASER_PG), from the connections that were made again. Round 2b has round 2's counts |
| RS-422 pairs to the scan head | Length of both lines of each pair; then the repo's own model (`sim/si/rs422_routed.py`) on the three boards ([`out/crosstalk_rerun.si.json`](out/crosstalk_rerun.si.json)) | 22 to 35 mm, mismatch up to 11 mm (rev A up to 10 mm): nothing at 2 MHz. The repo's model gives the same lengths, a largest skew of 84 ps on the STATUS pair (rev A 67 ps on X) against a 500 ns bit, and the same pair impedance (103 to 117 Ω). Round 2b equals round 2 |
| Crosstalk | The repo's own model (`sim/si/`: field solver, coupled-line formulas, ngspice), run again in scratch copies on rev A, round 2 and round 2b (`scripts/crosstalk_rerun.sh`, [`out/crosstalk_rerun.json`](out/crosstalk_rerun.json)) | The rerun of rev A gives the committed result exactly (154 net pairs, no difference). Round 2: the worst pair is unchanged, ETH_RST onto IN4 at 46.7 % of its limit, which is the README's 47 %. The largest rises are GATE_REQ and DAC_CS on each other, 5.5 → 7.8 %, and P2_OK onto IN1, 39.7 → 40.8 %. Round 2b equals round 2 to within 0.05 % of the limit. One number in the model's output is not a real gap: it lists H_X beside H_Y at 0.071 mm, where the copper is 0.415 mm apart (measured on the tracks); the pair is at 2.6 % of its limit even so |
| Ringing on the long logic lines, and the isolation barrier's capacitance | The repo's own models (`sim/si/ringing.py`, `barrier.py`) on the three boards, same scratch copies | The XY2-100 lines from the Pico to U31 are 3 to 7 mm longer (XY_CLK 141 → 148 mm). At the pin's strongest drive setting the largest modeled overshoot goes from 1.12 to 1.13 V; at the default setting it stays under 0.06 V on every line (XY_SYNC 0.055 → 0.056 V, the clock and data lines about 0.015 V); no line comes back across the input threshold on either board. GATE_REQ, DAC_SCLK and WD_HB: 0.44 → 0.51, 0.49 → 0.53 and 0.72 → 0.79 V at the strongest setting. The barrier model's 326 values are all identical on rev A, round 2 and round 2b: the copper in the barrier bands is the same on all three (the bridging parts' pads, and the 0.14 mm of a +5V track on In2 under U32 in the isolation row above) |
| Temperatures | The repo's own thermal model (`sim/thermal/`), run again in scratch copies on the three boards (`scripts/thermal_compare.py` says how; [`out/thermal_rerun.json`](out/thermal_rerun.json)) | 30 cases of load, enclosure and air temperature. Round 2 is within 0.06 °C of rev A in every one, and so is round 2b. At typical load in the die-cast box on a shelf the hottest point is 56.8 °C in 25 °C air and 74.9 °C in 44 °C air: the README's 57 and 75 °C. My rerun of rev A is up to 0.6 °C from the committed result (89.9 against 89.5 °C in the hottest case, which `sim/thermal/README.md` already discusses). The cause: the model takes part positions from whichever of two files is newer, and a copy does not keep file times, so mine read `design/board_spec.json` and the committed run `kicad/out/placement.json`. The comparison between boards is made within my rerun |
| Copper balance | Copper share per layer | Top 81.8 %, In1 89.4 %, In2 79.6 %, bottom 85.3 %; each within 1 % of rev A |
| Solder mask and paste | Openings against pads, from the Gerbers | Mask openings are pads only (733 front, 102 back), so every via is tented on both sides. Paste apertures 610 → 608 (TP2, TP3) |
| Test points | 24 pads of 1.5 mm | Nearest other pad 1.27 mm or more. See section 6 |
| Rework room | Gap from each part's pads to the nearest other part's pads | Smallest 0.73 mm, median 1.3 mm, none under 0.5 mm |

The board has no crystal and no USB traces: both are on the Pico module.

## 4. Round 2 against rev A: every difference, explained

Found by comparing the two board files object by object, and confirmed from the order Gerbers alone: 11 layers of
each set rendered at 20 µm per pixel and compared. Edge cuts, back paste and back silkscreen are identical. On the
other layers every differing spot lies at a change in this table, apart from 146 specks of under 0.006 mm² along
pour outlines, which shrink to single pixels when re-rendered at 2 µm per pixel (the same outline rounded
differently). Picture: [`img/gerber_diff_layers.png`](img/gerber_diff_layers.png).

**Nothing in round 2 was edited by hand.** Rev A's board, put through the via mover of PR 650 with its default
options and then through `round2/round2_layout.py`, comes out as `round2.kicad_pcb`: the same 351 vias, 1,662 tracks,
pads and drawings, and the same pour copper to 0.000001 mm² (`scripts/rebuild_round2.sh`,
[`out/rebuild_round2.json`](out/rebuild_round2.json)). So the table below is the whole effect of those two scripts.

| Difference | Count | Why |
|---|---|---|
| Footprints | 0 of 226 changed in reference, value, footprint, position, rotation, side, fields or drawing | Round 2 keeps the placement, so rev A's placement file still fits |
| Pads of J1 | 2 pads: hole 1.4 → 1.6 mm, pad 2.08 → 2.4 mm wide | The maker's hole size (KEFA KF2EDGR-5.08: Ø1.60 +0.10/−0). The pad grew to keep the ring: 0.34 → 0.40 mm. Pad-to-pad gap 3.00 → 2.68 mm |
| Pads of J3, J4 | 9 pads: hole 1.2 → 1.4 mm, pad 1.8 → 2.1 mm wide | The maker's hole size (KF2EDGR-3.81: Ø1.40 +0.10/−0; the 0.8 mm square pin is 1.13 mm across its corners, so 1.2 mm left 0.07 mm). Ring 0.30 → 0.35 mm, gap 2.01 → 1.71 mm |
| Pads TP2, TP3 of A1 | paste layer removed | The Pico's USB test pads, 0.5 mm apart: no paste, so they cannot bridge |
| Vias | 343 → 351: 52 unchanged, 278 moved by 0.3 to 2.6 mm (median 0.9), 13 removed, 21 added; sizes unchanged | The via mover takes each via out of its pad. Where a via could not simply slide (the Pico's north row, U57, U23), it removed the via and made the connection again: 8 north-row nets now leave the pad northward to a via at y = 2.5 mm, cross under the pad row on the bottom layer, and come up at y = 9.2 mm under the module ([`img/pico_north_row.png`](img/pico_north_row.png)) |
| Tracks | 1122 → 1662 segments: 1084 unchanged, 38 removed (326 mm), 578 added (838 mm: top 444, In2 302, bottom 92). Half of the added segments are under 0.9 mm long | Stubs from each pad to its moved via, in the net's own width, and the re-made connections above. Longest re-laid runs: XY_SYNC on top (one 85 mm segment replaced by the same run with a 0.1 mm jog past a moved via), DAC_SCLK on In2 (64 mm) |
| Net lengths | 84 nets changed; their total 4529 → 5041 mm. Largest: GND +82, +3V3 +40, GND_L +30, GND_H +28 | Same cause |
| Pours | Refilled. Ground pour area: top 7107 → 7009 mm², In2 7040 → 6937, bottom 7836 → 7729; the In1 plane 8553 → 8543 | Pours pull back from the new vias and stubs. Four strips between tracks lost their connection and were dropped as islands: In2 near (100, 9), (93, 14) and (142, 32), bottom near (105, 24); 110 mm² in all |
| Front and back mask | 14 spots, 9.9 mm² each side | The larger J1, J3, J4 pads. No via opening on either board |
| Front paste | 2 apertures fewer, 4.3 mm² | TP2, TP3 |
| Front silkscreen | 17 spots, 32.6 mm² | The title, and the J1, J3, J4 outlines, which the plot clips to the larger pad openings |
| Drill file | Tools 1.2 mm × 9 and 1.4 mm × 2 become 1.4 mm × 9 and 1.6 mm × 2; 343 → 351 via holes. Round 2's zip has no drill-map files (rev A's had two) | J1, J3, J4. The maps are drawings, not needed for fabrication |
| Title text | "rev A" → "rev A1" | |
| Not changed | Board outline, stackup, design rules, net classes, project file (identical), every net's membership | |

**What round 2 has of the changes written down for rev A1.** Round 2 is rev A with three repairs. The other changes
the repo lists for the next revision are not in it; each row was checked on the board or the order files.

| Planned change, and where it is written | In round 2? | Checked how |
|---|---|---|
| No vias in SMD pads (`design/spec.md`) | Yes. Four remain, U1's thermal vias, as intended | Gerbers and paste apertures (section 3) |
| J1, J3 and J4 drilled 1.6 and 1.4 mm (Dec 23 review) | Yes | Drill file |
| No paste on the pads under the Pico's USB test points (Dec 23 review, round log) | Yes | Paste Gerber |
| J2's footprint variant, 7.70 mm (Dec 23 review) | No: finding 13 | Drill file and the maker's drawing |
| A silkscreen the bench can follow (`design/spec.md` on the base branch) | No: finding 7 | Board file |
| `WD_HB` off the bottom layer (`design/spec.md`) | No: 69 mm of it on the bottom layer (rev A 66 mm). The spec's own figure for its pickup is 197 mV against the 2.0 V a false edge needs | Board file |
| A `GND_L` tie to chassis next to J3 (`design/spec.md`) | No: no chassis copper within 8.7 mm of the LASER domain | Gerbers (section 3) |
| All four mounting holes on CHASSIS (`design/spec.md`, Dec 23 review) | No: MH1 and MH4 have no net (finding 11) | Board file |
| Circuit changes: a Schmitt gate for U50, a regulator that is stable with ceramics for U30, brighter LEDs, 1 kΩ at GP14, a Schottky and a lower clamp at VIN, a dropping resistor at U22, IN4 for 24 V, a larger R20, the second gate channel (`design/spec.md`, Dec 23 review) | None. Round 2 has rev A's circuit, part for part | KiCad's parity check against rev A's schematic: 0 differences; 226 of 226 footprints unchanged |

The best-practices review weighs what that means for a re-order (its gap 4), and the round log decides which of
these go into round 4. They are listed here so that "order round 2" is read for what it is.

## 5. Design-check tools run on both boards

| Tool | Rev A | Round 2 |
|---|---|---|
| KiCad DRC, round 2's rule file, schematic parity on | 199 via-in-pad errors (KiCad's cap per type), 0 unconnected, 0 parity; 81 + 12 silkscreen warnings | 0 errors, 0 unconnected, 0 parity; 85 + 12 silkscreen warnings, 2 slivers, 1 loose track end |
| KiCad DRC with the via rule at 0.20 mm | not run | 18 hits (finding 3) |
| KiCad ERC on the schematic | 1 warning that is the design's: A1 pin 3 (GND) and pin 33 (AGND) are both power outputs on one net. 232 library messages come from the runner having no symbol table | same schematic |
| `kicad/assembly_checks.py` with its DRC step | `via_in_smd_pad` FAIL 291, the rest pass or warn | `kicad_drc` pass, `via_in_smd_pad` pass (0 of 351), `bom_lcsc` pass, `solder_mask` pass, **`paste` FAIL 2** (finding 8); warnings: 19 through-hole to surface-mount pairs under 2.5 mm, no fiducials, 127 silkscreen items near pads |
| The pcb-design skill's `order_files_check.py` (PR 650) | not run | all ok; one "look": U22's placement point is 1.2 mm from the center of its pads, which is JLC's origin for that package |
| gerbv 2.10 | loads and renders all layers | same; used for the bitmap netlist and the picture comparison |
| KiCad DRC with JLCPCB's published limits as the rule file (`scripts/jlc_drc.py`, [`out/jlc_drc.json`](out/jlc_drc.json)) | 0 hits on copper, holes, rings or the edge. The two silkscreen rules fire: text under 1.0 mm high (0.8 mm) and lines under 0.15 mm (0.12 mm), 199 or more each (finding 7) | The same, and the same for round 2b |
| The same run with each limit set just above the smallest value I had measured, so that every rule must fire ([`out/jlc_drc_teeth.json`](out/jlc_drc_teeth.json)) | not run | Every rule fires, and KiCad's own smallest values are spacing 0.1500 mm, via ring 0.1500, hole to other-net copper 0.3023, holes 0.2651 apart, copper to edge 0.6500: the Gerber numbers |
| My Gerber checks (`scripts/`) | 0 shorts, 0 opens; 294 holes at pads | 0 shorts, 0 opens; 4 holes at pads |
| `kicad/export.py check`, the order gate, on a scratch copy with patches 01 and 02 | not run (its override for 291 vias is already in the repo) | **Passed**: `paste` fails for the two bare test pads and is overridden; every other check passes or warns |

Not run: JLCDFM and other vendors' online checkers. The ground rules say not to contact JLCPCB or any vendor, and an
upload is a contact. The README reports JLCDFM's result for round 2 (4 results, down from 268); my Gerber count of
holes at pads (294 → 4) agrees with it.

## 6. Test and repair

- **Test points:** 24, each a bare 1.5 mm pad, 1.27 mm or more from any other pad. Nets covered: +12V_L, +24V, +3V3,
  +3V3_H, +5V, +5V_L, AOUT, ARM, DAC_OUT, DWELL_WIN, GATE_DRV, GATE_FINAL, GATE_OUT, GATE_REQ, GND, GND_H, GND_L,
  P2_OK, PERMIT, WD_HB, XY_CLK, XY_SYNC, XY_X, XY_Y.
- **No test point:** 0V_F, +5V_H, P1_OK, NFAULT, IN1 to IN4, BUCK_SW, and the Pico's RUN pin (A1 pin 30 has no net).
  The logic side has one ground point (TP3, at the right edge), far from the gate chain in the middle.
- **Labels:** no test point's signal name is printed; see finding 7.
- **Probe room:** TP1 (24 V) is 1.35 mm from C1's can, TP3 (GND) 1.5 mm from L1, TP43 to TP45 (AOUT, GATE, GND_L) 1.8
  to 2.3 mm from J3's body. A probe tip from above reaches all of them; a hook clip will not hold on a flat pad.
- **Iron room:** 0.73 mm between neighboring parts' pads at the tightest, 20 of 214 parts under 1.0 mm. Closest to a
  tall part: C19 (0.8 mm from PS1), R68 and D7 (1.0 mm from PS1), C18 and C33 (1.2 mm from PS1 and PS2), R5 (1.2 mm
  from C1). Each can still be reached from its other side.
- **Through-hole pins** all have thermal spokes, so J1 to J4, PS1 and PS2 can be reworked with an ordinary iron.
- **The moved vias** make rework a little easier than rev A: no via is inside a pad to pull solder away.

## 7. Round 3 laid out on top of round 2

**It routes; it did not get stuck.** [`round3-layout/round3.kicad_pcb`](round3-layout/) is round 2's board with round
3's 25 new parts placed in free space and wired: **0 DRC errors, 0 unconnected**. No round 2 part, pour, rule area or
drawing moved. The full account, the scripts that build it and its pictures are in
[`round3-layout/REPORT.md`](round3-layout/REPORT.md). A helper session laid it out; I then checked the finished board
with this review's own scripts, which share no code with the build.

![Round 3 on round 2: new copper with a white edge, round 2 copper with a new net in yellow](round3-layout/img/round3_new_copper.png)

| Check (mine, independent of the build) | Result |
|---|---|
| KiCad DRC with parity against rev A's schematic | 0 errors, 0 unconnected. The 35 parity messages are exactly round 3's change list: 25 new parts, 9 re-netted pins, R33's value |
| Every pad's net against a netlist written from `design.py` and `circuit_a1.py` alone | 251 parts, 785 pads, 0 differences. A planted error was caught |
| Netlist rebuilt from the board's Gerbers, by vectors and by gerbv bitmaps | 145 nets, 714 pins, 0 shorts, 0 opens, both ways |
| What happened to round 2's copper | 1,611 of 1,662 tracks and 345 of 351 vias unchanged. Everything removed or re-netted is on a net that round 3 re-nets |
| Isolation gaps and spacing, from the Gerbers | The same as round 2 for every pair of domains and every layer. No net in two domains |
| JLC's limits, row by row from the board file and by KiCad's rule engine; pours refilled | No row under a limit; 0 hits on copper and drill; 15 of 16 pours identical after a refill and the other with the same area |
| The build script run again in a scratch copy | The same board, object for object |

What it cost, and where a real layout would differ:

- **Round 2's copper had to be cut**: 16 tracks and vias deleted and 41 re-netted, three of the four cuts on the inner
  layer In2. A built round 2 board cannot be reworked into round 3.
- **No room at U50.** The four resistors that belong at U50's inputs (R77, R78, R81, R82) sit at the optocoupler end,
  so two 100 kΩ nodes run 59 and 82 mm, side by side at 0.15 mm for 47 mm. Pickup is estimated at a few tenths of a
  volt for about a microsecond, under the gate's threshold; not simulated. Moving C64 by 0.8 mm would open the space,
  which the rule "keep everything else fixed" did not allow.
- **U58 and U61 have their decoupling capacitors 5.2 mm of track from the supply pin** (U59 and U60: 1.7 and 1.8 mm).
- **20 pad pairs between a new part and a neighbor are closer than the fault study's 1.0 mm screen**, the closest
  0.66 mm. The study assumed none, and four have no safe reading by inspection (R80.2 to U60.4, R75.1 to TP1, R72.1 to
  TP42, C76.1 to R34.2).
- The positions suggested in `circuit_a1.py` for U58, U59 and U61 land on existing pads.
- U60 takes U50's part number, so round 3 needs two of the part that is out of stock; patch 01 covers both.

Not done: a BOM and placement file for it, JLC's rotations for the new parts, the fault study with this layout's
bridges, and the round 2b via fixes (it starts from round 2, as asked). The round log now says to drop round 3's
circuit as drawn, so this is a test of fit and a set of tools (`build_round3.py` places and routes parts on a fixed
board, `scripts/check_round3.sh` checks any board against a netlist written from `design.py`), not a board to order.

## 8. Checked a second way

| Finding or result | First way | Second way | Agree? |
|---|---|---|---|
| 0 shorts, 0 opens | Vector Gerber netlist | gerbv bitmap netlist; and KiCad's own DRC connectivity | Yes |
| The difference list | Board files | Gerber pictures | Yes: no unexplained spot |
| Every difference has a known cause | The table in section 4, each row explained | Round 2 rebuilt from rev A with the two committed scripts and compared object by object | Yes: the rebuilt board is round 2 |
| U50 has no stock; C2859595 has | Script read of JLC and LCSC | My own request per part, 5 minutes later | Yes |
| Every BOM line has stock for five boards once U50 is changed | My reads of JLC's and LCSC's records for all 77 numbers, at about 07:30 and 10:15 UTC | The repo's own resolver, `kicad/jlc_parts.py`, run in a scratch copy with patch 01 at 11:24 UTC | Yes: 84 lines, 77 numbers, each found with stock for five boards. Its only flags are the Pico's two notes (Standard assembly only; X-ray). Under 1,000 at JLC: J2 460, U50's new number 583, L1 970, the Pico 994. Control: the same script without patch 01, at 11:32 UTC, raises its error for U50 ("stock 0 < 40 needed: out of stock for this order"), so C16360 was still at 0 then. Run once more at 11:48 UTC inside the order-file chain (`RESOLVE=1`): the same four lines under 1,000 with the same figures, no flag, and the thinnest line holds 57 times its order quantity. At 11:49 UTC, by my own script: C16360 0 at JLC and at LCSC, L1's C83451 965 |
| Patches 01 and 02 give order files with the new number | `export.py check` on the patched BOM and placement file (08:47 UTC) | The export run again from scratch with the patches, as a person would (11:21 UTC) | **No, then yes.** The rerun wrote C16360 back, because patch 01 did not touch the stored table the BOM is written from. Patch 01 now does; rerun on round 2, round 2b and the candidate: the BOM differs from the released one in U50's line only (finding 14) |
| UMW's thresholds | Helper's reading of the data sheets | My own reading of the two PDFs | Yes |
| C4, C5 far from L1 | Path search on round 2's tracks | The same on rev A's tracks; the cause found in `gen_pcb.py`; U2, C12, C13, J6 confirmed unfitted | Yes |
| Ripple about 32 mV | ngspice model | Hand estimate: 0.3 A of ripple current into about 0.1 Ω of track and capacitor impedance at 420 kHz gives 30 mV | Yes, as an order of magnitude |
| 18 vias with the hole under 0.20 mm from a pad | Gerbers | KiCad DRC with the rule raised | Yes, the same 18 |
| Vias beside another net's pad (findings 4 and 5) | My count from the board file, pads taken as their bounding boxes: 28 in rev A, 47 in round 2, 31 in round 2b within 0.20 mm | KiCad's rule engine with the pads' true shapes (a rule of 0.2005 mm between a via and a surface-mount pad of another net): 26, 40 and 29 | Yes in substance. KiCad names the same parts in round 2 (R2, R5, R11, R13, R16, R52, R63, U57 pin 6) and drops the seven resistors in round 2b. The four 0805 capacitors sit at 0.20 mm by their boxes and just over it by their rounded corners |
| The new U50 number needs no placement change | Helper's reading of JLC's library footprints | The repo's own `assembly_checks.py`, with the new number's library record fetched: 190 of 190 parts land, none turned | Yes |
| The via fixes leave the circuit as it was (round 2b) | KiCad DRC with schematic parity | The netlist rebuilt from round 2b's order zip, two ways; the zip compared with round 2's picture by picture; the repo's order gate | Yes: 0 shorts, 0 opens, no spot away from a moved via |
| Spacing, rings, holes and edge clear JLC's limits | Measured on the Gerber copper: 0.15, 0.149, 0.30, 0.265 and 0.65 mm | KiCad's rule engine given JLC's table as its rules: no hit; given limits just above those numbers: every rule fires, at 0.1500, 0.1500, 0.3023, 0.2651 and 0.6500 mm. And each row of the table measured from the board file with my own geometry code: the same numbers (`out/jlc_table.json`) | Yes |
| Isolation gaps, and how much track runs over its own ground | My measurements on the Gerber copper and the board's tracks | The repo's own `sim/si/routed_geometry.py`, which shares no code with mine, on the three boards in scratch copies ([`out/routed_geometry_rerun.json`](out/routed_geometry_rerun.json)): 0.948 mm at PS1 and PS2, 3.5 mm at the three barriers, 0.30 mm to chassis, 8.7 mm from LASER to chassis, no net in two domains; the same on rev A, round 2 and round 2b. Track over its own ground: 84.9 % of 4,720 mm in rev A, 81.8 % of 5,088 mm in round 2, 81.9 % of 5,107 mm in round 2b; with no plane beside it 305 → 416 → 418 mm | Yes. The same gaps. For the return paths the two measures are defined differently and move alike: mine has 362 → 487 mm of top and bottom track off its reference. The added length is the short pieces from pads to moved vias, each of which crosses its via's clearance hole in the plane |
| The isolation gaps, place by place | Each domain pair's smallest gap on each layer, from the Gerbers | Every piece of track, via or pour of one domain within 3.5 mm of another's, same layer or not, from the board file (`scripts/through_board.py`, [`out/through_board.json`](out/through_board.json)), on rev A, round 2, round 2b and the round 3 layout | The figures agree (3.5 mm at the barriers, 0.94 mm at PS1 and PS2, nothing of one domain over another through the board). The second way also found what a pair's smallest gap hides: the +5V track on In2 under U32, 3.36 mm from the head's copper, the same on all four boards. The isolation row in section 3 is corrected for it |
| The order zip matches the board file | The netlist rebuilt from the zip's Gerbers and drill files, against the schematic and the board's nets; the zip's pictures against rev A's | A fresh plot of `round2.kicad_pcb` against the zip's 14 files, line by line (`scripts/zip_vs_fresh_plot.sh`) | Yes: 0 differing lines. With the rebuild from rev A (the third row of this table), the zip follows from rev A's board file by committed code alone |
| A track 0.33 mm from MH4's pad (finding 11) | My measurement from the board file | KiCad's rule engine with a 0.5 mm rule between mounting pads and tracks or vias: one hit, XY_SYNC at MH4, 0.327 mm | Yes |
| Parts land on their pads | JLC's library footprints placed from the placement rows onto the board file's pads: 190 of 190 | The placement points against the paste Gerber in the order zip, with no board file: 138 of 138 two-pad parts centered on their openings | Yes |
| Thermal spokes, not solid joins | The pours' and pads' settings in the board file | The pour copper in the Gerbers around each pad: 210 pad faces show 5 to 39 % of the ring as copper (spokes), 2 show all of it (U1's and U22's heat pads) | Yes. My first run of the second way used the pads' bounding boxes and misread round pads; it is corrected, and it showed that the mounting-hole pads meet no pour, which the first version of this report had wrong |
| C3 to U1's input pin: 5.4 mm in rev A, 7.6 mm in round 2 (finding 6) | Path search on the tracks | The same segments listed and summed by hand: 1.98 + 2.31 + 1.08 + 0.10 = 5.47 mm, and 1.10 + 1.10 more in round 2 = 7.67 mm | Yes |
| Sharp track corners: 4 in rev A, 67 in round 2, 72 in round 2b (finding 12) | My script on the board file: two tracks of a net that share an end point less than 89° apart, where no via or pad covers the point | KiCad 9's own track-angle rule ([`scripts/track_angle.kicad_dru`](scripts/track_angle.kicad_dru), [`out/track_angle_kicad.json`](out/track_angle_kicad.json)); it reports each pair twice, so 12, 146 and 164 hits are 6, 73 and 82 pairs. Matched pair by pair: 3 of my 4, 66 of my 67 and 71 of my 72 | Yes. KiCad's extra pairs are corners inside a pad or via ring, which I leave out (3, 2, 4), and tracks that end inside another track's width without sharing its end point (0, 5, 7). The one corner of mine it does not report has a 0.0001 mm piece at the joint |
| Reference texts collide (finding 7) | My script: text boxes that overlap by more than 0.05 mm²: 48 texts | KiCad's own silkscreen-overlap test, which the project has set to "ignore", switched on in a scratch copy (`scripts/silk_overlap_kicad.py`, [`out/silk_overlap_kicad.json`](out/silk_overlap_kicad.json)): 119 hits, 14 of them reference text against reference text (28 texts), 73 a reference text against an outline | Yes in substance. KiCad tests the strokes, so it counts fewer than a test of boxes: 28 of the 48 actually touch |
| Silkscreen lines are 0.12 mm wide (finding 7) | Text settings in the board file | The stroke widths in the silkscreen Gerber of the order zip: 8,897 of 10,884 strokes are under 0.15 mm, 8,212 of them 0.12 mm | Yes |
| Vias are out of the pads | Holes against the mask openings in the Gerbers: 294 at pads in rev A, 4 in round 2 | Holes against the paste apertures in the board file, the Pico's oversize ones included: 287 under paste in rev A, 4 in round 2 | Yes: the same four, U1's |
| No part sits on another | KiCad's courtyard test in the DRC: no hit | Every pair of courtyards intersected with my own code: none overlap; a planted overlap was caught | Yes |
| J2's flange lands 1.16 mm inside the board edge (finding 13) | The Dec 23 review's script and its reading of CONNFLY's drawing | My own reading of the drill file in round 2's zip (near pin row 9.26 mm from the edge) and of the drawing (8.10 mm) | Yes, to 0.01 mm |
| LED polarity | Helper's landing script | My own reading of JLC's pad positions and pin names | Yes |
| J1, J3, J4 hole sizes | Helper's reading of KEFA's drawings | My own reading | Yes |
| README's round 2 results | | KiCad 0/0/0: same. No via within 0.10 mm of a pad: same (closest 0.102 mm). `paste` fails for two pads: same. One 0.1 mm track end and two slivers: same | Yes. Crosstalk 47 % of its limit: 46.7 % in my rerun of the repo's model. Hottest point 57 °C and 75 °C: 56.8 and 74.9 °C in my rerun |

## 9. Not checked, or could not confirm

- JLCDFM and JLC's own placement preview (vendor tools; not run).
- How JLC's feeders present each reel: JLC's library footprint is taken as its reference for rotation.
- J2's pin-out against the scan head's manual. It matches `design/spec.md`.
- Whether JLC holds parts from the first order for a re-order (needs the account).
- The ripple and ringing numbers are models. The rev A boards can settle both with a scope.
- Mask registration at JLC is not on its capabilities page; finding 3 assumes it can use up the 0.10 mm web.
- Whether a plug mates fully with J2 where it sits (finding 13). That is the installed review's analysis; only
  the flange's position was checked here. Whether the flange clears the board's surface is read from CONNFLY's
  drawing, not from a part.

## 10. Files

- [`fixes/`](fixes/): four patches, checked with `git apply --check` against the branch, not applied.
  `01-u50-part-number.patch` (BOM, `jlc_parts.py`, the new number's record in `jlc_bodies.json`, and U50's entry in
  the stored table `out/jlc_parts.json`),
  `02-order-gate-bare-test-pads.patch` (`order-overrides.json`), `03-generator-buck-capacitors-at-l1.patch`
  (`design.py`; it only takes effect when the board is generated again, which places and routes everything anew, so
  it is for rev B and not for round 2).
- [`fixes/order-round2/`](fixes/order-round2/): the BOM with U50's line changed, ready to upload, the three files
  for the form with their hashes, and the gate's record from the export run that wrote it.
- [`fixes/round2b/`](fixes/round2b/): round 2 with the via fixes made, its order zip, the list of moved vias, a
  picture of each one before and after, and the check results. `fixes/make_round2b.sh` builds it from `round2/` (which it only reads),
  `fixes/move_between_pad_vias.py` is the second step's tool, and `fixes/check_round2b.sh` reruns its checks.
- [`fixes/04-round4-order-gate.patch`](fixes/04-round4-order-gate.patch): **superseded at 12:34 UTC**, kept for
  the record. It held body records for round 4's three new part numbers (C75547, C92651, C2859595), against
  `round4/` as pushed at 12:16 UTC, and the dry runs of section 11 used it. Round 4 has since added the same
  records itself, so the patch is not needed and no longer applies. Its first version also carried the override
  for the two bare test pads, which round 4 took in at 12:16 UTC.
- [`fixes/make_order_files.sh`](fixes/make_order_files.sh): order files for any candidate board, written by the
  repo's own export through its gate in a scratch copy, with patches 01 and 02 and, for a board with moved parts,
  the footprint fit run again. With `RESOLVE=1` it first runs the repo's resolver live, which reads every line's
  stock and writes the stored parts table afresh. Run on round 2, round 2b and the placement review's candidate,
  and with `RESOLVE=1` on round 2.
- [`stock/`](stock/), [`footprints/`](footprints/): items 4 and 3, each with its own report, tables and scripts.
- [`buck/`](buck/): the 5 V rail model (`buck_rail.py`, needs ngspice), its figure and numbers.
- [`scripts/`](scripts/): `dump_board.py` (board file to JSON), `compare_boards.py`, `gerber_lib.py`,
  `gerber_netlist.py`, `raster_netlist.py`, `negative_control.py`, `gerber_image_diff.py`, `copper_model.py`,
  `copper_checks.py`, `via_pad_distance.py`, `via_other_net.py`, `vias_between_pads.py`, `layout_review.py`,
  `rail_path.py`, `test_repair.py`, `rework_room.py`, `mounting_holes.py`, `sharp_corners.py`, `cpl_vs_paste.py`,
  `thermal_relief.py`, `via_under_paste.py`, `buck_nodes.py`, `j2_flange.py`, `creepage.py`, `through_board.py`, `refill_check.py`, `crosstalk_rerun.sh` with `crosstalk_compare.py` and `si_compare.py`, `thermal_compare.py`, `rebuild_round2.sh`, `silk_overlap_kicad.py`, `cap_ratings.py`, `courtyards.py`, `zip_vs_fresh_plot.sh`, `jlc_table.py`, `jlc_drc.py` with its rule files (`jlc_limits.kicad_dru`,
  `jlc_limits_teeth.kicad_dru`, `track_angle.kicad_dru`), `closeup.py`, and
  `check_board.sh` with `check_summary.py`, which run the DRC, the Gerber netlist, the via checks, JLC's limits, the
  mounting holes, the corners, the pour refill and the comparison on any candidate board. `round3_netlist.py`, `round3_pad_nets.py` and `check_round3.sh` are for section 7.
- [`round3-layout/`](round3-layout/): item 7. The board, the scripts that build and check it, its report and
  pictures, and `verify/` with this review's independent check of it.
- [`out/`](out/): each script's result as JSON. [`img/`](img/): close-ups.
- Raw vendor records and data sheet PDFs are not in the repository; the reports link them.

## 11. For the round after this one

The round log ([`../../ROUNDS.md`](../../ROUNDS.md)) has had round 4 being built on issue 551 since 11:22 UTC. It
starts from the placement review's candidate (round 2b with C4 and C5 at L1) and adds three board items: the
silkscreen (its No. 5), 6N137S-TA1-L for U20 and U21 (No. 7) and a BSS138-class part for Q2 (No. 8; Nexperia's
BSS138P, C75547, since 12:16 UTC). The chassis
tie at J3 (No. 6) is now off the board, so the two bullets on it below are background. Its board was pushed at
11:48 UTC ([`../../round4/`](../../round4/)), with R8 and R9 changed, an unfitted C79 and wider mounting-pad
clearances as well. What this review can say about these, all verified as stated:

- **Round 4's board, as pushed at 11:48 UTC (commit `805271fa`, silkscreen still to do), passes this review's
  check chain.** Run at 11:52 UTC on a scratch copy, against round 4's own schematic and netlist
  ([`out/round4_805271fa/SUMMARY.txt`](out/round4_805271fa/SUMMARY.txt)); nothing in `round4/` was changed.

  | Check | Round 4 at `805271fa` |
  |---|---|
  | KiCad DRC with parity against round 4's schematic | 0 errors, 0 unconnected, 0 parity. Warnings as the candidate's, with two more silkscreen ones |
  | Netlist rebuilt from freshly plotted Gerbers, against `round4/out/scan-controller.net` | 164 nets, 685 pins, 0 shorts, 0 opens |
  | Vias | 354. None in or touching a pad but U1's four, none under 0.20 mm from a pad, closest 0.232 mm |
  | JLC's limits, measured row by row and by KiCad's rule engine | No row under a limit; 0 hits on copper and drill |
  | Pours | A refill changes 0 of 16 |
  | Courtyards, paste, isolation, room for an iron | 227 courtyards with no overlap; only U1's four holes under paste; every isolation list equal to the candidate's; no pad gap under 0.5 mm |
  | Pad-to-pour joins and return paths | As the candidate's, with C79's ground pad added: spokes on every pad that meets a pour but the heat pads of U1 and U22; the same openings in the ground plane; track off its reference 186.8 of 1,569.0 mm on the top layer (candidate 186.1 of 1,563.5), the other layers unchanged |
  | The repo's signal models (crosstalk, RS-422 pairs, ringing, barrier), against the candidate | The same 148 coupled pairs, none new, none gone, no figure changed. Worst pair ETH_RST → IN4 at 46.7 % of its limit; XY_SYNC's one pair (with XY_CLK on In2) is untouched by its reroute at MH4; largest pair skew 84.2 ps; worst overshoot 1.132 V; barrier values identical |
  | Mounting pads (finding 11) | **Fixed.** 1.0 mm to the pour on the outer layers and 0.5 mm on the inner ones at all four holes (0.30 mm before). Nothing of another net lies under a 7 mm washer at any hole; XY_SYNC did at MH4 |
  | Differences from the candidate | C79 added (not fitted) with four GATE_OUT track pieces, one GND_L piece and one GND_L via; XY_SYNC rerouted at MH4 (69 mm taken out and put back); the pours re-cut around the mounting pads; the values of Q2, R8, R9, U20 and U21; a part number field on 123 footprints. No pad moved |

  Not run on it: JLCDFM (the thermal model was run on the next commit, below). Still in it from this review's
  list: findings 5, 6, 12 and 13.

  **The silkscreen followed at 12:03 UTC (commit `3e457239`), and the chain was run again at 12:04 UTC**
  ([`out/round4_3e457239/SUMMARY.txt`](out/round4_3e457239/SUMMARY.txt)). Every row of the table above comes out
  the same: DRC with parity 0 errors, the Gerber netlist 164 nets and 685 pins with no short and no open, the same
  vias but one (C79 moved beside J3's pin 1, and its ground via with it), JLC's limits clean, pours current,
  courtyards, paste, isolation, joins and return paths as before, and the signal models again equal to the
  candidate's. What changed is finding 7, measured with the scripts of section 6:

  | Silkscreen | Round 2 | Round 4 at `3e457239` |
  |---|---|---|
  | Reference texts with 15 to 50 % of their box within 0.15 mm of a pad opening | 57 | 0 |
  | Reference text boxes that overlap another's; of those, with strokes that touch (KiCad's own test) | 48; 28 | 27; 0 |
  | Reference texts more than a fifth inside another part's courtyard | 91 | 5 |
  | Texts under JLC's 1.0 mm height | all 226 | 29: 25 at 0.8 mm and J3's four pin digits at 0.7 mm |
  | Other texts | 22 | 70: the net name of each of the 24 test points, pin numbers at J3, pin names at J1, J3, J4 and J9, "5 V max" at IN4, RESET |
  | Silkscreen items within 0.15 mm of a pad opening or hole (the gate's count) | 127 | 39 |

  Close-ups: [the gate's test points](out/round4_3e457239/silk_gate_test_points.png) and
  [J3](out/round4_3e457239/silk_j3.png). Each test point there has its name beside its number. So finding 7 is
  answered in round 4, with the 29 small texts as the remainder. For the person's look that is still due, the
  whole top side as one picture, silkscreen over pads: [`silk_full.png`](out/round4_3e457239/silk_full.png)
  (rendered from the 12:03 board; the 12:16 commit changed no drawing). Read off it: all 24 test points carry
  their net name, J3 and J4 carry pin numbers with a pin-1 mark, and J1, J3, J4 and J9 carry pin names.

  **The repo's thermal model on this board** (12:08 to 12:20 UTC, run the way section 3's temperature row
  describes, with a rerun of rev A beside it as the reference;
  [`out/round4_3e457239/thermal_compare.json`](out/round4_3e457239/thermal_compare.json)): round 4 is 0.03 to
  0.18 °C warmer than rev A in the 30 cases, where round 2 was within 0.06 °C. The hottest point is 90.1 °C against
  89.9 °C, in the same worst case (the die-cast box on a shelf, full load, 44 °C air), and PS2's margin there is
  -5.1 K against -4.9 K. That shortfall is the bounding case's own and is in `sim/thermal/README.md` (-4.4 K
  there, from the committed run); it is not a layout matter. At typical load
  in that box it is 56.8 °C in 25 °C air and 75.0 °C in 44 °C air. The likely cause, which I did not test on its
  own, is a little less pour copper: 83.0 % of the top layer against 83.9 %, and 85.9 % of the bottom against
  86.9 %, by the model's own raster. Nothing to act on. The model reads part positions from rev A's
  `design/board_spec.json`; a second run with the four moved parts at round 4's positions differs by less than
  0.001 °C (only D3 carries power, 20 mW). The loads are rev A's, so R8 and R9 at 4.7 kΩ are not in it.

  **A third commit followed at 12:16 UTC (`d8188339`)**: Q2 as Nexperia's BSS138P (C75547), the override for the
  two bare test pads in round 4's own `order-overrides.json`, and its part checks. The chain was run again at
  12:21 UTC ([`out/round4_d8188339/SUMMARY.txt`](out/round4_d8188339/SUMMARY.txt)): DRC with parity 0 errors, the
  Gerber netlist 164 nets and 685 pins with no short and no open, and every other count as before. On this commit
  the netlist was also rebuilt the second way, from gerbv bitmaps at 20 µm per pixel
  ([`raster_netlist.json`](out/round4_d8188339/raster_netlist.json)): the same 164 nets and 685 pins, no short and
  no open. One open and one short planted in a copy of its Gerbers were both caught. Against the
  12:03 board the only differences are Q2's value and its part number field: no footprint moved, and no pad, via,
  track, pour or drawing changed ([`against_round4_3e457239.json`](out/round4_d8188339/against_round4_3e457239.json)).
  So the checks that depend on copper and silkscreen alone (the signal models, the thermal model, the silkscreen
  measurements, isolation, paste, courtyards) were not run again and stand as recorded for the 12:03 board.
- **Before round 4 had order files (it has them since 12:34 UTC; next bullet): a dry run of its own export,
  11:59 UTC, again on the board with the silkscreen at 12:05 UTC, and again on the 12:16 commit at 12:23 UTC**
  ([`out/round4_805271fa/order_dry_run/`](out/round4_805271fa/order_dry_run/README.md) for the first,
  [`out/round4_d8188339/order_dry_run/`](out/round4_d8188339/order_dry_run/ORDER-CHECKS.md) for the last; scratch
  copies, nothing in `round4/` changed). On the first two commits its gate refused as pushed for two reasons:
  `cpl_landing` 46, because there is no footprint fit for this board yet, and `paste` 2, because its
  `order-overrides.json` was rev A's and had no entry for the Pico's two bare test pads. The 12:16 commit has that
  entry (patch 02's text), so now it refuses for the missing fit alone, and with the fit run on its board it
  passes. So round 4 needed the footprint fit before its export would write order files; its 12:34 commit ran
  it. What the passing run shows:
  - The BOM has 85 rows for the same 190 parts. Against the released BOM five rows change and one is added:
    U50's (C2859595), the optocouplers' (C92651), Q1's (Q2 gets a row of its own: BSS138P, C75547, since 12:16;
    BSS138, C82045, before), and R8 and R9 move from the 100 kΩ row to R36's 4.7 kΩ row (C23162). Between the
    12:05 and 12:23 runs the BOM changes in Q2's row only, and the placement file not at all.
  - Finding 14's first half does not reach round 4: its `design.py` carries a number for every fitted part, and
    `export.py` takes a part's own number before it looks at the stored table. The second half does, as above.
  - Six placement rows differ from the released file: C4, C5, C10 and D3 (the candidate's move), Q2 by 0.08 mm and
    U50 by 0.04 mm. This review's check of that file against the paste Gerber: 138 two-pad parts, none off.
  - **The gate cannot check the four parts whose numbers changed.** It lists Q2, U20, U21 and U50 as
    "unverified" and checks their bodies by courtyard only, because `round4/jlc_bodies.json` is rev A's and has no
    record for C75547 (C82045 before 12:16), C92651 or C2859595. The footprint fit, which reads JLC's library
    records, places all four:
    U50 cleanly, and Q2, U20 and U21 with a residual of 0.28, 0.22 and 0.22 mm, because JLC draws those land
    patterns with another lead span than the board's footprints (the two bullets on those parts below). With
    the three records added, the gate checks them itself: 190 of 190 rows land and 190 of 190 bodies are checked,
    with the same BOM and placement file.
  - The zip the export writes is a plot of round 4's board, line for line: 0 differing lines in each of its 14
    Gerber, drill and job files against a fresh plot (`scripts/zip_vs_fresh_plot.sh`, 12:34 UTC,
    [`zip_vs_fresh_plot.json`](out/round4_d8188339/zip_vs_fresh_plot.json)). It also holds two drill maps, as the
    first order's zip did; JLC needs neither.
  - **The landing checked a second way** (12:31 UTC, [`landing_own_check.json`](out/round4_d8188339/landing_own_check.json)):
    this review's own `footprints/scripts/landing.py`, which shares no code with the repo's landing check, on the
    dry run's BOM and placement file. The ten changed or moved rows (Q2, U20, U21, U50, R8, R9, C4, C5, C10, D3)
    land with JLC's pin 1 on pad 1; Q2's library pins are gate, source, drain on pads 1, 2, 3. The other 180 rows
    have round 2's part number and round 2's cover figure.
  - **[`fixes/04-round4-order-gate.patch`](fixes/04-round4-order-gate.patch)** holds the three body records
    (C75547, C92651, C2859595) as a patch against `round4/` at `d8188339`. Tested at 12:24 UTC as a person would
    use it: a fresh copy of `round4/`, `git apply`, the footprint fit, the export, which passed with 190 of 190
    rows landing and 190 of 190 bodies checked. Not applied here. The records come from the repo's own
    `assembly_checks.py --update-bodies`; the 77 records already in the file are left as they are. The patch's
    first version (12:03 UTC, in this file's history) also carried the override entry and a record for C82045; it
    no longer applies, because round 4 has taken the override in and changed Q2.
  - Stock for the changed numbers, read at 12:25 UTC from JLC's parts library and LCSC: C75547 (BSS138P,215)
    281,459 and 281,440; C92651 (6N137S-TA1-L) 98,145 and 98,185; C2859595 583 and 437; C23162 21.3 million at
    JLC. Since 12:16 UTC `round4/part-checks/` has reads of its own, which I did not check.
- **Round 4's own order files, pushed at 12:34 UTC (commit `2f9a2604`,
  [`../../round4/order/`](../../round4/order/)), checked at 12:35 UTC the way round 2's were**
  ([`out/round4_2f9a2604/SUMMARY.txt`](out/round4_2f9a2604/SUMMARY.txt); the zip unpacked in a scratch folder,
  nothing in `round4/` changed):
  - Its gate record says passed: 190 of 190 rows land, 190 of 190 bodies checked, `paste` overridden for the
    Pico's two bare test pads. The board file is the 12:16 commit's, unchanged.
  - **The BOM and the placement file are byte for byte the two files of my dry run at 12:23 UTC** (sha256
    `640b5392…` and `bd2d94d8…`). So what was checked on those holds for these, among it this review's own landing
    code: the ten changed or moved rows land with pin 1 on pad 1, the other 180 as in round 2.
  - The zip's 16 members are the 16 files in `order/gerbers/`. Against a fresh plot of the board, each of its 14
    Gerber, drill and job files has 0 differing lines; the other two are drill maps, which JLC does not need.
  - **The netlist rebuilt from the zip alone, two ways** (my vector reader, then gerbv bitmaps): 164 nets, 685
    pins, 0 shorts, 0 opens, against round 4's own netlist.
  - Against round 2's zip ([`zip_vs_round2_zip.json`](out/round4_2f9a2604/zip_vs_round2_zip.json)): the outline
    Gerber and the unplated drill file are identical apart from header lines; the job file gives the same four
    copper layers in the same order; and all 102 plated holes over 0.45 mm, the component and mounting holes, are
    the same size in the same place. So section 3's checks of layer order, outline and holes hold for this zip.
  - Placement points against the zip's paste Gerber: 138 of 138 two-pad parts at the middle of their two openings
    (largest offset 0.0005 mm).
  - BOM against placement file: 85 rows, 190 designators, none twice, the same 190 as the placement rows; 78 part
    numbers, none blank. 13 rows share six part numbers, as in the released BOM, so all 85 rows want ticking on
    the form.
  - `round4/jlc_bodies.json` now holds the three new records itself, equal to patch 04's apart from the retrieval
    time. Patch 04 is superseded.
  - Stock: all 78 of its part numbers read at JLC and LCSC between 12:41 and 12:45 UTC
    ([`stock/round4_bom_stock.csv`](stock/round4_bom_stock.csv)). None is at 0. Under 1,000 at JLC are the same
    four lines as for round 2: J2's C77838 385 (460 at 12:25 UTC), U50's C2859595 583, L1's C83451 864, the
    Pico 2 994. The thinnest line holds 57 times its five-board quantity (C77273); J2 holds 77 times.
  - On the order form the choices are round 2's: tented vias (284 of its 354 are within 0.35 mm of a pad
    opening), Standard assembly for the Pico 2, the remark that U1's four vias are intended, and D5, D6 and D9 left
    as placed.
  - The two parts that are turned from rev A, D3 and C5, read from the board at 12:40 UTC: D3's pad 1, the
    cathode, is on VSYS and its pad 2 on +5V, and JLC's library pad 1 (its cathode) lands on it; C5 and C4 have
    +5V on the pad nearer L1's output pad. They are still worth a look in JLC's placement preview, as for the
    candidate.
  - Not done: JLCDFM on its zip. That and a person's look at the silkscreen are what is left.
- **The 0.30 mm gap between CHASSIS and GND_H at MH2** (the log asks for it to be checked). It is the pours' own
  clearance: the same 0.30 mm on all four layers, and the same at MH1, MH3 and MH4 against logic ground
  (`out/mounting_holes_round2.json`). With the head's ground bled to chassis through 1 MΩ, almost no voltage stands
  across it, and IPC-2221B's table 6-1 asks 0.13 mm under solder mask for up to 100 V, so it is enough for the
  functional isolation the spec describes. It is not a 1 kV gap: the same table asks about 2.3 mm on the outer layers
  and 1.5 mm inside at 1 kV. The capacitor's 1 kV rating is therefore a part rating and not a board rating, which is
  fine for a static bleed and a radio-frequency path. A GND_L tie at J3 can use the same clearance.
- **Where chassis copper is for a tie at J3.** The nearest CHASSIS copper to the LASER domain is R23's pad at
  (66.1, 88.9), 8.7 mm from LASER copper and on the far side of the 3.5 mm barrier at x = 71.25 to 74.75. The tie has
  to cross that barrier: a 1206 is too short to span it, so it needs a longer part or a chassis track let into the
  barrier by a rule change. Not tried here.
- **6N137S-TA1-L, C92651, for U20 and U21** (the log asks for JLCPCB's assembly library to be checked). It is in the
  library as an extended part with 98,145 in stock at 09:26 UTC. JLC's footprint for it has the same pad numbers in
  the same places around the same origin as the current part's (C16496, Everlight 6N137S(TA)), so the placement rows
  of U20 and U21 stay as they are. JLC draws its pads 0.22 mm nearer the body than the board's; they overlap the
  board's pads over 1.67 of their 1.78 mm length. Read from JLC's library records for both numbers. Its electrical
  ratings were not read in this review.
- **A BSS138 for Q2.** In JLC's library with stock at 09:26 UTC: onsemi BSS138LT1G (C82045, 242,490), Nexperia
  BSS138P (C75547, 281,465), Diodes BSS138-7-F (C40912, 365,960). All three share one JLC footprint, with pads 1, 2
  and 3 (gate, source, drain) placed as the current 2N7002's (C8545) are, so the placement row stays. Q1 and Q2
  share one BOM line today; changing Q2 alone splits it.
- **The finish.** The best-practices review counts five parts at 0.5 mm pitch; so does this one (U10, U12, U51,
  U52, U53, with 0.15 mm between pads). Everything else is 0.65 mm or coarser.
- **Mounting.** Finding 11 costs nothing to fix on a board that is being changed anyway: 1 mm of clear space
  around each mounting pad.
- **J2.** A layout that moves parts anyway is the time for finding 13: the `EdgePinOffset7.70mm` footprint variant,
  2.2 mm nearer the edge, with the twelve RS-422 lines and their diodes following. The installed review weighs this
  against a spacer frame; `scripts/j2_flange.py` gives the flange's position for any order zip.
- **The buck's corner.** If C4 and C5 move to L1 (the log's item 1), the other part worth moving is C3, to U1's
  pins 1 and 2 on the top layer (finding 6). The feedback net's 26 mm run (section 3, the buck converter's nodes)
  matters less than its length suggests. C8 (100 nF, 3.8 Ω at 420 kHz) ties FB to the ripple node at the switching
  frequency, and C7 (3.3 nF) holds that node to the 5 V rail through about 115 Ω, so the run is not at the divider's
  7.6 kΩ. Moving C8 alone would only move the length from FB to the ripple node, as the placement review says
  ([`../placement/README.md`](../placement/README.md), "Not in this move"), and I agree: an earlier wording of this
  bullet asked for C8 beside R1. A real improvement moves R6, C7 and C8 to FB together, which redoes the corner.
  `scripts/buck_nodes.py` and `scripts/rail_path.py` measure the result.
- **The first step of round 4 exists, and it passes this review's board checks.** At 11:05 UTC the placement review
  committed round 2b with the capacitors moved and routed
  ([`../placement/out/fix_no1/round2b_no1/`](../placement/out/fix_no1/round2b_no1/), commit `a47ff270`; board file
  sha256 `8958a8df…`). I ran this review's checks on a scratch copy of that board at 11:08 UTC, and changed nothing in
  that folder. Results are in [`out/candidate_round2b_no1/`](out/candidate_round2b_no1/):

  | Check | The candidate | Round 2b |
  |---|---|---|
  | KiCad DRC with schematic parity | 0 errors, 0 unconnected, parity 0; warnings 2 slivers, 1 dangling 0.1 mm track end, 85 and 12 silkscreen | The same, item for item in kind and count |
  | Netlist rebuilt from freshly plotted Gerbers, against the schematic | 164 nets, 683 pins, 0 shorts, 0 opens | The same |
  | Via holes against pads | None in or touching a pad but U1's four; none under 0.20 mm; closest 0.232 mm | The same |
  | Vias between a two-pad part's pads | 11 | 15 |
  | JLCPCB's limits, measured and as KiCad rules | No row under a limit; 0 copper or drill hits | The same |
  | Mounting holes, sharp corners, pours | As round 2b: 72 corners, a refill changes 0 of 16 pours | The same |
  | What differs from round 2b | C4, C5, D3 and C10 (position; C5 and D3 also turned). 30 track pieces added and 11 removed, 5 vias added and 3 removed, all on +5V, GND and VSYS. The ground pours on the top layer and In2 around them. Nothing else | |
  | Copper from L1's pad | C4 3.9 mm, C5 6.1 mm, D3 8.4 mm, all on the top layer with no via (`rail_path.py`; the placement review's 3.9 and 6.1 mm found again). PS2 65 mm, PS1 114 mm | C4 173 mm, C5 178 mm |
  | Ground of the moved capacitors | C4, C5 and C10 each have a ground via 0.45 mm from the pad's edge, and the top pour reaches each pad | |
  | Courtyards, paste, isolation, the buck's nodes | No courtyard overlaps another; only U1's four holes are under paste; the isolation list is round 2b's, item for item; switch node, feedback and bootstrap nets unchanged | The same |
  | Pad-to-pour joins; track over its own ground plane | Spokes everywhere but U1's heat pad and U22's tab, the same counts as round 2. Top-layer track off its reference plane: 186 of 1,564 mm | Round 2: 183 of 1,532 mm |
  | The repo's crosstalk, RS-422, ringing and barrier models (`scripts/crosstalk_rerun.sh`, 11:34 UTC) | 148 net pairs, the worst (ETH_RST to IN4) at 46.7 % of its limit; largest skew within an RS-422 pair 84 ps; worst modeled overshoot 1.13 V; the barrier model's values unchanged | The same figures |
  | Room for an iron | The four moved parts sit 0.68 to 0.70 mm pad to pad, and C4's body is 0.86 mm from L1's (4.5 mm tall). No pad gap under 0.5 mm anywhere; 26 parts under 1.0 mm | 20 parts under 1.0 mm |

  So the move costs nothing that these checks measure, and it removes finding 2's cause (and has findings 3 and 4
  fixed, since it is built on round 2b).

  Looked at as copper ([`img/buck_candidate.png`](img/buck_candidate.png), round 2b beside the candidate): C4, C5
  and D3 hang in a row on one top-layer track from L1's output pad, each capacitor with its own ground via into the
  plane. The loads still leave L1's pad through the via at the pad and the old In2 track, so the pad is where the
  two branches meet; with 3.9 mm to the first capacitor that is as good as putting the capacitors in line. The In2
  track passes under C4 and C5 with the ground plane between. TP3, the ground test point, is now 0.89 mm from C5's
  ground pad (1.47 mm from R1's pad before): closer, and the same net. I see nothing in it to change.

  **Order files for it now exist**, in
  [`out/candidate_round2b_no1/order_files/`](out/candidate_round2b_no1/order_files/): written at 11:28 UTC by the
  repo's own `export.py` through its order gate, in a scratch copy (`fixes/make_order_files.sh`). Two things had to
  be done first, and both will be needed for round 4 (finding 14): patch 01's new hunk, and the footprint fit run
  again on the new board. Without the fit the export kept the old rotation for the two turned parts, C5 and D3, and
  the gate refused the files, which is the gate doing its job. With it:

  - the gate passes: all 190 placement rows land JLC's footprint on the board's pads with pin 1 on pad 1, and no
    JLC body touches another part, the four moved parts beside L1 included;
  - five placement rows differ from the released file: C4 and C10 moved; C5 moved and 270 → 180; D3 moved and
    270 → 0; U50 0.04 mm, from JLC's narrower land pattern for the new number. The BOM differs in U50's line only;
  - apart from the gate: every two-pad part's placement point is at the middle of its paste openings (138 parts,
    none off by more than 0.02 mm), and the netlist rebuilt from the zip, by vectors and from bitmaps, has no
    short and no open.

  Still to do before that board is ordered: JLCDFM on its zip, and a look at D3 and C5 in JLC's placement preview.
  The placement review's model gives 7 mV of ripple at L1 on this board against 49 mV on round 2. This review's
  model ([`buck/buck_rail.py`](buck/buck_rail.py)), run here at 11:41 UTC with the candidate's copper put in by the
  placement review's wrapper (`../placement/scripts/buck_layout_model_fix.py`: 3.9, 2.2 and 2.3 mm of top-layer
  track from L1's pad to C4, C5 and D3, the lengths `rail_path.py` measures), gives 4.3 mV at L1, 1.9 mV at PS2
  and at PS1 and 1.4 mV at VSYS, against 32.3, 10.3, 8.3 and 5.4 mV as round 2 is routed, and 3.7 mV with the
  capacitors on L1's pad itself ([`out/candidate_round2b_no1/buck_rail_routed.json`](out/candidate_round2b_no1/buck_rail_routed.json)).
  Two models, about the same factor of seven. Both are models; a scope on a built board settles it.
  Not done here: the rest of round 4's list.
- **Checking the result.** `scripts/check_board.sh <board> <work dir> <schematic dir> <netlist>` runs KiCad's DRC with
  parity, plots the order files, rebuilds the netlist from them and compares, and runs the via checks, JLC's limits
  (measured, and as KiCad rules), the mounting-hole and corner checks and the pour refill, on any board.
  `scripts/check_round3.sh` shows how to give it a netlist written from `design.py` when the circuit has changed.
