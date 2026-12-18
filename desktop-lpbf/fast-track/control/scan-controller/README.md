# FT-1 scan controller board (issue 551)

**The answer.** FT-1's scan controller is ready to order as a custom board. It is a Raspberry Pi Pico 2 on a 4-layer,
166 × 100 mm board, in place of the RTC4 card and its Windows PC. It does three jobs:
- drives the hurrySCAN 25 over isolated RS-422 (XY2-100);
- gates the laser through an optocoupler, behind two hardware watchdogs and a gate-permit section;
- sets the laser's power with an isolated 0-10 V output.

The board is drawn, placed and routed. KiCad reports 0 DRC errors, 0 unconnected nets, 0 schematic-parity issues
and 0 ERC messages. An independent pinout review against the data sheets found five faults that would have stopped
the board working: three isolators with the wrong channel directions, three surge diodes the wrong way round, and the
buck's on-time resistor tied to 24 V. All five are fixed on the board
([below](#found-by-the-pinout-review-fixed-on-this-board)).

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
  as in issue 549's plan. Now is **$34,951 against the $35,000 cap, $49 of headroom** (`budget.py --check` passes). Issue 495's build powder and its matching cuts, merged after this board, make it $34,957, $43 ([`budget-35k/README.md`](../../budget-35k/README.md)).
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

1. Upload [`kicad/out/scan-controller-gerbers.zip`](kicad/out/scan-controller-gerbers.zip):
   - 4 layers, 1.6 mm, JLC04161H-7628 stackup;
   - LeadFree HASL, quantity 5.
2. Turn on PCB Assembly, **Standard**, top side. The Pico 2 module (C41407547) is Standard-only and needs X-ray.
3. Upload [`kicad/out/jlc/scan-controller-bom.csv`](kicad/out/jlc/scan-controller-bom.csv) (84 lines, every one with
   its LCSC number) and [`kicad/out/jlc/scan-controller-cpl.csv`](kicad/out/jlc/scan-controller-cpl.csv) (190
   placements). The CPL's rotations carry kicad-jlcpcb-tools' default corrections
   (`kicad/out/jlc_rotations.json`), which are a starting point, not verified JLC orientations: check every part in
   JLC's placement preview. Check the three surge diodes (D2, D10, D11) especially: the band goes on the rail
   side, at the footprint's marked end.
4. The price breakdown and its sources are in [`kicad/out/jlc_assembled.json`](kicad/out/jlc_assembled.json).
   - Two assembled boards instead of five would save about $140 with the tariff (estimate).
   - Leaving the Pico 2 off JLC's BOM and soldering it at BYU allows Economic assembly at $315 before shipping and
     tariff (estimate).
5. Order through ME Orders (budget-35k row A30).

The enclosure's parts are in [`enclosure/out/enclosure_bom.csv`](enclosure/out/enclosure_bom.csv) (budget-35k row
A31). Machining the box and bending the hood are shop time (about 4 h by hand, estimate).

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
| [`kicad/`](kicad/) | KiCad 9 project. The schematic is generated by `gen_sch.py` (the root sheet and six blocks: power, MCU, head, laser, field, permit) and the board by `gen_pcb.py`; `scan-controller.kicad_pcb` is the routed board. `lib/` holds the custom DC-DC footprint, its 3D model and the symbols. `export.py` writes DRC, Gerbers, the JLC BOM and CPL, the STEP and the renders; `jlc_parts.py` and `jlc_assembled.py` read JLC's prices |
| [`kicad/out/`](kicad/out/) | Gerbers and drill (zip), JLC BOM and CPL, `schematic.pdf`, DRC and ERC reports, STEP (zipped), netlist, JLC price reads and the live quote page's screenshot |
| [`kicad/renders/`](kicad/renders/) | KiCad 3D renders: top, bottom, perspective, front edge, and one per block |
| [`sim/spice/`](sim/spice/) | ngspice decks (`*.cir`), the Python that writes and runs them, results (`out/*.json`) and plots (`img/`) |
| [`sim/si/`](sim/si/) | On-board signal integrity from the routed copper |
| [`sim/fields/`](sim/fields/) | Interference from FT-1's neighbors, shielding of the three enclosure options, placement |
| [`sim/thermal/`](sim/thermal/) | Thermal model of the board in the 1590D |
| [`enclosure/`](enclosure/) | CadQuery model, options, clash check, STEP and STL, renders, BOM |
| [`video/`](video/) | The narrated video's scripts: scenes, narration (Kokoro), slides, captions (`captions.en.srt`), chapters, description |

Budget rows: [`../../budget-35k/adds.csv`](../../budget-35k/adds.csv) A30 (the boards) and A31 (the enclosure), and
the C1 row in [`../../budget-35k/decisions.csv`](../../budget-35k/decisions.csv) (the Windows PC, now `later`).
