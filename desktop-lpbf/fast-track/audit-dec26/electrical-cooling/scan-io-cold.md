# What connects to the scan controller: cold pass (audit 6 of 8, helper B)

Written 2026-12-28 before any earlier review was opened. Scope: the cables, connectors, supplies and signals at
the edge of the round 6 board, and whether the rest of the design agrees with it. The board's own circuit is not
audited here.

**Commits read.** Round 6: PR #653, `study/scan-controller-rev-a1`, 43c39a4
(`control/scan-controller/study-rev-a1/round6/`, with `design/spec.md` and `enclosure/` on the same commit).
Wiring: PR #506, 2837a3a. Firmware and supervisor: PR #556, 6b4855a. I/O list: PR #510, bda5bdc. Bring-up:
PR #649, 24ce205. Order lists: PR #294, 499a3a4 (`shop/jan4-changes/power.csv`, `bom-full/order-rows.csv`,
`shop/out/jan4.csv`, `shop/out/order-now.csv`, `budget-35k/adds.csv`).

**Labels.** *Measured on the files*: read or computed from the repo's own tables by a script here. *Calculated*:
my arithmetic, inputs stated. *Data sheet*: the maker's document, cited. *Suspected*: not confirmed.

**Checks written for this pass** (in `checks/`, outputs in `checks/out/`):

| Script | What it does | Result |
|---|---|---|
| `scanio_pinmap.py` | Reads round 6's KiCad netlist and compares J2 pin by pin with SCANLAB's connector sheet; lists J1, J3, J4, J9 and the RS-422 parts' A/B pins | all 25 pins agree |
| `scanio_ground_graph.py` | Builds the graph of PR 506's wire list and terminal bridges and asks which 0 V groups reach the 24 V supply's minus, and through what | finding S1 |
| `scanio_coil_kick.py` | Bounds, a middle case and a transient for the voltage at IN2 when the trace-cell valve's coil is switched off with no diode | finding S2 |

Two more comparisons were run from scratch scripts in `/tmp` and are reported below: round 6 against rev A at the
board's edge, and PR 556's pin list against round 6's.

**Makers' documents read**

- SCANLAB, "hurrySCAN 20, 25, 30: Standard Connector Positions and Pin-Outs" (2021),
  <https://www.scanlab.de/sites/default/files/2020-10/pin-out-hurrySCAN-20-30mm.pdf>, page 1. It is the
  current-production sheet; the head is from 2003.
- Alpha Omega Instruments, Series 3000 Trace Oxygen Analyzer instruction manual, rev. 4.0619,
  <https://core.instrumart.com/assets/Alpha-Omega-Series-3000-Manual.pdf>, sections 2.2.3, 3.3 and 5.2.1.
- Omron G9SE data sheet, <https://www.farnell.com/datasheets/2548570.pdf>, ratings table and the terminal table.
- AutomationDirect cut sheet for S301YH16V8BD7 (GC Valves),
  <https://cdn.automationdirect.com/static/specs/cutsheet/S301YH16V8BD7_cutsheet.pdf>, page 1: 24 VDC, "Power
  Rating 10W", "18mm DIN style wiring plug".
- Waveshare, USB TO RS485 (SKU 17286), <https://www.waveshare.com/usb-to-rs485.htm>: FT232 and SP485EEN, a 200 mA
  resettable fuse and TVS parts. The page claims no isolation for this model (it does for other models).
- IPG YLR-series user guide (24-pin generation), ManualsLib copy,
  <https://www.manualslib.com/manual/1315720/Ipg-Ylr-Series.html?page=44>, Tables 4 and 5. Read only through a
  text extraction whose columns were scrambled: the pin names are usable, the per-pin electrical values are not.
  The two other copies the repo cites returned HTTP 403 to the runner. **No document for the EOS unit was found.**
- Distributor listings found by search, not opened: LAPP 53112620 (clamp range 4.5 to 10 mm), Phoenix 1757019
  and 1803604 (the 2-pole 5.08 mm and 5-pole 3.81 mm plugs).

---

## Findings, in rank order

None was rated must-fix in this pass; five are should-fix and the rest later. The final report raises S5 to
must-fix, as an arrival rule (see the second look and README section 4).

### S1. The oxygen instruments' 0 V and the Pi's ground have no wire to the control 0 V; a USB ground is the only return (should-fix)

- **Place.** PR #506, 2837a3a: `wiring/out/wire-list.csv` (nodes 201, 206, 709, 219, USB-1),
  `wiring/out/terminals.csv` (X2:5-8, X2:16, X3:39-41), `wiring/out/core-maps.csv` (`ao3000` core 2, `o2_room`
  core 2, `o2_exh` core 2), and `wiring/make_wiring.py` (X2's bridges are 1-4, 5-8, 9-10, 11-12 and 13-14 only).
- **What is drawn.** The AO3000's supply return (terminal 30) and both OX-6 supply returns land on X3:39-41
  ("0V-AI"). That group's only conductor is wire 709-1, 22 AWG, to the MCC 128's AGND, which is the Pi's ground
  (X2:16, G4's minus). G4 is fed from L and N, so its output floats. Nothing joins X2:16 or X3:39-41 to X2:5-8.
  Wire 206-5's note says the Pi's ground is "tied ... to the control 0 V at X2", but no row does it.
- **What goes wrong.** The instruments draw about 0.5 to 0.7 A from the control 24 V (AO3000 about 10 W, each
  OX-6 3 W, `control/power-budget.csv`). To get back to G1's minus that current must cross from the Pi's ground
  to the control 0 V, and the only crossings are inside USB devices. As drawn it is the USB-RS485 adapter: a Pi
  USB port, the adapter's lead, its GND terminal, then the RS-485 cable's drain wire (219-1) to X2:8. The adapter
  on the order list claims no isolation, so this path conducts and the missing wire stays hidden. Once the scan
  controller and the beat Pico are fitted, their USB grounds are in parallel with it: the Pico's USB ground to
  the board's ground to J1's 0 V core (and through R37 to the box and PE), and the beat Pico's ground wire to J4
  pin 5. So the analyzers' supply current runs in the scan board's logic ground and in USB shields, and it moves
  each time a USB plug is pulled. With one such device left, pulling its plug turns off all three O2
  instruments, the room monitor that permits argon among them (that one fails toward "no argon").
- **How I know.** Measured on the files: `checks/scanio_ground_graph.py` finds no path in the drawn conductors
  from G1's minus to G4's minus, the MCC 128's AGND or X3:39-41. With the links inside the Pi and a non-isolated
  adapter added, the path it finds is the one above (`checks/out/scanio_ground_graph.json`). The scan
  controller's own 0 V (X4:32) does reach G1's minus by wire. Data sheet: Waveshare's page for SKU 17286.
- **Smallest fix.** One 18 AWG wire from the 0V-AI group (X3:39) to X2:7, so the instruments' supply current has
  its own return. Keep 709-1 as the analog reference; it then also references the Pi's ground to 0 V at one
  point, which is what 206-5's note already says.
- **Who, when.** Whoever owns PR 506's generator (`make_wiring.py`), before the cabinet is wired (Jan 5-7).
- **Second confirmation.** On the wired cabinet, with every USB plug out of the Pi, measure resistance from X3:41
  to X2:5. Open circuit confirms the finding; under 1 Ω after the fix.

### S2. The trace-cell valve's coil has no diode, and the board's IN2 hangs on that node (should-fix)

- **Place.** PR #506, 2837a3a: wire 524-2 (X3:22 to X4:28), `scan_status` core 2, `valve_g02` to `valve_g04` in
  `wiring/out/core-maps.csv`. Round 6 `design.py`: R42 (4.7 kΩ, 1206), D42, D52, U42. PR #294:
  `shop/out/jan4.csv` row G7 (three S301YH16V8BD7 valves).
- **What is drawn.** IN2 senses the switched + side of G-04's coil. The valve on the Jan 4 list has a 24 VDC,
  10 W coil (cut sheet), so 0.42 A. Only G-01's table mentions "a flyback diode or an LED-suppressor plug" and
  leaves it to the order. G-02, G-03 and G-04 have no suppression anywhere, and no diode is on an order list.
- **What goes wrong.** When relay KA4 opens, the coil's 0.42 A has nowhere to go but the opening contact and,
  backward, the board's input (D52, then R42). The node falls at about 1.4 kV/µs and passes R42's 200 V working
  voltage in about 160 ns. If the contact gap breaks over and holds about 300 V, the node sits near -276 V for
  0.4 to 1.5 ms: 275 V across R42 (1.4 times its rating), 16 W, 7 to 23 mJ, at every switch-off. If the gap
  holds off, R42 takes all of it: up to 1.8 to 1.9 kV and 700 to 800 W peak. Over many cycles a thick-film
  resistor run this way drifts or opens. IN2 then reads "valve shut" for good and the gate never opens. Each
  switch-off is also a fast edge of some hundreds of volts on core 2 of the 12-core status cable, beside the
  beat's 3.3 V core (suspected: glitches on IN4 and on the beat Pico's pin), and in the cabinet beside the
  4-20 mA and USB wiring.
- **How I know.** Calculated: `checks/scanio_coil_kick.py` (`checks/out/scanio_coil_kick.json`). Coil power is
  the cut sheet's figure; inductance (0.3 and 1.0 H) and stray capacitance (300 pF) are estimates, and the
  bounds don't depend on them. With a diode across the coil the node stops at -0.7 V. The same sum for a 9 mA
  interface relay coil gives 42 V, which is why IN3 is not at risk.
- **Smallest fix.** A diode across each of the four valve coils, cathode on the + side. The three Jan 4 valves
  take an 18 mm DIN plug (cut sheet), so the tidy way is a DIN plug with a built-in LED and suppressor diode for
  24 VDC on all four valves; a 1N4007 under each plug's screws does the same job. Four parts on the Jan 4 list.
  PR 506's tables for G-02 to G-04 still describe ASCO coil leads in conduit and need redrawing for the DIN
  plugs in any case.
- **Who, when.** PR 506's owner for the tables; the Jan 4 list. Before the valves are first switched with the
  scan controller connected.
- **Second confirmation.** An ngspice run of the same circuit, or a scope on IN2's node with one valve switched
  by a PLC-RSC relay on the bench, with and without the diode.

### S3. Nothing on any order list makes the host beat, so permit P2 can never set (should-fix)

- **Place.** PR #556, 6b4855a: `control/xy2-100/host-beat/README.md` ("one more Pico and a USB lead ... a hub as
  well"). PR #506, 2837a3a: wire 851 and `scan_status` core 4 still read "USB GPIO adapter ... OPEN". PR #294,
  499a3a4: `shop/out/jan4.csv`, `shop/out/order-now.csv`, `bom-full/order-rows.csv`, `budget-35k/adds.csv`,
  `shop/jan4-changes/power.csv`.
- **What goes wrong.** The board lets the gate through only while IN4 sees a falling edge at least every 162 ms.
  PR 556 makes those edges with a second Pico on USB. No list carries that Pico, its lead or a hub (the Pi would
  have six USB serial devices on four ports). PR 649's bench kit needs a second Pico too. Without it the bench
  gate on Jan 12 and every later step stall for an ordering cycle.
- **How I know.** Measured on the files: no row in the five lists names a Pico (other than the PicoScope and the
  module soldered to the board) or a hub.
- **Smallest fix.** Add to Jan 4: two Raspberry Pi Picos (bench and machine), two micro-USB leads, one powered USB
  hub. In PR 506, name wire 851's source (the beat Pico's GP15) and give it a return core to J4 pin 5.
- **Who, when.** The Jan 4 list's owner, by Jan 4.
- **Second confirmation.** A person checks the lab's drawers for a spare Pico and hub; if both exist, this is
  closed without an order.

### S4. PERMIT RESET can't be reached with the lid on, and no button, hole or cable exists for it (should-fix)

- **Place.** PR #653, 43c39a4: `enclosure/README.md` (no line mentions RESET, J9, SW2 or a button); round 6
  `design.py` SW2 and J9 (`RESET_INPUT = False`, so J9 is a bare 3.3 V header). PR #506: the station's only
  RESET is the G9SE's (cores 9 and 10); no cable goes to J9. PR #556: `ftctl/scanctl.py` line 228 asks the
  operator to "press PERMIT RESET at the station".
- **What goes wrong.** The permit latch starts cleared at every power-up and after every permit drop. It sets
  only on a press of SW2 or of a button on J9. SW2 is inside a die-cast box under six lid screws. As drawn, the
  machine arms only with the lid off, and the supervisor prompts for a station button that isn't there.
- **How I know.** Measured on the files (greps of the enclosure note, PR 506's tables and the order lists).
- **Smallest fix.** A sealed 12 mm momentary push button in the box's end wall on a short twisted lead to J9, so
  the 3.3 V line stays inside the shield; add the hole to the enclosure's table before the box is machined, and
  change the prompt to "on the scan controller's box". A button at the station needs an isolated input, which
  round 6 leaves out.
- **Who, when.** The enclosure's owner; before the 1590D is machined and on the Jan 4 list.
- **Second confirmation.** Walk PR 556's `arm()` prompt on the assembled box at the bench gate.

### S5. The laser's real interface is unknown, and two things at the board's edge depend on it (should-fix in the cold pass; must-fix in the final report, as an arrival rule)

- **Place.** Round 6 `design.py`: J3 (GATE_OUT from U27 on the unregulated +12V_L through R34 100 Ω; AOUT through
  R29 49.9 Ω). PR #506: `laser_status` cores 1-8, `interlock`, `laser_serial`. `parts.csv` L1 (PR #294): an
  IPG YLR-400-SM-EOS built in February 2015, with INTERLOCK, RESET, MODULATION INPUT (BNC), RS-232 (DE-9) and
  ANALOG CONTROL (DA-15) on its panel.
- **What goes wrong.**
  1. Every level and pin in the design comes from IPG's guide for the 24-pin laser, which this unit is not. The
     board's gate is a fixed 12-14 V with no 5 V option. If the EOS unit's BNC input is a 5 V input with a clamp,
     the first connection pushes tens of mA into it.
  2. `laser_status` assumes Error/Ready, PS Active and Emission ON outputs and remote key and START inputs. If the
     EOS panel has none of them, the red and amber stack lights, the station's EMISSION lamp and the supervisor's
     `LASER_PS_ACTIVE` input have no source, and `arm()` waits forever at "Press LASER START".
- **How I know.** Data sheet for what the generic guide says (Modulation +/-: "5-24 VDC"; Analog Input: "1-10 VDC =
  10-100 %"; its return is separate from the digital common). Suspected for the EOS unit: no document found.
- **Smallest fix.** Ask IPG for the interface description for this serial number now. Until it is in hand: read the
  BNC input's current against voltage from 0 to 5 V with a bench supply limited to 10 mA before J3 is plugged in,
  and don't cut `laser_status` or buy the laser-end plugs. The Jan 4 change list already holds the DA-15, BNC
  and M12 lines until the rear-panel photos.
- **Who, when.** Sterling (IPG takes the request from the owner), this week; the measurement at the unboxing.
- **Second confirmation.** The rear-panel photos and the continuity checks already planned in
  `control/README.md` section 5.

### L1. The status cable doesn't fit the box's gland (later)

PR #506 gives `scan_status` as 12 x 20 AWG shielded, 11.4 mm across. The enclosure's STATUS IN gland is a LAPP
SKINTOP MS-SC-M 16x1.5 (53112620), whose clamp range is 4.5 to 10 mm in distributor listings. An M20 gland
probably won't fit beside the 24 V gland: its hex is about 24 mm and the two centers are 22 mm apart (estimate).
Measured on the files. Fix: a shielded cable of five or more cores under 10 mm for this run (five cores are
used). Also settle the shield: PR 506 says the box end is "not connected", and the enclosure's EMC gland bonds
it there. Who: PR 506's owner, before the reel is cut.

### L2. The laser harness from J3 is a $20 line, not a design (later)

One M16 EMC gland has to pass both the gate and the 0-10 V, and the far end is a BNC and a DA-15. A made-up BNC
lead doesn't pass the gland and two cables don't seal in it. Name the cable (two individually shielded pairs, 4.5
to 10 mm), a solder or crimp BNC plug for it, the DA-15 and its hood, and where the shield ends at the laser.

### L3. The board adds a second 0 V to PE bond (later)

R37 (0 Ω, fitted) ties the board's ground to the box, and the box has a PE stud. The cabinet already bonds 0 V to PE
at X2:8, and PR 506 calls that the single bond. With both, a broken 0 V core goes unnoticed because the PE wire
carries the board's return. Fit R37 as 1 MΩ with C51 on the installed boards, or record the second bond as intended.

### L4. The head's plugs: one gender is still "to suit" (later)

SCANLAB's sheet gives DIGITAL IN as a 25-pin female and POWER IN as a 9-pin male. The Jan 4 change list has the
two DB-25 males right. The DE-9 for POWER IN must be a socket part; row B0049 says "gender to suit" with no part
number, and the change list doesn't fix it. Three contacts a rail carry 2 A each at the 6 A peak, inside any
D-sub contact's rating. PR 506's `pm15` row still draws the old 3 x 1.5 mm² cable.

### L5. 15.0 V at the supplies is under 15 V at the head (later, for the power side)

Three 20 AWG cores a rail over 2.53 m, plus 1.1 m of 14 AWG in the panel, is 37.5 mΩ a conductor. At a 6 A peak
the head sees 14.55 V from a 15.00 V supply (calculated; the change list's own figure is 0.3 V for the cable
alone). The repo quotes SCANLAB's requirement as ±(15 + 1.5) V. `cad/out/electrical.md` already tells the
builder to raise the HDR-150-15s, so this is known: set each to about 15.8 V and measure at the head's plug.
(Superseded by E3 in the final report: 15.90 V, and on these lengths capacitors at the head's end as well, once
the supply's own dip on a load step is counted.)

### L6. The trace analyzer's "O2 OK" contact: the manual's answer to PR 506's open item (later)

Data sheet (manual 2.2.3, 3.3.1): alarm 1 is COM 26, NO 27, NC 28. Fail-safe is DIP switch SW6-1, **off as
shipped**, and with SW6-8 on (also as shipped) the analyzer ignores the switches and boots from its battery-backed
memory. In the default state a dead analyzer leaves NC to COM closed, which would read as "O2 OK". Wire COM 26
and NO 27, set alarm 1 as a high alarm with fail-safe on, then pull the analyzer's power and check that IN1's LED
goes dark. The relay is a 10 A part switching 4 mA; if it reads open when it shouldn't, add a load resistor.

### L7. IN4 is a 5 V input on a 24 V terminal strip (later)

Wire 851 brings the beat to X4:30, between 24 V terminals. 24 V there puts 48 mA in the opto (50 mA absolute
maximum) and 1.1 W in a 0.25 W resistor, and 24 V on the beat Pico's pin. Take the beat Pico's pair straight to
the box, or tag X4:30 "5 V max".

### L8. The Pico's USB lead into the cabinet is only "suggested" (later)

The enclosure note suggests the old Ethernet gland. Its clamp range is 6-12 mm and a USB lead is about 4 mm; only
the micro-B end passes the gland. The box's USB cutout also needs a slim micro-B overmold (11 x 8 mm or less).
PR 506 has no row for this cable.

### L9. Two DE-9 plugs that must not be swapped (later)

The ±15 V cable ends in a DE-9 socket. If the laser's RS-232 port is a DE-9 plug, that cable fits it and puts
+15 V on the port's ground pin. Tag both ends.

*Added in the retry run (Dec 29), worked pin by pin:* on a DE-9 plug wired as usual for RS-232, pin 5 is signal
ground, 2 receive, 3 transmit, 4 DTR, 7 RTS. The head's cable has +15 V on 4, 5 and 9, the midpoint on 3, 7 and 8,
and -15 V on 1, 2 and 6 (SCANLAB's sheet). Most of that an RS-232 port survives: ±15 V on its inputs is inside the
standard's ±25 V, and its drivers are short-circuit proof. Pin 5 is the problem. Once E3's bond ties the midpoint
to PE, and if the laser ties its signal ground to its chassis (usual, not known for this unit), +15 V on pin 5 is
a short from the head's supply through the laser's signal ground to PE, at the supply's overload current (9 to
11.5 A, Mean Well's 105 to 135 %) until it drops into hiccup. Without E3's bond there is no return and nothing
flows, so the bond E3 asks for is what turns this mistake into a fault inside the used laser. It is still rated
later, because it takes a mistake with a cable that runs to the gantry, and the laser's port may be a socket,
which the head's cable cannot enter (the change list hedges both ways: a straight extension and a null-modem
adapter). But read the laser's DE-9 gender on arrival (it is already step 1 of this week's list) and, if it is a
plug, label both cables before either is made up.

### L10. The I/O list has no rows for the scan controller's edge (later)

`control/io-list.csv` (PR 510 and PR 556) has no rows for J4's three status inputs, the beat or J1's feed. PR 506
and the board agree with each other, so nothing is wrong today; the list is just not the place to look them up.

---

## Checked and found in agreement

- **J2 against SCANLAB's sheet:** all ten used pins match in name and polarity (CLOCK 1-/14+, SYNC 2-/15+, CHAN1
  3-/16+, CHAN2 4-/17+, STATUS 6-/19+); pins 7-13 and 20-25 are unconnected on the board; pins 5 and 18 carry nets
  but nothing drives them (U37 and D24 not fitted); the shell is on CHASSIS. Each driver's A output is on the "+"
  pin (`checks/out/scanio_pinmap.json`). A straight-through 25-wire stand-in cable is therefore safe to plug in.
- **The XY2-100 cable on the Jan 4 change list:** pairs 1/14, 2/15, 3/16, 4/17 and 6/19, male at both ends, 10 ft
  against 2.45 m needed.
- **The head's POWER IN against PR 506:** +15 V on 4, 5, 9; 0 V on 3, 7, 8; -15 V on 1, 2, 6 (X2:10, 12, 14),
  as on SCANLAB's sheet.
- **Round 6 against rev A at the edge:** J1 to J4, J9, the Pico's pins and every part between a connector and
  the first chip have the same pins, values and part numbers. PR 506, PR 556 and PR 649 were written against rev
  A and still fit.
- **PR 506's X4:27-32 against round 6:** IN1 to IN4 on J4 pins 1-4, 0V_F on pin 5, J1 pin 1 +24 V and pin 2 0 V.
  Names, order and polarity agree.
- **PR 556's firmware against round 6:** the pin list agrees (GP0, 1, 2-9, 10-15, 20, 22, 26, 27). IN1 to IN3
  are read inverted (`main.c` lines 111-113), which matches the optocouplers: energized is low is OK.
- **PR 649's checklist:** its J1 and J4 pins (O2 on 1, valve on 2, safety on 3, beat on 4, return on 5; J1
  + on 1) are round 6's.
- **The mating plugs:** Phoenix 1757019 (2-pole, 5.08 mm) and 1803604 (5-pole, 3.81 mm) are what the change
  list says they are. 1803594 was not found by the search.
- **SAFETY_OK:** the G9SE's X1 is a PNP output, 100 mA, "the same logic as Safety outputs" (data sheet). Its loads
  here are about 13 mA. A cut wire reads as not OK.
- **IN1 to IN3:** about 4.2 mA at 24 V (calculated); a cut wire or dead supply reads as not OK on each. The
  reverse diode sits ahead of both LEDs, so a reversed input puts 0.7 V on them.
- **Laser mode before emission:** PR 556's `arm()` reads the laser's status and requires modulation and analog
  control before it sends EMON.
- **Cabinet 24 V off with the laser on:** the board's isolated supplies are off, and J3's gate and 0-10 V sit on
  10 kΩ and 100 kΩ pull-downs.
- **Head status:** read every frame. The check rejects an all-zeros and an all-ones frame (`xy2_core.c` line
  812), so a dead head or a pulled cable faults whichever way the line sticks (read in the source, not run).

## Where this pass was not fully cold

- PR 556's host-beat README cites an earlier review by finding number for the missing beat source and for the
  count of USB devices. S3 is still open on the order lists either way.
- A grep for "J9" hit `study-rev-a1/ROUNDS.md`, which lists the reset with the lid on as open. I did not read
  that file further.
- A commit title on PR 653 mentions the coil sums for IN2 and IN3. S2's numbers are from my own script.

## Not checked, and why

- The EOS laser's pins, levels and connectors: no public document.
- The 2003 head's own manual: only the 2021 connector sheet was found, so the supply current and ripple limits
  are the repo's figures, not re-read.
- Phoenix's page for the PLC-RSC relay (2966171) refused the runner (HTTP 403). A search summary of it lists a
  freewheeling diode and reverse-polarity protection on the coil side; not read directly.
- Whether the Waveshare adapter's GND terminal is the USB ground: inferred from a page that claims no isolation,
  not measured.
- The D-sub hoods' shield clamps and the stand-in cable's listing: not opened.
- Left unopened on purpose: `study-rev-a1/review/`, `round6-review/`, `round6/adversarial/`, `round6/checks/`,
  `round6/circuit-checks/`, `round6/part-checks/` and `ROUNDS.md` (I could not tell which of these are reviews).

## For the other audits

- **Power side:** no fuse or breaker sits between the 10 A 24 V supply and the 18 to 22 AWG field wiring; J1's
  20 AWG feed is one case. The ±15 V midpoint (X2:11) has no bond to 0 V or PE in the wire list. Wire 206-1
  carries +5 V under the Pi's 0 V node number (206; the +5 V node is 205).
- **Firmware:** STATUS is sampled 100 ns after CLK's rising edge. The round trip through two isolators, an SP3485
  driver and receiver and 3 m of cable sums to roughly 126-290 ns from data-sheet delays (the head's own delay is
  a guess), so the margin at the short end is thin (suspected).
- **Safety:** if the EOS laser has no Emission ON output, the emission lamps have no source (S5). The INTERLOCK
  and RESET M12 pins are unread.
- **Gas and monitoring:** L6's relay setting; the analyzer's status relay (17-19) is unused; the three Jan 4
  valves have DIN plugs where PR 506 draws conduit and a junction box (S2).

---

## Second look at S1 to S5 (the audit's lead, separately from the pass above)

- **S1, confirmed.** Before reading this file I traced the same nodes by hand in the wire list (every wire on
  X2:5-8, X2:16 and X3:39-41, and nodes 201, 206, GND and 709) and found the same gap: nothing joins X2:16 or
  X3:39-41 to X2:5-8. The graph script was then rerun and gives the same path through the USB-RS485 adapter.
  *Added later:* the same gap matters more in a fault. A short across one oxygen instrument's 24 V, at the
  instrument or in its cable, returns the same way: wire `709-1` (22 AWG), the analog board's ground, the Pi and
  the USB cable to the adapter. The 24 V supply gives 15 A for 3 s, or more for 2 s, before it shuts down (Mean
  Well). Wire `709-1` survives that; a USB cable's 28 AWG ground wire would see about eight times what it
  survives, and a 24 AWG one about 1.3 times (I²t against k²S², `checks/elec_conductor_protection.py`). The
  cable's braid shares the current, and the board's traces are thinner still. With the wire from X3:39 to X2:7
  in place, the fault current takes that wire instead.
- **S2, confirmed by hand.** A 24 V, 10 W coil carries 0.417 A (57.6 Ω). If the contact gap holds about 300 V, the
  node sits at 24 - 300 = -276 V while the current decays: t = (L / R) ln(1 + 24 / 276), which is 0.43 ms for
  0.3 H and 1.45 ms for 1 H, with about 275 V across R42 (16 W). If the gap held off altogether, 0.417 A through 4.7 kΩ
  would be 1.96 kV. These are the script's figures.
- **S3, confirmed, with one addition.** PR 556 (6b4855a) does carry three Pico 2 H boards (`control/xy2-100/bom.csv`
  row X01, `bom-full/order-rows.csv`), but that row is marked "not on the order list". Moving it onto the Jan 4
  list, with a powered hub and two leads, closes this.
- **S4, confirmed.** PR 653's `enclosure/README.md` has no line for a reset button, J9 or SW2; PR 556's
  `ftctl/scanctl.py` (line 228) prompts for "PERMIT RESET at the station" and its own comment says the board's SW2
  is inside the box. *After the comparison with the earlier reviews:* the board's own review had already decided
  where the button goes: at the operator's station, reaching J9 through an optocoupler inside the box
  (`study-rev-a1/ROUNDS.md`, item 11: "The button belongs at the operator station, not on the box wall"; the
  whole-machine review's reason is that the press comes between two other station presses). Round 6 does not
  have the isolated input that round 4 tried (`RESET_INPUT = False`). So the station route needs four things that
  are on no drawing or list: the button, a core to the box, an optocoupler inside the box and a hole or gland.
  The button in the box's wall is the fallback that needs only the hole. Either way the hole has to be in the
  enclosure's table before the box is machined.
- **S5, still suspected, and rated must-fix as an arrival rule in the final report.** The whole-machine review
  rated it that way (its S6), and the rule costs nothing: nothing from J3 is plugged into the laser until the BNC
  input's current has been read against voltage from a bench supply limited to 10 mA. Two more searches found no
  document for the EOS unit. PR 649's checklist confirms the
  gate is "0 to 11-13 V" (`bring-up/CHECKLIST.md` step 5), and no step in it measures the laser's input before J3
  is plugged in. That measurement is the fix.
