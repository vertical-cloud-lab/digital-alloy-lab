# The scan controller board's field connections

This is step 4 of the Dec 26 controls audit ("parts and ports"). It lists every connector on the round 6 scan
controller board (budget row A30) and says, for each one, what plugs into it, where the cable runs, and whether the
plug, the cable and the device at the far end are on a parts list and on the wiring list. It then answers ten
questions about those connections. It is a report only: no design file was changed.

## Where the facts come from

File paths are relative to `desktop-lpbf/fast-track/`. Each citation names the branch by its pull request.

| Short name | What it holds | Commit |
|---|---|---|
| base | this audit's starting checkout (the fast-track tree as merged) | `499a3a4` |
| PR 653 | the round 6 board, `control/scan-controller/study-rev-a1/round6/` | `43c39a4` |
| PR 506 | the wiring plan, `wiring/` (last changed Dec 18) | `2837a3a` |
| PR 556 | the board's firmware and the Pi's driver, `control/xy2-100/` and `control/ftctl/` | `6b4855a` |
| PR 649 | the board's bring-up kit, `control/scan-controller/bring-up/` | `24ce205` |
| PR 500 | the install plan, `install/` | `7fdcf98` |
| PR 517 | gas monitoring, `gas-monitoring/` | `4395741` |

How each fact is known is marked in the text: **measured** means read or computed from those files, **data sheet**
means a maker's figure as quoted in the file named, and **suspected** means inferred and not shown by any file.
Nothing was measured on hardware. No board exists yet: round 6 says "Nothing is ordered"
(`control/scan-controller/study-rev-a1/round6/README.md:5`, PR 653), and the earlier rev A order shows as "re-order
pending" (`budget-35k/bought.csv:8`, base).

Not opened, as instructed: `shop/rubber-duck-dec18.md`, `shop/duck/`, `assumptions-audit/`, `ablation/`, and
`control/scan-controller/study-rev-a1/review/system/` on PR 653. The last one holds the board study's own list of
off-board findings (`ROUNDS.md:311`, PR 653), so some of what follows may repeat it.

**How this file was made and checked.** A helper drafted it and was stopped before it could report. The auditor then
checked it against the files on December 28: every claim that one of the audit's findings rests on (the USB cable in
the enclosure's list, the 11.4 mm cable against the 4.5-9 mm gland, the IN4 circuit, wire 851, the analyzer's cores,
the chain on X1, the RESET prompt in `scanctl.py`, the J3 line on the Jan 4 list) and about thirty of the other line
numbers. All of them matched. The file quotes one earlier check in five places,
`control/scan-controller/review/2026-12-23/machine-fit/REPORT.md` on the base checkout. That check is not one of the
reviews this audit was told to leave unopened, and each use is marked; where a finding here repeats it (the
"3.3-5 V only" label at X4:30, and measuring the laser's input before J3 is plugged in), the finding says so. The
findings list itself (F1 to F17) went to the audit's coordinator as text: the tool this helper writes files with does
not let a helper write a findings file.

## In short

The board has four field connectors (J1 24 V in, J2 scan head, J3 laser, J4 status inputs), the Pico 2's micro-USB
port, and a two-pin header for a RESET button (J9). Two more headers (J6, J7) are not fitted.

- The plugs for J1, J3 and J4, the XY2-100 cable with its two D-sub plugs, and the USB cable are all on the Jan 4
  list. None is bought.
- PR 506's wiring knows the board, but only J1 and J4 (terminals X4:27-32). It has no cable for J2, J3 or the USB
  link, and no earth lead for the box.
- Six things are missing or do not fit. Each is explained in the answers below.
  1. IN4's host beat has no source: the second Pico that makes it, its USB lead, a USB hub and the wire from it to
     the terminal are on no parts list, and PR 506's wire for it starts at "open". Without the beat the board
     never lets the laser gate through (questions 4 and 8).
  2. The cable PR 506 picked for J4 is 11.4 mm thick, and the gland the box gives it clamps 4.5-9 mm (question 9).
  3. The program asks the operator to "press PERMIT RESET at the station". That button, its lead and the part that
     isolates it from J9 are on no list and no wiring page. With the box's lid on, nothing else can reset the
     permit (question 10).
  4. J3's lead to the laser is one unnamed line on the Jan 4 list, held until the laser is unboxed. The gate is a
     12 V signal and the laser's input has not been measured (question 6).
  5. No file shows that the used oxygen analyzer has alarm relays, which terminals they are on, or what set point
     it holds (question 1).
  6. PR 506 still wires the RTC4 card and a Windows PC in several places (question 9).

## 1. The connectors, one table each

### J1: 24 V in

| | What the files say |
|---|---|
| Connector on the board | KF2EDGR-5.08-2P, a 2-pin pluggable header, 5.08 mm pitch (`round6/design.py:115`, `round6/order/jlc/scan-controller-bom.csv:30`, PR 653) |
| Pins | 1 `+24V_IN`; 2 `GND` (the board's logic ground, which is also the 24 V return) |
| On the board behind it | F1, a 1 A fast fuse (`design.py:118`), then a reverse-polarity diode, a surge diode and the 5 V converter |
| What plugs in | A 2-pin 5.08 mm screw plug. Jan 4 list: Phoenix MSTB 2,5/2-ST-5,08, quantity 2, priority 1, vendor to choose, part number marked "not confirmed" (`shop/out/jan4.csv:23`, base). It is on no other list: the board's order places only the header |
| Cable | `scan_24v`: 5 cores of 20 AWG, unshielded, 8.1 mm outside diameter, cut from the stack light's reel; 1,411 mm needed of 2,000 mm (`wiring/out/field-cables.csv:28`, PR 506). The reel is on the Jan 4 list at priority 4 (`shop/out/jan4.csv:257`, base) |
| Where it enters the box | The hood's polyamide M16 gland, which clamps 4-10 mm (`control/scan-controller/enclosure/out/enclosure_bom.csv:5`, PR 653). 8.1 mm fits |
| Far end | Terminal X4:31 (+24 V, from X3:34) and X4:32 (0 V, from X3:30) in the cabinet: wires 200-20 and 201-18 (`wiring/out/wire-list.csv:185-186`), cores 1 and 2 (`wiring/out/core-maps.csv:131-132`, PR 506) |
| Source | G1, the cabinet's 24 V 10 A control supply (Mean Well SDR-240-24). On the Jan 4 list at priority 3, not bought (`shop/out/jan4.csv:177`, base) |
| On PR 506's wiring list | Yes: wires 200-20 and 201-18, cable `scan_24v` |

### J2: XY2-100 to the scan head

| | What the files say |
|---|---|
| Connector on the board | DB-25 female, right angle (`design.py:279`, BOM line 31, PR 653) |
| Pins used | 1/14 CLOCK −/+, 2/15 SYNC −/+, 3/16 X −/+, 4/17 Y −/+, 6/19 STATUS −/+. Pins 5/18 (Z) go only to parts that are not fitted. Pins 7-13 and 20-25 have no copper. The shell goes to chassis |
| What plugs in | A DB-25 male. Jan 4 list: two DB-25 male solder-cup plugs, priority 1, vendor to choose, no part number (`shop/out/jan4.csv:27`, base), with metal hoods (row B0051, `jan4.csv:208`) |
| Cable | Five twisted pairs of 24 AWG with foil and braid, "Belden 8105 class", 10 ft, priority 1, vendor to choose, no part number (`shop/out/jan4.csv:26`, base). An optional molded male-to-male cable is listed as a bench stand-in (`jan4.csv:12`) |
| Where it enters the box | A D-shaped cutout in the box wall, with two jack posts (`enclosure_bom.csv:15`, PR 653). No gland |
| Far end | The hurrySCAN 25's DIGITAL IN, a DB-25 female (`control/io-list.csv:25`, base). The head is bought (`budget-35k/bought.csv:3`) |
| On PR 506's wiring list | No. `field-cables.csv` and `off-cabinet-cables.csv` have no XY2-100 cable. The CAD model still draws it from the "RTC4 SCAN HEAD (DB-25)" (`cad/out/electrical.md:15`, base: 2,048 mm route, 2,450 mm needed) |

### J3: laser gate and 0-10 V

| | What the files say |
|---|---|
| Connector on the board | KF2EDGR-3.81-4P, a 4-pin pluggable header, 3.81 mm pitch (`design.py:384`, BOM line 32, PR 653) |
| Pins | 1 `GATE_OUT` (12 V through 100 Ω, high = laser on); 2 `GND_L`; 3 `AOUT` (0-10 V through 49.9 Ω); 4 `GND_L`. `GND_L` is the board's isolated laser-side common |
| What plugs in | A 4-pin 3.81 mm screw plug. Jan 4 list: Phoenix 1803594 (MC 1,5/4-ST-3,81), quantity 2, priority 4 (`shop/out/jan4.csv:261`, base) |
| Cable | One line, "DA-15 male + hood, BNC cable", priority 4, vendor "to name", to be added "after the rear-panel photos confirm the connectors" (`shop/out/jan4.csv:263`, base). No cable type, length or diameter is given. The older RTC4-era cable row is marked DROP (`jan4.csv:4`) |
| Where it enters the box | The hood's brass EMC gland, which clamps 4.5-9 mm and bonds the shield (`enclosure_bom.csv:4`, PR 653) |
| Far end | The laser's MODULATION INPUT (BNC) and ANALOG CONTROL (DA-15), as read from the seller's photos (`cad/vendor/laser-optics/lo_parts.py:177`, base). Pin-outs and levels are not known (question 6). The laser is bought (`budget-35k/bought.csv:2`) |
| Off-board parts the study asks for | A 4.7 nF 1 kV capacitor and a 1 MΩ resistor from J3 pin 2 to the hood's stud (`study-rev-a1/ROUNDS.md:36` and `:320`, PR 653). On no list |
| On PR 506's wiring list | No. Its `laser_status` cable carries the laser's status outputs, remote key and START only (`wiring/out/core-maps.csv:20-32`). The CAD model still draws a "Laser control cable, RTC4 LASER (DE-9)" (`cad/out/electrical.md:20`, base) |

### J4: status in

| | What the files say |
|---|---|
| Connector on the board | KF2EDGR-3.81-5P, a 5-pin pluggable header, 3.81 mm pitch (`design.py:22` and `:401`, BOM line 33, PR 653) |
| What plugs in | A 5-pin 3.81 mm screw plug. Jan 4 list: Phoenix 1803604 (MC 1,5/5-ST-3,81), quantity 2, priority 4 (`shop/out/jan4.csv:262`, base) |
| Cable | `scan_status`: 12 cores of 20 AWG with an overall shield, 11.4 mm outside diameter; 1,424 mm needed (`wiring/out/field-cables.csv:27`, PR 506). It is part of PR 506's 30 ft row W02 (`wiring/out/bom-rows.csv:3`). The Jan 4 list carries 20 ft of the same cable for the head's ±15 V lead only (`shop/out/jan4.csv:25`, base) |
| Where it enters the box | The hood's second brass EMC gland, 4.5-9 mm (`enclosure_bom.csv:4`, PR 653). **11.4 mm does not fit** |
| Far end | Terminals X4:27-30 and X4:32 in the cabinet (`wiring/out/terminals.csv:104-109`, PR 506) |

| Pin | Signal | Input circuit | Cabinet terminal and core | Source in PR 506 |
|---|---|---|---|---|
| 1 | IN1, O2 OK | 24 V: 4.7 kΩ, a green LED and an optocoupler | X4:27, core 1 | the analyzer's alarm contact, cable `ao3000` core 6 (`core-maps.csv:103`) |
| 2 | IN2, sample valve | 24 V, as IN1 | X4:28, core 2 | wire 524-2 from X3:22, the switched side of valve G-04's coil (`wire-list.csv:182`) |
| 3 | IN3, SAFETY_OK | 24 V, as IN1 | X4:29, core 3 | wire 330-4 from the safety relay's X1 output (`wire-list.csv:183`) |
| 4 | IN4, host beat | **3.3-5 V only**: 470 Ω and an optocoupler, no LED | X4:30, core 4 | wire 851-1 from "(USB GPIO adapter, issue 549)", marked open (`wire-list.csv:184`) |
| 5 | `0V_F`, the inputs' return | | X4:32, core 5 | wire 201-18 from X3:30, shared with J1's 0 V (`wire-list.csv:186`) |

Cores 6-11 are spare. The input circuits are at `design.py:405-422` (PR 653).

### The Pico 2's micro-USB port (the link to the Pi)

| | What the files say |
|---|---|
| Connector on the board | The micro-USB socket of the Raspberry Pi Pico 2 soldered to the board, at the board's right-hand edge (`design.py:164`; `control/scan-controller/design/spec.md:44` and `:291`, PR 653) |
| Cable | USB A to micro-B, 2 m, Adafruit 2185, quantity 1, with a note to check that its molded plug is 11 x 8 mm or smaller (`enclosure_bom.csv:17`, PR 653). It is part of the enclosure row A31, on the Jan 4 list at priority 3 (`shop/out/jan4.csv:211`, base) |
| Where it leaves the box | A 12 x 9 mm cutout in the right end wall (`control/scan-controller/enclosure/README.md:146`, PR 653) |
| Far end | A USB port on the Pi 5 in the cabinet. The enclosure note suggests the cabinet's bottom "eth" gland (`enclosure/README.md:222`). No file names the Pi port or a hub |
| On PR 506's wiring list | No. Its only USB entry is the heater controllers' adapter (`wire-list.csv:71`) |

### J9: RESET (panel)

| | What the files say |
|---|---|
| Connector on the board | A 1 x 2 pin header, 2.54 mm (`design.py:502`, BOM lines 34-36, PR 653) |
| Pins | `BTN_RC` and `GND`. It is in parallel with the on-board button SW2 and is on the logic side, not isolated |
| What plugs in | Nothing is assigned. No button, lead, isolating relay or hole in the box is on the enclosure's list, the Jan 4 list or PR 506's wiring |

### Parts with nothing to plug in

| Part | What it is | State |
|---|---|---|
| SW2 | RESET button on the board (`design.py:499`) | fitted; reachable only with the lid off |
| JP1 | SERVICE jumper (lets the limits be written) | fitted header; a bench-only setting |
| JP2 | sets the board's longest gate-on time to 430 ms | fitted header |
| J6 | 2 x 5 header for an optional Ethernet module (`design.py:219`) | not fitted |
| J7 | 1 x 4 header: layer marker and a copy of the laser-on signal (`design.py:206`) | not fitted |
| M5 stud on the box | earth bond: 1 m of 4 mm² green/yellow wire to the cabinet's PE bar (`enclosure_bom.csv:8-9`, PR 653, parts "to select") | on the enclosure's list; PR 506's wire list has earth wires PE-1 to PE-6 and none for this box (`wire-list.csv:23-28`) |

### Is the device at the far end on a list?

| Connector | Device at the far end | Row | Status (base checkout, December 28) |
|---|---|---|---|
| J1 | the cabinet's 24 V supply, Mean Well SDR-240-24 | C5, B0395 | to buy: Jan 4 line 177 |
| J2 | SCANLAB hurrySCAN 25 | L3, B0072 | bought (`budget-35k/bought.csv`) |
| J3 | IPG YLR-400-SM-EOS laser | L1, B0073 | bought; its connectors are unconfirmed until it is unboxed |
| J4 pin 1 | Alpha Omega Series 3000 analyzer's alarm relay | G5, B0452 | bought; no file shows that this used unit has the relays |
| J4 pin 2 | valve G-04's coil | G7, B0261 | to buy: Jan 4 line 293 |
| J4 pin 3 | Omron G9SE-201, output X1 | S1, B0430 | to buy: Jan 4 line 247 |
| J4 pin 4 | the host-beat Pico | PR 556 `control/xy2-100/bom.csv` X01 | **on PR 556's list only**; not in `budget-35k/` or on the Jan 4 list |
| Micro-USB | Raspberry Pi 5 | C2, B0358 | to buy: Jan 4 line 144. The Pi has four USB ports and six devices to take (`pi-ports.md`, section 2) |
| J9 | a RESET button at the operator station | none | **on no list** |

## 2. Answers to the ten questions

### 1. IN1, the "O2 OK" contact from the oxygen analyzer

**Which contact.** PR 506 runs two cores of the analyzer's cable for it: core 5 takes +24 V from X3:36 to an
"alarm relay COM", and core 6 brings back the "alarm relay contact, closed while O2 is OK" to X4:27
(`wiring/out/core-maps.csv:102-103`, PR 506). Neither core has a terminal number at the analyzer, where the supply
and 4-20 mA cores do (terminals 29, 30, 12 and 13, lines 98-101). The note on core 6 reads: "set the alarm
(fail-safe, NO or NC) from the analyzer's manual on arrival: OPEN". The board expects the relay "energized below
the set point" (`round6/design.py:406`, PR 653), so the contact that is closed while the relay is energized is the
one to use.

**Does any file show that this used unit has the relays?** No. The only evidence is the maker's data sheet for the
product line, quoted in `control/custom-control/sources.md:48` (base): "Three oxygen alarm relays and one status
alarm relay. All four relays are Form C (SPDT) types rated at 10 amps at 115/230 VAC and 30 VDC. The relays are user
configurable for fail-safe operation." (data sheet). The same folder lists the check as still to do: "confirm the
trace analyzer's alarm relays and set one fail-safe" at the 1,500 ppm trip (`control/custom-control/README.md:280`,
base). The analyzer was due on Dec 23 (`budget-35k/bought.csv:5`), but `budget-35k/received/` holds only a photo of
the lens's box, so no file records the unit's relays, terminals or set point. PR 517's gas-monitoring page does
not mention the relays. PR 506 says "The analyzer's alarm setting stays open until it arrives"
(`wiring/README.md:255`).

**What feeds the contact.** The cabinet's +24 V field group (X3:36), on a ferrule shared with the analyzer's own
supply core.

**Is the wire on PR 506's list?** Yes: cable `ao3000` cores 5 and 6, terminal X4:27, then `scan_status` core 1 to
J4 pin 1.

**One open point already written down.** The contact is rated 10 A and IN1 draws about 4.4 mA. Whether it switches
that small a current reliably is listed as open in the Dec 23 check
(`control/scan-controller/review/2026-12-23/machine-fit/REPORT.md:88-91`, base).

### 2. IN2, the sample valve

IN2 is tapped at X3:22, the switched +24 V side of the coil of G-04, the trace-cell isolation valve. Relay KA4
(the Pi's TRACE_SAMPLE output) feeds X3:22 by wire 524-1, and wire 524-2 carries the same node to X4:28
(`wiring/out/wire-list.csv:131` and `:182`, PR 506). It matches the board's note, "wire FIN2 to the coil's switched
+ side" (`control/scan-controller/design/spec.md`, section 6, PR 653). It is on PR 506's list. IN2 therefore shows
that the valve is commanded open, not that it has moved; the board's own text calls it "coil sense". The valve is
on the Jan 4 list (row G7).

### 3. IN3, SAFETY_OK from the safety relay's X1 output

**Loads on X1.** The base I/O list gives X1 as "PNP 24 V, 100 mA" and names three loads: the Pi's SAFETY_OK
optocoupler input, K3's coil and K5's coil (`control/io-list.csv:34`, base; the rating is the I/O list's figure and
was not re-read on Omron's data sheet). PR 506 wires node 330 as a chain: X1 to K3's coil (330-1), on to the Pi's
optocoupler board (330-2), on to terminal X3:46 for the optional door-sign relay K5 (330-3), and a fourth wire
from X1 to X4:29 for the board's IN3 (330-4) (`wiring/out/wire-list.csv:83-85` and `:183`, PR 506).

| Load on X1 | Current | Source |
|---|---|---|
| K3's coil | 9 mA | `parts.csv:40` (base), "a PLC-RSC coil (9 mA)" |
| The Pi's optocoupler input | about 4-5 mA | 4.7 kΩ in series (`wiring/out/bom-rows.csv:29`, PR 506); computed |
| The board's IN3 | about 4.4 mA | `review/2026-12-23/machine-fit/REPORT.md` item 7 (base) |
| K5's coil, if the option is fitted | 9 mA | same relay type; K5 has quantity 0 (`parts.csv`, row S8) |
| **Total** | **about 18 mA, or 27 mA with K5** | against 100 mA |

**Does PR 506 wire IN3?** Yes: wire 330-4, terminal X4:29, `scan_status` core 3.

**Is K3 still wired although the RTC4 is deferred?** Yes. K3's coil stays on X1 (330-1), and its contact still runs
to "RTC4 LASER pin 9 (/STOP)" (wires 331-1 and 332-1, `wire-list.csv:89-90`) through the `k3_stop` cable, which is
marked as the fallback (`field-cables.csv:26`). PR 506 says so on purpose: "The RTC4 fallback stays drawn"
(`wiring/README.md:290`). With no RTC4, K3 is a relay that switches nothing. It costs 9 mA and does no harm. The
Pi's SAFETY_OK wire is chained through K3's coil terminal, so if K3 is left out, wire 330-2 has to start at X1
instead.

### 4. IN4, the host beat

**The input.** IN4 is not like the other three. IN1-IN3 are 24 V inputs: a 4.7 kΩ resistor, a green LED and the
optocoupler. IN4 is a 3.3-5 V logic input: R44 is 470 Ω with no LED in series (`round6/design.py:405-422`, PR 653;
`control/scan-controller/design/spec.md:204`: "470 Ω, no series LED (3.3 V: ~4.5 mA; 5 V: ~8 mA)"). Round 4 added
"5 V max" to the silkscreen at IN4 (`study-rev-a1/ROUNDS.md:29`). On 24 V it would pass about 48.5 mA and put
about 1.1 W into a resistor rated 0.25 W; the optocoupler's limit is 50 mA (data sheet figure, quoted in
`review/2026-12-23/machine-fit/REPORT.md:17-24`, base, which asks for a "3.3-5 V ONLY" label at X4:30).

**The source.** The board's spec and PR 506 both say "a USB GPIO adapter on the Pi", and PR 506 leaves it open:
wire 851-1 runs from "(USB GPIO adapter, issue 549)" to X4:30, with no length and the note "the adapter is issue
549's choice: open" (`wiring/out/wire-list.csv:184`; `wiring/README.md:289`). PR 556 has since chosen the source:
"a spare Pico on USB", which puts a 50 Hz square wave on its pin GP15 for as long as the supervisor keeps renewing
a lease (`control/xy2-100/PROTOCOL.md:61-66`; `control/xy2-100/host-beat/README.md`, PR 556).

**The return.** PR 556 says the wire needs one: "wire 851's source is this Pico's GP15, and it needs a return:
this Pico's ground to J4-5 (`0V_F`), run as a pair with wire 851" (`host-beat/README.md:99-100`). PR 506 has no
such wire. J4-5 does reach the cabinet's 0 V at X4:32, so the current still has a way back, through the scan
board's own USB cable; the pair is there to keep that current out of it.

**Is any of it on a list?** No.

- The second Pico: PR 556 says "The purchase list: one more Pico and a USB lead" (`host-beat/README.md:106`), and
  lists that as something it did not change. PR 556's own parts file has three Pico 2 boards on a "bench" route
  (`control/xy2-100/bom.csv:2`), but that row is not on the base lists: a search of `shop/out/jan4.csv`,
  `budget-35k/adds.csv`, `budget-35k/bought.csv` and `bom-full/bom-full.csv` (base) finds no Pico other than the
  one soldered to each scan controller board.
- Its USB lead and a hub: on no list (same search; see question 8).
- The wire and its return: PR 506 has wire 851-1 with an open source and no return.
- The bring-up kit needs a second Pico as well, for the same job on the bench (`bring-up/README.md:14`,
  `bring-up/CHECKLIST.md:9-11`, PR 649).

**Why it matters.** The beat is permit P2. With no beat the board's permit latch cannot be set, the board refuses
ARM, and the program stops with "the scan board reports no host beat on IN4" (`control/ftctl/scanctl.py:147`,
PR 556). The laser cannot be gated until this exists.

**A small difference in the text.** The round 6 circuit file says the beat is "10 Hz or more"
(`round6/design.py:409`, PR 653), the spec and PR 506 say 20 Hz or more, the bench kit beats at 20 Hz and the
machine's beat is 50 Hz. All of them are fast enough for the board, so this changes nothing.

### 5. The 24 V feed (J1)

- **Supply:** G1, the SDR-240-24 (24 V, 10 A), through the bridged +24 V terminals X2:1-4, wire 200-5 to the field
  group at X3:33, then X3:34 to X4:31 (`wiring/out/wire-list.csv:29`, `:37`, `:185`, PR 506).
- **Breaker or fuse:** the only breaker is Q3, a 6 A C-curve breaker on the supply's mains side
  (`install/bom-rows.csv:6` and `install/power.md:242`, PR 500). PR 500 calls that "the 24 V control supply is
  fused (Q3)" (`install/safety-pl.md:235`). PR 506 has no fuse on the 24 V side: its only fuse is F1 for the
  heaters (`wiring/README.md:54`). On the board, F1 is a 1 A fast fuse right behind J1.
- **Current:** the board draws 2.11 W typically and 2.92 W at most from J1, about 0.09 to 0.12 A at 24 V
  (`control/scan-controller/design/spec.md:316`, PR 653; computed).
- **Mating plug:** a 2-pin 5.08 mm screw plug, Jan 4 list line 23, part number "not confirmed".
- **One thing to note (suspected):** between the 10 A supply and the board's fuse, the 20 AWG cable has no fuse of
  its own. The same is true of every other 24 V field cable in PR 506, so this is a question for the wiring plan as
  a whole, not for this board.

### 6. The laser gate and 0-10 V (J3)

**What the files say the laser's connectors are.** They are read from the seller's photos, not from the unit: a
recessed strip with "INTERLOCK and RESET (M12-type), MODULATION INPUT (BNC-type), RS-232 (DE-9), ANALOG CONTROL
(DA-15)" (`cad/vendor/laser-optics/lo_parts.py:177`, base). The I/O list still marks both inputs as unconfirmed:
the gate is "EOS: MODULATION INPUT (likely BNC)", status "guide; EOS connector to measure", and the analog input
is "guide; EOS: may take power over RS-232 only (measure)" (`control/io-list.csv:5-6`, base). The DA-15's pin-out
is an open question to the seller (`shop/out/questions-dec19.md:87`, base). The laser was due Dec 28-31
(`budget-35k/bought.csv:2`); no photo or note of its rear panel is in the repository yet. So the connectors are
unconfirmed until the unit is unboxed.

**The cable.** One line on the Jan 4 list, "DA-15 male + hood, BNC cable", vendor to name, to be added after the
photos (`shop/out/jan4.csv:263`, base), and it is among the rows held out of the first approval
(`shop/out/jan4-doc.md:5`, base). The line names the two end connectors only. It does not name the cable between
the box and the laser, which has to be one shielded cable of 4.5-9 mm to pass the box's EMC gland and then split
to the two connectors (suspected gap). It is not on PR 506's lists.

**The levels.** The board's gate is 12 V through 100 Ω. IPG's guide for the family gives the modulation input as
5-24 V at 6 mA, in which case about 11.4 V reaches it and all is well (data sheet, as quoted in
`review/2026-12-23/machine-fit/REPORT.md`, "Checked OK" item 4, base). But the unit's own input has not been
measured, and the board study says so: "Measure the laser's modulation input before J3 is plugged in ... If it is
a 5 V input", a divider is needed (`study-rev-a1/ROUNDS.md:153`, PR 653). If it were a 50 Ω input, the gate would
draw 80 mA and overheat R34 (`REPORT.md:34-36`, base). So J3 must not be plugged into the laser before that
measurement.

**The analog common and isolation.** The board's laser side has its own isolated supply (a 5 V to 12 V converter
rated 1.5 kV, `round6/design.py:291-292`) and isolators for the gate and the converter's data lines
(`design.py:303-304`, `:335`). Both outputs share one common, `GND_L`, on J3 pins 2 and 4. `GND_L` is tied to
nothing else on the board, so it takes the potential of the laser's commons. If the laser keeps the gate's return
and the analog common apart inside, the board joins them at J3 (suspected; it depends on the DA-15's pin-out). The
study also wants `GND_L` tied to the box's chassis through 4.7 nF and 1 MΩ at the hood's stud; those two parts are
on no list.

### 7. The DB-25 (J2) to the scan head

- **Gender:** female at both ends, so the cable is male to male. The board's J2 is a DB-25 female
  (`round6/design.py:279`, PR 653) and the head's DIGITAL IN is a DB-25 female (`control/io-list.csv:25`, base).
  The Jan 4 list says the same (`shop/out/jan4.csv:27`).
- **Pins used:** five pairs, 1/14, 2/15, 3/16, 4/17 and 6/19. Everything else is open, which is what SCANLAB's
  sheet asks for ("DO NOT CONNECT"), as the Dec 23 check re-read
  (`review/2026-12-23/machine-fit/REPORT.md`, "Checked OK" items 1-2, base).
- **Cable and length:** five pairs of 24 AWG, foil and braid, 10 ft, with two male solder-cup plugs and hoods; all
  priority 1 on the Jan 4 list, with no vendor or part number yet (`shop/out/jan4.csv:26-27`, base). The CAD model
  needs 2,450 mm for this run and plans a 3 m length (`cad/out/electrical.md:15`, base). That route was drawn
  from the PC's card slot; the box now stands where the PC stood (`enclosure/README.md:4`, PR 653), so 10 ft
  should still reach, but the model has not been redrawn (`enclosure/README.md:293`).
- **On PR 506's list:** no.

### 8. USB to the Pi

- **Connector:** micro-USB (micro-B) on the Pico 2 (`control/scan-controller/design/spec.md:44`, PR 653).
- **Cable:** USB A to micro-B, 2 m, in the enclosure's parts list (`enclosure_bom.csv:17`), which is row A31 on
  the Jan 4 list at priority 3 (`shop/out/jan4.csv:211`, base). The plug's molded body has to be 11 x 8 mm or
  smaller to pass the box wall, and the list says to check it.
- **Which Pi port or hub:** no file says. The driver's default is the first USB serial device, `/dev/ttyACM0`
  (`control/ftctl/hw/xy2.py:863`, PR 556). PR 556 counts six USB serial devices on a Pi with four ports (the scan
  board, the beat Pico, the laser's adapter, the heater controllers' adapter, the stage and the piston
  controller), "so a hub as well", and asks for both Picos on the same hub (`host-beat/README.md:103-108`).
  No hub is on any base list. The Pi's port count is the subject of this audit's `pi-ports.md`.
- **On PR 506's list:** no.

### 9. Does PR 506's wiring know this board?

Partly. It knows J1 and J4 and gives them six terminals. `wiring/README.md:272-274` (PR 506): "The scan path is
moving to the lab's own Pico 2-based XY2-100 controller, which sits in a Hammond 1590D at P3 on the bench. The
cabinet leaves it room on X4:27-32, through two new glands on the cabinet's right side". The table that follows
gives X4:27 O2_OK, X4:28 TRACE_SAMPLE, X4:29 SAFETY_OK, X4:30 "the host's heartbeat, ≥ 20 Hz", X4:31 +24 V and
X4:32 0 V.

It does not know the rest of the board, and it still wires the RTC4 and the PC in these places:

- "**The RTC4 fallback stays drawn.** The `k3_stop` cable runs from K3 to the RTC4's /STOP (W36, later), along
  with the PC link (W31, later)" (`wiring/README.md:290`).
- Wires 331-1 and 332-1: "K3 COM -> RTC4 LASER pin 9 (/STOP)" (`wiring/out/wire-list.csv:89-90`).
- The laser's serial lead: "Laser RS-232: PC USB -> FTDI USB-RS232 adapter" (`wiring/out/off-cabinet-cables.csv:8`),
  although its own parts row says "the Pi takes the PC's place on the serial link" (`wiring/out/bom-rows.csv:10`).
- The scope leads: "LASERON copy, A6 breakout" and "layer marker (RTC4 EXTENSION 1 bit 0)"
  (`off-cabinet-cables.csv:4-5`). On this board those two signals are on J7, which is not fitted.
- It has no J2 cable, no J3 cable, no USB cable for the board and no earth lead for the box.

**Two places where PR 506 and the box disagree.**

- *The gland.* PR 506's `scan_status` cable is 11.4 mm thick (`wiring/out/field-cables.csv:27`). The box's gland
  for it clamps 4.5-9 mm (`enclosure_bom.csv:4`, PR 653), and the hood's holes are for M16. The cable cannot go
  in. The enclosure note already asks that the range be matched "to the actual cable ODs"
  (`enclosure/README.md:289-293`). Only five or six cores are needed, so a thinner shielded cable is the simple
  cure. Measured on the two files; the diameter and the range are the makers' figures as those files quote them.
- *The shield.* PR 506 lands every shield at the cabinet only and leaves the far end "not connected"
  (`wiring/README.md:240-241`; `core-maps.csv:130`). The enclosure ends the STATUS IN shield all the way round in
  the brass gland on the hood (`enclosure/README.md:13`). The Dec 23 check lists this as open
  (`review/2026-12-23/machine-fit/REPORT.md`, "Decisions since Dec 18", base).

### 10. Connectors with nothing assigned, and signals with no connector

**Connectors with nothing assigned.**

- **J9 (panel RESET).** The header is fitted and nothing is assigned to it. This one matters: the board's permit
  latch sets only when a person presses RESET, and the program asks for exactly that: "press PERMIT RESET at the
  station (on the bench: SW2 on the scan controller board)" (`control/ftctl/scanctl.py:228`, PR 556). No such
  station button exists on any list: the one RESET button on the lists is the safety relay's
  (`shop/out/jan4.csv:251`, base). The board study records it as open: "RESET can't be pressed with the lid on ...
  The button belongs at the operator station, not on the box wall" (`study-rev-a1/ROUNDS.md:325`, PR 653), and
  says the button needs "an optocoupler or relay" between it and J9 (`ROUNDS.md:133`), because J9 is on the
  board's logic ground. The permit drops every time the program stops (the beat stops with it), the oxygen reading
  goes over its trip or the sample valve shuts, so a press is needed at least once per start. Until the button
  exists, the only way to press it is with the box's lid off.
- **J6 and J7** are not fitted. Nothing in FT-1's current plan needs J6 (Ethernet). J7 carries the layer marker
  and the laser-on copy that the deferred PicoScope would read.

**Signals the firmware or the driver expects.**

| Signal (PR 556, `control/xy2-100/PROTOCOL.md:341` and `:351`) | Connector | Path exists? |
|---|---|---|
| O2_OK (IN1) | J4-1 | wired in PR 506; the analyzer's contact is unconfirmed (question 1) |
| VALVE_OPEN (IN2) | J4-2 | yes |
| SAFETY_OK (IN3) | J4-3 | yes |
| HOST_OK (permit P2, IN4) | J4-4 | **no source** (question 4) |
| PERMIT latch, set by a RESET press | SW2 or J9 | **no button outside the box** |
| Head status | J2 pins 6/19 | yes, in the XY2-100 cable |
| SERVICE | JP1, on the board | a jumper; lid off, bench only |
| LASER_PG, HW_ARM | none needed | made on the board |
| The layer marker AUX1 (`PROTOCOL.md:334`) | J7-1 | header not fitted; only the deferred monitor uses it |
| The link itself | the Pico 2's USB, or TCP through J6 (`control/ftctl/hw/xy2.py:5`) | USB: cable listed; J6 not fitted |

The beat Pico is the one device the driver talks to that is not on the board at all: `control/ftctl/hw/beat.py`
(PR 556) opens it by its USB serial number.

## 3. Found fine

- The three plugs on the Jan 4 list match the board's headers in pin count and pitch: J1 2-pin 5.08 mm, J3 4-pin
  3.81 mm, J4 5-pin 3.81 mm (`shop/out/jan4.csv:23`, `:261`, `:262` against `round6/design.py:115`, `:384`, `:401`).
  The connectors did not change from rev A through round 6 (`ROUNDS.md:176`, PR 653).
- J2 and the head are both female, the cable is male to male, and the five pairs match (question 7).
- IN1, IN2 and IN3 are 24 V inputs and PR 506 feeds each from a 24 V source, at about 4.4 mA each.
- IN2 is tapped at the right point, the switched side of the valve's coil.
- The safety relay's X1 output carries about 18 mA (27 mA with the optional K5) against its 100 mA.
- The 24 V cable fits its gland (8.1 mm in 4-10 mm), the board has its own 1 A fuse, and the load is about 0.1 A
  on a 10 A supply.
- The USB cable to the Pi is on a list (in A31).
- PR 506 gives the board terminals, wire numbers and core numbers for all of J1 and J4.

## 4. Could not check

- **The laser, the scan head and the analyzer as received.** No receiving note or photo of any of them is in the
  repository, so the laser's connectors, pin-outs and input levels, and the analyzer's relays, terminals and set
  point, rest on product-line documents and the seller's photos.
- **Whether the Phoenix plugs mate with the board's KEFA headers.** Pin count and pitch agree on paper; no maker's
  drawing was compared. The Jan 4 list itself marks J1's part number "not confirmed".
- **The makers' figures behind the fit checks**: the glands' clamping ranges, the cables' diameters and the
  safety relay's 100 mA were taken from the repository's files, not re-read on the makers' data sheets.
- **The off-board findings in the board study's system review** (`review/system/` on PR 653), which this audit was
  told not to open. `ROUNDS.md` points there for them.
- **Whether the base lists carry terminals for X4:27-32.** PR 506's own parts rows (W02, W04, W06) are not on the
  Jan 4 list under their part numbers; the base list buys a different make of terminal block. Counting positions
  is part of this audit's branch comparison, not of this file.
- **The earth lead's length.** The enclosure lists 1 m; the two cables on the same run need about 1.4 m each. The
  box's position in PR 506 is an estimate, so this is suspected, not measured.
- **Anything on hardware.** No board is built, and the firmware and bring-up kit are written for rev A's circuit
  (`round6/README.md:66`, PR 653).
