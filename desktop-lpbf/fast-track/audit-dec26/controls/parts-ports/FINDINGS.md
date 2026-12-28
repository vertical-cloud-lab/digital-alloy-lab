# Parts lists and Pi ports against the control software: findings

Independent audit of FT-1, December 28, 2026. Report only: no design file was changed, nothing was committed.

**The question.** Does every sensor, signal, cable and port that the control software needs exist on a parts list, and does the Raspberry Pi 5 have the ports?

**The short answer.** No, in four ways that would stop the machine:
1. Two of the Pi's input pins are also the analog HAT's own Reset and IRQ lines.
2. The supervisor stops at its first reading without two sets of sensors that the budget has put off.
3. The board bought to read the 24 V inputs cannot be read by any code here, and the board the code needs is on one pull request's list only.
4. Six USB devices have to share four ports and no hub is on any list.

The scan controller board's own plugs and cables are mostly listed. What is missing around it is the host-beat Pico, a RESET button outside its box, and a status cable that fits its gland.

**Files in this folder.**

| File | What it is |
|---|---|
| `signals.csv` | 55 names the software reads or drives, and the 32 fault codes: what each is, how it reaches the Pi or the Pico, the row that buys it, and its status |
| `build_signals.py` | builds `signals.csv` from the worktrees; stops if a name in the code is missing from its table. `python3 build_signals.py` |
| `check_now_set_sensors.py` | runs PR 510's simulator with the put-off sensors unplugged (finding F2). `python3 -B check_now_set_sensors.py` (needs numpy) |
| `pi-ports.md` | the Pi 5's USB ports, USB current, the 40-pin header pin by pin, the clashes, the other connectors, and where the branches disagree |
| `board-connections.md` | the scan controller board's connectors, one by one |

**Commits read.** Base checkout `claude/audit-ft1-dec26-controls` at `499a3a40`; PR 506 `2837a3a2`; PR 510 `bda5bdc4`; PR 556 `6b4855a3`; PR 653 `43c39a4e`; PR 500 `7fdcf988`; PR 517 `43957418`; PR 562 `85ab4559`; PR 649 `24ce2057`. Paths are under `desktop-lpbf/fast-track/`. "Jan 4 line N" is line N of `shop/out/jan4.csv` on the base checkout.

**How each finding is known** is stated in it:
- *measured on the files*: read or computed from the files named;
- *run*: a script in this folder;
- *maker's data sheet*: with its address and page;
- *suspected*: inferred; no file or data sheet shows it.

Nothing was measured on hardware.

**Ratings.** Must-fix: could hurt someone, damage the laser or scan head, or the machine cannot work. Should-fix: would cost about a week or about $500. Later: everything else.

| # | Rating | Finding |
|---|---|---|
| F1 | must-fix | LASER_EMISSION and LIMIT_OK are on the MCC 128's Reset and IRQ pins (GPIO 16 and 20) |
| F2 | must-fix | The supervisor faults at its first reading without the percent O2 transmitter and four thermocouples, which are later or on no list |
| F3 | should-fix | Nothing on the Jan 4 list lets the software read its ten 24 V inputs |
| F4 | should-fix | Six USB devices, four ports, no hub; the host-beat Pico and two USB cables are on no list |
| F5 | should-fix | The scan controller's status cable (11.4 mm) does not fit its gland (4.5-9 mm) |
| F6 | should-fix | PR 506's wiring purchases have not reached the base budget or the Jan 4 list, and two row ids collide |
| F7 | should-fix | No RESET button for the scan controller's permit outside its closed box |
| F8 | should-fix | The laser's status and control connections cannot be wired until the unit is unboxed; three inputs have no confirmed pin |
| F9 | should-fix | The beam dump's flow switch has no input in the software |
| F10-F17 | later | Pi boot settings; pull-up margin on GPIO 2 and 3; boot state of GPIO 4 and 6; shunt resistors; Pi accessories; the piston controller's small parts; stale text and double-booked channels; the IN4 label |

## Must-fix

### F1. LASER_EMISSION and LIMIT_OK are on the MCC 128's Reset and IRQ pins

**Place.**
- `control/ftctl/hw/pinode.py` line 9 (the claim) and line 33 (`IN_PINS`), base checkout at `499a3a40` and PR 556 at `6b4855a3` (file last changed in `3c346487`); line 9 and line 44 on PR 510 at `bda5bdc4` (last changed in `7518021e`).
- `control/io-list.csv` line 69 (row P-01) and line 72 (row P-04), base checkout.
- `wiring/out/wire-list.csv` lines 144 and 148 (wires 623-1 and 625-1 to GPIO 16 and GPIO 20) and lines 161 and 163 (10 kohm pull-ups PU-3 and PU-5), PR 506 at `2837a3a2`.

**What goes wrong.** The files say "the HATs use GPIO 8-11, 12, 13 and 26 (MCC electrical specs), which the pin map below avoids". The MCC 128 also uses GPIO 16 as its Reset line and GPIO 20 as its IRQ line. The pin map puts the LASER_EMISSION input on GPIO 16 and the LIMIT_OK input on GPIO 20, each with an opto collector and a pull-up to 3.3 V.

I expect two effects:
- The pull-up holds the MCC 128 in reset whenever the laser is not emitting, so the node cannot read the trace O2, percent O2 or room O2 loops.
- LIMIT_OK reads wrong, because the HAT drives the same wire.

The supervisor would stop on "signal lost" and the machine would not run. It fails to the safe side.

**How I know.**
- *Maker's data sheet:* Measurement Computing, "MCC 128 electrical specifications", <https://mccdaq.github.io/daqhats/_static/esmcc128.pdf>, page 3: "Raspberry Pi GPIO pins used: GPIO 8, 9, 10, 11 (SPI interface); ID_SD, ID_SC (ID EEPROM); GPIO 12, 13, 26 (Board address); GPIO 16, 20 (Reset, IRQ)". The MCC 134's sheet (`esmcc134.pdf`, page 5) lists only the first three groups.
- *Maker's library:* <https://github.com/mccdaq/daqhats>, `lib/mcc128.c` at `5a2fa3e0`, lines 108-109 (`RESET_GPIO 16`, `IRQ_GPIO 20`); lines 2686-2695 drive GPIO 16 high to reset the board.
- *Measured on the files:* the pin map and the wires.
- *Suspected:* the effect. The clash is certain; what the board does with GPIO 16 held high was not tested, and MCC does not publish the HAT's circuit.

**Smallest fix.** Move the two inputs to GPIO 5 and GPIO 6, which belong to options that are not being bought (the door sign and the loop blower). That changes two numbers in `IN_PINS`, io-list row P-04, wires 623 and 625 with their pull-ups, and the sentence on line 9. Do it before PR 506's input board is built, then try it on the bench with the HAT on.

**Rating: must-fix**, because the analog readings the supervisor cannot do without share a pin with a field signal. The fix is small if made now.

### F2. The supervisor faults at its first reading without sensors that are later or on no list

**Place.**
- `control/ftctl/supervisor.py`, PR 510 at `bda5bdc4`:
  - lines 349-354: a missing `o2_pct` raises O2_HIGH;
  - lines 355-357: a missing `window`, `beam_tube`, `box_air` or `stage` raises TC_OPEN;
  - both are called from `poll` at line 229;
  - line 728: the purge waits on `o2_pct`;
  - line 1646: the vent waits up to 3 h for `o2_pct` to reach 19.5 %, else O2_TIMEOUT.
  - The same checks are on the base checkout (lines 289-297) and PR 556 (lines 291-299).
- `control/ftctl/config.py` lines 595-605, PR 510: `now_set()`, "FT-1 as bought under the $35,000 hardware cap", switches off the camera, the recorder, the loop, the room sensor, the monitor inputs and the UPS. It has no switch for the percent O2 transmitter or the thermocouples.
- `bom-full/bom-full.csv`, base: line 494 (B0493, the percent O2 transmitter, phase later); lines 493, 445, 492 and 449 (the window and beam-tube patches, their plugs, the box-air probe and its union, all phase later).
- `budget-35k/decisions.csv` line 16 defers the transmitter and says "the lid opens after a timed air purge".
- `control/io-list.csv` line 70 (row P-02): the fourth thermocouple, "stage body", has a channel and no part on any list.

**What goes wrong.** With the parts as they will be bought, the MCC 128's channel 1 and all four MCC 134 channels have nothing on them. The supervisor treats each as a lost signal and stops before it does anything. There is no timed vent in the code, so the plan the budget wrote down for opening the lid does not exist either. WINDOW_HOT, STRAY_BEAM and BOX_AIR_HOT have no sensor on a "now" list; the bimetal switches in the hard-wired chain (B0439, Jan 4 line 250) remain as the backstop.

**How I know.** *Run:* `check_now_set_sensors.py` runs PR 510's simulator as `Config().now_set()` for two layers.

| Case | Result |
|---|---|
| Every sensor present | build completes |
| `o2_pct` absent | fault O2_HIGH, "o2_pct signal lost (4-20 mA loop below 3.6 mA)", at 0 s |
| Four thermocouples absent | fault TC_OPEN, "thermocouple 'window' open", at 0 s |

*Measured on the files:* the phases.

**Smallest fix.** One of two:
- (a) Add two switches to the configuration (percent O2 fitted, monitor thermocouples fitted), turn both off in `now_set()`, skip those checks when off, and write the timed vent that `decisions.csv` describes.
- (b) Buy the sensors now. The transmitter is about $570 at list, the three thermocouples and their fittings are small, and the "stage" one needs a part chosen or its channel dropped. This goes over the cap.

**Rating: must-fix**, because no build can start as the code and the lists stand. It is software work or a purchase decision, not a redesign.

## Should-fix

### F3. Nothing on the Jan 4 list lets the software read its ten 24 V inputs

**Place.**
- `control/io-list.csv` line 72 (row P-04), base: "Opto input board (16-ch, 24 V -> 3.3 V, PC817 class)", "part to choose", feeding ten Pi pins.
- `bom-full/bom-full.csv` line 370 (B0369): "eletechsup 24DIA16_R 16-channel NPN opto input board, RS485 Modbus RTU". `budget-35k/bought.csv` line 17 (row C3): bought on December 18. Jan 4 line 13 keeps it as a conditional reorder, and Jan 4 line 210 plans to wire the dump's flow switch "to a spare input of C3's 16-input board".
- `control/ftctl/hw/pinode.py` `IN_PINS` (all branches): the inputs are read as Pi pins.
- PR 506 `wiring/README.md` lines 146-160 and `wiring/out/bom-rows.csv` line 29 (W28): "The board was the error"; a BYU-built board of three LTV-847 optocouplers replaces it. PR 506's `budget-35k/adds.csv` line 45 (A63) replaces B0369 with it. W28 is not on the base lists or the Jan 4 list.
- PR 510 `pinode.py` line 49 (`MODBUS_DI`) reads a different RS-485 module (Waveshare, 8 inputs, address 3) for the monitor inputs. That module is on the later list (`control/bom-rows-490.csv` line 7, R490-06).

**What goes wrong.** SAFETY_OK, LASER_PS_ACTIVE, LASER_READY, LIMIT_OK, ROOM_O2_OK, WATER_OK, LID_CLOSED and K1_ON have no path into the Pi with what is bought and what is on the Jan 4 list.
- The board that was bought speaks Modbus, and no code on any branch reads it. A search of `control/` and `wiring/` on the base checkout and PRs 506, 510 and 556 for its name finds only two CAD layout files.
- The list also calls it an NPN board, while the machine's signals switch +24 V. Whether it can take them was not checked.
- With every input reading "off", the supervisor stops on ROOM_O2_LOW at its first reading.

**How I know.** *Measured on the files.* The NPN point is *suspected* (the maker's sheet was not read).

**Smallest fix.** Put PR 506's W28 parts on the Jan 4 list (about $35, PR 506's estimate) with the pin change of F1, and take the reference to "C3's 16-input board" off Jan 4 line 210. The bought board can serve later as the monitor-input module if someone writes its driver.

**Rating: should-fix** (a few parts and a day's soldering if ordered now; about a week if found at wiring).

### F4. Six USB devices, four ports, no hub; the host-beat Pico and two cables are on no list

**Place.** `pi-ports.md` sections 2 and 3 give the table. The sources:
- PR 556 `control/xy2-100/host-beat/README.md` lines 99-108: "one more Pico and a USB lead ... this is the sixth USB serial device on a Pi with four ports, so a hub as well", "Put both Picos on the same hub".
- PR 556 `control/xy2-100/bom.csv` line 2 (X01): three Pico 2 H boards on a "bench" route. Not in `budget-35k/` and not on the Jan 4 list.
- PR 506 `wiring/out/wire-list.csv` line 184: wire 851-1 to the scan controller's IN4 starts at "(USB GPIO adapter, issue 549)" and is marked "open"; there is no return wire.
- PR 510 `control/ftctl/config.py` line 533 and PR 556 `control/ftctl/hw/xy2.py` lines 863 and 933: the Teensy and the scan controller both default to `/dev/ttyACM0`. PR 510 `config.py` line 225: the laser defaults to `COM3`.
- PR 506 `wiring/out/wire-list.csv` line 177 and `wiring/README.md` line 265: the Pi is fed from the HDR-60-5 through a pigtail.

**What goes wrong.** In January the Pi has to take six devices on four ports: the scan controller, the host-beat Pico, the laser's serial adapter, the heaters' RS-485 adapter, the Zaber stage and the piston's Teensy.
- No hub is on any list I searched (base, PRs 500, 506, 510, 556).
- The host-beat Pico is not on a purchase list, nor is its USB lead, nor the Teensy's micro-USB lead, nor the pair of wires from the Pico to J4.
- Without the beat the scan controller never sets its permit, so the laser cannot be gated (`control/ftctl/scanctl.py` line 147, PR 556).
- A Pi 5 fed from a supply that does not negotiate limits all its USB ports together to 600 mA. That is enough for the six small devices and not enough once the later recorder (PicoScope and SSD) is added.

**How I know.**
- *Measured on the files:* searches for "hub", for the Pico and for the cables across the Jan 4 list, `bom-full.csv`, `adds.csv`, `parts.csv` and the four branch lists.
- *Maker's documentation* for the current: Raspberry Pi, <https://www.raspberrypi.com/documentation/computers/raspberry-pi.html>, "Typical power requirements": "When connected to any other compatible power supply, Raspberry Pi 5 restricts downstream USB devices to 600 mA of power", and 1.6 A with a 5 A supply; `usb_max_current_enable=1` lifts it. No file here names that setting.
- The devices' own currents are my estimate.

**Smallest fix.**
- Add to the Jan 4 list: a mains-powered USB hub (seven ports), one Pico 2 H with a USB lead, a micro-USB lead for the Teensy, and 2 m of twisted pair for the beat.
- In PR 506, give wire 851 its source (the Pico's GP15) and a return to J4 pin 5.
- Name every serial device by `/dev/serial/by-id` in the configuration.

**Rating: should-fix** (well under $100, but the first laser-and-scanner checks cannot start without them).

### F5. The scan controller's status cable does not fit its gland

**Place.** PR 506 `wiring/out/field-cables.csv` line 27: cable `scan_status` is the 12-core shielded cable, 11.4 mm outside diameter. `control/scan-controller/enclosure/out/enclosure_bom.csv` line 4 (base checkout and PR 653): the box's two brass EMC glands, for LASER and STATUS IN, clamp 4.5-9 mm.

**What goes wrong.** The cable cannot pass the gland that is meant to bond its shield. PR 506 also leaves that shield unconnected at the box end (`wiring/out/core-maps.csv` line 130), while the enclosure ends it in the gland.

**How I know.** *Measured on the files.* Both figures are makers' figures as the two files quote them; I did not re-read the makers' sheets. The enclosure's own notes ask for this check (`enclosure/README.md` lines 289-290).

**Smallest fix.** Use a thinner shielded cable for this run (five conductors are needed, plus one for the beat's return), and decide at which end the shield lands.

**Rating: should-fix** (a few days and a few dollars if found at assembly; nothing if chosen now).

### F6. PR 506's wiring purchases have not reached the base budget or the Jan 4 list

**Place.**
- PR 506 `wiring/out/bom-rows.csv` (39 rows, 31 marked "now").
- PR 506 `budget-35k/adds.csv` lines 22-48 (rows A40 to A66, file last changed in `a500af62`).
- Base `budget-35k/adds.csv` lines 30-31 (rows A40 and A41, file last changed in `c1cb8fcd`).
- `shop/out/jan4.csv`.

**What goes wrong.**
- On the base checkout A40 is a flow switch and A41 is a set of fittings. On PR 506 A40 is the 18-core control cable and A41 the 12-core shielded cable. The same ids name different parts, and PR 506's 27 added rows are not in the base budget.
- Of PR 506's 31 "now" rows, 7 are on the Jan 4 list under the same part number and 24 are not (about $1,000 at PR 506's prices).
- The 24 include the Pi input board (W28), the cables to the station and the valves (W01, W03), and the X4 terminal blocks that the scan controller's wires land on (W06).
- The status cable (W02) is listed, but not in the length needed: the Jan 4 list has 20 ft of it for the scan head's supply only (line 25).
- The door switch count differs: two on the Jan 4 list (line 249), three on PR 506 (W21).

**How I know.** *Measured on the files* (a part-number match, PR 506's rows against the Jan 4 list). Some of the 24 have a base-list equivalent under another part number (DIN rail, terminal blocks). I did not reconcile them row by row, so the true gap is smaller than 24 rows.

**Smallest fix.** Renumber PR 506's budget rows, then decide row by row which list wins, before the order is placed.

**Rating: should-fix** (the wiring cannot be built from the Jan 4 order as it stands; a second order costs about a week).

### F7. No RESET button for the scan controller's permit outside its box

**Place.**
- PR 556 `control/ftctl/scanctl.py` line 228: the program asks the operator to "press PERMIT RESET at the station (on the bench: SW2 on the scan controller board)".
- PR 653 `control/scan-controller/study-rev-a1/ROUNDS.md` line 325: "RESET can't be pressed with the lid on ... open. The button belongs at the operator station". Line 133 says it needs an optocoupler or relay between it and J9.
- The board's header J9 (`study-rev-a1/round6/design.py` line 502) has nothing assigned in the enclosure's list, the Jan 4 list or PR 506's wiring. The only RESET button on the lists is the safety relay's (Jan 4 line 251).

**What goes wrong.** The permit has to be set by a press each time the program starts, and the only button is inside the closed box. Details are in `board-connections.md`, question 10.

**How I know.** *Measured on the files.* The board study already lists it as open; it is repeated here because no parts list or wiring page has picked it up.

**Smallest fix.** A button at the station, an isolating relay or optocoupler in the box, a lead, and a place for them in PR 506 and on the Jan 4 list.

**Rating: should-fix.**

### F8. The laser's status and control connections cannot be wired yet

**Place.**
- `control/io-list.csv`, base, lines 11-13 (rows L-10 to L-12): LASER_READY, LASER_PS_ACTIVE and LASER_EMISSION are pins 19, 23 and 24 of a 24-pin connector. Lines 5-6 (rows L-04, L-05) mark the gate and the analog input "EOS connector to measure".
- `cad/vendor/laser-optics/lo_parts.py` line 177 (from the seller's photos): the unit has M12 INTERLOCK and RESET, a BNC MODULATION INPUT, a DE-9 and a DA-15.
- Jan 4 line 263 (the J3 lead: "DA-15 male + hood, BNC cable", no cable named), line 221 (M12 plugs) and line 205 (the USB-RS232 set) are held out of the first approval until the laser is unboxed (`shop/out/jan4-doc.md` line 5).
- PR 653 `study-rev-a1/ROUNDS.md` line 153: "Measure the laser's modulation input before J3 is plugged in".

**What goes wrong.** Three Pi inputs have no confirmed pin on the laser that was bought, and two fault checks need them (LASER_FAULT and BACK_REFLECTION use LASER_READY and LASER_PS_ACTIVE). PR 506's `laser_status` cable is drawn for the generic connector. The scan controller's gate is a 12 V signal; if the unit's input is a 5 V or 50 ohm input, plugging J3 in unmeasured could damage one or the other.

**How I know.** *Measured on the files.* The files already say the connectors wait on the unboxing. No receiving note for the laser is in the repository (`budget-35k/received/` holds one photo, of the lens's box).

**Smallest fix.** On unboxing, record the rear panel and the DA-15's pin-out in the io-list, then redraw the `laser_status` cable and name the J3 lead. Keep J3 unplugged until the gate input is measured.

**Rating: should-fix.** It would be a must-fix if J3 were connected before the measurement; the files say not to.

### F9. The beam dump's flow switch has no input in the software

**Place.**
- Jan 4 line 210 (L11, B0332): the switch is moved to the dump's tap-water line, "wired to a spare input of C3's 16-input board that ftctl's S2 mode requires".
- `control/ftctl/hw/interfaces.py` `INPUTS` (all branches) has no name for it.
- PR 506 `wiring/out/wire-list.csv` lines 187-192: "no GPIO is left".

**What goes wrong.** The switch is bought and has nowhere to go: the 16-input board is not read by any code (F3), no input name exists for it, and the header is full. The dump would run at up to 400 W with nothing proving its water flow, which is what the note on line 210 set out to prevent.

**How I know.** *Measured on the files.*

**Smallest fix.** Wire the dump's switch in series with the WATER_OK string (the laser loop's switch A40 and the chiller's alarm contact), so that COOLING_FAULT covers it with no new input.

**Rating: should-fix** (it protects the beam dump and what is behind it).

## Later

**F10. The Pi's boot settings are written nowhere as a list.** Three are needed:
- `dtoverlay=spi0-1cs`: K1_ON is on GPIO 7, the second SPI chip select. This one is named in `pinode.py` and `control/README.md` line 470.
- The serial port left off: SAFETY_OK and LASER_PS_ACTIVE are on GPIO 14 and 15, the header's TXD and RXD. No file says so.
- `usb_max_current_enable=1` (F4).

*Measured on the files* (searched for `enable_uart`, `raspi-config`, `config.txt`, `dtparam`). Fix: a ten-line setup note for the Pi beside `pinode.py`. See `pi-ports.md` 5.2 and 5.3.

**F11. The pull-up margin on GPIO 2 and 3 is 1.3, not "far more".** PR 506 `wiring/README.md` lines 157-160. Raspberry Pi's documentation gives fixed 1.8 kohm pull-ups on these two pins, so the opto must sink 1.8 mA against the 2.4 mA PR 506 computes at the minimum transfer ratio. These are WATER_OK and LID_CLOSED. Fix: a lower input resistor on those two channels, and the bench check PR 506 already lists. See `pi-ports.md` 5.5.

**F12. GPIO 4 (LEDS) and GPIO 6 (BLOWER) are in the group the Pi pulls up at reset.** The outputs go through MOS modules whose floating-input behavior is unknown (`parts.csv` row C3 says to "fit pull-downs or check the outputs at the Pi's boot"). No pull-downs are on any list. Neither output has a load today. *Suspected*: the Pi 5's default pulls were not confirmed from a Raspberry Pi document. Fix: measure at first power-up, and do not reuse these two pins for a valve or a heater. The io-list row P-03 and `pinode.py` line 29 still name a ULN2803A.

**F13. The three 250 ohm, 0.1 % shunt resistors for the 4-20 mA loops are on no list.** PR 506 `wiring/out/wire-list.csv` lines 167-170 name them; `pinode.py` depends on them for o2_ppm, o2_pct and room_o2_pct. *Measured on the files.* Fix: three resistors on the Jan 4 list (four with a spare).

**F14. Pi accessories on no list.**
- The USB-C power pigtail (PR 506 `wire-list.csv` line 177 names it without a part).
- A clock battery; without one, and without a network time server, log dates are wrong after each power-off.
- Any cooling.
- Whatever the operator types on (a laptop on the network, or a keyboard and screen).

The Cat 6 cable on Jan 4 line 182 is still described as "the PC to the Pi node". See `pi-ports.md` section 6.

**F15. The piston controller's small parts are on PR 510's list only.** `control/bom-rows-490.csv` lines 2-4 (R490-01 to R490-03: a 74AHCT125 buffer, four resistors, a perfboard; phase "now") are not in `budget-35k/adds.csv` or on the Jan 4 list, though the Teensy and the driver are (Jan 4 lines 244 and 384). A few dollars; department stock may cover them.

**F16. Stale or conflicting text between branches** (the full table is `pi-ports.md` section 7):
- "the PC" in the io-list and PR 506's README, where the Pi now does the job;
- "27 W USB-C supply" against the HDR-60-5;
- K4 with two NO contacts against a relay with one changeover;
- the UPS signal path: PR 500 wires the UPS's relay to "Pi input module IN8" and its USB to a PC; PR 510 reads it over USB on the Pi; both later;
- MCC 128 channel 6 claimed by both PR 517 (box pressure) and PR 562 (module ID);
- two rows with id M-01 in PR 562's io-list.

**F17. Terminal X4:30 (the scan controller's IN4) needs a "3.3-5 V only" label.** It sits between 24 V terminals (PR 506 `wiring/out/terminals.csv` lines 104-109), and IN4 has a 470 ohm resistor with no LED (PR 653 `study-rev-a1/round6/design.py` lines 405-422); 24 V there would overheat it. The December 23 check on the base checkout already asks for the label (`control/scan-controller/review/2026-12-23/machine-fit/REPORT.md` lines 17-24). It is repeated here because PR 506 has not taken it up.

## Checked and found fine

- **Header pins.** GPIO 0 and 1 (HAT ID) and the SPI and address pins (GPIO 8-13, 26) carry nothing but the HATs. The two HATs have different addresses. MCC 128 channels 6 and 7 are free on the base checkout, PR 510 and PR 556.
- **Inputs fail to the safe side.** Every Pi input is active low with a pull-up, so a pulled ribbon or a dead input board reads "not OK".
- **Outputs at boot.** ARGON, ARGON_LOW, VENT, TRACE_SAMPLE, VIBRATOR, HEAT_EN and BEACON are on pins that are pulled down at reset, if the Pi 5 follows the earlier models (to be measured).
- **Faults whose sensors are not bought but whose checks are switched off under the cap:** DOOR_SIGN_DARK, GAS_FLOW_LOST, DEW_POINT, SPREAD_CHECK and POWER_LOST. The simulator completes a two-layer build as `now_set()` with every other sensor present.
- **Parts the software needs that are bought or on the Jan 4 list:** the Pi, both HATs, the output modules and relays, the SOLO controllers and their RS-485 adapter (bought), the Zaber stage and its USB cable (bought), the trace analyzer (bought), the room O2 monitor, the safety relay, the contactors, the valves, the lid switch, the stack light, the Teensy and the stepper kit. `signals.csv` has the row and line for each.
- **The Pi's supply** (HDR-60-5, 6.5 A) is ample. The camera cable on the later list is the right kind for a Pi 5.
- **The scan controller board.**
  - The plugs for J1, J3 and J4 on the Jan 4 list match the board's headers in pin count and pitch.
  - J2 and the head are both female, and the cable is male to male with the right five pairs.
  - The USB cable to the Pi is in the enclosure's list (row A31, Jan 4 line 211).
  - PR 506 gives the board terminals X4:27-32, and IN1, IN2 and IN3 are each fed from a 24 V source.
  - PR 506 still draws the RTC4's stop line and the PC link, marked as a later fallback, which does no harm.
- **K4** works with its one changeover contact as PR 506 draws it (wire 230-3).

## Could not check

- **Anything on hardware.** No board, HAT or Pi was powered. In particular: what the MCC 128 does with GPIO 16 held high (F1), the Pi 5's default pulls (F12), and the MOS modules' floating inputs.
- **The laser, the scan head and the trace analyzer as received.** No receiving note exists for them. Whether the used analyzer has alarm relays, on which terminals, and at what set point is the one unknown here that could turn into a should-fix: the scan controller's IN1 depends on that contact (PR 506 `wiring/out/core-maps.csv` lines 102-103: "set the alarm ... on arrival: OPEN").
- **Makers' sheets not read:** the eletechsup input board (NPN or PNP, register map), the safety relay's 100 mA auxiliary output (the io-list's figure), the gland ranges and cable diameters (as quoted in the files), each USB device's current, and whether the Phoenix plugs mate with the board's headers.
- **Whether base-list equivalents cover the 24 PR 506 rows of F6**, row by row.
- **How a real build is started.** The `ftctl` command line on PR 510 (`control/ftctl/__main__.py`) lists simulate, resume, envelope, info, study-dwell, plot, interlock and lasers. I found no command there that runs a build on hardware and did not look further. PR 556 says "No command builds a real machine on this controller yet". So the node's flags and port names for a real run are not written down where I could check them.
- **The four earlier reviews** this audit was told not to open. Some findings here may repeat theirs. `board-connections.md` does quote the December 23 machine-fit check on the base checkout, which is not on that list; F8 and F17 overlap with it and say so.
- **PRs 505 and 508** were not read for this piece, and PRs 500, 517, 562 and 649 only for the rows named.
