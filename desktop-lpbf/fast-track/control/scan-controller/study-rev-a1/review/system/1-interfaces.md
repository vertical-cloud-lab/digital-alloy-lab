# Item 1. The interface table: what is on the other end of every pin

**Answer: no pin has a confirmed match yet, because no part at the other end has been opened or measured, and
several are not bought. On paper, 6 signals match a document for the real part, 6 rest on a sibling
product's guide, 3 have nothing at the other end, and 5 mismatches need a change somewhere. None of the five needs
a change to the board, but two have a board option (S4 and S6 in the [README](README.md)).**

**State after PR 556's fixes of Dec 25 (added 12:56 UTC).** This item describes the branches as they stood on the
morning of Dec 25, with PR 556 at `efac29e0`. Between 11:48 and 12:41 UTC a run on PR 556 fixed the program's
side of S1 to S5, S11, S12 and B1, and I re-ran each fix. The [README](README.md)'s first table has every
finding's state now. For this item nothing changes at the far ends: the parts are no nearer, and the host beat's
source is now chosen (a spare Pico on USB) but is on no parts list and has no return wire in the plan.

The line-by-line evidence, with every file and line, is in [`evidence/other_ends.md`](evidence/other_ends.md) (a
helper agent traced each pin through the wiring plan, the safety notes, the code and the purchase lists; I
spot-checked the rows I lean on, named under "How I checked") and in
[`evidence/laser_head_public.md`](evidence/laser_head_public.md) (the makers' public documents). This file is the
short form with a verdict per signal. Labels are the README's.

Whose finding: **[M]** mine in this review. **[I]** the installed review (`../installed/`). **[F]** the Dec 23
machine-fit review (`../../../review/2026-12-23/machine-fit/`). I repeat theirs only where the row needs it.

Verdicts: **match** (a document for this part agrees), **sibling** (it agrees with a guide for a related part
only), **nothing there** (no part, wire or program on the other end), **mismatch**, **no source**.

## 1. Where the other ends stand

| Other end | State on Dec 25 (document) |
|---|---|
| Laser, IPG YLR-400-SM-EOS (built 2015, used) | bought, in transit, due Dec 28-31. No manual or pin-out for this unit. Its panel has INTERLOCK and RESET (M12), MODULATION INPUT (BNC), RS-232 (DE-9) and ANALOG CONTROL (DA-15) |
| Scan head, SCANLAB hurrySCAN 25 (built 2003, used) | bought, due Dec 24. "No cables or manual"; the seller did not test it. XY2-100 is "likely", to confirm |
| Trace O2 analyzer, Alpha Omega Series 3000 (used) | bought, due Dec 23. Its stored alarm configuration is unknown |
| Head's ±15 V supplies, 2 × Mean Well HDR-150-15 | not ordered ("pending") |
| 24 V control supply (Mean Well SDR-240-24), safety relay, switches, the Pi, cables and plugs | on the Jan 4 list, not bought |
| Sample valve G-04, percent-O2 sensor G6 | the valve is on the Jan 4 list; the sensor is deferred (S8) |
| Host heartbeat adapter, the board's RESET button | on no list (S1, S4) |
| The board itself (added 12:09 UTC) | not on order. Five were ordered on Dec 18; the order was "cancelled and refunded Dec 21", and the budget gives "about 7-10 working days after the new order" (`budget-35k/README.md` row A30 on PR 294's branch, Dec 23). One is for FT-1, one for the bench, three are spares |
| The board's three mating plugs, the lead from J3 to the laser, the laser's M12 mates, a USB to RS-232 set (added 12:09 UTC) | on the Jan 4 change list since the Dec 19 shop review found them on no list (`shop/jan4-changes/power.csv`). The lead and the M12 mates wait for photographs of the laser's rear panel. J4's plug is listed as 5-pin |

## 2. The table

Times on the board's side are simulated (`sim/spice/README.md`); laser figures marked "sibling" are from IPG's
generic YLR guide, which is not this unit's (S6); head figures marked "sibling" are from SCANLAB's hurrySCAN 10
manual and its current hurrySCAN data sheet.

### J1, power

| Pin | Board side | Other end, as planned | Unplugged, or other end off | Verdict |
|---|---|---|---|---|
| J1-1 `+24V_IN` | 24 V; on at 12.4 V, off at 11.6 V; fuse F1 1 A; a diode blocks a reversed feed; draws 0.1-0.16 A (estimate) | Cabinet terminal X4:31, from the bridged +24 V field group, 18 AWG then about 1.4 m of 20 AWG. Supply: 24 V, 10 A, 15 A for 3 s (data sheet). The E-stop does not cut it. Breaker Q3 on the mains side only | The board's 5 V rail is off. With USB in, the Pico and the 3.3 V logic stay up on USB; the head and laser sides are dead, the gate is low | **match** for level and load. **To check [M, from the trace]:** no DC fuse or breaker between a 10 A supply and the 20 AWG lead; F1 protects the board, not the lead. Whether the wiring code asks for one is for the electrician's review of PR 506; I did not read it |
| J1-2 `GND` | logic 0 V | X4:32, in one twin ferrule with J4-5 | as above | **match**. The board's R37 makes a second 0 V to PE bond **[F]** |

### J2, scan head (DB-25)

| Pin | Board side | Other end | Unplugged, or other end off | Verdict |
|---|---|---|---|---|
| 14/1 CLOCK, 15/2 SYNC, 16/3 CHAN1, 17/4 CHAN2 | RS-422 from 3.3 V drivers, 2 MHz clock, 20-bit frames, sent all the time the firmware runs | hurrySCAN 25 DIGITAL IN, same pin numbers on SCANLAB's current data sheet | Head with no clock or bad frames: SCANLAB's manuals do not say what the mirrors do. They warn that the beam may go "in an unintended direction" when the head's power fails | pins: **sibling** (the current sheet; this head is from 2003). Receiver levels, termination, protocol: **no source**. Arrival check before anything else |
| 18/5 CHAN3 | not driven (U37 not fitted) | "only with the optional z-out, otherwise do not connect" | - | **match** |
| 19/6 STATUS (input) | 120 Ω, biased to read 1 when idle | the head drives it | Board reads all ones with the cable out or the head off. As PR 556 ships, the firmware takes that as "head OK" (S2) | pins: **sibling**. Bit layout: **sibling**, and two makers' tables swap the X and Y bits. **Mismatch [M]: S2** |
| 7-13, 20-25 | not connected | "do not connect" | - | **match** |
| shell | chassis; 1 MΩ and 4.7 nF to the head-side 0 V | the cable's braid, then the head's shell | - | **no source** for the head's shell or supply 0 V to its housing; where the braid lands is not decided **[I]** |

Not a board pin, but it decides whether the other end of J2 is alive:

| Item | What the head's maker asks (sibling manual) | As planned | Verdict |
|---|---|---|---|
| ±15 V supply | "balanced source of ±(15+1.5) V"; ripple "should not exceed 10 mV" peak to peak; "only use a power supply with soft start" | two Mean Well HDR-150-15 in series, ripple 120 mV peak to peak max (data sheet), not ordered | **mismatch [M]: S9 below** |
| Power order | "Power for the scan head must be applied only when the control (PC, RTC ... and control software) are active", or the beam "might be deflected in an arbitrary direction"; and power off before unplugging either cable | breakers Q2 (head) and Q3 (24 V) are separate, and the planned first power-up closes Q3 before Q2. Nothing enforces the order afterwards. With Q3 off and Q2 on, or while the Pico restarts or is being flashed, the head is powered with no frames | **no rule written [M]:** add "Q2 last on, first off; Q2 off before the Pico is flashed or J2 is unplugged" to the operating steps (item 6). The laser is dark in all those states, so this protects the mirrors' drives, not people |
| What cuts it | - | Q2 only. Not the E-stop, not the safety relay | by design: after an E-stop the mirrors stay held |

### J3, laser

| Pin | Board side | Other end | Unplugged, or other end off | Verdict |
|---|---|---|---|---|
| J3-1 `GATE_OUT` | 12 V through 100 Ω, active high; 10 kΩ holds it low with the board off | MODULATION INPUT, a BNC. Sibling: "5 to 24 VDC, 6 mA, 20 µs", needs modulation mode enabled, "not intended to be used for functional safety" | Laser's input left open: not stated anywhere. Board off: low | **no source** for this unit (S6). **Mismatch [M]: S3**, nothing checks the mode. The firmware's README still says "a 5 V CMOS inverter" (document) |
| J3-2, J3-4 `GND_L` | one net for both returns, floating from chassis on rev A | BNC shell; the DA-15's analog common. Sibling: two separate isolated groups | - | **no source**: whether the BNC's shell or the analog common is tied to the laser's chassis. If both are, the board joins them at a second point. Arrival check: each to chassis, laser off |
| J3-3 `AOUT` | 0-10 V; clamped to about 0.1 V (104 mV or less, simulated) when the board's ARM drops | ANALOG CONTROL, a DA-15, pin not mapped; whether this unit has an analog input at all is an arrival check. Sibling: 1-10 V = 10-100 %, 1 mA | Below 1 V or open: IPG's guide does not say. FT-1's I/O list says "below 1 V the laser holds its 10 % minimum" with no source | **no source**. **[M]** If the I/O list is right, 0 V on this pin is 40 W, not dark, and the clamp is not a way to end light. It matters if the gate is ignored (S3) or stuck on ([item 3](3-beam-stopped.md), section 2a, added 13:38 UTC). Arrival test: gate high, 0 V, read the power |
| - | - | The lead from J3 to the laser is on no wiring table and is not ordered **[I]** | - | **nothing there** yet |

Laser signals that do not touch the board, for the sequences in item 2:

| Signal | Path | Note |
|---|---|---|
| Emission on and off | RS-232 from the host only (`EMON`, `EMOFF`). The hardware emission-enable input is not wired | After a host crash the gate is low but the laser stays enabled until a person acts (item 2) |
| Interlock loops | the safety relay's two contacts, straight to the laser | The cable's laser end is open until the unit arrives. Sibling: off within 500 ms |
| Status outputs | to the cabinet and the Pi, if this unit has them | Their common is tied to the cabinet's 0 V |
| Remote key, START | the key switch's third contact; the station's START button | START may be the RESET connector on this unit (document) |

### J4, status inputs

| Pin | Board side | Other end | Unplugged, or other end off | Verdict |
|---|---|---|---|---|
| J4-1 IN1, O2 OK | 24 V input, about 4 mA, 4.7 kΩ and two LEDs, a diode for reversed inputs. Permit P1 drops 41-201 µs after it falls | One alarm relay of the trace analyzer, switching the cabinet's 24 V. Which relay, which contact and which set point: open in the wiring plan | Unplugged: reads "not OK". Analyzer off: depends on its fail-safe setting, factory default off, and on a stored configuration nobody has read **[I]** | **no source** for the contact. Three things beyond [I]'s fail-safe point, **[M]**: the analyzer's own instrument-fault relay is not wired, so a failed cell that reads low keeps P1 true (the cable has five spare cores: put that contact in series); the relay and the supervisor trip at the same 1,500 ppm (item 5); and P1 is true as soon as the valve opens, while the cell still holds the argon it was sealed with (see note 1) |
| J4-2 IN2, sample valve | as IN1 | The + side of valve G-04's coil, switched by relay KA4 from the Pi | Reads "valve shut". Pi off: 0 V. At the Pi's boot the driver module's output is not stated | **match** for level. It senses the command, not the flow. **Mismatch [M]: S8**, the valve's only trigger is a sensor the budget defers. The coil's suppressor that [I] asked to make required is written in the wiring plan for valve G-01's plug only; G-04 has flying leads in a lever splice, so it needs a diode there |
| J4-3 IN3, SAFETY_OK | as IN1; read by firmware only, every 1 ms | The safety relay's auxiliary output X1 (a transistor output, 100 mA, "not a safety output"), shared with K3's coil (9 mA, data sheet), the Pi's input and IN3 (about 5 mA each, estimates) and the door sign's relay if fitted: far under 100 mA | Reads "chain open": the firmware stops the list and refuses to arm | **match**. X1's delay behind the safety outputs is not given (**no source**), so the "17 ms" in item 2 is an estimate. Documents written for the RTC4 call this path a hardware stop (S7) |
| J4-4 IN4, host beat | 3.3-5 V logic only, 470 Ω, 20 Hz or more. Permit P2 drops 162-333 ms after the last edge | Wire 851 from "(USB GPIO adapter, issue 549)": no part, no program | Reads "no beat": the latch cannot set | **nothing there [M]: S1**. A 5 V-only input on the 24 V strip beside the +24 V terminal **[F, I]**. The design script still says "10 Hz or more"; at 10 Hz one missed beat can drop P2 (document) |
| J4-5 `0V_F` | return of the four inputs | X4:32, the cabinet's 0 V | all four read false | **match** |

Note 1. The supervisor counts the purge as done only after the cell has sampled for 90 s (an estimate in
`ftctl/config.py`), because "a cell left sealed in argon after the last vent reads low until the box's gas reaches
it". The board's P1 has no such delay. So from the moment the valve opens until the cell has caught up, with the
box near 1.5 % O2, ten times the trip point, the hardware permit reads "O2 OK". The fix is in S4's fix, not on the
board: the supervisor asks for the board's RESET only after its own purge test has passed, and nobody presses it
earlier. Later; it belongs in `control/custom-control/gate-permit-board.md` as a stated limit of P1.

### J9, USB, chassis

| Pin | Board side | Other end | Unplugged | Verdict |
|---|---|---|---|---|
| J9 RESET | closes a 3.3 V logic node to logic 0 V; no series resistor | no button, no hole in the box, no part, no wire **[I]** | RESET only from SW2 inside the closed box | **nothing there**. **[M]: S4**, every build needs a press and the supervisor has no step for it |
| Pico's micro-USB | USB serial; the firmware stops the list 250 ms after the last valid packet | The host. Three answers: a Windows PC (the supervisor, PR 500, PR 506, PR 510), the Pi (the budget: "no Windows PC on hand", the board's spec), a laptop (bench). The cable is on no wiring table and has no gland **[I]** | list stops after 250 ms; the Pico runs on | **mismatch [M, from the trace]: S10 below**, the documents and the code disagree on which computer runs the supervisor |
| Box stud, MH3, shields | chassis; logic 0 V to chassis through R37 | a 4 mm² strap to the cabinet's PE, in no wire list **[I]** | - | two shield rules: the wiring plan lands every shield at the cabinet only, the box ends them all round at its glands **[I]** |
| J6, J7 | not fitted | - | - | **match**. PR 510's README section 15.3 plans a PicoScope on J7's two pins later; the header then has to be fitted by hand |

### The safety relay, the door and the contactors

The board has one connection to this circuit: IN3, above. Nothing from the board goes back into it. The lid and
beam-tube switches, the E-stop and the key open the safety relay; its two contacts open the laser's loops; the
E-stop's third contact drops the heater contactor K1. K3 has nothing to stop with this board in ([item 4](4-safety-split.md)).
The room O2 monitor's relay is in series with the argon valves' coils and does not reach the board.

## 3. The count

| Verdict | Signals |
|---|---|
| match (6) | J1 level and return, CHAN3 and the unused J2 pins, IN2's level, IN3, `0V_F`, J6/J7 |
| sibling's document only (6) | the four XY2-100 output pairs (as one), STATUS pins and bits, the gate's level, the gate's and analog returns, `AOUT`'s scale, the interlock's 500 ms (not a board pin) |
| nothing at the other end (3) | IN4's source (S1), J9's button (S4), the J3 lead |
| mismatch (5) | head status check off by default (S2); laser mode not confirmed (S3); the sample valve's trigger deferred (S8); the head supply's ripple (S9); which computer is the host (S10). A sixth, the missing DC fuse, is a wiring-plan item |
| no source at all | 33 items, listed in `evidence/other_ends.md` section D. The ones that can hurt: what the laser's gate and analog inputs do when open or below 1 V; what the head does with no clock; the analyzer relay's stored configuration; X1's delay |

## 4. Two more findings from the table

### S9. The planned head supplies have twelve times the ripple the head's maker allows (should-fix; a purchase not yet made)

- **Where:** `budget-35k/bought.csv` row L6 (2 × Mean Well HDR-150-15, "pending"); PR 506's terminals X2:9-14.
- **What goes wrong:** SCANLAB's manual for the hurrySCAN 10 asks for a balanced ±15 V source whose ripple "should
  not exceed 10 mV" peak to peak, with soft start. The HDR-150-15's data sheet gives 120 mV peak to peak max.
  Supply ripple can reach the mirrors as jitter. If it does, the symptom is a noisy track, and the first suspects
  will be this board, its cable and its firmware. Two separate supplies in series also each start in their own
  time, so one rail can lead the other at switch-on; the manual does not say what the head does with one rail (my
  reading of "balanced" is symmetric rails).
- **How I checked, two ways:** the manual's lines are quoted in `evidence/laser_head_public.md` (H4), and the HDR's
  figure in `../installed/sources/FACTS.md` line 582. Then I went to the makers: Mean Well's HDR-150
  specification, downloaded, gives "RIPPLE & NOISE (max.) 120mVp-p" for the HDR-150-15, measured at 20 MHz
  bandwidth; and page 23 of the hurrySCAN 10 manual, fetched again, has "a balanced source of ±(15+1.5) V with a
  maximum current of 3 A per pole", "The residual ripple of the power source should not exceed 10 mV" and "Only
  use a power supply with soft start".
- **How sure:** medium. The manual is for a smaller sibling of the lab's head, and a data-sheet maximum is not
  what a given unit shows.
- **Smallest fix:** since the supplies are not ordered, order a linear or low-noise ±15 V supply instead (a
  dual-output unit also settles the "balanced" point), or keep the HDRs and add an LC filter per rail and measure
  the ripple at the head's connector before the head is plugged in. Goes to PR 294's thread (row L6).

### S10. The documents and the code disagree on which computer runs the supervisor, and nothing follows through on the one that exists (should-fix; a decision)

**Corrected twice, last at 11:24 UTC.** The title first read "No document or code puts the supervisor on a
computer that exists". That was wrong. PR 510, which I had only skimmed, decides it and writes it down in three
places: `control/recovery.md` ("What runs where": "The Pi 5 runs `ftctl` itself", beside its I/O node as a service
at 127.0.0.1:5055), `control/README.md` section 15 ("runs on the Pi 5 beside its I/O node") and section 15.3, which
also asks for the USB serial ports to be opened by serial number (`/dev/serial/by-id/...`; point 7 of
[item 5](5-software.md) section 4 is theirs first). What is left of this finding:

- PR 510 is not merged, and PR 556's and PR 506's documents still describe a PC, so the wiring plan has no USB lead
  from the Pi to the board.
- The code's defaults have not followed: the laser on `COM3` on both branches.
- Nobody has counted the Pi's USB ports. PR 510 itself adds the piston's Teensy on USB serial; neither its README
  nor its `recovery.md` mentions a hub (searched).

- **Where:** `ftctl/hw/pinode.py` and `ftctl/config.py` (the supervisor runs on a Windows PC, talks to the Pi over
  Ethernet, and opens the laser on `COM3`); `budget-35k/decisions.csv` row 30 ("the scan controller board drives
  the head from the Pi", "no Windows PC on hand"); the board's spec and box parts list ("Pi to the Pico 2").
- **What goes wrong:** the board's USB cable, the heartbeat adapter (S1), the laser's serial adapter and the
  driver's port name all hang on which computer runs `ftctl`. If it is the Pi, the supervisor and the I/O node
  share one small computer, whose 5 V supply holds up for 12 ms against the 24 V supply's 20 ms (document: PR 500's
  `install/ups.md`), and whose four USB ports would carry five devices: the board, the laser's serial adapter, the
  heater controllers' adapter, the stage and the beat adapter (my count from the trace's list), and a sixth,
  PR 510's piston Teensy. So a hub, which
  nobody has chosen, and which the firmware's own failure table lists as a risk ("hub reset by EMI"). If it is a
  PC, one has to be found, and the USB lead to the board has to leave the cabinet area.
- **How I checked:** the trace's section 6, and I read `pinode.py` lines 1-5 and the budget row myself. PR 556's
  own defaults show it in one code base: the laser on `COM3` (`config.py` line 225), a Windows name, and the scan
  board on `/dev/ttyACM0` (`hw/xy2.py` line 730), a Linux one.
- **How sure:** high that the documents disagree.
- **Smallest fix:** PR 510 has decided it; carry that into PR 506's wiring plan (the board's USB lead, the beat
  adapter) and the defaults, and draw the Pi's USB tree: six serial devices on four ports, the scan board on a
  port of its own. No change to the board either way.

## 5. How I checked, and what I did not

- I read these myself: PR 506's `wiring/out/core-maps.csv` rows for `valve_g01`, `valve_g04`, `ao3000` and
  `scan_status`, and `make_wiring.py` lines 353-370 and 457-459; the board's input network in `design/spec.md`
  section 6; `ftctl/supervisor.py`, `config.py` and `hw/pinode.py` on PR 556's branch; `budget-35k/decisions.csv`
  rows 16 and 30; the installed review's `CABLES.md`; and IPG's guide, which I downloaded (S6).
- Everything else in the table is the helpers' reading, with file and line in the two evidence files.
- I did not read the makers' PDFs for the analyzer, the supplies or the safety relay, PR 505's procedure drafts,
  or anything about the parts as delivered. Nothing was measured.
- **The board's side of the tables, checked against the board files (added 14:24 UTC).** The "Pin" and "Board
  side" columns came from the board's description. In the three `.kicad_pcb` files (the ordered board's, round
  2's and round 4's), every pad of J1, J2, J3, J4 and J9 carries the net these tables give it: J1 2 of 2, J2 all
  25 pins and the shell (14/1 clock, 15/2 sync, 16/3 X, 17/4 Y, 18/5 Z, 19/6 status, the + line on the higher
  number; 7 to 13 and 20 to 25 on nothing; the shell on `CHASSIS`), J3 4 of 4, J4 5 of 5, J9 2 of 2
  ([`checks/pins_from_the_board_files.py`](checks/pins_from_the_board_files.py)). The connectors' places and
  footprints are the same on all three ([`checks/drop_in_board_files.py`](checks/drop_in_board_files.py)).
  This says the copper agrees with the tables' board side; it says nothing new about the far ends.
