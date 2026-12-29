# What is at the other end of each connector

Evidence for the whole-machine review of the scan controller board, rev A. Gathered on 2026-12-25 from FT-1's
design, wiring, safety and purchase documents, not from the board's own description. This file holds facts and
where each one is written. It draws no conclusions.

Nothing was built, powered or measured. Nobody was contacted. No file outside this folder was changed.

**Where the hardware stands, as the documents record it:**

- "Nothing has been bought, wired, powered, or reviewed by an electrician, BYU's Laser Safety Officer or EHS."
  (`FT/control/README.md:6`, written before Dec 18.)
- Bought since then: the laser (in transit, due Dec 28-31), the scan head (due Dec 24), the trace O₂ analyzer
  (due Dec 23) and the heater supply (`FT/budget-35k/bought.csv:2, 3, 5, 11`). No document read says any of
  them has been opened, photographed or measured.
- Not bought: the board itself ("re-order pending", `FT/budget-35k/bought.csv:8`); the head's ±15 V supplies
  ("pending", "no order email through Dec 22", `FT/budget-35k/bought.csv:15`); and everything on the Jan 4 list, which
  includes the 24 V control supply, the safety relay, every switch, the Pi, and the cables and plugs
  (`FT/shop/out/jan4.csv:144, 177, 246-254`).

So every "other end" below is a plan, a listing photo or a sister model's guide. None is a part on the bench.

## How to read this

| Prefix | Means | State |
|---|---|---|
| `SC/` | `desktop-lpbf/fast-track/control/scan-controller/` in this checkout | the board's own files; used only for the board-side pin and net |
| `FT/` | `desktop-lpbf/fast-track/` in this checkout | the base branch: control plan, supervisor, purchases |
| `INST/` | `SC/study-rev-a1/review/installed/` | the installed-in-the-machine reviewer's survey; relied on, not redone |
| `W:` | `desktop-lpbf/fast-track/` on PR 506's branch, at `2837a3a2` | the wiring plan; open, not merged |
| `S:` | the same folder on PR 500's branch, at `7fdcf988` | the safety and power notes; open, not merged |
| `FW:` | the same folder on PR 556's branch, at `efac29e0` | the firmware and host driver; open, not merged |
| `PR510:` | `control/ftctl/` on PR 510's branch, at `bda5bdc4` | the newer supervisor; open, not merged; four files read |

**Kinds:**

- **doc**: a repo document's own statement.
- **ds**: a maker's data-sheet or manual value, as quoted in the repo line cited.
- **ds (sister)**: from IPG's guide for the 24-pin YLR generation. The copy read is for the YLR-200-SM EOS,
  not the lab's unit (`INST/sources/FACTS.md:437`). The control plan says this guide "gives the functions to
  look for, not the pins" (`FT/control/README.md:489-491`).
- **est**: the repo labels it an estimate, a model or a simulation.
- **none**: an assumption nobody has a source for.

**What I relied on.** For the makers' data I used the quotes in `INST/sources/FACTS.md` (sections 13-16) and did
not open the makers' PDFs again. For cable fit and bonds I used `INST/CABLES.md` and
`INST/setup/current_setup.md`. I checked the lines I cite. One of their statements differs from its source (the
valve's suppressor, section 3.2).

**A sibling file.** `SC/study-rev-a1/review/system/evidence/laser_head_public.md` appeared in this folder while I
worked. It reads the makers' public documents. I read only its closing lists (lines 804-861) and did not
reconcile the two files. "No source" in this file means none in the FT-1 documents I read.

Comments are cited by date and time (UTC) on PR 294 or issue 551.

## A. One table per connector

### J1, 24 V in

| board pin | net | other end: part | its terminal or pin | voltage | current | timing | polarity | state when unplugged | state when the other end is unpowered | source | kind |
|---|---|---|---|---|---|---|---|---|---|---|---|
| J1-1 | `+24V_IN` | G1, Mean Well SDR-240-24 (planned, not bought; the heater supply or a lab supply stands in on the bench) | X4:31, fed from X3:34 on the bridged +24 V field group X3:33-38; cable `scan_24v` core 1 | 24 VDC (doc); the board turns on at 12.4 V and off at 11.6 V (ds, in the board spec) | 0.1-0.16 A (est); board fuse F1 1 A; no DC fuse in the cabinet on this feed | supply hold-up 20 ms at full load (ds) | positive; D1 blocks a reversed feed | 5 V rail off. With USB in, the Pico and 3.3 V logic run from USB; head and laser sides dead (doc) | same as unplugged | `W:wiring/out/terminals.csv:62-63, 108`; `W:wiring/out/wire-list.csv:185`; `SC/kicad/design.py:97-103`; `SC/design/spec.md:34`; `S:install/ups.md:131`; `INST/noise/NOISE.md:343-345` | doc |
| J1-2 | `GND` | the cabinet's 0 V | X4:32, fed from X3:30; one twin ferrule with J4-5's core; 0 V is bonded to PE at X2:8 to X1:9 | 0 V | return | - | - | - | - | `W:wiring/out/terminals.csv:59, 109`; `W:wiring/out/wire-list.csv:31, 186` | doc |

### J2, XY2-100 to the scan head (DB-25 female on the board and on the head)

| board pin | net | other end: part | its terminal or pin | voltage | current | timing | polarity | state when unplugged | state when the other end is unpowered | source | kind |
|---|---|---|---|---|---|---|---|---|---|---|---|
| J2-14, J2-1 | `CLK_P`, `CLK_N` | SCANLAB hurrySCAN 25 (built 2003, used; due Dec 24), DIGITAL IN | 14 CLOCK+, 1 CLOCK− | RS-422 from 3.3 V drivers (doc); the head's receiver levels: not found | into the head's termination, "~100-120 Ω" (doc, board spec; no head source) | 2 MHz clock (doc) | driver A on the + pin (doc) | the head gets no clock: its behavior is not found | the head's inputs with its ±15 V off: not found | `INST/sources/FACTS.md:499-502, 511-518`; `SC/kicad/design.py:254-260`; `SC/design/spec.md:189-192` | ds for the pins (current sheet; the head is from 2003); none for the rest |
| J2-15, J2-2 | `SYNC_P`, `SYNC_N` | same | 15 SYNC+, 2 SYNC− | as CLK | as CLK | 20-bit frames (doc) | as CLK | as CLK. Board side: its gate drops 27-38 µs after SYNC stops (est, simulated) | as CLK | as CLK; `SC/README.md:119` | as CLK |
| J2-16, J2-3 | `X_P`, `X_N` | same | 16 CHAN1+, 3 CHAN1− | as CLK | as CLK | 100 kHz position rate per axis (doc) | as CLK | as CLK | as CLK | as CLK | as CLK |
| J2-17, J2-4 | `Y_P`, `Y_N` | same | 17 CHAN2+, 4 CHAN2− | as CLK | as CLK | as X | as CLK | as CLK | as CLK | as CLK | as CLK |
| J2-18, J2-5 | `Z_P`, `Z_N` (driver U37 not fitted) | same | 18 CHAN3+, 5 CHAN3−: "only with the optional z-out, otherwise do not connect" | not driven | - | - | - | - | - | `INST/sources/FACTS.md:500-501`; `SC/kicad/design.py:235-241` | ds, doc |
| J2-19, J2-6 | `ST_P`, `ST_N` (an input to the board) | same; the head drives this pair | 19 STATUS+, 6 STATUS− | RS-422; the board ends it in 120 Ω with 680 Ω bias, 268 mV idle (doc) | - | the status word's bit layout: not found | - | the board reads the line high: a word of all ones (doc) | the same: reads high (doc) | `INST/sources/FACTS.md:499-502, 511-513`; `SC/kicad/design.py:243-249`; `FW:control/xy2-100/PROTOCOL.md:97` | ds, doc; none for the bits |
| J2-7 to 13, J2-20 to 25 | no net | same | "DO NOT CONNECT" | - | - | - | - | - | - | `INST/sources/FACTS.md:501-502`; `SC/kicad/design.py:256-257` | ds, doc |
| J2 shell and board locks | `CHASSIS` | the cable's braid and metal hoods, then the head's connector shell | the sheet "names no shield or housing pin" | - | - | - | - | the braid's bond at the box is lost | whether the head's shell or its supply ground is tied to its housing: not stated. "The head's earth is not decided" | `INST/sources/FACTS.md:505-506`; `SC/kicad/design.py:254`; `INST/CABLES.md:56-59` | ds; none |

### J3, laser gate and power set point

| board pin | net | other end: part | its terminal or pin | voltage | current | timing | polarity | state when unplugged | state when the other end is unpowered | source | kind |
|---|---|---|---|---|---|---|---|---|---|---|---|
| J3-1 | `GATE_OUT` | IPG YLR-400-SM-EOS (built 2015, used; in transit), MODULATION INPUT | a BNC (listing photos); center contact assumed; not mapped | board: 12 V through 100 Ω, 11 V or more at 6 mA (doc). Laser: 5 to 24 VDC (ds, sister) | 6 mA sink (ds, sister) | typical response 20 µs (ds, sister). Highest rate and shortest pulse: not found for this unit | active high (the board spec's statement; no line quoted for this unit) | laser input left open: not stated. (Board plugged in but unpowered: its 10 kΩ pull-down holds the line low, doc) | not stated | `FT/parts.csv:2`; `INST/sources/FACTS.md:444-456`; `SC/design/spec.md:128-131, 172-173`; `SC/kicad/design.py:332-341` | ds (sister); none for this unit |
| J3-2 | `GND_L` | the same input's return | BNC shell assumed. Sister: pin 16 "Modulation −"; the pair is "differential" and "isolated" | 0 V of the board's isolated LASER side | return | - | - | - | - | `INST/sources/FACTS.md:444-447, 466-469` | ds (sister); none for this unit |
| J3-3 | `AOUT` | the same laser, ANALOG CONTROL | a DA-15 (listing photos); pin not mapped. Sister: pin 12 | board: 0-10 V. Laser: 1 to 10 VDC = 10 to 100 % (ds, sister) | 1 mA sink (ds, sister); "about 10 kΩ" is an inference | typical response 20 µs as INST read the guide (ds, sister); 100 µs in the control plan and the I/O list (doc) | positive | below 1 V or open: not stated (ds, sister). The I/O list says "below 1 V the laser holds its 10 % minimum" (doc, no source). Board side: the clamp holds 104 mV or less when ARM drops (est, simulated) | not stated | `INST/sources/FACTS.md:457-463`; `FT/control/io-list.csv:6`; `FT/control/README.md:497`; `SC/README.md:118` | ds (sister); doc; none |
| J3-4 | `GND_L` (the same net as J3-2) | ANALOG CONTROL's common | not mapped. Sister: pin 14 "Isolated Analog Com" | 0 V | return | - | - | - | - | `INST/sources/FACTS.md:457-459, 466-469`; `SC/kicad/design.py:338-341` | ds (sister); none for this unit |

The lead from J3 to the laser is on no wiring table and is not ordered: "ADD after the rear-panel photos confirm
the connectors" (`FT/shop/out/jan4.csv:263`; `INST/CABLES.md:30`).

### J4, status inputs

| board pin | net | other end: part | its terminal or pin | voltage | current | timing | polarity | state when unplugged | state when the other end is unpowered | source | kind |
|---|---|---|---|---|---|---|---|---|---|---|---|
| J4-1 | `FIN1` (IN1, O₂ OK) | Alpha Omega Series 3000 trace analyzer (used; due Dec 23), one alarm relay. Which relay and which contact: open | relay COM gets +24 V from X3:36 (`ao3000` core 5); the contact returns on core 6 to X4:27, then `scan_status` core 1. Alarm 1 is 26 COM, 27 NO, 28 NC (ds) | 24 V when O₂ is OK (doc) | about 4 to 4.4 mA (est). Relay rated 10 A at 30 VDC; minimum load not stated (ds) | the relay's delay and hysteresis: not in the repo. Board: the gate drops 41-201 µs after the input falls (est, simulated) | high = OK | reads "not OK" (doc) | depends on DIP bank SW6. Fail-safe ON: the relay changes state when the analyzer loses power. Factory setting: OFF (ds). Which applies: open | `W:wiring/out/core-maps.csv:102-103, 124`; `W:wiring/out/terminals.csv:65, 104`; `INST/sources/FACTS.md:529-540`; `SC/design/spec.md:103, 201`; `SC/README.md:120` | doc; ds |
| J4-2 | `FIN2` (IN2, TRACE_SAMPLE) | the + side of valve G-04's coil (2-way, normally closed, 24 VDC; not bought), switched by relay KA4 from the Pi's GPIO 23 through MOS module U4 | X3:22 (V4+, from KA4:14), then X4:28 and `scan_status` core 2 | 24 V while the coil is energized (doc) | about 4 to 4.4 mA into the board (est); the coil is about 10 W (doc) | follows the supervisor: on when `o2_pct` is under 1.5 %, off at the vent (code) | high = coil energized | reads as valve shut: permit P1 false | Pi off or KA4 released: 0 V. At the Pi's boot, the MOS module's output with a floating input is not stated (doc) | `W:wiring/out/terminals.csv:51, 105`; `W:wiring/out/wire-list.csv:116-117, 131, 182`; `FT/control/io-list.csv:59`; `FT/shop/out/jan4.csv:293`; `FT/parts.csv:40` | doc |
| J4-3 | `FIN3` (IN3, SAFETY_OK) | Omron G9SE-201 safety relay (A1; not bought), auxiliary output X1 | A1:X1, wire 330-4 to X4:29, then `scan_status` core 3 | 24 V while the safety outputs are closed (ds) | about 4 to 5 mA into the board (est). X1 is a PNP output, 100 mA, shared with K3's coil, the Pi's opto and K5's coil (ds, doc) | "Outputs drop within 15 ms" (ds); X1's own delay is not given. The firmware polls IN3 every 1 ms (doc) | high = chain closed | reads "chain open": the firmware stops the list and refuses ARM (doc). No hardware permit uses IN3 | the same: X1 low | `W:wiring/out/wire-list.csv:83-85, 183`; `FT/control/io-list.csv:34`; `FT/control/README.md:376-380`; `FW:control/xy2-100/PROTOCOL.md:303-305`; `SC/design/spec.md:203` | ds; doc |
| J4-4 | `FIN4` (IN4, host heartbeat) | "(USB GPIO adapter, issue 549)". No part, no order, no program | wire 851-1 to X4:30 (22 AWG, no length given), then `scan_status` core 4 | 3.3 to 5 V logic only (doc). X4:30 is on the 24 V strip, next to X4:31 | about 4.5 mA at 3.3 V, about 8 mA at 5 V (est). At 24 V: 48.5 mA and 1.1 W in a 0.25 W resistor (est) | 20 Hz or more (spec, wiring plan) or "10 Hz or more" (design script). Permit P2 ends about 250 ms after the last edge: 162-333 ms (est, simulated) | toggling; falling edges count | permit P2 false: the latch can't be set, so no gate | the same | `W:wiring/out/wire-list.csv:184`; `W:wiring/out/core-maps.csv:127`; `SC/kicad/design.py:357`; `SC/design/spec.md:104, 204`; `SC/review/2026-12-23/machine-fit/REPORT.md:19-24`; `SC/README.md:120` | doc; none for the source |
| J4-5 | `0V_F` | the cabinet's 0 V | X4:32, one twin ferrule with J1's 0 V core; `scan_status` core 5 | 0 V | return of the four inputs | - | - | all four inputs read false | - | `W:wiring/out/terminals.csv:109`; `W:wiring/out/core-maps.csv:128` | doc |

### J9, the micro-USB, J6 and J7

| board pin | net | other end: part | its terminal or pin | voltage | current | timing | polarity | state when unplugged | state when the other end is unpowered | source | kind |
|---|---|---|---|---|---|---|---|---|---|---|---|
| J9-1, J9-2 | `BTN_RC`, `GND` | "a panel push button on the box". No part chosen, no hole in the box, on no parts list | - | 3.3 V through a 10 kΩ pull-up (doc) | - | debounce 10 kΩ and 100 nF (doc) | closing to `GND` = RESET, momentary | RESET only from SW2, inside the closed box | - | `SC/kicad/design.py:427-433`; `SC/design/spec.md:111-114, 211`; `SC/enclosure/README.md:140-151`; `INST/README.md:22-25` | doc; none for the button |
| Pico 2 micro-USB | VBUS, D+, D−, `GND` | the host: a Pi 5 (planned, not bought), a lab laptop (bench), or a PC (older documents) | a host USB-A port; a 2 m A to micro-B cable on the box's parts list; on no wiring table; no cabinet gland | 5 V | not stated | USB CDC; the firmware stops the list 250 ms after the last valid packet (doc) | - | list stops after 250 ms; the Pico keeps running on the board's 5 V | the same | `SC/design/spec.md:15, 36, 43-44`; `SC/enclosure/README.md:146, 219-222, 274`; `FW:control/xy2-100/PROTOCOL.md:31-33, 94, 314`; `FT/shop/rubber-duck-dec18.md:1685`; `INST/CABLES.md:33`; `INST/noise/NOISE.md:343-345` | doc |
| J6 (not fitted) | W5500 Ethernet header | nothing | - | - | - | - | - | - | - | `SC/kicad/design.py:198-202`; `SC/design/spec.md:208-209`; `SC/enclosure/README.md:151` | doc |
| J7 (not fitted) | `AUX1` (layer marker), `AUX2` (a copy of the final gate through 47 Ω), `GND`, `GND` | the PicoScope, bought "later" | - | 3.3 V logic | - | - | - | - | - | `SC/kicad/design.py:184-187`; `SC/design/spec.md:210`; `FT/budget-35k/decisions.csv:2` | doc |

### Chassis and PE

| board pin | net | other end: part | its terminal or pin | voltage | current | timing | polarity | state when unplugged | state when the other end is unpowered | source | kind |
|---|---|---|---|---|---|---|---|---|---|---|---|
| the box's M5 stud | the box (chassis) | the cabinet's PE | the cabinet's "PE stud" in one file, its "PE bar" in another; 4 mm² green/yellow, 1 m on the box's parts list; in no wire list | PE | - | - | - | the box's other paths to earth are R37 with the 24 V return, and the cable shields (read from the rows below; no document states it) | - | `SC/README.md:135-136, 155`; `SC/enclosure/README.md:148, 269`; `INST/CABLES.md:34` | doc |
| MH3 | `CHASSIS_E`; R37 0 Ω to `GND` | the box, through a metal standoff | - | - | 85 % of the board's return flows in the PE strap (est, model) | - | - | - | - | `SC/kicad/design.py:131, 449-452`; `INST/README.md:97-102` | doc; est |
| MH2 and the DB-25 shell | `CHASSIS`; R23 1 MΩ and C32 4.7 nF to `GND_H` | the box; the XY2-100 cable's braid | - | - | - | - | - | - | - | `SC/kicad/design.py:254, 261-262, 449-452` | doc |
| the hood's glands | the box | the shields of the laser lead and the status cable | wiring plan: every shield lands at the cabinet end only. Box design: both shields end all round in the glands | - | - | - | - | - | - | `W:wiring/README.md:240-241`; `SC/enclosure/README.md:12-14`; `INST/CABLES.md:14-16` | doc (two rules) |
| J3-2, J3-4 | `GND_L` | no chassis tie on rev A | "the laser's cable shield bonds at the gland"; rev A1 adds 4.7 nF and 1 MΩ to chassis | - | - | - | - | - | - | `SC/design/spec.md:217-225` | doc |

## B. Answers to the eight questions

### 1. The laser

**1.1 The unit and its connectors**

- IPG YLR-400-SM-EOS, used, "manufactured Feb 2015" (rating label in the listing photos, read 2026-11-27;
  `FT/parts.csv:2`). *doc.*
- Rear panel, from the same photos: "the process fiber leaves the back through a ribbed bend restrictor, next to
  INTERLOCK, RESET, MODULATION INPUT (BNC), RS-232 (DE-9), ANALOG CONTROL (DA-15), 2 fuses and the C14 inlet"
  (`FT/parts.csv:2`). *doc.*
- INTERLOCK and RESET are "two M12-type receptacles (photos); coding and pin count unknown"
  (`FT/shop/rubber-duck-dec18.md:1678`). *doc.*
- Nobody has this unit's manual or pin-outs. "The 2015 laser's connector, pins and interlock wiring are read
  from its own manual when it arrives." (`W:wiring/README.md:231-232`.) The questions for IPG ask for "the
  pin-outs of ANALOG CONTROL (DA-15), INTERLOCK and RESET (M12) and the RS-232 port (pins, baud)"
  (`FT/shop/out/questions-dec19.md:87-89`). They are drafted, not sent: "Nobody has been contacted." (`FT/shop/out/questions-dec19.md:4`.)
  None of the seven IPG questions (`FT/shop/out/questions-dec19.md:69-91`) asks about the MODULATION INPUT (polarity, impedance, the open
  input) or whether any common is tied to chassis (searched the file).
- Every electrical figure below is from the guide for the 24-pin generation. Its connector is a 24-pin Harting,
  and "DB-25, DA-15 and BNC inputs: **not found in this guide.**" (`INST/sources/FACTS.md:440-443`.)
- A model-specific IPG specification sheet is on a university server under a confidentiality notice. The other
  reviewer did not use it (`INST/sources/FACTS.md:453-456`), and neither did I.
- Bought Dec 18, shipped Dec 21, due Dec 28-31, with a 30-day guarantee from delivery
  (`FT/budget-35k/bought.csv:2`). The first step on arrival is to photograph the rear panel
  (`FT/shop/rubber-duck-dec18.md:1726-1729`).

**1.2 Modulation (gate) input**

| Property | Value | Source | Kind |
|---|---|---|---|
| Connector | BNC | `FT/parts.csv:2` | doc (photos) |
| Level | "5 to 24 VDC" | `INST/sources/FACTS.md:444-446` | ds (sister) |
| Current | "6 mA (sink)" | `INST/sources/FACTS.md:444-446` | ds (sister) |
| Response | "typical response time 20 µs" | `INST/sources/FACTS.md:444-446` | ds (sister) |
| Highest rate, rise and fall, shortest pulse | "**not found in the guide.**" The control plan's table has "≤ 50 kHz" in its guide column | `INST/sources/FACTS.md:451-453`; `FT/control/README.md:496` | none for this unit |
| Polarity | "The IPG's modulation input is active high" (board spec); "LASERON active high" (I/O list) | `SC/design/spec.md:130-131`; `FT/control/io-list.csv:5` | doc; no data-sheet line quoted |
| Isolation | the pair is "differential" and "isolated" | `INST/sources/FACTS.md:447` | ds (sister) |
| Input open or unplugged | not stated anywhere | - | none |
| Input impedance and threshold of the BNC | to measure on arrival: "input impedance, the threshold with a 0-5 V square wave". If it were 50 Ω, the board would drive 80 mA (est) | `FT/control/README.md:496`; `SC/review/2026-12-23/machine-fit/REPORT.md:34-36` | doc; est |
| Needs a mode | "Modulation mode must be enabled". The signal "is not intended to be used for functional safety" | `INST/sources/FACTS.md:448-450` | ds (sister) |
| Two modes on the same pins | in modulation mode the pins switch emission; in gate mode they start and stop internally made pulses | `INST/sources/FACTS.md:481-483` | ds (sister) |

- The supervisor sets the mode with `EEC EMOD DGM DLE ABF`, then sends `EMON` (`FT/control/README.md:125-126`;
  `FT/control/ftctl/hw/ipg.py:68-75`). Between those two steps it reads the status word only for the
  back-reflection bit (`FT/control/ftctl/supervisor.py:548-554`). This is the lead's S3.
- With the board unpowered and the laser on, the gate line sits low through the board's 10 kΩ pull-down: "no
  power, no gate" (`FT/control/custom-control/gate-permit-board.md:24-25`; `SC/kicad/design.py:335`). *doc.*

**1.3 Analog power input**

| Property | Value | Source | Kind |
|---|---|---|---|
| Connector | DA-15, pins not mapped | `FT/parts.csv:2` | doc (photos) |
| Does this unit have one | an arrival check: "whether this unit has an analog input at all, or takes its power only over RS-232" | `FT/control/README.md:497` | doc |
| Range | "1 to 10 VDC = 10 to 100 % setpoint" | `INST/sources/FACTS.md:457-459` | ds (sister) |
| Current | "1 mA (sink)" | `INST/sources/FACTS.md:457-459` | ds (sister) |
| Impedance | about 10 kΩ, an inference: "The guide gives no impedance." | `INST/sources/FACTS.md:460` | est |
| Response | "typical response 20 µs" (the guide, as INST read it); "100 us" (I/O list); "100 µs" (control plan) | `INST/sources/FACTS.md:458`; `FT/control/io-list.csv:6`; `FT/control/README.md:497` | ds (sister); doc |
| Below 1 V | "**not stated.**" IPG "recommends the integrator sets the voltage on this pin to zero volts" when emission, the laser's supply or mains is off | `INST/sources/FACTS.md:461-463` | ds (sister) |
| Below 1 V, other documents | "below 1 V the laser holds its 10 % minimum" | `FT/control/io-list.csv:6` | doc, no source |
| Input open | not stated | - | none |
| Return | "Isolated Analog Com" | `INST/sources/FACTS.md:458-459` | ds (sister) |
| Needs a mode | "needs EEC (external control) over RS-232" | `FT/control/io-list.csv:6` | doc |

**1.4 Emission enable**

- It is commanded in software, over RS-232: `EMON` and `EMOFF` (`FT/control/ftctl/hw/ipg.py:74-75`). `DLE` means
  "emission switched over the link, not by the hardware input" (`FT/control/ftctl/hw/ylr_ac.py:150-151`). *doc
  (code).*
- The hardware emission-enable input is not wired. I/O list row L-15: "not wired", "done over RS-232 instead
  (ABN/ABF, EMON, RERR)" (`FT/control/io-list.csv:16`). The wiring plan leaves it a coiled spare
  (`W:wiring/out/core-maps.csv:28`). On the sister model it is pin 18, "5 to 24 VDC, 6 mA sink, 120 ms", and
  "not a safety function" (`INST/sources/FACTS.md:474-477`). *ds (sister).*
- Emission also needs both interlock loops closed, the remote key (the key switch's third contact:
  `W:wiring/out/core-maps.csv:8-9, 24-25`) and LASER START (the station's START button to the laser's remote
  START: `W:wiring/out/core-maps.csv:12-13, 26-27`). On this unit the START input may be the RESET connector: "24-pin: 10-11;
  EOS: RESET connector?" (`FT/control/io-list.csv:10`). *doc.*
- "Emission = laser supply active AND EMON (software, RS-232) AND LASERON (RTC5 gate)."
  (`FT/control/ftctl/interlock.py:10`.) After `EMON` the log line reads "emission enabled; the RTC5's LASERON
  gates the beam" (`FT/control/ftctl/supervisor.py:562`).
- "Nothing drops the gate when the PC dies: EMON stays latched." (`FT/control/custom-control/README.md:147`.)
- Which key-switch position allows `EMON` over the link is not confirmed: "the 24-pin guide and the mock
  disagree" (`FT/control/ftctl/hw/ylr_ac.py:19-20`).

**1.5 Interlock loops**

- Sister model: "dual channel, pin 1 to pin 4 and pin 2 to pin 3, potential-free contacts only, rated above 1 A
  at 24 VDC. Response under 500 ms (CW)". "Stated as ISO 13849-1 Cat. 3 PL d. Both pairs must open and re-close
  before the supply can restart." (`INST/sources/FACTS.md:470-473`.) *ds (sister).*
- I/O list: "24 VDC from the laser, < 1 A", "< 500 ms (<= 1000 ms with one channel failed)"
  (`FT/control/io-list.csv:3`). *doc, from the guide.*
- What opens them: only the safety relay's two outputs, 13-14 and 23-24 (`W:wiring/out/wire-list.csv:91-94`;
  `W:wiring/out/core-maps.csv:33-36`). The cable's laser end is open: "(pins open on arrival)". Cooling plans
  would add contacts (section 5).
- On this unit INTERLOCK is an M12-type receptacle of unknown pin count. Its mating plug is a Jan 4 line, to add
  "after the rear-panel photos", with "Never jumper the loops" (`FT/shop/out/jan4.csv:221`).
- Whether the guide's rating covers a 2015 EOS unit "stays the open question CTL-OUT-IPG"
  (`S:install/safety-pl.md:169-170`).
- Arrival check: "which INTERLOCK pins pair up (continuity, unpowered); each pair's open-circuit voltage and
  closed-loop current (powered, key off); that the two loops share no conductor; isolation to chassis"
  (`FT/control/README.md:495`).

**1.6 Status outputs and where each goes**

- Sister model: "24 VDC, 100 mA sourcing outputs Error/Ready 19, Power On 22, Power Supply Active 23, Emission
  ON 24 (120 ms)", referenced to pin 20 "System Common" (`INST/sources/FACTS.md:466-468, 478-480`). *ds
  (sister).*
- None of them goes to the scan controller board. The wiring plan sends them to the cabinet
  (`W:wiring/out/core-maps.csv:20-23`; `W:wiring/out/terminals.csv:94-97`;
  `W:wiring/out/wire-list.csv:141-146`):

  | Output | Cabinet terminal | Then |
  |---|---|---|
  | Error/Ready | X4:17 | opto U10.4, Pi GPIO 19 `LASER_READY` |
  | Power supply active | X4:18 | opto U10.2, Pi GPIO 15 `LASER_PS_ACTIVE`; the stack light's amber |
  | Emission ON | X4:19 | opto U10.3, Pi GPIO 16 `LASER_EMISSION`; the stack light's red; the station's EMISSION lamp. "three loads on one 100 mA output: about 25 mA in all (estimate)" (`W:wiring/out/core-maps.csv:22`) |
  | Common | X4:20 | the cabinet's 0 V, from X2:7 (`W:wiring/out/wire-list.csv:39`), which is bonded to PE at X2:8 (`W:wiring/out/wire-list.csv:31`) |

- Those wires carry "the laser's own 24 V, live with the cabinet off" (`W:wiring/out/wire-list.csv:141`).
- Whether this unit has these outputs, and on which connector, is not known. The arrival table says "which
  exist; their voltage" (`FT/control/README.md:499`). The cable's far end is "laser control socket (connector
  and pins open until the 2015 laser arrives)" (`W:wiring/out/field-cables.csv:13`). The panel shows "INTERLOCK,
  MODULATION INPUT and RESET connectors, not the 24-pin and 8-pin connectors of the guide"
  (`FT/control/ftctl/hw/ipg.py:9-10`).
- Use in the supervisor, while armed: `LASER_PS_ACTIVE` low is LASER_FAULT; `LASER_READY` low forces a status
  read (`FT/control/ftctl/supervisor.py:315-316, 321-324`).

**1.7 RS-232**

- A DE-9 on the panel (`FT/parts.csv:2`). The guide's link: "57,600 8N1, 3-wire, CR-terminated ASCII"
  (`FT/control/io-list.csv:8`). *doc, from the guide.* For this unit "its serial port, baud rate and command set
  must be confirmed on arrival" (`FT/control/ftctl/hw/ipg.py:9-11`).
- Sister model: the RS-232 pins are their own isolated group (`INST/sources/FACTS.md:466`). *ds (sister).*
- Adapter, as planned: an FTDI US232R cable and a straight DE-9 extension, "from the PC to the laser's RS-232"
  (`W:wiring/README.md:234-236`; `W:wiring/out/off-cabinet-cables.csv:8`). The Jan 4 list adds a null-modem
  adapter, because the DE-9's gender is unknown (`FT/shop/out/jan4.csv:205`). Not bought.
- The supervisor's port setting is `serial_port: str = "COM3"`, a Windows name
  (`FT/control/ftctl/config.py:225`).
- The panel shows "no Ethernet jack" (`FW:control/xy2-100/README.md:205-206`).

**1.8 What is "confirm on arrival"**

From `FT/control/README.md:493-502, 508-516`, `FT/parts.csv:2` and `FT/control/ftctl/hw/ylr_ac.py:19-23`:

- the pins of INTERLOCK, RESET, ANALOG CONTROL and RS-232, and the DE-9's gender;
- the interlock pairs, their voltage and current, that they share no conductor, and their isolation to chassis;
- the gate's connector, impedance, threshold and response at 1, 10 and 50 kHz;
- whether an analog input exists, its pins, power against voltage, and its step response;
- the serial port, baud rate and command set, and which key position allows `EMON`;
- which status outputs exist and their voltage;
- whether back-reflection protection is fitted (a question for IPG, with the serial number);
- the mains inlet and inrush; water fittings and flow;
- that the unit needs START after a power cycle (`S:install/ups.md:201-203`);
- hours, cooling and the fiber end, "inside the return window" (`FT/parts.csv:2`).

**1.9 Are the gate's and the analog input's commons isolated from chassis**

- Sister model: four isolated groups: RS-232; the analog pins, referenced to pin 14; the modulation pair; and
  the control and status pins, referenced to pin 20. "Whether any common is tied to chassis or PE inside the
  laser: **not stated.**" (`INST/sources/FACTS.md:466-469`.) *ds (sister).*
- For this unit: not stated anywhere (`INST/setup/current_setup.md:268-271`). Whether the BNC's shell is
  isolated from the laser's chassis: no source.
- The board ties the gate's return and the analog return together: J3 pins 2 and 4 are both `GND_L`
  (`SC/kicad/design.py:338-341`). The guide lists them as separate isolated groups.
- The wiring plan ties the status outputs' common to the cabinet's 0 V at X4:20, and so to PE
  (`W:wiring/out/wire-list.csv:31, 39`).
- The guide wants external circuits PELV, and an overall shield ended at the laser's connector housing
  (`INST/sources/FACTS.md:484-489`). *ds (sister).*

### 2. The safety circuit

**2.1 The chain, as drawn in the wiring plan**

From `W:wiring/out/core-maps.csv:2-13, 33-41, 46-49, 58-63` and `W:wiring/out/wire-list.csv:32-34, 75-94, 183`.
The words on X1 are the I/O list's (`FT/control/io-list.csv:34`):

```
Omron G9SE-201 (A1): 24 VDC from X2:2 and X2:6; T33 strapped to +24 V = manual reset

channel 1  T11 > X4:1 > E-stop NC1 > key NO1 > X4:2 > lid switch NC 11-12 > X4:3 >
           box J1: tube switch 1 NC 11-12 > tube switch 2 NC 11-12 > bimetal TS-T1 > bimetal TS-W1 > X4:4 > T12
channel 2  T21 > X4:5 > E-stop NC2 > key NO2 > X4:6 > lid switch NC 21-22 > X4:7 >
           box J1: tube switch 1 NC 21-22 > tube switch 2 NC 21-22 > bimetal TS-T2 > bimetal TS-W2 > X4:8 > T22
reset      T31 > X4:11 > SAFETY RESET button (NO) > X4:12 > T32

safety outputs   13-14 > laser interlock loop 1        23-24 > laser interlock loop 2
                 (cable `interlock`; the laser's end is open until it arrives)

auxiliary X1 (PNP, 100 mA, "not a safety output")
           > K3's coil      (K3's contact is wired only to the RTC4 fallback's /STOP)
           > opto U10.1     > Pi GPIO 14 SAFETY_OK
           > K5's coil      (the lit door sign, an option)
           > X4:29          > the scan controller's J4-3 (IN3), "about 5 mA, estimate"

beside the relay
           E-stop NC3 > relay KA6 (HEAT_EN) > K1's coil: the heater contactor
           key NO3    > the laser's remote-key input
           START button > the laser's remote START
```

**2.2 The parts**

| Part | As planned | Status | Source |
|---|---|---|---|
| Safety relay | Omron G9SE-201, 24 VDC, 3 W; PL e, Category 4 (ds); the sheet gives no PFHd | Jan 4 list, not bought | `FT/control/README.md:371`; `S:install/safety-pl.md:163-164`; `FT/shop/out/jan4.csv:247` |
| E-stop | IDEC XW1E-BV403M-R, 3 NC | Jan 4 list | `FT/shop/out/jan4.csv:254` |
| Lid switch | Omron D4NS-2CF with a D4DS-K1 key; 2 NC direct opening + 1 NO | Jan 4 list | `FT/shop/out/jan4.csv:248-249`; `FT/control/io-list.csv:36` |
| Beam-tube switches | two, one on each half-shell, in series (three switches with the lid's) | Jan 4 list: two D4NS-2CF in all | `W:wiring/out/core-maps.csv:58, 61`; `FT/shop/out/jan4.csv:249` |
| Key | three NO contacts in the I/O list; the Jan 4 part has 1 NO + 1 NC; the wiring plan's part has 3 NO | Jan 4 list | `FT/control/io-list.csv:38`; `FT/shop/out/jan4.csv:252`; `W:wiring/out/bom-rows.csv:17` |
| Temperature switches | four Sensata-Airpax 67L075 bimetals, NC, 75 °C: two on the beam tube, two on the window ring | Jan 4 list | `FT/control/io-list.csv:39`; `FT/shop/out/jan4.csv:250` |
| SAFETY RESET | IDEC HW1B-M1F10-S, blue, 1 NO | Jan 4 list | `FT/shop/out/jan4.csv:251` |
| LASER START | IDEC HW1B-M1F10-W, white, 1 NO | in PR 506's parts rows only | `W:wiring/out/bom-rows.csv:9` |

**2.3 Outputs, reset and restart**

- Safety outputs 13-14 and 23-24: relay contacts, "30 VDC 5 A resistive, DC-13 24 V 1.5 A, min 24 V 4 mA" (ds;
  `FT/control/io-list.csv:32`). They switch the laser's two loops and nothing else.
- X1: "24 V, 100 mA; follows the safety outputs"; "not a safety output; its load (opto, K3 and K5 coils) stays
  well under 100 mA: check the coils' currents on the parts bought" (`FT/control/io-list.csv:34`). K3's coil is
  9 mA at 24 V (ds; `FT/cad/ft_electrical.py:1034`). The Pi's opto input is about 4.9 mA (est;
  `W:control/io-list.csv:72`). The board's IN3 adds "about 5 mA, estimate" (`W:wiring/out/wire-list.csv:183`).
- Reset: manual, by the SAFETY RESET button, "T32 OFF -> ON -> OFF, >= 250 ms" (ds; `FT/control/io-list.csv:31`).
  The relay may start "2 s after power-up" or later (ds; `FT/control/io-list.csv:28`). "A mismatch between the channels
  latches until both open" (ds; `FT/control/README.md:379-380`).
- Restart of emission takes a person: the key, SAFETY RESET and LASER START
  (`FT/control/custom-control/README.md:171-172`). After a mains cut "Nothing hazardous restarts by itself"
  (`S:install/ups.md:19-20`).
- The E-stop "does not cut mains, so the PC, the Pi, the O₂ monitors and the argon keep running"
  (`FT/control/README.md:448`). It opens the chain and, by NC3, the heater contactor. It does not cut the
  board's 24 V or the head's ±15 V.

**2.4 Response times**

| Step | Time | Source | Kind |
|---|---|---|---|
| Safety relay, input open to outputs open | 15 ms or less | `FT/control/ftctl/interlock.py:12-13`; `FT/control/README.md:379` | ds (Omron instruction sheet) |
| Laser, loop open to diode power off | under 500 ms; up to 1,000 ms with one loop failed | `S:install/safety-pl.md:80`; `FT/control/io-list.csv:3` | ds (sister) |
| The safety path in all | "up to 515 ms"; "up to 1,015 ms" with one loop failed | `S:install/safety-pl.md:280-281` | doc |
| X1 relative to the safety outputs | not given | - | none |
| Firmware on IN3 | next 1 ms poll; analog at 0 within about 50 µs | `FW:control/xy2-100/PROTOCOL.md:303-305` | doc |
| Numbers written for the Laser Safety Officer | "laser gate (12 µs) and wiring, 1 ms"; "safety relay into the laser's interlock loop, 20 ms"; "a slow path, 100 ms" | `FT/day0/lso-numbers.md:23-25` | est ("Estimates for the request", `FT/day0/lso-numbers.md:3`) |

**2.5 The performance-level calculation's assumptions (PR 500, not merged)**

- Result: "**As drawn, the lid, beam-tube and E-stop functions reach PL c, not PL d. The key reaches PL b.**
  All four are under their PLr." (`S:install/safety-pl.md:19-20`.)
- Why: the lid and the tube's two halves "are open together on every build", which gives diagnostic coverage
  "none" for the series string (`S:install/safety-pl.md:21-26`). The key "has no direct-opening contacts in the chain" (`S:install/safety-pl.md:27-29`).
- The fixes are not funded: "None of this is in the now list." (`S:install/safety-pl.md:65`.)
- Logic: the G9SE-201 at PL e, Category 4; no PFHd in its sheet (`S:install/safety-pl.md:163-164`).
- Output: the laser's loops at Category 3, PL d, from the generic guide; "whether the rating covers it stays the
  open question CTL-OUT-IPG" (`S:install/safety-pl.md:165-172`).
- Common-cause score, one line: "the 24 V control supply is fused (Q3) and PELV; contacts run far below rating
  (24 V, 5 mA)" (`S:install/safety-pl.md:235`). Q3 is the breaker on the supply's mains side (`W:wiring/make_wiring.py:63`). The wire
  list has no fuse on the 24 V control bus; its only DC fuse is on the heater bus
  (`W:wiring/out/wire-list.csv:100-101`).
- The channels need separate cables to score: "required here" (`S:install/safety-pl.md:313`).
- Open items, among others: the required level may be e; the lid's opening time against 515 ms is "not measured";
  validation is "not done" (`S:install/safety-pl.md:303-304, 314, 316`).
- The base branch's control plan still says "No Performance Level calculation" (`FT/control/README.md:656-657`).

**2.6 Every place that leans on the board, its gate, its watchdogs, its permits or firmware to protect people**

*Places that use a scan-path stop as margin for people:*

1. `S:install/safety-pl.md:88-89`: "**The /STOP path.** The X1 output drops K3, which pulls the RTC's /STOP low
   and stops the scan list in hardware. In practice that stops emission well before the 500 ms. It is not
   certified, so it is not counted."
2. `S:install/safety-pl.md:283-287`: "With no guard lock, the beam has to stop before anyone can look through the
   gap." Then: "**Is the margin enough?** Ask the LSO whether the K3 path's millisecond stop counts as the
   practical margin."
3. `FT/control/README.md:394-395`: "The same X1 edge drops K3, so the RTC's list stops and the gate closes as the
   sign goes dark (the laser's diode supply follows within 500 ms). If X1 fails low, the sign is dark and the
   list is stopped together."
4. `FT/control/README.md:152`: the fault table's hardware column for INTERLOCK_OPEN: "the G9SE opens both laser
   loops; K3 pulls the RTC5's /STOP low".
5. `FT/control/io-list.csv:40` (row S-13, group SAFETY): "chain open -> /STOP low -> list stopped without
   software". Row S-16 (`FT/control/io-list.csv:43`): "X1 also drops K3, so a dark sign and a stopped list go together."
6. `FT/control/custom-pcbs/README.md:541` lists "K3 (the scan controller's /STOP from the chain)" among the
   chain's parts.
7. `FT/day0/lso-numbers.md:23-24`: the stop times prepared for the Laser Safety Officer are 1 ms through the gate
   and 20 ms through the safety relay.
8. `FT/control/custom-control/firmware-requirements.md:51` (FW-10's bench test): "Open the lid with the beam in
   the dump: the list stops and the gate drops before the chain removes the laser's supply".

On this board's path, K3 stops nothing. The wiring plan says of X4:27-32: "With the RTC4 fallback, K3 and the
k3_stop cable serve instead and these stay unwired." (`W:wiring/make_wiring.py:242-243`.) K3's contact goes only
to the RTC4 (`W:wiring/out/wire-list.csv:89-90`), and no RTC4 was bought (`FT/budget-35k/decisions.csv:43`). What
takes K3's place is IN3, which is "firmware only" (`SC/design/spec.md:203`): the firmware reads it "At the next
1 ms poll" (`FW:control/xy2-100/PROTOCOL.md:304`). FW-10 says so: "On the RTC4 the same signal reaches /STOP
through K3", "so the two paths match" (`FT/control/custom-control/firmware-requirements.md:51`). No document restates items 1 to 7 for the
firmware path. That last sentence is my reading of the documents side by side, not a quote.

*Places where the gate is the only thing holding the beam off once emission is enabled:*

9. `FT/control/ftctl/interlock.py:10`: "Emission = laser supply active AND EMON (software, RS-232) AND LASERON
   (RTC5 gate)."
10. `FT/control/ftctl/supervisor.py:562`: "emission enabled; the RTC5's LASERON gates the beam".
11. `FT/day0/safety-equipment.md:75`: the interlock timing test is run with emission off, "Not `ftctl`'s `arm()`,
    which sends EMON and leaves only the RTC5's LASERON gating the beam."
12. `FT/control/custom-control/README.md:147`: "Nothing drops the gate when the PC dies: EMON stays latched."
    And: "On the XY2-100 path the firmware's watchdogs *are* the scan path's protection, so their bench proof
    (A6) comes before first light".

*Fire in the box, which rests on the O₂ permit:*

13. `FT/control/custom-control/README.md:44`: a bug can "lase into a box that isn't inert: the O₂ gate is
    software only, a fire path with AlSi10Mg powder".
14. `FT/control/custom-control/README.md:149`: "**A fire inside the box is possible** (AlSi10Mg powder in air).
    The O₂ gate is software only". And: "No hardware permit." "None is wired".
15. `FT/control/custom-control/README.md:161`: "Lasing gated on chamber O₂ by the machine | Software O₂ gate | Add
    the hardware permit (A7)".
16. `FT/control/custom-control/README.md:243`: the top score is for an addition that "removes a path to fire or
    injury that today rests on software alone, or is the only protection on its path". The gate-permit section
    (A12) scores "3 / 5" and the firmware's list checks (A13) "n/a / 5" (`FT/control/custom-control/README.md:268-269`).
17. `FT/control/custom-control/README.md:262` (A7): "until wired, the operator reads the analyzer before LASER
    START (written procedure)".
18. `FT/control/custom-control/gate-permit-board.md:81-82`: "P1 is fire protection, so it belongs on the `now`
    list."
19. `FT/control/README.md:159`: the fault table's hardware column for O2_HIGH is "-".

*A procedure that leans on short gates:*

20. `FT/shop/rubber-duck-dec18.md:1269` cites PR 505's alignment draft: dump routines "in gates of 50 ms or less
    (06d §2 rule 13)". The draft itself is in no local checkout, so I did not read it.

PR 500's install notes do not mention the scan controller, its permits or its firmware anywhere, apart from
budget lines (searched).

**2.7 Places that say it must not be relied on**

- `SC/design/spec.md:98-99`: "**It is not a safety function for people:** nothing from the G9SE chain or the
  interlocks passes through it, and it doesn't count in PR 500's performance-level calculation."
- `SC/README.md:101-102`: "Neither it nor the RP2350 ever sits in the safety chain (the G9SE and the
  interlocks)."
- `SC/kicad/design.py:347`: "four read-only 24 V status inputs (never in the safety chain)".
- `FT/control/custom-control/gate-permit-board.md:27-30`: "**What it is not:** a safety function for people. The
  G9SE chain, which opens the laser's own interlock loops, stays the only thing between a person and the beam."
  And: "Don't route anything from the chain through it, and don't count it in PR 500's performance-level
  calculation."
- `FT/control/custom-control/firmware-requirements.md:31-32`: "None of this is a personnel safety function.
  People are protected by the G9SE chain, which opens the laser's own interlock loops whatever the controller
  does." FW-10 (`FT/control/custom-control/firmware-requirements.md:51`): "It is redundant with the chain, not a substitute for it."
- `FT/control/custom-control/README.md:171-174`: "**People's safety never runs through code.**" And: "no software
  output may close, bypass or reset the chain".
- `FT/control/custom-pcbs/README.md:25`: "**Nothing in the safety chain goes on a custom board.**" Row 12
  (`FT/control/custom-pcbs/README.md:71`): "**not the safety chain**"; "It protects the laser, the optics and the bed from software, not people".
- `FW:control/xy2-100/README.md:208-209`: "the controller only *reads* SAFETY_OK through an optocoupler and never
  sits in the chain". And `FW:control/xy2-100/README.md:293-294`: "No software, PLC or Pico sits in it."
- `S:install/safety-pl.md:289-290`: "the uncertified K3 path can't count toward the stopping time".
- `FT/control/README.md:42-44` and `FT/day0/safety-equipment.md:50-52`: emission only through the hardware chain;
  "software can only request emission"; "`ftctl` has no service, bypass or override mode."
- IPG's guide: the modulation signal "is not intended to be used for functional safety"; the emission-enable
  input is "not a safety function" (`INST/sources/FACTS.md:448-450, 474-477`). *ds (sister).*
- Omron: X1 is "not a safety output" (`FT/control/io-list.csv:34`).

### 3. J4's inputs

**3.1 IN1, O₂ OK**

- **Device.** The Alpha Omega Series 3000 trace analyzer, used, due Dec 23 (`FT/budget-35k/bought.csv:5`). "it
  samples the CB75's 1/8 NPT tap through 1/4 in. PTFE and G-04" (`FT/parts.csv:80`). Its supply is 18-32 VDC:
  terminal 29 (+) from X3:36 and terminal 30 (−) to X3:41 (`W:wiring/out/core-maps.csv:98-99`).
- **Terminal and contact.** Open. Core 5 puts +24 V on "alarm relay COM"; core 6 returns from "alarm relay
  contact, closed while O2 is OK", with the note "set the alarm (fail-safe, NO or NC) from the analyzer's manual
  on arrival: OPEN" (`W:wiring/out/core-maps.csv:102-103`). "The analyzer's alarm setting stays open until it
  arrives" (`W:wiring/README.md:255`).
- **Relays (ds).** Four: three O₂ alarms and one instrument status alarm, all "SPDT (Form C), rated 10 A at
  30 VDC and 115/230 VAC". Alarm 1 is terminals 26 common, 27 NO, 28 NC; alarm 2 is 23, 24, 25; alarm 3 is 20,
  21, 22; status is 17, 18, 19 (`INST/sources/FACTS.md:529-530, 537-538`).
- **Fail-safe (ds).** Set per relay on DIP bank SW6, switches 1 to 4. "the factory setting is OFF (not
  fail-safe)". In fail-safe mode a relay "also changes state on loss of AC power". "With switch 8 ON (the
  default) the analyzer ignores the switches and uses its stored configuration." With fail-safe ON, an alarm
  closes NC to COM; with it OFF, an alarm closes NO to COM (`INST/sources/FACTS.md:531-536`). What a used unit
  has stored: no source.
- **Minimum load.** "**not stated** in the data sheet or the manual" (`INST/sources/FACTS.md:540`). The input
  draws about 4 mA (est; `SC/design/spec.md:201`) or 4.4 mA (est;
  `SC/review/2026-12-23/machine-fit/REPORT.md:65`). The other reviewer's note on a 10 A relay at this load:
  `INST/CABLES.md:95-98`.
- **Voltage when true.** +24 V, from the same terminal that feeds the analyzer (X3:36, a twin ferrule;
  `W:wiring/out/core-maps.csv:98, 102`).
- **Route.** Analyzer terminals, `ao3000` cable cores 5 and 6, X3:36 and X4:27, `scan_status` core 1, J4-1. Both
  cables' shields land at the cabinet only (`W:wiring/out/core-maps.csv:106, 130`).
- **Unplugged or unpowered.** See the table. The other reviewer's line: "**The analyzer's relay must be set
  fail-safe**"; otherwise, it says, a dead analyzer reads as O₂ OK (`INST/CABLES.md:99-101`).
- **Set point.** Nobody has set one, and no document says who will. The permit's design says the analyzer "reads
  under the 1,500 ppm trip" (`FT/control/custom-control/gate-permit-board.md:15`), and addition A7 says
  "(fail-safe, at the 1,500 ppm trip)" (`FT/control/custom-control/README.md:262`). The supervisor's values are
  `o2_start_ppm: float = 1000.0` and `o2_trip_ppm: float = 1500.0`, the second marked "(estimate: start threshold
  x 1.5)" (`FT/control/ftctl/config.py:29-30`). The alarm's hysteresis, delay and latching, and how it is
  programmed: not in the repo.
- **How fast the analyzer answers.** `analyzer_t90_s: float = 30.0`, "(estimate; not in the Series 3000 sheet)"
  (`FT/control/ftctl/config.py:35`).
- **The settle time is in software only.** The supervisor counts the purge as done "only once the cell has
  sampled this long", 90 s, because "a cell left sealed in argon after the last vent reads low until the box's
  gas reaches it" (`FT/control/ftctl/config.py:38-40`). Permit P1 has no delay: it is true whenever IN1 and IN2
  are both true (`SC/design/spec.md:103`).
- **The analyzer's status relay** (instrument fault) is not wired: the cable uses cores 1 to 6 only
  (`W:wiring/out/core-maps.csv:98-104`).
- **No bench test** of this contact is in the wiring plan's test list (searched `W:wiring/BENCH-TESTS.md`; it
  tests the room monitor's relay only).

**3.2 IN2, TRACE_SAMPLE**

- **Source.** X3:22, "V4+", the switched + side of valve G-04's coil (`W:wiring/out/terminals.csv:51`; wire
  524-2, `W:wiring/out/wire-list.csv:182`). It senses "G-04's coil voltage" (`W:wiring/out/core-maps.csv:125`),
  not the valve's position or the sample flow.
- **The valve.** A 2-way, normally closed, 24 VDC solenoid valve, about 10 W (`FT/control/io-list.csv:59`); GC
  Valves S301YH16V8BD7 on the Jan 4 list (`FT/shop/out/jan4.csv:293`). Not bought.
- **What switches it.** Pi GPIO 23, MOS module U4, relay KA4's coil, KA4:14, X3:22
  (`W:wiring/out/wire-list.csv:116-117, 131`). On the MOS modules: "The data sheet doesn't say what a floating
  input does, so fit pull-downs or check the outputs at the Pi's boot" (`FT/parts.csv:40`).
- **Suppressor.** None is written for G-04 (`W:wiring/out/core-maps.csv:82-84`). The wiring plan's one
  flyback note, "a flyback diode or an LED-suppressor plug at the valve (estimate", is on valve G-01's plug
  (`W:wiring/out/core-maps.csv:71`; `W:wiring/out/tables.md:264`). `INST/CABLES.md:92-94` reads it as applying to
  G-04; the core map does not show one there.
- **When the supervisor switches it** (`FT/control/ftctl/supervisor.py`):
  - off at `connect()` (`FT/control/ftctl/supervisor.py:453-457`);
  - on in the purge, when `o2_pct` is under `trace_open_below_pct`, 1.5 % (`FT/control/ftctl/supervisor.py:468-472`;
    `FT/control/ftctl/config.py:37`);
  - off at the vent (`FT/control/ftctl/supervisor.py:883-886`);
  - `safe_stop()` does not switch it off (`FT/control/ftctl/supervisor.py:899-933`), and the Pi node's own watchdog does not either: it drops
    only `HEAT_EN`, `VIBRATOR`, `LEDS` and `BLOWER` (`FT/control/ftctl/hw/pinode.py:118-123`).
- **The valve opens only on a sensor the budget has deferred.** `o2_pct` is the percent-range transmitter on the
  exhaust, MCC 128 channel 1 (`FT/control/ftctl/hw/pinode.py:37`; `FT/control/ftctl/config.py:41`). The budget's decision:
  "Exhaust percent-O2 transmitter (G6)", "later", "no percent-range O2 reading on the exhaust; the lid opens
  after a timed air purge" (`FT/budget-35k/decisions.csv:16`). The wiring plan agrees: "The exhaust OX-6 (G-06)
  and its 4-core cable are `later`, with G6." (`W:wiring/README.md:256`.) With no transmitter the channel reads
  "NaN below 3.6 mA (open loop or a failed transmitter)" (`FT/control/ftctl/hw/pinode.py:48-51`), and the supervisor then raises
  O2_HIGH, "signal lost" (`FT/control/ftctl/supervisor.py:288-294`). PR 510's supervisor does the same (`PR510:supervisor.py:349-354,
  728-731`). No other code path sets TRACE_SAMPLE on (searched both versions). So as coded and as budgeted, IN2
  never goes true. That is two facts side by side; no document states it.

**3.3 IN3, SAFETY_OK**

- **Source.** The safety relay's X1: "PNP", "24 V, 100 mA; follows the safety outputs", "not a safety output"
  (`FT/control/io-list.csv:34`). The board's design script calls it an "auxiliary contact"
  (`SC/kicad/design.py:356`); it is a transistor output.
- **Current limit.** 100 mA for all of X1's loads (ds). The loads are listed in section 2.3.
- **Route.** A1:X1, wire 330-4, X4:29, `scan_status` core 3, J4-3 (`W:wiring/out/wire-list.csv:183`).
- **Use.** Firmware only: it stops the list, forces the gate off, latches fault INTERLOCK and refuses ARM
  (`FW:control/xy2-100/PROTOCOL.md:303-305`). No hardware permit reads it (`SC/design/spec.md:203`).
- **The same X1** reaches the Pi as `SAFETY_OK`. The supervisor raises INTERLOCK_OPEN while armed and its safe
  stop sends `scan.stop` and `EMOFF` (`FT/control/ftctl/supervisor.py:311-314, 903`).

**3.4 IN4, the host heartbeat**

- **Source.** None exists. Wire 851-1 starts at "(USB GPIO adapter, issue 549)", with the note "the adapter is
  issue 549's choice: open" (`W:wiring/out/wire-list.csv:184`; `W:wiring/README.md:289`).
- **Part.** None on any list: not in `FT/parts.csv`, `FT/shop/out/jan4.csv` or `W:wiring/out/bom-rows.csv`
  (searched). The machine-fit review says the same: "the heartbeat adapter isn't on any order"
  (`SC/review/2026-12-23/machine-fit/REPORT.md:23`).
- **Software.** None toggles a pin. The host driver's heartbeat thread sends STATUS packets over USB
  (`FW:control/ftctl/hw/xy2.py:940-946`). The protocol note says P2 "is a separate wire from a USB GPIO adapter"
  (`FW:control/xy2-100/PROTOCOL.md:55-57`).
- **No free Pi pin.** "GPIO 6, the last free pin" (`FT/control/ftctl/hw/pinode.py:32`). "the Pi's GPIO pins are
  all assigned once the loop is fitted, and GPIO 2 and 3 (I²C) are inputs, so it needs a USB GPIO adapter"
  (`FT/control/custom-control/gate-permit-board.md:16`).
- **Rate.** "10 Hz or more" (`SC/kicad/design.py:357`) against "**20 Hz or more**" (`SC/design/spec.md:104`).
  "At 10 Hz, one missed beat can drop P2 at the short corner (simulated)." (`SC/README.md:517`.)
- **Level.** 3.3 to 5 V only, on a terminal strip that is otherwise 24 V (`INST/CABLES.md:21-22, 87-91`).
- **Its ground** is "on 0V_F" (`SC/design/spec.md:204`), which is X4:32, the cabinet's 0 V.
- **At power-up.** A host line already stuck on when the board powers up makes P2 read true for about 250 ms
  (`SC/design/spec.md:107-110`).
- **On the bench.** A second Pico running `pico/host_beat.py`, or "A signal generator at 0/3.3 V, 20 Hz" (issue
  551, comment of 2026-12-25 06:29; `SC/bring-up/CHECKLIST.md:8-11`). That program is on PR 649's branch, which
  I did not read.
- This is the lead's S1 (`SC/study-rev-a1/review/system/README.md`).

### 4. The 24 V supply

- **Model and rating.** G1, a Mean Well SDR-240-24, "24 V 10 A" (`W:wiring/make_wiring.py:65`). Data: 24 V,
  10 A, "peak 360 W for 3 s", ripple 50 mVp-p, a DC-OK relay contact (ds; `INST/sources/FACTS.md:575-581`).
- **Status.** Not bought: it is a Jan 4 line (`FT/shop/out/jan4.csv:177`). "the SDR-240-24 is deferred; the
  bought HRP-600-24 or a lab supply stands in on the bench" (`FT/shop/rubber-duck-dec18.md:1683`).
- **Hold-up.** 20 ms at 115 VAC and full load (ds; `S:install/ups.md:131`). At the real load: not computed. The
  UPS "waits for a later budget", and "A power cut ends the build in progress." (`S:install/ups.md:12-18`.)
- **What else is on the supply.** The control budget's row: the safety relay, two SOLO controllers, the CN708,
  K1 to K4, the trace analyzer, two OX-6 O₂ monitors, four valves, lamps, the fan, LEDs, the vibrator, and
  the opto and relay boards: 70 W typical, 140 W max (est; `FT/control/power-budget.csv:6`). The board is not in
  that row. A later note adds "the scan board's 0.1-0.15 A (estimate)" (`FT/shop/rubber-duck-dec18.md:1616`).
- **What else is on the board's branch.** X2:3 feeds the field group by one 18 AWG wire (wire 200-5). X3:33-38
  are bridged: the fan, the room O₂ monitor, the exhaust O₂ monitor, the trace analyzer's supply and its alarm
  COM, the room monitor's alarm COM and the water flow switch. The board's +24 V is the second wire on X3:34
  (`W:wiring/out/terminals.csv:62-67`; `W:wiring/out/wire-list.csv:37, 185`).
- **Branch protection.** On the mains side, Q3, a C6 breaker shared with the Pi's 5 V supply
  (`W:wiring/make_wiring.py:63`). On the DC side, none in the wire list. The supply can give "150 % (15 A, 360 W)
  for 3 s" (ds; `FT/shop/rubber-duck-dec18.md:1616`). The board's own F1 is 1 A (`SC/kicad/design.py:100-101`).
- **Wire gauge.** G1 to X2:1: 14 AWG, "(sized for its 10 A)". X2:3 to X3:33: 18 AWG. X3:34 to X4:31: 18 AWG
  (`W:wiring/out/wire-list.csv:29, 37, 185`). X4:31 to J1: cable `scan_24v`, 5 × 20 AWG, 8.1 mm across, two
  cores used, about 1.4 m needed and cut from 2 m (est; `W:wiring/out/field-cables.csv:28`).
- **What switches it off.** Q3, Q1 or the cabinet's plug. There is no DC switch, and the E-stop does not cut it
  (`FT/control/README.md:448`). The planned first power-up order is "close Q4, Q3 and Q2 one at a time"
  (`S:install/power.md:251`), so the board's 24 V comes up before the head's ±15 V.
- **0 V.** "0 V bonded to PE at one point", X2:8 to X1:9 (`W:wiring/out/wire-list.csv:31`). The board's R37 is a
  second bond (`SC/review/2026-12-23/machine-fit/REPORT.md:25-30`).
- **The board's draw.** 2.11 W typical, 2.92 W max, 3.76 W with the Ethernet module (est;
  `SC/design/spec.md:315-316`).

### 5. The scan head

- **The unit.** A SCANLAB hurrySCAN 25, used; its check sheet reads "test passed 24.10.03". The seller: "'We did
  not test this scanner separately'"; "no cables or manual" (`FT/parts.csv:13`). Due Dec 24
  (`FT/budget-35k/bought.csv:3`).
- **Protocol.** Not confirmed: "XY2-100 is likely for a 2003 head, confirm on arrival" (`FT/parts.csv:13`). The
  questions for SCANLAB are drafted, not sent (`FT/shop/out/questions-dec19.md:149-158`).
- **±15 V supplies.** G2 and G3, two Mean Well HDR-150-15 in series; the midpoint X2:11 is the head's 0 V
  (`W:wiring/out/terminals.csv:22-27`; `W:wiring/out/wire-list.csv:173-176`). They sit on rail A in the cabinet
  (`FT/shop/rubber-duck-dec18.md:1614`). Each gives 15 V, 8.55 A at 115 VAC (ds; `INST/sources/FACTS.md:582`).
  The head wants "±(15 +1.5) V DC, max. 3 A (max. 6 A for hurrySCAN 20-30)" (ds, quoted at
  `FT/shop/rubber-duck-dec18.md:1614`). Status: "pending", "no order email through Dec 22"
  (`FT/budget-35k/bought.csv:15`).
- **What switches them.** Q2 only, a C6 breaker for both (`W:wiring/make_wiring.py:62`), behind Q1. No DC
  switch, no contactor, no rail fuses in the wire list. The I/O list asks to "fuse each rail; switch both rails
  together" (`FT/control/io-list.csv:24`). A reverse diode across each output is a Jan 4 line
  (`FT/shop/out/jan4.csv:24`).
- **Does the E-stop cut them.** No (`FT/control/README.md:448`). Not on the UPS either
  (`S:install/ups.md:91`).
- **The midpoint's earth.** "The ±15 V midpoint's earth bond isn't stated: decide it in PR 506 before the head's
  cable is made." (`FT/shop/rubber-duck-dec18.md:1634-1635`.) The firmware note assumes "one star point at the
  ±15 V supply's 0 V" (`FW:control/xy2-100/README.md:281`).
- **Power cable.** To the head's POWER IN, a DE-9 male: −15 V on 1, 2, 6; GND on 3, 7, 8; +15 V on 4, 5, 9 (ds,
  current sheet; `INST/sources/FACTS.md:503-504`). "check the POWER IN pins against SCANLAB's sheet by continuity
  first" (`FT/control/README.md:524-525`). The cable is 3 × 1.5 mm² shielded as drawn
  (`W:wiring/out/field-cables.csv:8`) and 12 × 20 AWG shielded on the Jan 4 list (`FT/shop/out/jan4.csv:25`).
- **XY2-100 cable.** "Belden 8105 class", 5 pairs 24 AWG, foil and braid, 10 ft, vendor not chosen
  (`FT/shop/out/jan4.csv:26`). DB-25 male solder cups at both ends, in metal hoods (`FT/shop/out/jan4.csv:27, 208`). A
  molded, untwisted DB-25 cable is the bench stand-in (`FT/shop/out/jan4.csv:12`). It is on no wiring table
  (`INST/CABLES.md:29`). "**The braid is required**" (`SC/README.md:125`). Where the braid lands at the head is
  not decided (`INST/CABLES.md:56-59`).
- **Cooling water.** "Typical water requirements 5 l/min at Δp < 0.1 bar" and "p < 4 bar" (ds, quoted at
  `FT/shop/rubber-duck-dec18.md:830`). The note calls 5 L/min "typical", "not a minimum". "Neither sheet gives a minimum
  flow, a water temperature or a laser power above which water is needed." (`FT/shop/rubber-duck-dec18.md:833-839`.) "The head needs about
  1 L/min, not 5." (est, model; `FT/shop/rubber-duck-dec18.md:840`.) The head has "two WATER and one AIR push-in fitting"
  (`FT/parts.csv:13`).
- **Flow switch.** The I/O list adds one in the head's return, to Pi GPIO 2 `WATER_OK`, marked "addition
  (estimate)" (`FT/control/io-list.csv:26`). The supervisor raises COOLING_FAULT, "scan head cooling water flow
  lost", while armed (`FT/control/ftctl/supervisor.py:317-318`). The latest cooling layout takes it away: "Head's
  branch: 1/4 in. needle valve and a spinner flow indicator", and "L11's switch moves to the dump's tap line"
  (`FT/shop/rubber-duck-dec18.md:1014`; `FT/shop/out/jan4.csv:210`). The loop's one flow switch goes "in the
  laser's line after the head's tee" (`FT/shop/rubber-duck-dec18.md:1008`). The chiller is not bought.
- **Mirror air.** "clean dry air, 20 L/min at dp < 2 bar" (ds, brochure for the family;
  `FT/control/io-list.csv:27`).
- **With no commands, or no power.** Not found. "Cable type, maximum length, shield termination, ±15 V current
  and ripple for the hurrySCAN 25, supply sequencing, the status word's bit layout, operating temperature and
  humidity: **not found.**" (`INST/sources/FACTS.md:511-513`.) Where the mirrors go, and whether the head
  reports it, has no source. The four drafted questions for SCANLAB ask about the pin-out, the current draw,
  running dry and the mirror geometry, not about this (`FT/shop/out/questions-dec19.md:151-158`).
- **What the board sees.** The status line reads high "with the head unplugged or unpowered"
  (`FW:control/xy2-100/PROTOCOL.md:97`). The host driver treats a mask of 0 as "head OK", and 0 is the default
  (`FW:control/ftctl/hw/xy2.py:732, 1258-1260`). This is the lead's S2. The supervisor asks for the head's
  `power` and `temp` bits every 0.2 s while scanning (`FT/control/ftctl/supervisor.py:328-332`).

### 6. The host

**Which computer runs `ftctl`: three answers.**

| Answer | Where | Lines |
|---|---|---|
| A Windows PC runs `ftctl`; the Pi 5 is an I/O node on an Ethernet link | the base supervisor, the I/O list, PR 500, PR 506, PR 510 | `FT/control/ftctl/hw/pinode.py:1-5`; `FT/control/io-list.csv:69`; `S:install/ups.md:84`; `W:wiring/out/field-cables.csv:9`; `PR510:hw/pinode.py:14` |
| The Pi 5 runs `ftctl` and talks to the board over USB | the firmware branch, the budget's decision, the board spec, the box's parts list ("Pi to the Pico 2") | `FW:control/xy2-100/README.md:117, 210`; `FT/budget-35k/decisions.csv:30`; `SC/design/spec.md:43-44`; `SC/enclosure/out/enclosure_bom.csv:17` |
| A lab laptop, for the bench | the Dec 18 check, the bring-up program | `FT/shop/rubber-duck-dec18.md:1685`; issue 551, comment of 2026-12-25 06:29 |

- The budget's decision: "none now; the scan controller board (issues 549, 551) drives the head from the Pi" and
  "no Windows PC on hand" (`FT/budget-35k/decisions.csv:30`).
- No code read moves the supervisor onto the Pi. The I/O node still serves "the supervisor on the PC as JSON
  lines over TCP" (`FT/control/ftctl/hw/pinode.py:1-2`), and the laser's port is still `COM3`
  (`FT/control/ftctl/config.py:225`).
- The Pi itself: a Pi 5 with 4 GB, a Jan 4 line, not bought (`FT/shop/out/jan4.csv:144`). It stands on a DIN
  plate on rail B and "takes its 5 V from an HDR-60-5 on rail A" (`FT/parts.csv:39`), through a USB-C pigtail
  (`W:wiring/out/wire-list.csv:177-178`). That supply's hold-up is 12 ms (ds; `S:install/ups.md:132`).

**How it reaches the board.**

- A USB A to micro-B cable, 2 m, with a slim overmold, on the box's parts list (`SC/enclosure/README.md:146,
  274`). The model's route is about 1.1 m (`INST/setup/current_setup.md:208`).
- It is on no wiring table and has no cabinet gland (`INST/CABLES.md:19-20, 33`). The box's note suggests the
  cabinet's bottom "eth" gland (`SC/enclosure/README.md:221-222`).
- A hub: "Not stated anywhere read: a VFD, an Ethernet switch, a USB hub" (`INST/setup/current_setup.md:96`). The
  firmware note's failure table names "hub reset by EMI" and "ferrites on USB"
  (`FW:control/xy2-100/README.md:276, 280`).
- Other USB devices planned on the Pi: the SOLO controllers' RS-485 adapter (`W:wiring/out/wire-list.csv:71`);
  the Zaber stage's and the PicoScope's cables, "assumed to go to the Pi instead"
  (`SC/enclosure/README.md:219-221`); the laser's serial adapter, if the Pi is the host; and the heartbeat
  adapter. No document counts them against the Pi's ports. The model allows "1.6 A to USB"
  (`FT/cad/ft_electrical.py:1046`).
- Port name: `/dev/ttyACM0` by default (`FW:control/ftctl/hw/xy2.py:730`). PR 510 gives the same default to its
  piston controller's Teensy (`PR510:config.py:533`).

**How it reaches the laser.** A USB to RS-232 adapter and a DE-9 extension, drawn "from the PC"
(`W:wiring/README.md:234-236`). See section 1.7.

**When it crashes or reboots.**

| What acts | When | What it does | Source |
|---|---|---|---|
| Firmware host watchdog | 250 ms with no valid packet (doc) | stops the list, fault HOST_TIMEOUT | `FW:control/xy2-100/PROTOCOL.md:94, 314` |
| Permit P2 (hardware) | about 250 ms after IN4's last edge: 162-333 ms (est, simulated) | drops the gate and latches until RESET | `SC/README.md:120` |
| The laser | never, by itself | "EMON stays latched" | `FT/control/custom-control/README.md:147` |
| Pi I/O node watchdog | 5 s with no request (doc) | drops `HEAT_EN`, `VIBRATOR`, `LEDS`, `BLOWER`; leaves the valves, TRACE_SAMPLE included | `FT/control/ftctl/hw/pinode.py:88, 118-123` |
| Supervisor, if it is the Pi that went quiet | 2 s (doc) | IO_LINK_LOST | `FT/control/README.md:170` |
| Laser driver | only on a clean exit | `close()` sends `EMOFF` | `FT/control/ftctl/hw/ipg.py:91-96` |

- After a latch drop, "a person must press RESET" (`SC/design/spec.md:114`), "on the board"
  (`FW:control/xy2-100/PROTOCOL.md:308`).
- "The USB device has no reset interface." (`FW:control/xy2-100/PROTOCOL.md:33`.)
- The bench proof of a dead host (A6: "kill the Pi's process, unplug the link and stall the stream") is listed
  "before first light" (`FT/control/custom-control/README.md:257`). It has not been run.

### 7. J9 RESET, J6, J7, PE and chassis

- **J9.** A two-pin header "to a panel push button on the box, in parallel with SW2"
  (`SC/kicad/design.py:431-433`). The permit's design says "A front-panel button resets it"
  (`FT/control/custom-control/gate-permit-board.md:20`), and the board's README says the latch holds "until the
  panel RESET" (`SC/README.md:101`). The box's opening table has no hole for a button
  (`SC/enclosure/README.md:140-151`), and no button is on the box's parts list
  (`SC/enclosure/out/enclosure_bom.csv:2-18`), the Jan 4 list or `FT/parts.csv` (searched). "The closed box has no RESET button, so the gate can never be enabled with the lid on."
  (`INST/README.md:22-23`.) The header's pins are in the board's parts list (`SC/README.md:201`).
- **Three different buttons.** The board's RESET (SW2 or J9) sets the permit latch. SAFETY RESET on the station
  resets the safety relay. LASER START starts the laser's supply. No document wires one to another.
- **J6.** Not fitted. Its knockout "is a placeholder" (`SC/enclosure/README.md:291`).
- **J7.** Not fitted; "for the PicoScope later" (`SC/design/spec.md:210`). The PicoScope is deferred
  (`FT/budget-35k/decisions.csv:2`). The wiring plan still draws the scope's gate copy and layer marker from the
  RTC4's breakout box (`W:wiring/out/off-cabinet-cables.csv:4-5`).
- **PE strap.** 4 mm² green/yellow from the box's M5 stud "to the cabinet's PE bar"
  (`SC/enclosure/README.md:148`), or to "the cabinet's PE stud" (`SC/README.md:155`). One meter is on the box's
  parts list (`SC/enclosure/README.md:269`). It is in no wire list and has no gland (`INST/CABLES.md:34`).
- **Where shields land.** The wiring plan: "Every shield lands at the cabinet end only, on the shield bar",
  "At the far end it is cut back and not connected" (`W:wiring/README.md:240-241`). The status cable's shield is
  drawn that way (`W:wiring/out/core-maps.csv:130`). The box: "the LASER and STATUS IN cable shields end 360
  degrees in brass EMC glands on the hood" (`SC/enclosure/README.md:12-14`). The laser's guide wants the shield
  on its connector housing (ds, sister; `INST/sources/FACTS.md:484-487`).
- **The status cable and its gland.** The cable is 11.4 mm across with an M20 gland at the cabinet
  (`W:wiring/out/field-cables.csv:27`). The hood's glands take 4.5 to 9 mm (`SC/enclosure/README.md:290`;
  `INST/CABLES.md:17-18`).
- **Board to chassis.** `GND` to the box through R37, 0 Ω, at MH3; `GND_H` through 1 MΩ and 4.7 nF at MH2;
  `GND_L` has no tie on rev A (`SC/kicad/design.py:131, 261-262, 449-452`; `SC/design/spec.md:217-225`).
- **The frame and the head's housing.** A PE bond for the frame, the process box or the head's housing is "**not
  stated for FT-1**" (`INST/setup/current_setup.md:262`).

### 8. Decided since Dec 18

| Date | What | Which answer it changes | Source |
|---|---|---|---|
| Dec 18 | The laser, the head, the analyzer and the heater supply were bought. "RTC4 (L5b): not bought. It stays the fallback only if the scan controller board misses its bench gate." No PC either | 6 (no PC on hand); 2 (K3's /STOP has nothing to stop); 5 ("Only A30 can drive the head: no RTC4 or PC was bought.") | PR 294, comment of 2026-12-19 00:19; `FT/budget-35k/decisions.csv:30, 43`; `FT/shop/rubber-duck-dec18.md:1695` |
| Dec 18-19 | The cooling loop was redrawn (loop R): one flow switch on the laser's line, a spinner on the head's branch | 5 (no flow switch on the head's branch) | `FT/shop/rubber-duck-dec18.md:873-879, 1008, 1014`; `FT/shop/out/jan4.csv:210` |
| Dec 19 | The Dec 18 check ended with the second request waiting on the laser's labels; "Nobody was contacted" | 1 (pin-outs still unknown) | PR 294, comment of 2026-12-19 02:04 |
| in the current decisions file | The exhaust percent-O₂ transmitter (G6) is "later" | 3 (the sample valve's only trigger is deferred) | `FT/budget-35k/decisions.csv:16` |
| Dec 21 | The board's order was "cancelled and refunded Dec 21" for a fix. It is "re-order pending": "about 7-10 working days after the new order", against a bench gate of Jan 12 | all (no board on hand) | PR 294, comment of 2026-12-22 21:18; `FT/budget-35k/bought.csv:8` |
| Dec 22 | The head's ±15 V supplies: "L6 is still pending." | 5 | PR 294, comment of 2026-12-22 21:19; `FT/budget-35k/bought.csv:15` |
| Dec 22 | Laser Safety Officer: "nothing new since Dec 16, when he asked about an emission light and signs, written low-power alignment procedures with training, and lockout". Facilities: no work order number yet. EHS: "nothing yet" | 2 (nothing from him since Dec 16; PR 500's stop-time question for him is a to-do, with no record that it was asked) | PR 294, comment of 2026-12-22 21:18; `FT/shop/rubber-duck-dec18.md:1260`; `S:install/safety-pl.md:287` |
| Dec 23 | The machine-fit review: IN4 is 3.3 to 5 V only; R37 is a second 0 V to PE bond; measure the laser's BNC and DA-15 first | 3, 4, 7 | issue 551, comment of 2026-12-23 01:52; `SC/review/2026-12-23/machine-fit/REPORT.md:19-36` |
| Dec 25 | A bring-up program run from a laptop, with a second Pico as the host beat (PR 649) | 3, 6 (bench only) | issue 551, comment of 2026-12-25 06:29 |
| Dec 25 | This review was restarted; the lead posted S1 to S3 | - | issue 551, comments of 2026-12-25 09:13 |

Still not decided anywhere I read: the heartbeat adapter; the J9 button; the analyzer's relay, contact and set
point; the head's earth and the ±15 V midpoint's bond; which computer is the host; every pin on the laser.

## C. Documents disagree

1. **Which computer is the host.** A PC, the Pi or a laptop (section 6).
2. **Heartbeat rate.** "10 Hz or more" (`SC/kicad/design.py:357`;
   `FT/control/custom-control/gate-permit-board.md:16`) against "20 Hz or more" (`SC/design/spec.md:104`;
   `W:wiring/out/wire-list.csv:184`).
3. **IN4's level.** 3.3 to 5 V logic (`SC/design/spec.md:204`) on the 24 V terminal strip
   (`W:wiring/out/terminals.csv:107-108`).
4. **The gate's drive.** 12 V (`SC/design/spec.md:128, 173`) against "a 5 V CMOS inverter on the laser side"
   (`FW:control/xy2-100/README.md:207`).
5. **The analog input's response.** 100 µs (`FT/control/io-list.csv:6`; `FT/control/README.md:497`) against 20 µs
   (`INST/sources/FACTS.md:457-458`).
6. **Below 1 V.** "the laser holds its 10 % minimum" (`FT/control/io-list.csv:6`) against "not stated"
   (`INST/sources/FACTS.md:461`) and "the response isn't specified"
   (`SC/review/2026-12-23/machine-fit/REPORT.md:60-61`).
7. **The gate's response.** 20 µs (`INST/sources/FACTS.md:445`) against "laser gate (12 µs)"
   (`FT/day0/lso-numbers.md:23`).
8. **The stop time given to the Laser Safety Officer.** 1 ms and 20 ms (`FT/day0/lso-numbers.md:23-24`) against
   "up to 515 ms" (`S:install/safety-pl.md:280`).
9. **Is there a performance-level calculation.** "No Performance Level calculation"
   (`FT/control/README.md:656`) against PR 500's (`S:install/safety-pl.md`).
10. **What X1 is.** An "auxiliary contact" (`SC/kicad/design.py:356`) against a PNP output
    (`FT/control/io-list.csv:34`).
11. **K3.** "K3 (the scan controller's /STOP from the chain)" (`FT/control/custom-pcbs/README.md:541`) against a
    contact wired only to the RTC4 fallback (`W:wiring/make_wiring.py:242-243`).
12. **Which RESET.** "the panel RESET" (`SC/README.md:101`), "A front-panel button"
    (`FT/control/custom-control/gate-permit-board.md:20`), "RESET on the board" (`FW:control/xy2-100/PROTOCOL.md:308`); the box has none.
13. **Shields.** The cabinet end only (`W:wiring/README.md:240-241`) against all round at the box
    (`SC/enclosure/README.md:12-14`).
14. **0 V to PE.** "at one point" (`W:wiring/out/wire-list.csv:31`) against R37's second bond
    (`SC/kicad/design.py:131`).
15. **Mounting holes.** "all four mounting holes are `CHASSIS`" (`SC/design/spec.md:215`) against two with a net
    and two with none (`SC/kicad/design.py:449-452`).
16. **The status cable and its gland.** 11.4 mm (`W:wiring/out/field-cables.csv:27`) against 4.5 to 9 mm
    (`SC/enclosure/README.md:290`).
17. **The board's 24 V source.** X4:31 and X4:32 (`W:wiring/README.md:281-282`) against "the cabinet's 24 V
    through X17" (`FW:control/xy2-100/README.md:167`).
18. **The head's flow switch.** In the head's return (`FT/control/io-list.csv:26`) against none on the head's
    branch (`FT/shop/rubber-duck-dec18.md:1014`).
19. **Where a cooling trip acts.** Four statements: relay contacts "in the G9SE's two input channels"
    (`FT/cooling/README.md:204-205`); the Pi's `WATER_OK` input (`S:install/chilled-water.md:36-37`); "into the
    laser's hardware interlock through a relay" (`FT/budget-35k/adds.csv:30`); and "K6's coil string"
    (`W:wiring/out/core-maps.csv:108`, for PR 510). PR 500 calls it "machine protection, not a safety function"
    (`S:install/chilled-water.md:141-142`). "K5" names the door sign's relay in one file and the cooling relay
    in another (`FT/control/io-list.csv:43`; `FT/cooling/README.md:204`).
20. **The head's water flow.** 5 L/min (`FT/control/io-list.csv:26`) against about 1 L/min
    (`FT/shop/rubber-duck-dec18.md:840`).
21. **The sample valve's trigger.** The supervisor needs `o2_pct` (`FT/control/ftctl/supervisor.py:468-472`); the
    budget defers that sensor (`FT/budget-35k/decisions.csv:16`). The same decision says "the lid opens after a
    timed air purge", while the code waits on `o2_pct` (`FT/control/ftctl/supervisor.py:891`).
22. **The key switch.** 3 NO (`FT/control/io-list.csv:38`; `W:wiring/out/bom-rows.csv:17`), 1 NO + 1 NC
    (`FT/shop/out/jan4.csv:252`), and PR 500 wants two NC (`S:install/safety-pl.md:306`).
23. **The station.** Five holes with a START button (`W:wiring/out/bom-rows.csv:9, 18`) against four holes and
    no START button (`FT/shop/out/jan4.csv:246`).
24. **Beam-tube switches.** One (`FT/control/io-list.csv:37`) against two in series
    (`W:wiring/out/core-maps.csv:58`). With the lid's that is three switches; the Jan 4 list has two
    (`FT/shop/out/jan4.csv:249`).
25. **The head's supplies.** "15 V 9.5 A" (`FT/budget-35k/bought.csv:15`) against 8.55 A at 115 VAC
    (`INST/sources/FACTS.md:582`); the power budget still lists "2 x Mean Well LRS-100-15 class"
    (`FT/control/power-budget.csv:4`).
26. **The ±15 V cable.** 3 × 1.5 mm² (`W:wiring/out/field-cables.csv:8`) against 12 × 20 AWG
    (`FT/shop/out/jan4.csv:25`).
27. **The XY2-100 cable.** 6 pairs, 9 ft, against 5 pairs, 10 ft (both in `FT/shop/out/jan4.csv:26`).
28. **USB and PE strap lengths.** USB: 2 m bought against about 1.1 m routed (`INST/setup/current_setup.md:208`).
    Strap: "0.5 m or less" against 1 m, and PE bar against PE stud (`INST/CABLES.md:34`).
29. **The main breaker and the laser's circuit.** Q1 C20 (`W:wiring/make_wiring.py:61`) against C15 booked
    (`S:install/power.md:245`); circuit A at 15 A (`FT/control/README.md:434`) against 20 A
    (`FT/shop/rubber-duck-dec18.md:1658`).
30. **The laser's connectors.** A 12-core status cable to a "laser control socket"
    (`W:wiring/out/field-cables.csv:13`) against a panel with a BNC, a DA-15, a DE-9 and two M12s
    (`FT/parts.csv:2`; `FT/shop/rubber-duck-dec18.md:1678`).
31. **The Pi's inputs and outputs.** A bought 16-channel opto board and a ULN2803A relay board
    (`FT/control/io-list.csv:71-72`) against a BYU-built opto board and MOS modules
    (`W:control/io-list.csv:72`; `W:wiring/out/wire-list.csv:116-117`).

## D. No source

Nobody has a source for any of these in the FT-1 documents I read. Each is either "confirm on arrival" or
simply not written. The sibling file on the makers' public documents lists most of the laser and head items as
unknown too, and gives a likely status-word layout for item 15
(`SC/study-rev-a1/review/system/evidence/laser_head_public.md:823, 827-840`).

**Laser**

1. This unit's manual and every pin-out: INTERLOCK, RESET, ANALOG CONTROL, RS-232.
2. The gate input with nothing connected, and with the laser's supply off.
3. The gate's polarity, shortest pulse and highest rate on this unit.
4. The BNC's input impedance and threshold, and whether its shell is isolated from the chassis.
5. Whether this unit has an analog power input, and what it does below 1 V or open.
6. Whether any signal common is tied to chassis or PE inside the laser.
7. Whether this unit has status outputs, and on which connector.
8. What the RESET connector does.
9. Whether this unit has a hardware emission-enable input.
10. Whether the laser can be read back as being in modulation mode, and by which status bit.
11. Whether it needs START after a power cycle.
12. Whether the 2015 unit's loops carry the guide's Category 3, PL d rating; their PFHd.

**Scan head**

13. That this 2003 head speaks XY2-100, with the current sheet's pin-out.
14. What it does with no commands, with a stopped clock, and with its ±15 V off.
15. The status word's bits.
16. Its inputs' termination and levels.
17. Whether its shell or supply ground is tied to its housing.
18. The minimum water flow at 400 W.

**Analyzer and valve**

19. Which relay and contact feed IN1, and how the used unit is configured.
20. The relay's minimum load and contact material.
21. The alarm's set point, hysteresis, delay and latching, and who programs it.
22. The analyzer's real response time.
23. The MOS modules' outputs at the Pi's boot.

**Host and wiring**

24. The heartbeat's adapter, its program and its ground.
25. The J9 button: part, hole and wiring.
26. The PE strap's and the USB cable's routes and glands; whether a hub is used.
27. A DC fuse for the board's 24 V feed.
28. The 24 V supply's hold-up at its real load.
29. X1's delay behind the safety outputs, and its total load on the parts bought.
30. The J3 lead: cable, length, connectors.

**Safety**

31. The safety relay's PFHd.
32. How fast the lid can be opened.
33. The Laser Safety Officer's view of the stop time. PR 500's question for the officer is a to-do
    (`S:install/safety-pl.md:287`). No document records that it was asked, and nothing new has come from the
    officer since Dec 16 (PR 294, comment of 2026-12-22 21:18).

## E. What I did not read

- PR 505's procedure drafts (alignment, lockout, the operating procedure). They are in no local checkout.
- PR 649's bring-up files, including `pico/host_beat.py`.
- PR 510 beyond `supervisor.py`, `config.py`, `hw/pinode.py` and `faults.py`.
- The firmware's C source on PR 556. Of that branch I read the README, `PROTOCOL.md` and the host driver
  `xy2.py`.
- The sibling file `laser_head_public.md` beyond its closing lists.
- The makers' own documents. I used the other reviewer's quotes in `INST/sources/FACTS.md`.
- The confidential-marked IPG specification sheet named in `INST/sources/FACTS.md:453-456`. It was left alone on
  purpose.
- Whether the analyzer and the head have arrived. The Dec 22 comment says they were due at the department
  office on Dec 23-24 "as BYU closes for the holidays".
