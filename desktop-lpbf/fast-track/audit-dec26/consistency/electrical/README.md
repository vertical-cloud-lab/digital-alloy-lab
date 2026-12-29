# FT-1 consistency audit, electrical slice (helper B)

> **Corrections, Dec 29.** An at-source recheck changed two entries of this slice. E-04: the ±15 V set-and-meter step exists in the every-step video storyboard (`video/every-step/ch4/STORYBOARD.md` lines 24-25 and 106), though in no step list a builder works from. E-14b: the power budget does have a row for the booster pump's 5.0 A (row F, on another receptacle); what is missing is the choice between circuit C and that receptacle, and the relay. The text below is as first written; the corrected rows are in [`../contradictions.csv`](../contradictions.csv) and the table of corrections in [`../README.md`](../README.md).

Scope: connectors, pins, wires, supplies, protective devices, I/O assignments and electrical or timing setpoints,
compared across PR 294 (`499a3a4`) and PRs 506, 500, 556, 510, 562, 517, 505, 508, 649 and 653. The scan controller
to be ordered (round 6, PR 653, `43c39a4`) is the fixed point: I audited what connects to it, not the board.
Written cold on 2026-12-28, finished 23:12 UTC. Nothing here was measured on hardware.

**Result: no must-fix that blocks the Jan 4 orders. One must-fix on a document (the Laser Safety Officer sheet's
stop time), seven should-fix items, six later.** The round 6 board, PR 556's firmware, SCANLAB's pin-out sheet and
PR 506's terminals agree with each other pin for pin. The disagreements are around them: the laser's cord and
connectors, the head's cable, the input board, the chiller's circuit, and lists that still describe the RTC4/RTC5
card.

## How each label is used

- **measured on the files:** read or parsed from the named file at the named commit.
- **calculated:** [`calcs.py`](calcs.py), output in [`out/calcs.txt`](out/calcs.txt).
- **data sheet:** read from the maker's own sheet during this audit (which one is named).
- **suspected:** a consequence I infer and did not confirm.

Commits are `git log -1` on the file on its branch ([`out/cited-commits.txt`](out/cited-commits.txt)).

## Findings

### E-01. The Laser Safety Officer sheet gives 20 ms where the design's own safety path takes up to 515 ms (must-fix, on the document)

- **Place:** `day0/lso_numbers.py` line 70 and `day0/lso-numbers.md` line 24, PR 294, `4de8afe2` (Dec 13). The
  file is byte for byte the same on all 14 branches, so no open PR fixes it.
- **Two places disagree:** the sheet says "safety relay into the laser's interlock loop, 20 ms, 8.0 J".
  `install/safety-pl.md` lines 280-281 (PR 500, `2bdea5a4`) says "up to 515 ms: 15 ms for the relay and 500 ms for
  the laser to remove diode power. With one loop failed it can take up to 1,015 ms". `control/README.md` line 379
  (PR 294, `5288dbd9`) and `control/io-list.csv` L-02 (`3c346487`) give the same 15 ms and 500 ms.
- **Current:** 515 ms, and 1,015 ms with one loop failed, until the drop is timed on this laser (S2). At 400 W
  that is 206 J and 406 J on a stationary spot, not 8 J (calculated).
- **What the hardware as designed delivers:** two paths. (1) The rated one: G9SE-201 outputs open in 15 ms or less,
  then the laser's interlock, 500 ms or less by IPG's guide for the 24-pin generation; this 2015 EOS unit is not
  measured. (2) The scan controller: a permit input drop to gate low is 41 µs on the board (simulated in PR 653's
  `ROUNDS.md`), plus the input optocoupler and the laser's modulation response, so about 1 ms in practice. But that
  path is one channel, and the board's own schematic calls its four inputs "read-only ... never in the safety chain".
  The sheet's 1 ms row is real but is not a safety function and should say so.
- **How I know:** measured on the files and calculated. The relay's 15 ms is confirmed on Omron's G9SE data sheet
  (search result of Omron's sheet: "response time 15 ms max", auxiliary output PNP 100 mA). IPG's 500 ms is the
  repo's reading of the public guide; both public copies refused the runner (HTTP 403), so I did not re-read it.
- **Smallest fix:** in `lso_numbers.py` replace the 20 ms row with 515 ms (206 J) and add 1,015 ms (406 J); label
  the 1 ms gate row "not a safety function". **Who:** the owner of `day0/` on PR 294. **By:** before the sheet goes
  to the LSO. It does not hold any order.
- **Status against earlier reviews:** see "Cold rule" below. One line I should not have seen says this is already an
  item elsewhere, so label it known and still open.

### E-02. The laser's cord, plug and breaker are stated four ways, and the cord on PR 500's list cannot plug into the laser (should-fix, by Jan 4)

- **Places and values:**

  | Place | Says |
  |---|---|
  | `control/io-list.csv` L-01, `control/power-budget.csv`, `day0/cb154-facility.md`, PR 294 (`3c346487`, `ecf64519`, `71720b8b`; Dec 12-17) | 208/240 V, 15 A two-pole |
  | the same three files on PR 500 (`75755e12`, `08e9ab18`) and PR 506 (`8363c172`, `b06f4c6a`), Dec 18 | 208 V, 20 A two-pole, L6-20R suggested, from Facilities' Dec 17 walkthrough |
  | `install/bom-rows.csv` A494-7 and A494-8, `install/power.md`, PR 500 (`2bbe3844`) | a 12/3 SJOOW cord with a loose L6-20P, so the 20 A breaker protects the cord; written for a hard-wired input (A494-7: "The laser's input is a terminal block") |
  | `control/io-list.csv` L-01, all branches | "rear terminal block (24-pin generation: L1/L2/PE screw terminal)", connector to check |
  | `parts.csv` L1 and `shop/jan4-changes/power.csv`, PR 294 (`154942fd`, `eb680683`; Dec 19-22) | the laser has an IEC C14 inlet; a molded L6-20P to C13 cord (14 AWG, 15 A) is proposed, on hold until Facilities answers |
- **Current:** the circuit is 208 V with a 20 A two-pole breaker requested (PR 500 and PR 506 agree and are later
  than PR 294's files). For the cord, `jan4-changes/power.csv` is current: it is the only one written against the
  laser's actual inlet. PR 500's SJOOW cord was written for a terminal-block input. With the C14 inlet that L1
  reads off the listing's photos it has no way in: cord sets with a C13 stop at 14 AWG and 15 A.
- **What goes wrong:** the cord is on the not-bought list for Jan 4. Ordering PR 500's rows gives a cord that cannot
  reach the laser; ordering the molded cord leaves a 15 A cord set behind a 20 A breaker, which PR 500 ruled out.
  The laser's 30-day window (closes late January) needs it powered.
- **How I know:** measured on the files. Second check, calculated: 125 % of the label's 10 A is 12.5 A, so a 15 A
  two-pole breaker is enough. Cord-set makers' charts list the C13 at 15 A in North America, on 18, 16 or
  14 AWG (10, 13, 15 A); I did not read the UL standard itself.
- **Smallest fix:** ask Facilities for a 15 A two-pole breaker and an L6-15R, and order one molded L6-15P to C13
  cord; or get the electrician's written acceptance of the listed 15 A cord set on 20 A. Drop A494-7. Confirm the
  inlet at the unboxing first (the laser is due Dec 28). **Who:** Sterling with Facilities. **By:** Jan 4.

### E-03. The head's and laser's cables on the order rows are still the RTC4 design's (should-fix, by Jan 4)

- **Places:** `bom-full/order-rows.csv` rows B0043, B0044, B0045, B0048 and B0049, PR 294 (`8bca4e2b`); `wiring/out/field-cables.csv`
  row `pm15`, PR 506 (`cc0d4edf`); against `shop/jan4-changes/power.csv`, PR 294 (`eb680683`).

  | Item | Order rows and PR 506 | `jan4-changes/power.csv` (current) |
  |---|---|---|
  | head ±15 V cable | B0044, 3 x 16 AWG; PR 506 "3 x 1.5 mm² + shield (as drawn)" | 12 x 20 AWG, three cores a rail: 16 AWG does not fit a D-sub solder cup |
  | XY2-100 cable | B0043, 6 pairs, no vendor or part number | 5 pairs: 1/14, 2/15, 3/16, 4/17, 6/19; the rest open |
  | DB-25 ends | B0048, three, "gender to suit" | two, both male (the board's J2 and the head's DIGITAL IN are both female) |
  | laser control cable | B0045, "RTC4 LASER to the laser's DB-25" | dropped; a DA-15 and a BNC lead from the board's J3 instead |
  | mating plugs for J1, J3, J4 | on no list | added (the board's order places headers only) |
- **Current:** `jan4-changes/power.csv`. It is later and was written against the board and the laser's real
  connectors. PR 506's cable table and `shop/out/jan4.csv` have not taken it in.
- **How I know:** measured on the files. Second check, data sheet: I pulled the text of SCANLAB's own pin-out sheet
  for the hurrySCAN 20, 25, 30 ([PDF](https://www.scanlab.de/sites/default/files/2020-10/pin-out-hurrySCAN-20-30mm.pdf)).
  It gives DIGITAL IN as a 25-pin female and POWER IN as a 9-pin male; CLOCK, SYNC, CHAN1, CHAN2, CHAN3, STATUS on
  1 to 6 with their + sides on 14 to 19; 7 to 13 and 20 to 25 "DO NOT CONNECT"; and POWER IN −15 V on 1, 2, 6, GND
  on 3, 7, 8, +15 V on 4, 5, 9. So the male-male cable, the five pairs and a **female** DE-9 for POWER IN are right.
  Calculated: three 20 AWG cores a rail over 2.53 m drop 0.34 V at 6 A, 2 A a core.
- **Smallest fix:** order from `jan4-changes/power.csv`, with B0049 written as one DE-9 female for POWER IN.
  **Who:** Sterling at the Jan 4 order; PR 506's next pass for its cable table. **By:** Jan 4.

### E-04. No step sets or checks the ±15 V rails before the head is plugged in, and the supply trims to 18 V (should-fix, before the head's first power-up)

- **Place:** `parts.csv` L6, PR 294 (`154942fd`): "adjustable 13.5-18 V, so 16.5 V is in range". `control/io-list.csv`
  H-01: "+/-(15 + 1.5) V". I searched PR 506's `wiring/BENCH-TESTS.md`, PR 649's bring-up list, PR 505's
  procedures, PR 508's commissioning marks, `control/README.md` section 5 and `shop/break-plan.md` for a step that
  sets or meters the rails with the DE-9 unplugged. There is none; the only check is continuity of the POWER IN pins.
  A second search with other words (trim, adjust, V ADJ, potentiometer, 13.5) found none either.
- **What goes wrong:** the head's limit is 16.5 V a rail. A trimmer at the top of its range gives 18 V a rail, 36 V
  across the head (calculated), and L6's wording can be read as "set 16.5 V". The head is used and has no spare.
- **How I know:** measured on the files (no step found). The 13.5 to 18 V range and the 9.5 A rating are in Mean Well's
  HDR-150 spec sheet, read through a search result of the sheet (its PDF text is not extractable on the runner), and
  in the repo's own read. The damage is
  suspected, not known: SCANLAB states only the supply range.
- **Smallest fix:** one line in the head's power-up list: "DE-9 unplugged: set each HDR-150-15 to 15.0 to 15.5 V;
  at the DE-9 check +15 V on 4, 0 V on 3, −15 V on 1; then plug in". **Who:** the bring-up list's owner (PR 649 or
  `control/README.md` section 5). **By:** the head's first power-up (S1, about Jan 8-12).

### E-05. Three different input boards for the cabinet's ten inputs, and PR 510's I/O list describes a build that is not the one bought (should-fix, before the cabinet is wired Jan 5-7)

- **Places and values:**

  | Place | Says |
  |---|---|
  | `budget-35k/bought.csv` C3 and `shop/order-now.md` line 29, PR 294 (`154942fd`, Dec 22) | an eletechsup 24DIA16 "16-channel input board (RS485 Modbus RTU)" was bought Dec 18 "for the cabinet wiring and the interlock inputs" |
  | `wiring/README.md` section 2.2 and io-list P-04, PR 506 (`2837a3a2`, `8363c172`, Dec 18) | that board is a bus module and "was the error"; a BYU-built 12-channel LTV-847 board (W28) puts each input on its own Pi pin, GPIO 2 and 3 included |
  | io-list P-04, P-10, H-03, S-09, PR 510 (`12c76891`, Dec 18) | WATER_OK and LID_CLOSED move to a Waveshare Modbus RTU IO 8CH at address 3; GPIO 2 and 3 become I2C for a room sensor |
  | `control/ftctl/config.py` `Config.now_set()` and `hw/pinode.py` `LEGACY_IN_PINS`, PR 510 (`25cc70dd`, `7518021e`) | as bought: no input module, no room sensor; WATER_OK and LID_CLOSED are back on GPIO 2 and 3 |
- **Current for the Jan 5-7 wiring:** the as-bought set. That is PR 506's wire list (ten optocoupler inputs on Pi
  pins) with PR 510's legacy pins; the two agree. PR 510's rows P-10, S-18 to S-21, W-01 to W-04 and U-01 are for
  later and should say so, or a merged I/O list sends WATER_OK and LID_CLOSED to a module nobody has.
- **Still open:** which board carries the ten inputs. If the bought board is a plain 16-channel isolator with one
  output a channel, it does P-04's job and W28 need not be built. If it is a bus module, it cannot, but it could
  be PR 510's P-10 in place of the Waveshare. I could not settle it: the vendor's page returned HTTP 429. The page
  title the repo read on Dec 17 does not mention RS-485; the order row does.
- **How I know:** measured on the files on three branches; second check in the code (`pinode.py` on four branches).
- **Smallest fix:** read the board when it lands (Dec 29 to Jan 6) and write its job into `bought.csv`; then mark
  W28 or P-10 accordingly. **Who:** Sterling and the wiring lead. **By:** Jan 5.

### E-06. The as-bought motion electronics have no rows in the cabinet wire list (should-fix, before the cabinet is wired; consequence suspected)

- **Place:** `wiring/` on PR 506 (`4fd23d68`): zero mentions of the piston, the Teensy, the CL42T driver, 48 V, the
  PS14S supply or the Zaber stage in the README, wire list, cable tables and core maps (measured on the files).
- **Against:** io-list M-20 to M-28 on PR 510 (`12c76891`) and `control/custom-pcbs/out/phb-netlist.csv` on PR 294
  (`7ae456a8`): the piston and hopper board takes 24 V control (J3), 12 V (J4) and 48 V (J5), and two 24 V
  proximity switches. `shop/jan4-changes/power.csv` adds a junction box for the stage with no part numbers yet.
- **What goes wrong (suspected):** PR 506 says (`wiring/README.md` section 3.9) terminal strip X3 has no free position and the cabinet no spare
  gland; its `terminals.csv` has one spare terminal (X3:30, a 0 V). The 24 V and 12 V feeds for the piston's board
  then have nowhere to land on wiring day. I did not
  establish whether the as-bought piston uses that board or a hand-wired Teensy; either way its 24 V switches and
  its feeds are on no wire list.
- **Smallest fix:** add the feeds to PR 506's wire list (two terminals and one gland), or state that the board is
  fed outside the cabinet. **Who:** PR 506's and PR 510's authors. **By:** Jan 5.

### E-07. One analog channel is claimed twice once PR 562 and PR 517 are both merged (later)

- **Place:** MCC 128 channel 6. PR 562 (`7400c247`): io-list "Build-module ID" row and `ftctl/hw/pinode.py`
  `ID_CHANNEL = 6`. PR 517 (`e8d7b53e`): io-list G-16, the box pressure transmitter. Git merges the two cleanly.
- PR 562's new row also reuses the id M-01, which the stage's supply row already has (lines 53 and 78).
- **Current:** neither is bought. PR 562's has code behind it, so move G-16 (PR 517 already uses a second board's
  channels 0 to 2 for its other transmitters) and rename PR 562's row. [`channel_map.py`](channel_map.py) finds it;
  rows it flags "two rows on one branch" are one signal listed at both of its ends, not collisions.

### E-08. The I/O list still has the RTC5 as the scan card on every branch (later)

- **Place:** `control/io-list.csv`, generated by `control/make_tables.py`, all branches. 13 rows name the RTC4 or
  RTC5 (L-04, L-05, R-01 to R-06, H-02, S-07, S-13, P-09); none names the scan controller's J1 to J4 or J9.
- The gate's level differs with it: L-04 says TTL from the RTC5; the board's J3 pin 1 is 11 to 12 V through 100 Ω.
  IPG's guide gives 5 to 24 V for the 24-pin generation; PR 653 already says to measure this unit's input before
  J3 is plugged in.
- **Current:** the round 6 netlist, PR 506 section 3.8 and PR 556's pin table. Add five rows for the board and mark
  the RTC rows "fallback". J9 (the permit reset button on the controller's box) has no wire or button on any list.

### E-09. The heater bus is sized two ways (later, but before the cabinet is wired)

- **Place:** `install/power.md` section 1, PR 500 (`2bbe3844`): F1 is a 20 A Eaton FAZ-B20, 10 AWG from the supply
  to F1, each zone on its own pole of K1 and K2. `wiring/out/wire-list.csv` wires 400-1 to 403-2, PR 506
  (`4fd23d68`): 12 AWG from the supply to F1 and both zones through one pole of each contactor.
- **Current:** PR 500, which owns the sizing; both PRs say PR 506's next pass takes its values. Calculated: the T3
  bed draws 16.7 A, 8.3 A a zone; the supply limits at 28 to 36.5 A, which the lead ahead of F1 must carry.
- Same pattern for the main breaker: PR 500 makes Q1 15 A to protect the 14 AWG mains that PR 506 draws. So PR 500
  should merge before or with PR 506. F1's 17.5 mm slot in PR 506 (`make_wiring.py` line 143) is a one-pole
  breaker's width.

### E-10. Heartbeat rate, and a 5 V input on a 24 V terminal strip (later)

- Round 6's schematic note says the host heartbeat is "10 Hz or more" (`round6/design.py`, `097e9b64`).
  `scan-controller/README.md` line 517 and PR 506 say 20 Hz or more, PR 556's `host-beat/main.py` sends 50 Hz, and
  PR 649's kit 20 Hz. **Current:** 20 Hz or more; 50 Hz in the machine. Calculated against the board's shortest
  window of 162 ms: 10 Hz survives no missed edge, 20 Hz two, 50 Hz seven. Only the note is wrong.
- PR 506 still calls the source "a USB GPIO adapter, open"; PR 556 settled it (a spare Pico, 3.3 V).
- PR 506 lands that 3.3 V signal on X4:30, between SAFETY_OK at 24 V (X4:29) and +24 V (X4:31). The input is marked
  5 V max: 24 V on it puts 49 mA and 1.1 W into a 0.25 W resistor (calculated). Label X4:30 or run the lead
  straight to J4.

### E-11. The power budget's rows for the head supply and the computer are stale; six to eight USB devices, four ports (later)

- `control/power-budget.csv`, `control/make_tables.py` and `control/diagrams/draw.py` line 175 (PR 294, `ecf64519`)
  say "2 x LRS-100-15 class, 15 V 7 A". `parts.csv` L6 records the choice of two HDR-150-15 on Dec 10, and
  `bought.csv`, `jan4-changes/power.csv`, PR 506 (G2, G3) and PR 556 follow it. **Current:** two HDR-150-15, not yet
  bought (`bought.csv` says "pending"; Sterling says not bought), 30 % over the head's 6 A peak at 115 V.
- The budget's "PC with the RTC5" row is not in the as-bought set: a Pi 5 runs everything (PR 556).
- USB devices named for that Pi across the branches: the scan controller, the heartbeat Pico, the RS-485 adapter,
  the stage's adapter, the piston's Teensy, the laser's RS-232 adapter, and later the UPS and the recorder. PR 556's
  README line 514 asks for a hub; no list on PR 294 has one. A Pi 5 fed from a plain 5 V supply (PR 506's G4) also
  limits its ports to 600 mA in total unless `usb_max_current_enable=1` or `PSU_MAX_CURRENT=5000` is set (Raspberry
  Pi's white paper on USB power delivery, read through a search result); no file on any branch sets either.

### E-12. The cabinet's laser cables are mapped to a connector this laser does not have (should-fix, by Jan 4; known open)

- **Place:** `wiring/out/core-maps.csv` `laser_status` and `interlock`, PR 506 (`4fd23d68`): cores mapped to "24-pin
  gen." pins. `parts.csv` L1, PR 294: the unit shows INTERLOCK, RESET, MODULATION INPUT (BNC), RS-232 (DE-9),
  ANALOG CONTROL (DA-15) and a C14 inlet. PR 506 says its laser end stays open until the laser arrives.
- **What depends on it:** whether this unit has ready, supply-active and emission outputs, a remote key and a
  remote start at all. Three inputs, the amber and red stack lights and the station's lamp hang on them.
- **Smallest fix:** at the unboxing (due Dec 28) photograph the rear panel and ring out INTERLOCK, RESET and the
  DA-15; then order the mates on Jan 4. **Who:** Sterling and the controls lead. **By:** Jan 4.

### E-13. Three documents give three ground schemes for the head's data link (later; suspected)

- PR 556's `control/xy2-100/README.md` line 72: "the controller's 0 V ties to the ±15 V supply's 0 V".
- The round 6 board: its head-side ground is isolated, with 1 MΩ and 4.7 nF to chassis, and J2 has no ground pin.
- PR 506's wire list: the ±15 V midpoint (X2:11, X2:12) has no bond to earth or to the 24 V system's 0 V.
- **Current:** the board. To settle: at the arrival check, test continuity from POWER IN pins 3, 7, 8 to the head's
  case. If open, bond the midpoint to earth at one point, as the 24 V system is, and correct PR 556's sentence.

### E-14. The electrical files size circuit C for a chiller the purchase plan dropped, and the booster pump and its relay are on no electrical list (should-fix, before the cabinet is wired)

- **Places and values:**

  | Place | Says |
  |---|---|
  | `control/power-budget.csv` circuit C (PR 294 `ecf64519`, PR 500 `75755e12`), `install/power.md` lines 45-52 and 223-226 (PR 500, `2bbe3844`), `wiring/README.md` section 3.9 (PR 506), `control/ftctl/config.py` lines 373 and 598 (PR 510) | TEYU CW-6000DN, up to 17.4 A at 110 V, alone on circuit C: 87 % of 20 A |
  | `cooling/series.md` lines 27-39, PR 294 (`57e3c952`, Dec 19) | a CW-5300DH (0.5-10.2 A) with a Procon booster pump on a 1/4 hp 115 V motor (5.0 A): 15.2 A at most |
  | `budget-35k/README.md` lines 60-69 and `shop/order-now.md` lines 116-117, PR 294 (`154942fd`, Dec 22) | the CW-6000DN is ruled out ("up to 16.3 A, over the 16 A a 20 A circuit carries", and not in stock); the seller lists no CW-5300; buy its CW-6000 if a 110 V DH or DI is confirmed, else the CW-5200, "either way with the Procon booster" |
  | `shop/jan4-changes/cooling.csv` row A37, PR 294 (`af4cc85c`, Dec 19) | the booster's motor "on circuit C with the chiller (15.2 A at most with the CW-6000) or on any receptacle with 5 A spare" |
- **Current:** the Dec 22 text: a CW-6000 with the suffix DH or DI, else a CW-5200, with the booster either way.
- **Data sheet:** TEYU's page for the CW-6000 (read Dec 28 through the fetch tool) gives, at 110 V 60 Hz, 0.4 to
  10.1 A for the DH and the DI, and 7.5 to 17.4 A for the DN. With the booster's 5.0 A that is 15.1 A for a DH or DI,
  under the 16 A a 20 A circuit carries continuously, and 22.4 A for a DN, over the breaker (calculated). So the
  change list's 15.2 A holds, for a DH or DI only. The 16.3 A that the two Dec 22 files give for the DN is not
  TEYU's figure. I first read 15.2 A as the CW-5300DH's number misapplied; TEYU's table corrected that.
- **What goes wrong:**
  - The suffix decides whether circuit C carries the load, and every electrical file names the DN. No file under
    `control/`, `wiring/` or `install/` on PR 294, 500, 506 or 510 names the booster or its power relay (0 hits), so
    the power budget has no row for the booster's 5.0 A. Circuit B cannot take it: 15.2 of 16 A in the budget
    (11.9 A without its stale PC row, E-11).
  - The booster's dry-run stop is a power relay whose 3-60 V input "comes from the WATER_OK loop after the chiller's
    closed-when-OK contact" (`cooling.csv`, added Dec 19). It is on no I/O list or wire list. PR 506 joins the
    chiller's contact at the flow switch because the cabinet has no free terminal or gland, and its `water` cable
    carries +24 V and the return but no 0 V. Suggestion (not checked on hardware): the cable's spare core 3 to the
    one spare 0 V terminal, X3:30.
- **How I know:** measured on the files; data sheet; calculated. The CW-5200's current and the chiller's alarm
  contact were not read. Two of these files cite the excluded Dec 18 review for the change of model; I used only
  what the two files themselves say.
- **Smallest fix:** write "CW-6000DH or DI, not DN" on the order row; change circuit C's row to the chiller plus the
  booster (15.1 A); add the relay's input to PR 506's `water` core map and one I/O row. **Who:** Sterling for the
  order; PR 500's and PR 506's authors for the rows. **By:** the order on Jan 4; the rows before the cabinet is
  wired (Jan 5).

## Checked and found consistent

- **Board against firmware:** all 18 pin numbers in PR 556's `main.c` land on the net of the same name in the round
  6 netlist, and the PIO's six consecutive pins are in the order the program assumes
  ([`board_pins.py`](board_pins.py), [`out/pico-pins.csv`](out/pico-pins.csv)).
- **Rev A, round 4 and round 6:** every pin of J1, J2, J3, J4, J9, JP1 and SW2 is on the same net (59 pins, 0
  differing; [`out/connector-pins.csv`](out/connector-pins.csv)). A cable made for one fits the others.
- **J2 against SCANLAB's sheet:** the same pins, the same polarity, and nothing on the pins SCANLAB marks "DO NOT
  CONNECT" (the Z pair's driver and protection are unfitted, so pins 5 and 18 are open).
- **POWER IN pin-out:** the same in io-list H-01, `control/README.md`, PR 556's README, PR 506's terminals and
  SCANLAB's sheet.
- **J4 and J1 against PR 506:** IN1 O2_OK, IN2 the sample valve's coil, IN3 SAFETY_OK, IN4 heartbeat, 0V_F, and
  24 V in, match the board's schematic notes and the firmware's polarity (low = true).
- **G9SE auxiliary output:** its limit is 100 mA (data sheet). It carries K3's coil, one optocoupler (4.9 mA), the
  optional sign relay and the board's IN3 (4.9 mA): about 40 mA or less by my estimate; the two coil currents were
  not read.
- **PR 500 against PR 506 on the laser's circuit and the chiller's:** in the three files I compared cell by cell
  (io-list L-01, the power budget's circuits A and C, `cb154-facility.md`) they state the same facts in different
  words. The two branches conflict textually in eight control and day0 files; I did not compare the other five.
- **The 48 V supply:** 2.85 A of 3.75 A with the as-bought stage and piston driver (calculated from PR 510's row).
- **The used stage (X-LSM150A):** Zaber's page for it (read Dec 28) gives 24-48 VDC, 350 mA, a 2-pin screw terminal
  for power, a locking 4-pin M8 for data, RS-232 with Zaber ASCII, 26 mm/s and no encoder. PR 510's io-list M-28
  and M-20 say the same.
- **Supervisor pin map and defaults:** `ftctl/hw/pinode.py` is the same on every branch except PR 510 (the input
  module, E-05) and PR 562 (`ID_CHANNEL`, E-07). No branch changes an existing default in `ftctl/config.py`: PR 510
  adds 80 fields, PR 562 seven, and PR 508 drops one gas factor ([`ftctl_diff.py`](ftctl_diff.py),
  `out/ftctl-diff.txt`).
- **Enclosure:** every source names the same box for the controller (Hammond 1590D).
- **208 V against the laser's 200-240 V label:** PR 500's `install/power.md` lines 203-213 already works the low-line
  case (193 to 197 V at the bottom of the service band) and says to measure it at commissioning.

## Could not check

- IPG's guide (both public copies returned 403, and a search of its text did not return the 500 ms) and any
  document for the EOS unit itself.
- Mean Well's HDR-150 sheet beyond its rated current and adjustment range (its PDF text is not extractable with
  what the runner has).
- The eletechsup board's product page (429); a search found no page or manual for a "24DIA16".
- The pin functions of the Zaber stage's M8 plug and the chain's current limit: Zaber's page for the X-LSM150A
  does not give them, so "48 V on pin 1" in io-list M-28 is unchecked.
- The chiller's alarm contact (TEYU's page says only "integrated alarm functions") and the CW-5200's current
  (read later by the retry run on TEYU's CW-5200 page: 0.5 to 5.5 A for the 110 V DHTY, 0.6 to 6.7 A for the DITY).
- The K1 and K2 contactors' pole ratings, and the drawings in `control/diagrams/` (PNG and SVG, not read).

## Cold rule

One early search listed three lines from two files I was told not to open: a ripgrep include placed after the
exclusions let them back in. They were `shop/rubber-duck-dec18.md` line 1263, and `study-rev-a1/review/system/`
`1-interfaces.md` line 127 and `7-changes.md` line 202. The last says the 515 ms and 1,015 ms stop times are
already an item in the assumptions audit and in the system review. I had traced 20 ms to `lso_numbers.py` and 515 ms
to io-list L-02 plus the relay's 15 ms before that search ran, and used nothing else from those lines. Every later
search put the exclusions last. Two files inside my scope, `shop/order-now.md` line 117 and `budget-35k/README.md`
line 61, cite the Dec 18 review for the chiller's change of model; I did not follow the link (E-14).

## Files

| File | What |
|---|---|
| [`contradictions.csv`](contradictions.csv) | one row a disagreement, with which value is current and why |
| [`dor.csv`](dor.csv) | which file on which branch is the design of record for each electrical topic |
| [`board_pins.py`](board_pins.py), `out/pico-pins.csv`, `out/connector-pins.csv`, `out/board-pins.txt` | the board's off-board pins from the round 6 netlist, against the firmware and the earlier boards |
| [`channel_map.py`](channel_map.py), `out/channel-claims.csv` | every claim on a Pi pin, an analog channel or a bus address, by branch |
| [`csvdiff.py`](csvdiff.py), `out/io-list-diff.txt`, `out/power-budget-diff.txt` | row-keyed diffs of the I/O list and the power budget across branches |
| [`ftctl_diff.py`](ftctl_diff.py), `out/ftctl-diff.txt` | the supervisor's pin map and numeric defaults, branch by branch against PR 294 |
| [`calcs.py`](calcs.py), `out/calcs.txt` | the calculations cited above |
| `out/cited-commits.txt` | the last commit of each cited file on its branch |
