# FT-1 scan controller board (issue 551)

**The answer.** FT-1's scan controller is ready to order as a custom board. It is a Raspberry Pi Pico 2 on a 4-layer,
166 × 100 mm board, in place of the RTC4 card and its Windows PC. It does three jobs:
- drives the hurrySCAN 25 over isolated RS-422 (XY2-100);
- gates the laser through an optocoupler, behind two hardware watchdogs and a gate-permit section;
- sets the laser's power with an isolated 0-10 V output.

The board is drawn, placed and routed. KiCad reports 0 unconnected nets, 0 schematic-parity issues and 0 ERC
messages. Its only DRC errors are the 291 vias in or touching SMD pads, which a rule added on Dec 25 flags
([below](#jlcpcbs-via-in-pad-hold-dec-24-checks-that-run-before-an-order-goes-out)); KiCad's default rules allow them. An independent pinout review against the data sheets found five faults that would have stopped
the board working: three isolators with the wrong channel directions, three surge diodes the wrong way round, and the
buck's on-time resistor tied to 24 V. All five are fixed on the board
([below](#found-by-the-pinout-review-fixed-on-this-board)).

**JLCPCB's hold of Dec 21 is fixed on this board.** JLC held the first assembly order because PS1 and PS2 collided
with nearby parts, and they did. The DC-DC modules' pins sit 0.90 mm from one face of their 6 mm body, and our
footprint had drawn the body centered on the pins, so each module sat on its own capacitors. The footprint now
matches the data sheet, and C18, C19, C33 and D7 have moved clear
([below](#jlcpcbs-collision-hold-fixed-on-this-board)). Upload the new Gerbers, BOM and CPL from this folder (JLC's
option C). The CPL sat 100 mm off the Gerbers in Y until Dec 22, and now matches them
([below](#the-cpls-100-mm-y-offset-fixed-dec-22)).

**JLCPCB's hold of Dec 24: the boards are assembled with their vias in pads.** 291 vias sit open in SMD pads, which
KiCad's default rules allow, and Sterling chose to have the five boards assembled as they are. A DRC rule now flags
those vias, and `export.py` runs eleven checks the way an assembler would and writes no order files unless each
failure has a written override ([below](#jlcpcbs-via-in-pad-hold-dec-24-checks-that-run-before-an-order-goes-out)).
Solder can wick into those vias, so every single short and open on the gate chain was simulated. A few leave the gate
on: a bridge between U57's pins 4 and 5, both with vias, turns GATE_OUT on with GATE_REQ low (simulated). **Before any
laser is connected, run [`bring-up/CHECKLIST.md`](bring-up/CHECKLIST.md) on each board.** It lists the joints to
inspect and the bench step that finds each dangerous fault
([below](#solder-faults-in-the-gate-chain-dec-25-what-to-check-before-a-laser-is-connected)).

- **Cost.**
  - 5 bare boards from JLCPCB: **$40.70** (quoted live, 2026-12-17).
  - 5 assembled boards: about **$388** for the boards, the parts and the assembly. Delivered with UPS and JLC's 35 %
    US tariff, that is **$553**, about $111 a board (an estimate built from live reads: JLC's own assembled total
    needs a sign-in).
  - The enclosure's parts cost **$97.93** ($77.44 quoted live, the rest estimated).
- **Lead time:** about 7-10 working days from a paid order (estimate). That is a 3-day board, 4 or more days of
  Standard assembly, and 2-4 business days by UPS. BYU's ME Orders places orders through Fri Dec 18, then from Mon
  Jan 4.
- **Simulations:** the board does its job in every case simulated, with margin.
  - The RS-422 link to the head keeps 9× its receivers' threshold at 5 m (simulated).
  - The gate drops 27-38 µs after the scan stream stops, and 3.3-6.1 ms after a firmware hang (simulated).
  - On an MCU reset the laser's power input is clamped to 104 mV or less, and the gate is off (simulated).
  - At the recommended spot, in the box with a braided cable, every critical net keeps at least 32 dB of noise
    margin (simulated and model).
  - The board's hottest point is 57 °C in 25 °C air (simulated).

  The simulations found one bug, now fixed on the board: the host-heartbeat permit read true for 250 ms after
  power-up with no host. The rest are rev A1 items or notes for the firmware (below).
- **Enclosure:** a **Hammond 1590D die-cast aluminum box** with a bent aluminum hood that carries M16 EMC glands. It
  sits on the bench where FT-1's PC tower stood (P3) and clashes with nothing in FT-1's model. It gives 52-53 dB at
  2 MHz against plane waves (model). The conductive-PLA box gives 9 dB, and the plastic DIN housing doesn't fit the
  board.
- **Video:** [FT-1's scan controller board: layout, simulations and enclosure](https://youtu.be/SeodDh1bAXo)
  (9:55, unlisted, Kokoro narration). Chapters: 0:00 What the board does · 0:40 Four isolated islands · 1:19 The
  layout, part by part · 4:17 What the simulations show · 7:14 The enclosure · 8:17 Interference in the cabinet ·
  9:13 Cost and next steps. Captions: [`video/captions.en.srt`](video/captions.en.srt). This is the second cut, made
  after the pinout review and the deck audit; the first (https://youtu.be/XVwDMyWYKVA) is superseded.
- **Budget:** the board ($553) and the enclosure ($98) are on `budget-35k`'s now list. The Windows PC moves to later,
  as in issue 549's plan. Now is **$34,951 against the $35,000 cap, $49 of headroom** (`budget.py --check` passes).
  Issue 552's piston and hopper board (PR 554) is priced against the same headroom without this board ($148-217 net,
  its estimate), so with both merged, now would be about $35,100-35,170. Ordering 2 assembled scan controller
  boards instead of 5 saves about $140 (estimate) and brings the pair to about $34,960-35,030. Sterling decides.

Nothing here has been built or measured. Every number is labeled: **simulated** (a solver's output), **model** (a
formula or lumped circuit), **measured** (read off the routed board), **estimate**, **data sheet**, **published**,
or **quoted** (a live price read).

![The routed board (KiCad 3D render)](kicad/renders/hero-iso.png)

## The board

Four isolated domains. Only the isolators, the optocouplers and two isolated DC-DC modules cross between them, and no
copper crosses a barrier (measured). The full circuit, block by block, is in [`design/spec.md`](design/spec.md).

| Domain | What is on it |
|---|---|
| LOGIC | Pico 2 (RP2350), the protected 24 V entry and buck, both hardware watchdogs, the gate-permit section, USB to the Pi, the optional W5500 header, LEDs and test points |
| HEAD | B0505S isolated 5 V, 5 × SP3485 RS-422 transceivers with TVS (the Z driver's footprint stays empty: the DB-25's Z pins are do-not-connect on this head), the DB-25 to the hurrySCAN 25 |
| LASER | B0512S isolated 12 V, DAC8551 + REF3025 + OPA197 for 0-10 V, a clamp FET that zeroes the output when ARM drops, the gate optocouplers and the UCC27517 gate driver, the laser's terminal block |
| FIELD | 4 read-only status inputs (O₂ OK, sample valve, SAFETY_OK, host heartbeat) through EL357N optocouplers; never in the safety chain |

**The fail-safe rule.** The laser's gate is on only while all of these hold, each in hardware:
- the firmware asks for it (GP8, active high, fixed in hardware: there is no polarity setting);
- the XY2-100 frames keep coming (a one-shot on SYNC, about 30 µs);
- the firmware's main loop keeps toggling its heartbeat (a second one-shot, about 5 ms);
- ARM is high;
- the gate-permit section's latch is set.

Losing any one drops the gate. The RP2350 can read the permit, never drive it.

**The gate-permit section (U50-U57, labeled on the board).** It is issue 550's gate-permit board, put on this PCB as a
separate section, as Sterling asked on 2026-12-17. It ANDs three permits:
- P1: the O₂ trace analyzer's relay and the sample valve;
- P2: a host heartbeat on IN4, about 250 ms;
- P3: a dwell timer that ends any single gate-on after about 100 ms, or 430 ms with JP2 fitted.

It drops the gate on its own and latches until the panel RESET. Neither it nor the RP2350 ever sits in the safety
chain (the G9SE and the interlocks).

**The firmware contract** (for issue 549's firmware, from issue 550's review), in [`design/spec.md`](design/spec.md)
§3a:
- the gate's polarity is fixed in hardware (FW-15);
- the firmware checks each list at LIST_END and refuses, not clamps, anything out of limit (FW-5, FW-6, FW-7,
  FW-14): speeds, powers, delays, near-zero marks and long polygon delays;
- the limits live in flash and can be rewritten only with the SERVICE jumper fitted (FW-8);
- a power-ramp record along a mark;
- permit drops are reported with the list (FW-12).

## Simulations

| Simulation | Conclusion | Folder |
|---|---|---|
| **ngspice: RS-422 to the head** (2-5 m of twisted pair, termination, eye at the 2 MHz XY2-100 clock) | Works at 5 m with the weakest drivers and a 100 Ω cable. The eye is 3.71 V high (9× the receivers' ±0.2 V) and 496 of 500 ns wide. 156 ns of setup and hold margin is left after an 89 ns worst-case skew budget (simulated). | [`sim/spice/`](sim/spice/) |
| **ngspice: 0-10 V laser power** (DAC, op-amp, cable, the laser's input) | Settles to 1 LSB in 13.9 µs, against the laser's 100 µs. No overshoot, at most 5 mV at power-up, and the output only falls at power loss (simulated). When ARM drops, as on an MCU reset, the clamp holds the input at 104 mV or less, under the 1 V that commands 10 % power, and the gate is off at the same moment (simulated). Full scale reads 9.970 V, 0.30 % low: calibrate it in firmware. Noise is 1.0 mV rms (estimate). | [`sim/spice/`](sim/spice/) |
| **ngspice: gate and watchdogs** | When the XY2-100 stream stops, the gate drops in 27-38 µs. When the firmware hangs, it drops in 3.3-6.1 ms (simulated, at every tolerance corner). Neither watchdog trips in normal running: the shortest windows are 2.7× and 1.7× the normal period. | [`sim/spice/`](sim/spice/) |
| **ngspice: gate permits** | An O₂ or valve drop cuts the gate in 41-201 µs, and a host stop in 162-333 ms. The dwell limit is 75-134 ms, or 324-574 ms with JP2. The latch keeps the gate off until RESET (simulated). The run found a power-up bug, now fixed on the board: with no host, P2 now stays false at power-up and a RESET leaves the gate off (simulated). | [`sim/spice/`](sim/spice/) |
| **ngspice: single solder faults in the gate chain** (every short between neighboring pins and every open joint, from the routed board; Dec 25) | Of 423 faults, 53 can turn the gate on when it must be off, 20 of them at a via joint. The worst is a bridge between U57 pins 4 and 5: GATE_OUT then follows ARM alone (11.3 V with GATE_REQ low). Each of the 53 is found by a step of [`bring-up/CHECKLIST.md`](bring-up/CHECKLIST.md) before a laser is connected; 50 latent faults show nothing on the bench (simulated; 84 faults reasoned, estimate). | [`sim/spice/FAULTS.md`](sim/spice/FAULTS.md) |
| **ngspice: 24 V input** (TVS, reverse polarity, inrush, load dump) | Fine on the cabinet's 24 V supply (simulated). Reverse polarity leaves the buck's input at −0.02 V for the first millisecond and −0.5 V at DC, at microamps. Hot-plugging peaks at 25.4 V. A 58 V load dump passes without the TVS conducting. A 0.5 kV surge blows F1 within 8 µs, but until then takes the buck's input to 66-99 V against its 100 V rating (C1's ESR 0.3-1 Ω), and to 149 V if the fuse were slower; it also puts up to 473 V across the 100 V reverse diode. A rev A1 item if the 24 V wiring can ever carry surges. | [`sim/spice/`](sim/spice/) |
| **ngspice: isolated supplies** | Both isolated rails regulate from empty to full load: +3V3_H at 3.298-3.300 V and +5V_L at 4.999-5.000 V, with at least 1.8 V of regulator headroom (simulated). | [`sim/spice/`](sim/spice/) |
| **Signal integrity on the board** (2D field solver + ngspice on the routed copper) | The RS-422 pairs are 94-117 Ω differential, but each leg is only 18-31 mm, so they are lumped wires: the cable and the head's termination set the signal (simulated). Crosstalk is small: clock onto the gate path 5 mV against a 0.8 V margin, gate onto the analog chain 2 mV against 25 mV; the worst of 154 cases is 374 mV against 0.8 V. No copper crosses a barrier; what crosses is 24-25 pF of module capacitance per barrier (measured, simulated). | [`sim/si/`](sim/si/) |
| **Interference from the cabinet's neighbors** (Biot-Savart over FT-1's routed cables, 2D FD/FEM solves, FDTD; positions from FT-1's CAD) | Put the box at **P3**, flat on the bench where the PC tower stood. In the 1590D with a braided XY2-100 cable bonded 360° at both ends, every critical net stays at least 32 dB under its threshold and the DB-25 cable at least 49 dB (simulated and model). **The braid is required**: without it, a 2 kV EFT-level burst on the mains cord 0.29 m away puts between 46 mV and 137 V of common mode on the cable (model bounds), and a 50 mm pigtail leaves only 23 dB. 60 Hz magnetic fields decide nothing at P3 (≥ 88 dB of margin with no box). | [`sim/fields/`](sim/fields/) |
| **Thermal** (the board in the 1590D, 2D conduction with the routed copper, radiation and convection) | At P3 in 25 °C air the hottest point is 57 °C, and every part keeps at least 29 K (simulated). In the bounding case (44 °C air, every load at its maximum, a bare box, the W5500 fitted) the gate 6N137 reads 4 K over its 85 °C rating, or 1 K over without the W5500. If the box ever moves into the cabinet's 44 °C air, leave the W5500 off and paint the box (−5 to −17 K, simulated). | [`sim/thermal/`](sim/thermal/) |

## Enclosure

[`enclosure/`](enclosure/) has the CadQuery model, the three options compared, STEP and STL exports, the clash check
against FT-1 and the enclosure's BOM.

- **The choice: a Hammond 1590D**, natural finish, with a bent aluminum hood over the three pluggable terminals
  carrying M16 cable glands.
- **How the board mounts:** on four M3 × 8 standoffs. The DB-25 comes through the front wall on its jack posts. An M5
  ground stud takes 4 mm² green/yellow to PE.
- **It is chassis.** The LASER and STATUS IN cable shields end 360° in brass EMC glands on the hood.
- **Shielding effectiveness (model, openings included):**

  | Option | 60 Hz magnetic | 2 MHz plane wave | 100 MHz |
  |---|---|---|---|
  | (a) 1590D die-cast aluminum, lid on its 6 screws | 0.2 dB | 52-53 dB | 18 dB |
  | (b) Plastic DIN housing + tinplate can | the board doesn't fit (it takes 208 × 86.5 mm) | 52 dB, logic only | |
  | (c) Conductive PLA, 3 mm wall, 30 Ω·cm printed (published, Proto-pasta) | 0 dB | 9 dB | ≤ 18 dB |

  Conductive PLA's 30 Ω·cm is about 4 million times die-cast aluminum's 7 × 10⁻⁶ Ω·cm. No box stops 60 Hz magnetic
  fields: distance does, and P3 has it.
- **Fit:** 0 clashes with FT-1's 599 parts at P3 (model). That covers the box, the hood, the glands, the mated plugs,
  a 30 mm pull zone at every plug and the cable's bend zone. The P3 renders leave out the cables FT-1's model still
  draws to the PC; re-drawing them belongs in `cad/ft_electrical.py`.
- **Routing and grounding (from the fields model):**
  - Use a 25-way twisted-pair cable with an overall braid, clamped 360° in metal backshells at both ends.
  - Keep the cables ≥ 100 mm from mains cords and heater cables, and cross them at 90° where they meet. FT-1's
    PC-era route passes 15 mm from the well-block heater cable; move it.
  - Bond the box to the cabinet's PE stud.

## Ordering at JLCPCB

**Before any upload, two checks:**

- **The order gate.** `python3 kicad/export.py` must end with "order gate: passed", or run `python3 kicad/export.py
  check` on the files already in `kicad/out/`. Its record, [`kicad/out/jlc/ORDER-CHECKS.md`](kicad/out/jlc/ORDER-CHECKS.md),
  lists every check and override with each file's sha256. This order has one override, for the vias in SMD pads
  ([below](#jlcpcbs-via-in-pad-hold-dec-24-checks-that-run-before-an-order-goes-out)).
- **JLCDFM, by hand.** Open https://jlcdfm.com/, load `kicad/out/scan-controller-gerbers.zip`, and compare its results
  with [`review/2026-12-25/jlcdfm/REPORT.md`](review/2026-12-25/jlcdfm/REPORT.md). Run its assembly tab too, with the
  BOM and CPL: it checks component collisions with JLC's own models (not yet run on these files). These results are
  expected and accepted on this board:
  - *Via placed within a pad* (203 on top copper, a warning): the same-net, unfilled vias in SMD pads. JLC paused for
    them on Dec 24; the boards are assembled as they are and inspected and tested before any laser is connected.
  - *Through-hole to SMD* (19 pairs under 2 mm, closest 1.43 mm at J4 and R41-R44): JLC solders through-hole pins
    from the bottom, and this board has no SMD parts there.
  - *Via to pad* (0 and 0.03 mm) and *mask opening to trace* (0.03 mm): same-net copper, D5's pad 1 among them.
  - *Silkscreen to pad and hole*: labels and the GATE PERMIT frame, already clipped by KiCad; no polarity mark is
    touched.

  Anything else is new and needs a look before ordering: a different-net spacing under 0.15 mm, a drill or annular-ring
  result, a via-in-pad count other than 203, or a collision in the assembly tab.

1. Upload [`kicad/out/scan-controller-gerbers.zip`](kicad/out/scan-controller-gerbers.zip):
   - 4 layers, 1.6 mm, JLC04161H-7628 stackup;
   - LeadFree HASL, quantity 5.
2. Turn on PCB Assembly, **Standard**, top side. The Pico 2 module (C41407547) is Standard-only and needs X-ray.
3. Upload [`kicad/out/jlc/scan-controller-bom.csv`](kicad/out/jlc/scan-controller-bom.csv) (84 lines, every one with
   its LCSC number) and [`kicad/out/jlc/scan-controller-cpl.csv`](kicad/out/jlc/scan-controller-cpl.csv) (190
   placements). Since Dec 21 the CPL places 189 of the 190 parts from JLC's own library footprint for each LCSC
   number: the rotation and origin that land JLC's pads on ours, with JLC's pin 1 on our pad 1
   ([below](#jlcpcbs-collision-hold-fixed-on-this-board)). C1 keeps KiCad's 180°, which is also the best fit. JLC
   names its pins only 1 and 2, but its + mark and pin-1 dot are on pin 1, which lands on our +24 V pad (checked by
   hand). Look over the preview anyway, the three surge diodes (D2, D10, D11) especially: the band goes on the rail
   side, at the footprint's marked end.
   - **Since Dec 22 the CPL is in the Gerbers' frame** (outline X 0 to 166 mm, Y −100 to 0 mm), so every part lands
     on its pads without JLC's "automatically align" ([below](#the-cpls-100-mm-y-offset-fixed-dec-22)).
   - **Tick all 84 BOM rows.** 13 rows share an LCSC part with another row, and JLC's upload leaves them unticked
     (seen in a dry run on Dec 21). Left that way, 64 parts would not be placed, C18, C19 and C33 among them:
     - C14663: 100nF (33 parts) and 100nF X7R (C52);
     - C15850: 10uF (C10, C18, C19, C33, C36) and 10uF 25V (C34);
     - C28323: 1uF (C35, C40, C41) and 1uF 25V (C46, C49);
     - C25804: 10k 1% (R2) and 10k (9 parts);
     - C25803: 100k 1% (R4, R61) and 100k (R6, R8, R9, R30);
     - C492401: RESET (J9), SERVICE (JP1) and T_MAX 430 ms (JP2).
4. The price breakdown and its sources are in [`kicad/out/jlc_assembled.json`](kicad/out/jlc_assembled.json).
   - Two assembled boards instead of five would save about $140 with the tariff (estimate).
   - Leaving the Pico 2 off JLC's BOM and soldering it at BYU allows Economic assembly at $315 before shipping and
     tariff (estimate).
5. Order through ME Orders (budget-35k row A30).

The enclosure's parts are in [`enclosure/out/enclosure_bom.csv`](enclosure/out/enclosure_bom.csv) (budget-35k row
A31). Machining the box and bending the hood are shop time (about 4 h by hand, estimate).

## JLCPCB's collision hold: fixed on this board

On Dec 21 JLCPCB held the first assembly order: "PS1 has a component collision issue with nearby components. The same
applies to PS2." It offered three ways on: (A) leave PS1 and PS2 off, (B) pick a replacement part, or (C) cancel,
upload new files, and let a new order reuse the parts JLC holds.

**The collision was real.** PS1 and PS2 are Mornsun B0505S-1WR3 and B0512S-1WR3 isolated DC-DC modules (SIP-4,
11.60 × 6.00 × 10.16 mm). Our custom footprint drew the body centered on the pins. Mornsun's
[data sheet](https://www.mornsun-power.com/public/uploads/pdf/B_S-1WR3.pdf) (page 6, bottom and top views) puts the
pins 0.90 mm from one face, and JLC's library footprints for both parts (C512048, C7465188) agree. With pin 1 at the
top of the row, as on this board, the body reaches 5.10 mm to the right of the pins and 0.90 mm to the left, so it
sat on the left-hand pads of C18 and C19 (PS1) and on both pads of C33 (PS2). The body stands 0.50 mm off the board
and a 10 µF 0805 is about 1.25 mm tall (data sheet values), so the parts really collide. That rules out A, which
would leave the same clash for hand soldering. B doesn't help either: the capacitors are in the way of any module
of this size. C is the fix.

![PS1 and PS2 before and after the fix](kicad/out/ps_collision_fix.png)

**The fix** ([`kicad/fix_ps_bodies.py`](kicad/fix_ps_bodies.py), which edits the routed board in place):
- **The footprint** ([`kicad/lib/`](kicad/lib/scan_controller.pretty/SIP-4_B05xxS-1WR3.kicad_mod) and both modules
  on the board):
  - the fab, silkscreen and courtyard outlines now follow the real body;
  - the 3D model is shifted 2.10 mm to match;
  - the holes are opened from 0.8 to 1.0 mm, the data sheet's size for its 0.50 × 0.30 mm pins.

  The 1.6 mm pads, and so the 0.94 mm gap across the barrier between pins 2 and 3, are unchanged.
- **Moved parts:**
  - C18 (PS1's input capacitor) moves 1.55 mm right;
  - C19 (PS1's output capacitor) turns 90° and sits between the module and barrier B1;
  - C33 (PS2's input capacitor) moves 3.98 mm up, above the module;
  - D7 (the HEAD power LED) moves 0.40 mm down to clear the new courtyard.

  Only those parts' own tracks and vias changed: +5V, +5V_H, GND_H and LED_HEAD. The RS-422, gate, analog and
  permit nets are untouched, so no simulation's conclusion changes. The BOM is unchanged, so JLC's held parts match
  the new order.
- **Checks** (all measured on the fixed board):
  - KiCad DRC: 0 errors, 0 unconnected, 0 schematic-parity issues, and the same 93 silkscreen warnings as the
    ordered board.
  - [`kicad/jlc_footprint_check.py`](kicad/jlc_footprint_check.py) lays JLC's own footprint for every part's LCSC
    number over our pads and checks JLC's component bodies against each other, as JLC's review does. On the
    ordered board it finds exactly JLC's three collisions: C33 × PS2, C18 × PS1 and C19 × PS1
    ([`ordered-board/SUMMARY.md`](kicad/out/jlc_footprint_check/ordered-board/SUMMARY.md)). On the fixed board it
    finds none, and no two JLC bodies come within 0.25 mm of each other
    ([`kicad/out/jlc_footprint_check/SUMMARY.md`](kicad/out/jlc_footprint_check/SUMMARY.md)).
  - [`kicad/check_cpl_landing.py`](kicad/check_cpl_landing.py) places JLC's footprints at the new CPL's coordinates.
    JLC's pin 1 lands on our pad 1 for every part whose pins it can number. Every pad lands within 0.5 mm of ours
    (C1, the 10 mm can, is the 0.5), with two exceptions that aren't misplacements. U22's tab is a custom pad whose
    anchor sits off its center. A1 is the Pico 2: its castellated pads land within 0.40 mm, and its three SWD test
    pads, which JLC's drawing puts about 1 mm from KiCad's, have no net on this board.
- **The CPL's rotations were never corrected before.** `export.py` looked up kicad-jlcpcb-tools' table under the
  wrong key, so every row of the ordered CPL carried KiCad's orientation and origin. This README said otherwise.
  By JLC's footprints, 46 of the 190 parts needed a different turn:
  - 90° off: the SOICs, the four optocouplers, U24, the three headers, PS1, PS2 and the Pico 2;
  - 180° off: the SOT-23, SOT-23-5, SOT-23-6, SOT-89 and SOT-223 parts, and the five 0.5 mm-pitch VSSOP-8s (U10,
    U12, U51-U53).

  Nine parts' origins were more than 0.2 mm from JLC's, up to 16.6 mm for the DB-25. The VSSOP-8s fit their pads
  either way round, so a 180° error there is easy to miss. JLC raised only PS1 and PS2, so its engineers probably
  lined up the rest by hand. Those hand fixes don't carry over to a new upload, and with the new CPL none are
  needed.

**What it doesn't redo:** the 3D renders (`kicad/renders/`), the STEP and the video still show the old capacitor
positions and the centered module body. This runner had no KiCad 3D model library to rebuild them.

**Reply to JLC (option C).** Ask for the refund to go to the JLC balance, as JLC suggests, so that the new order can
be paid from it. ME Orders is closed until Jan 4. Then upload the three files from `kicad/out/` above.

### The CPL's 100 mm Y offset: fixed Dec 22

A dry run of the Dec 21 files through JLC's quote flow (nothing ordered) found the CPL 100 mm off the Gerbers in Y.
The outline spans Y −100 to 0 mm, but the CPL's Mid Y ran from +8.0 to +97.5 mm. JLC's "automatically align" put
every part on its pads there, but a Replace files upload may not offer it.

- **Cause:** `export.py` wrote `Mid Y = BOARD_H − y`, measured from the board's lower-left corner. kicad-cli plots
  the Gerbers from KiCad's own origin, which is the board's top-left corner here, with +y up, so Gerber y = −KiCad y.
  Both frames have +y up, so the error was a pure 100.000 mm shift. There was no mirror, and the rotations were
  already right.
- **Fix:** `export.py` writes `Mid Y = −y`. In the regenerated CPL, all 190 rows keep their Mid X and Rotation and
  move exactly −100.000 mm in Y, to between −92.0 and −2.5 mm. The Gerbers (zip sha256 `5414f062…`) and the BOM
  (sha256 `b0d8d301…`) are byte for byte the Dec 21 files, so the parts JLC holds still match.
- **Check** ([`kicad/check_cpl_gerbers.py`](kicad/check_cpl_gerbers.py), measured from the files JLC receives). It
  reads the outline from Edge_Cuts, every copper pad's shape from F_Cu, the paste openings and the drill hits. Then it
  places JLC's own footprint for each part at its CPL row, as JLC's preview does. The KiCad board only says which pads
  belong to which part, since the Gerbers carry no component names.
  - All 190 CPL points lie inside the outline and on their own part's pads. The Dec 21 CPL had 0 of 190 on the
    board.
  - JLC's footprints for all 190 parts, placed at their CPL rows: 634 of 634 JLC pads land on one of their own
    part's Gerber pads. None misses, none lands on another part's pad, and no Gerber pad is claimed twice. JLC's
    pin 1 lands on our pad 1 for every part whose pins match by number.
  - Every paste opening has a placed pad over it except 25, and none of those is a placement fault. 21 belong to six
    parts that aren't fitted (C12, C13, C51, D24, U2 and U37). The other four are unnumbered pads with no net at the
    USB end of KiCad's Pico footprint, which JLC's footprint doesn't draw. The paste layer is as ordered.
  - [`kicad/check_cpl_landing.py`](kicad/check_cpl_landing.py) now reads the CPL in the Gerbers' frame. Its output
    is byte for byte the Dec 21 one.
- **Left as Dec 21 wrote them:** `kicad/out/jlc_footprint_check/result.json` and `SUMMARY.md`. Their rotations and
  offsets are what `export.py` uses, and their CPL coordinates are in the Dec 21 frame, with Mid Y 100 mm higher.

![The Dec 21 and new CPLs over the Gerbers](kicad/out/jlc_footprint_check/cpl_on_gerbers.png)

## JLCPCB's via-in-pad hold (Dec 24): checks that run before an order goes out

JLCPCB paused assembly on Dec 24 because vias sit open in SMD pads: 294 of the 343 vias, with no epoxy or copper
fill and tented on the bottom. Sterling chose to have the five boards assembled as they are. KiCad's DRC had passed
the board with 0 errors, because it allows a same-net via inside a pad by default. The Dec 23 review found the vias
but listed them as "inspect later", and on Dec 21 JLCPCB, not our checks, found the PS1/PS2 collision. So the
export now checks the order files the way an assembler would, and refuses to write them when a check fails.

**The rule.** [`kicad/scan-controller.kicad_dru`](kicad/scan-controller.kicad_dru), which `gen_pcb.py` writes next
to the board so that a rebuild keeps it. It is Sterling's rule (tested by him with kicad-cli 9.0.8 and again here),
with the minimum raised from 0.01 to 0.10 mm:

```
(rule "no via in SMD pad"
  (severity error)
  (constraint physical_hole_clearance (min 0.1mm))
  (condition "A.Type == 'Via' && B.Pad_Type == 'SMD' && !(A.Locked && B.memberOfFootprint('U1'))"))
```

- `kicad-cli pcb drc --severity-error --exit-code-violations` now exits 5 on the routed board, where it exited 0.
  The unrouted board gives 0 hits.
- The minimum has to be above zero, because a hole inside a pad reports 0 mm. It is 0.10 mm because that is JLC's
  smallest solder-mask web (published): a hole closer to a pad than that has no mask between them that JLC can make,
  so it is open to the pad's solder too. On this board that adds one via to the 0.01 mm rule's count: the GND via
  whose hole is 0.036 mm from D5's pad 1 (measured), which JLCDFM reports as "via to pad, 0.03 mm".
- The one exception is U1's four locked thermal vias, in the LM5164's exposed pad.
- KiCad's report stops at 199 hits, so the full count comes from a script: **291 vias** (measured). That is the
  Dec 23 review's 294, less U1's four, plus the D5 via. 283 sit under paste, on 290 pads of 160 parts.

**The checks.** [`kicad/assembly_checks.py`](kicad/assembly_checks.py) runs eleven checks on the board and on the BOM
and CPL that JLC receives, in about 25 s. Each threshold and its source is in
[`kicad/out/assembly_checks/SUMMARY.md`](kicad/out/assembly_checks/SUMMARY.md).

| Check | What it catches | This board |
|---|---|---|
| `kicad_drc` | Any DRC error, unconnected item or schematic-parity issue, with the custom rules. The via rule's hits belong to the next check | pass |
| `via_in_smd_pad` | A via whose hole is in an SMD pad or within 0.10 mm of one | **fail: 291** (overridden for this order, below) |
| `bom_lcsc` | A fitted part missing from the BOM or without an LCSC number; BOM and CPL that disagree | pass |
| `cpl_landing` | JLC's own footprint, placed from each CPL row as JLC places it, landing off our pads or with pin 1 off pad 1 | pass for 190 of 190 rows; C1's polarity needs a person's look (JLC names its pins only 1 and 2) |
| `jlc_body_collision` | The body of the part JLC will actually place (its library body for that LCSC number) overlapping another part's body, pads or courtyard | pass (J1's body overhangs the board edge, by design) |
| `paste` | An SMD pad of a fitted part without paste, paste without a pad, a stencil area ratio under 0.66 | pass (A1's KiCad footprint overprints 43 pads; smallest area ratio 1.18) |
| `solder_mask` | Copper of another net inside a pad's mask opening; a mask web under 0.10 mm between different-net pads | pass |
| `tht_smd_spacing` | A through-hole pad closer than 2.5 mm to another part's SMD pad (JLC's wave-soldering guidance) | warn: 19 part pairs, closest 1.43 mm (J4 to R41), the same 19 and 1.43 mm as JLCDFM |
| `board_edge` | Pads off the board; bodies within 2.5 mm of the edge | warn: 11 parts, the edge connectors (JLC adds process rails) |
| `fiducials` | No fiducials | warn: none on the board; JLC adds them on its rails |
| `silk_on_pads` | Silkscreen within 0.15 mm of a pad or hole, which JLC removes | warn: 120 items |

**It catches the earlier boards** (measured, outputs in [`kicad/out/assembly_checks/`](kicad/out/assembly_checks/)):
- **The board as ordered on Dec 21** fails `jlc_body_collision` with exactly JLC's three collisions: C18 × PS1,
  C19 × PS1 and C33 × PS2 ([`before-dec21/`](kicad/out/assembly_checks/before-dec21/SUMMARY.md)). Its CPL fails
  `cpl_landing` too: 46 parts turned 90° or 180°, and every row 100 mm off in Y.
- **The Dec 21 fix (`f6f40ae`)** fails `cpl_landing` on all 190 rows, for the 100 mm Y offset that JLC's dry run
  found on Dec 22 ([`cpl-f6f40ae/`](kicad/out/assembly_checks/cpl-f6f40ae/SUMMARY.md)).
- **The released files** fail only `via_in_smd_pad`.

![JLC's real bodies over our courtyards on the board as ordered Dec 21](kicad/out/assembly_checks/before-dec21/jlc_body_collision.png)

**The gate.** `python3 kicad/export.py` writes the Gerbers, BOM and CPL to a temporary folder and runs the checks
there. It copies them into `kicad/out/` only if every check passes, or if each failing check has an override that
names the check and gives a reason. Otherwise it writes nothing and exits 2. Overrides live in
[`kicad/order-overrides.json`](kicad/order-overrides.json), reviewed in git, or come from
`--override CHECK="reason"`. An override can pin `max_count`, so a new instance of the same problem still fails.
Every check and override is saved next to the order files, in
[`kicad/out/jlc/ORDER-CHECKS.md`](kicad/out/jlc/ORDER-CHECKS.md) with each file's sha256. `export.py check` runs the
gate on the files already in `out/` and writes only that record; that is how the record for the released files was
made, without touching them.
- **This order has one override:** `via_in_smd_pad`, with max_count 291. The boards are being assembled as they are,
  and [`bring-up/CHECKLIST.md`](bring-up/CHECKLIST.md) covers the risk. Rev A1 moves the vias off the pads.
- **Tested** (measured): with no override the export refuses and writes nothing. With max_count one below the
  count it refuses too. With the override, the regenerated BOM and CPL are byte for byte the released ones, and the Gerbers
  differ only in their creation-date lines.

**Left out of the automatic checks, and why** (details in the summary):
- **Silkscreen polarity and pin-1 marks.** Judging whether a mark sits at pin 1 needs per-footprint rules and would
  be guesswork. `cpl_landing` checks pin 1 from JLC's own pin names instead, and `silk_on_pads` flags marks that
  JLC would clip.
- **Tall parts next to fine-pitch parts.** JLC publishes no rule, and the board carries no part heights.
- **JLC's part-to-part spacing table.** Our courtyards and `jlc_body_collision` cover it, and the board has no QFN,
  QFP or BGA.
- **Vias near pads for ink-plugged vias.** Our vias are tented, not plugged.

## Solder faults in the gate chain (Dec 25): what to check before a laser is connected

With 291 vias open in SMD pads, the likeliest assembly faults are joints starved by solder wicking into a via (opens)
and bridges from the solder that comes back up (estimate,
[`review/2026-12-25/jlcdfm/`](review/2026-12-25/jlcdfm/REPORT.md)). So every single short between neighboring pins and
every single open joint on the gate, permit, watchdog and dwell chain was simulated, starting with the joints that
have vias, and the results were turned into a bench list.

**The bench list:** [`bring-up/CHECKLIST.md`](bring-up/CHECKLIST.md), one page: the joints to look at under a loupe
(and the J1, J3 and J4 headers, whose holes are under KEFA's size), the unpowered resistance checks, and eleven powered
steps with a 2.0 kΩ dummy load on J3. Every dangerous fault the simulation found is caught by at least one of them
**before any laser is connected**. The powered steps are run by [`bring-up/bringup.py`](bring-up/bringup.py) on a
laptop and [`bring-up/pico/main.py`](bring-up/pico/main.py) on the board's Pico, which make the frames, the
heartbeat and the gate request; the person judges each step ([`bring-up/README.md`](bring-up/README.md)). A second
Pico makes the host beat, and [`bring-up/board_map.png`](bring-up/board_map.png) shows where everything is.

**How it was simulated** ([`sim/spice/FAULTS.md`](sim/spice/FAULTS.md)): one ngspice netlist of the whole chain
(U10-U13, U50-U57, U20, U21, Q2, U27, the field inputs, the Pico's pins), with a pin-accurate model of each IC, so a
fault is an edit at a real pin. The fault list comes from the routed board: 423 faults (157 shorts between neighboring
pads, 266 opens), 207 of them at a pad with a via. 339 were simulated; 84, mostly supply-pin opens, are reasoned from
the data sheets (estimates). Each runs through the same steps as the bench list, and GATE_OUT is checked for being on
with GATE_REQ low, with a permit missing, past T_max, after the watchdogs' inputs stop, and without a RESET.

| Class | Meaning | Faults | At a via joint |
|---|---|---|---|
| **Dangerous** | GATE_OUT can be on with GATE_REQ low, with a permit missing, or past T_max | **53** (11 only as sub-µs pulses) | 20 |
| Indeterminate | a node sits between the logic thresholds; 9 of these have a dangerous worst case | 29 | 19 |
| Degraded | only a watchdog or the RESET latch is bypassed; T_max and the permits still bound the gate | 30 | 12 |
| Latent | the gate is right, but a redundant path is lost | 88 | 40 |
| No effect | | 85 | 41 |
| Fail-safe | the gate won't come on, or drops early | 138 | 75 |

**The dangerous faults, and the step of the bench list that finds each** (simulated, E where reasoned):

| Faults | What they do | Found at |
|---|---|---|
| U57 4-5, U20 5-6, U27 4-5 (E) | the gate follows ARM alone: on with GATE_REQ low, with no permit, past T_max, with no RESET | step 1 (D5 lit) or 3 (TP44 not 0 V) |
| U55 4-5, U56 4-5, U56 5-6, U57 5-6; opens of U55:4, U56:6, U57:6 | the permits and the latch are bypassed | step 1 (D62 lit) or 6 |
| U50 1-2, 2-3, 4-5, U41 3-4, U42 3-4, A1 28-29, A1 31-32; opens of U50:1, U50:2, U50:4, U55:1 | an O₂ or valve drop is masked | step 6 |
| U51 6-7, C60; opens of U51:7, U55:3, R60 (2) | the host-beat permit never times out | step 7 |
| U52 6-7, C61, C61:2-C71:2, JP2; opens of U52:5, U52:7, R61 (2) | T_max is lost, or becomes JP2's 430 ms | step 8 |
| U13 1-2, U13:1 open, A1 10-11 | the gate follows ARM, for up to T_max | step 10 only |
| U10 and U12 7-8, R10, R38; opens of U10:6, U10:7, U12:6, U12:7, C14 (2), C52 (2) | a watchdog's timing is lost; 11 of these 12 pass only sub-µs pulses | step 3 (D6 dark or flickering) |
| VCC-pin opens of U50, U52, U55 (E) | the part's output floats | step 2, 4, 6 or 8 |

The main simulated sequence missed U13 1-2: it showed only after a supplementary sequence (RESET while the frames are
stopped, then frames with GATE_REQ low), added after the hand check below. That is bench step 10.

**Checked by hand** against the schematic's netlist and the data sheets: - **U57 pins 4-5** (GATE_FINAL to +3V3; both
pads have vias, 0.35 mm apart): GATE_OUT follows ARM alone, ignoring GATE_REQ, the permits, T_max and the latch. A
separate deck built from the original gate models
([`sim/spice/handcheck_u57_bridge.py`](sim/spice/handcheck_u57_bridge.py)) gives GATE_OUT 11.3 V with GATE_REQ low,
and about 143 mA from +3V3 into U57's output, past its 50 mA absolute maximum (simulated, data sheet). D5 lights at
power-up with the Pico held in BOOTSEL, which is the first bench step. - **U56 pins 4-5** (PERMIT to +3V3): the latch,
P1 and P2 are bypassed. T_max still ends each pulse at U57, but the gate comes back without RESET. D62 lights before
RESET. - **R61 open** (DW_RC): only leakage recharges C61, so DWELL_WIN times out late or never, and T_max is lost
(the simulation agrees with both 1 MΩ pulls). Only the T_max step (hold GATE_REQ for 0.5 s) shows it. - **U11 pins
4-5** (ARM to +3V3): both watchdogs are bypassed, and D6 lights at power-up. The frames-stop step finds it. T_max and
the permits still bound the gate.

**What no bench test finds** (FAULTS.md lists each): 50 latent faults change nothing that can be seen. The ones that
matter are on the ARM path into U27's IN+ (Q2's joints, U21 pins 5-6, R33), which leave the gate on one opto; the
ground-pin opens of the logic parts, which leave a logic low at 0.6-0.7 V against V_IL 0.8 V (E); and open decoupling
capacitors. An open input can also read safe on the day and drift later: 9 indeterminate faults have a dangerous worst
case (among them U56:4, U56:5, R51, R52 and A1 11-12). Inspection is the only screen for these. A bridge that sat
powered during a test may have overstressed the part (about 140 mA against a 50 mA rating, E), so replace the part
rather than only reflowing the joint.

**For rev A1** ([`design/spec.md`](design/spec.md) §7): - move every via off the pads; - give U27's IN+ a second,
independent channel of GATE_REQ, ARM and PERMIT, so that no single short or open can hold the gate on; - read
GATE_FINAL back on GP6, so firmware can drop ARM when it disagrees with GATE_REQ; - make "go" the low level at U57,
whose output sits beside VCC; - put 10 kΩ between each permit net and the Pico; - give the one-shots' timing pins more
than 0.15 mm.

FAULTS.md adds two more: the O₂ and valve contacts in series, and a self-test at every boot.

## Found by the pinout review: fixed on this board

A second agent checked every IC's pins against its data sheet without seeing this board's design notes (Dec 17,
11:00 UTC). It found five faults that would have stopped the board working. Each was checked again against the data
sheet before the fix, and each fix is on the routed board: DRC 0 errors, 0 unconnected, schematic parity 0, ERC 0.

| Part | Fault | Fix |
|---|---|---|
| U31, the clock, sync and position isolator | The CA-IS3741 has 3 forward channels and 1 reverse. The board is wired for 4 forward (ADuM1400 pinout), so channel 4 would have driven back into the Pico's Y line and the Y driver's input would have floated | CA-IS3740HW (C528653), 4 forward, same pinout: a part swap, no copper change |
| U23, the DAC isolator | The CA-IS3742 is 2 + 2. The board is wired 3 + 1 (ADuM1401), so the DAC's chip select would have floated and the isolator would have fought the Pico | CA-IS3741LW (C428891), 3 + 1, default-low: a part swap |
| U32, the Z and STATUS isolator | The CA-IS3721 is the mirror image of the ISO7721 directions the board uses | CA-IS3722HS (C428879), the ISO7721 directions: a part swap |
| D2, D10, D11, the surge diodes on +24 V, the 0-10 V output and the gate output | Unidirectional TVS drawn with the bidirectional symbol, cathode (pad 1, the band) on ground. D2 would have shorted the 24 V input and blown F1; D10 and D11 would have held the laser's power and gate inputs at about 0.7 V | Each footprint turned 180° in place, so the band is on the rail and the tracks still land. The schematic now draws them as Zeners (pin 1 = cathode) |
| R3, the LM5164's on-time resistor | 100 kΩ from +24 V into RON, a 5.5 V pin: the data sheet puts the resistor from RON to GND | 31.6 kΩ from RON to GND (396 kHz). The +24 V via that sat in R3's pad moved into R4's +24 V pad, and R3 returns to the GND via under R2, keeping the 0.6 mm the 24 V netclass needs |

Smaller items from the same review are on the board now too:
- The STATUS receiver's fail-safe bias is 680 Ω instead of 4.7 kΩ. With the cable unplugged that gives 268 mV, past
  the receiver's 200 mV threshold; 4.7 kΩ gave 42 mV. Issue 549's protocol counts on STATUS reading all ones with
  the head unplugged, and now it does.
- The Z driver (U37) and its surge diode (D24) are not fitted. SCANLAB marks DB-25 pins 5 and 18 do-not-connect on a
  head without the z-out option (issue 549's pin table). The footprints stay for a head that has it.
- The changes took the assembled price down $2 (quoted live).

Left for the bench or rev A1 ([`design/spec.md`](design/spec.md) §7): U50 in the permit section has slow opto edges on
non-Schmitt inputs; the two AMS1117s have only ceramic output capacitors; the green LEDs on 3.3 V will be dim. The
review also corrected the spec: the buck starts at 12.4 V, not about 10 V, and PS1 is rated 1 kVDC, not 1.5. No
simulation result changes: the decks already had the surge diodes the right way round, the isolators as buffers with
their data-sheet delays, and the buck as a power load. The signal-integrity and thermal runs weren't repeated: the
changes are a few millimeters of power and ground copper and three parts turned in place.

A second independent check, of every simulation deck against the routed board, found the safety timing (gate,
watchdogs, all 20 permit cases) as built. It found the 0-10 V decks missing C44, the 22 pF across R27: with it the
output settles in 13.9 µs (was 12.9) and is below 1 V 1.8-1.9 µs after ARM drops (was 0.7-0.8), still far inside the
laser's 100 µs. It also ran the 24 V surge with C1's ESR at 1 Ω, which leaves the buck no margin even before F1 melts,
and found the reverse-polarity reading was a 1 ms one (−0.5 V at DC). Both are rev A1 items below; the bench-supply
verdict stands ([`sim/spice/`](sim/spice/README.md#found-by-the-deck-audit-2026-12-17)).

## Found by the simulations: fixes for this board and for rev A1

**Fixed on this board:**
- **The host-heartbeat permit (P2) read true for 250 ms after power-up with no host** (simulated). A RESET press in
  that window, with no host, let the gate pulse. U51 now triggers on IN4's falling edge, with its other input tied
  high, so the power-up clear can't fire it. The fix is re-routed on the board: DRC 0 errors, 0 unconnected,
  schematic parity 0. Re-simulated after the fix, P2 stays false at power-up with no host, and a RESET leaves the
  gate off. One narrow case remains: a host whose line is already stuck on when the board powers up. The host should
  hold its line off until its program runs ([`design/spec.md`](design/spec.md) §3a).
- **The JLC BOM had 44 lines with no LCSC number** (a key mismatch in `kicad/export.py`). All 84 lines are filled now.
- **`kicad/lib/` wasn't in git.** The repository's `lib/` ignore rule caught the DC-DC modules' footprint, their 3D
  model and the symbols. They are added now, so the project opens complete.

**For whoever orders (a choice, not a fix):**
- With JP2 fitted, the dwell limit's shortest corner is only 1.10× the T3 bars' 293 ms contours (simulated). C62 at
  3.9 µF instead of 3.3 µF gives 1.26× (model). It is one line in JLC's BOM step.

**Notes for the firmware and the host** (in [`design/spec.md`](design/spec.md)):
- Send the host heartbeat at 20 Hz or more. At 10 Hz, one missed beat can drop P2 at the short corner (simulated).
- Leave the XY2-100 pins at the SDK's default 4 mA, slow slew. At 12 mA fast slew they overshoot by 1.1 V (simulated).
- Calibrate full scale: 9.970 V, 0.30 % low (simulated).

**Rev A1, or off-board fixes for rev A** (in [`design/spec.md`](design/spec.md)):
- **A GND_L tie to chassis.** With none, a fast common-mode step on the laser cable lands 91 % across the
  LOGIC-LASER barrier, against 0.5 % on the HEAD side (simulated). The gate optocouplers' CMTI is 5 kV/µs minimum
  (data sheet). Laser emission isn't at risk: a glitch lasts tens of ns, and the laser needs 20 µs. For rev A, fit a
  4.7 nF 1 kV capacitor ∥ 1 MΩ from J3's `GND_L` pin to the hood's ground stud. Rev A1 puts the pair on the board.
- **Move `WD_HB` off B.Cu.** It runs under three signals. Its worst pickup is 197 mV against the 2.0 V a false
  edge would need (simulated, data sheet).
- **24 V surges.** If the 24 V wiring can ever carry IEC 61000-4-5 surges, fit a bidirectional TVS at J1 and a
  200 V reverse diode, and keep the buck's input under 100 V with more than the TVS: with C1's ESR at 1 Ω a slow
  fuse would let it reach 131-149 V (simulated). The cabinet's own DIN-rail supply, on a short internal run, doesn't
  produce them.
- **Reverse polarity at DC** leaves the buck's input at −0.5 V, past its −0.3 V absolute maximum, at microamps
  (simulated). A small Schottky across the input holds it near 0 V.
- **ARM readback on GP14 has no series resistor** (GP0 and GP20 have 1 kΩ). If firmware ever drove GP14 as an output,
  U11 (24 mA) would win against the RP2350's 12 mA and ARM would stay near 0.3 V, under U13's 0.8 V threshold, so the
  gate stays safe (estimate), but firmware must keep GP14 an input. Rev A1: add 1 kΩ.
- **Hot-plugging** the 24 V draws 52 % of F1's melting I²t (simulated). Plug it in with the supply off, or fit a
  slow-blow fuse.
- **The isolation gap is 0.95 mm at the DC-DC modules' own pins**, not 3.5 mm (measured). That is enough for SELV
  (IPC-2221B asks 0.8 mm). A milled slot would restore the creepage if it ever matters.
- **Heat in the LASER corner.** A dropping resistor ahead of the 78L05 would take heat out of it. If the box ever
  moves into the cabinet's 44 °C air, leave the W5500 off and paint the box (simulated).
- **FT-1's CAD.** It still draws the PC-era cables, and the XY2-100 route passes 15 mm from the well-block heater
  cable. Re-drawing them to the box belongs in `cad/ft_electrical.py`.

## Coordination with issue 549

Issue 549 (branch `claude/xy2-100-linux-20261217`) chose the Pico 2 and the custom-board route. Its branch has a
hand-wired Digi-Key build in `control/xy2-100/` and no PCB, so this board is drawn to its spec
(isolated RS-422 to the DB-25, opto-isolated gate, isolated DAC and op-amp for 0-10 V, a hardware watchdog,
read-only interlock inputs, a protected 24 V input, USB and an optional W5500, test points and LEDs). The GPIO map in
[`design/spec.md`](design/spec.md) §2 is what its firmware should target. Three pins were added for issue 550's
review after the first comment on issue 549:
- GP0 reads the permit;
- GP1 reads the SERVICE jumper;
- GP20 reads the host heartbeat's one-shot.

## Files

| Folder | What |
|---|---|
| [`design/`](design/) | `spec.md`: the circuit, block by block, values and LCSC parts, the firmware contract, rev A1 changes; `board_spec.json`: outline and connector edge, written from the routed board |
| [`kicad/`](kicad/) | KiCad 9 project. The schematic is generated by `gen_sch.py` (the root sheet and six blocks: power, MCU, head, laser, field, permit) and the board by `gen_pcb.py`; `scan-controller.kicad_pcb` is the routed board. `lib/` holds the custom DC-DC footprint, its 3D model and the symbols. `export.py` writes DRC, Gerbers, the JLC BOM and CPL, the STEP and the renders; `jlc_parts.py` and `jlc_assembled.py` read JLC's prices. For JLC's Dec 21 hold: `fix_ps_bodies.py` (the PS1/PS2 fix), `jlc_footprint_check.py` (JLC's footprints against ours: rotations, origins, body collisions), `check_cpl_landing.py` (JLC's pads at the CPL's coordinates) and `plot_ps_fix.py` (the before/after figure). For the Dec 22 CPL offset: `check_cpl_gerbers.py` (the CPL and JLC's footprints over the Gerbers themselves). For the Dec 24 hold: `scan-controller.kicad_dru` (the via-in-pad DRC rule, written by `gen_pcb.py`), `assembly_checks.py` (the order gate's eleven checks), `jlc_bodies.json` (JLC's library bodies and pads for the 77 LCSC parts, so the checks run offline) and `order-overrides.json` (the overrides the gate accepts, each with its reason) |
| [`kicad/out/`](kicad/out/) | Gerbers and drill (zip), JLC BOM and CPL with the order gate's record (`jlc/ORDER-CHECKS.md`), the assembly checks (`assembly_checks/`, with the board as ordered on Dec 21 and the `f6f40ae` CPL), the JLC footprint check (`jlc_footprint_check/`), `schematic.pdf`, DRC and ERC reports, STEP (zipped), netlist, JLC price reads and the live quote page's screenshot |
| [`kicad/renders/`](kicad/renders/) | KiCad 3D renders: top, bottom, perspective, front edge, and one per block |
| [`sim/spice/`](sim/spice/) | ngspice decks (`*.cir`), the Python that writes and runs them, results (`out/*.json`) and plots (`img/`). For the Dec 24 hold: `FAULTS.md` and `faults*.py` (every single short and open on the gate chain, simulated) and `handcheck_u57_bridge.py` (the U57 pins 4-5 bridge, checked in a separate deck) |
| [`bring-up/`](bring-up/) | `CHECKLIST.md`: the one-page inspection and bench list for the five rev A boards, run before any laser is connected; `pico/main.py` (MicroPython + PIO) and `bringup.py`, the programs that run its powered steps, with their tests; `pico/host_beat.py` for a second Pico; `board_map.png` |
| [`sim/si/`](sim/si/) | On-board signal integrity from the routed copper |
| [`sim/fields/`](sim/fields/) | Interference from FT-1's neighbors, shielding of the three enclosure options, placement |
| [`sim/thermal/`](sim/thermal/) | Thermal model of the board in the 1590D |
| [`enclosure/`](enclosure/) | CadQuery model, options, clash check, STEP and STL, renders, BOM |
| [`review/`](review/) | `2026-12-23/`: the independent check of the released files before the build. `2026-12-25/jlcdfm/`: each JLCDFM result on the released Gerbers, and a solder-volume model of the vias in pads |
| [`video/`](video/) | The narrated video's scripts: scenes, narration (Kokoro), slides, captions (`captions.en.srt`), chapters, description |

Budget rows: [`../../budget-35k/adds.csv`](../../budget-35k/adds.csv) A30 (the boards) and A31 (the enclosure), and
the C1 row in [`../../budget-35k/decisions.csv`](../../budget-35k/decisions.csv) (the Windows PC, now `later`).
