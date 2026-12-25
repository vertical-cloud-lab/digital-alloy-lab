# Electrical noise at the scan board as installed

Part of the [installed review](../README.md). Labels: **verified** (read in a board file or a maker's
document, named each time), **simulated** (ngspice), **model** (a hand formula), **estimate**,
**suspected** (reasoned, not shown). Scripts: [`false_gate.py`](false_gate.py),
[`barrier_cases.py`](barrier_cases.py), [`barrier_spice.py`](barrier_spice.py), [`hotplug.py`](hotplug.py);
their numbers are in [`out/`](out/).
Source documents are listed in [`../sources/FACTS.md`](../sources/FACTS.md).

## Short answer

- **One standard fast-transient pulse cannot make a gate the laser responds to, but on the board as
  ordered the margin is about two, not fifty.** The laser-side stage has no memory, so a false gate
  lasts as long as the optocoupler is upset. My hand formula gave 0.4 µs. A circuit model with the
  laser lead's inductance in it gives up to 2.3 µs when `GND_L` has no tie, because the lead rings
  against the barrier (simulated, lightly damped lead; 0.4 µs if it is well damped). The laser needs
  about 5.4 µs of continuous gate to reach its 5 V threshold, if IPG's "typical response time" of
  20 µs is the rise time of a simple input filter (estimate; the figure is the 200 W sister model's).
- **With the tie and a rated optocoupler there is no upset at all** from a standard pulse of up to
  4 kV, in every wiring case modeled (simulated).
- **One case is not excluded: sustained ringing at 1 to 2 MHz across the laser barrier** for many
  microseconds, as an arcing contact on an unsuppressed coil can make. A train of 200 ns upsets at
  2 MHz reached 4.7 V behind the laser's input filter, against the 5 V the laser needs (simulated;
  the train itself is an estimate). It needs the transient to cross the barrier, which three cheap
  things prevent.
- **The three things:** a 4.7 nF 1 kV capacitor with 1 MΩ across it from `GND_L` to the chassis at J3;
  optocouplers with a guaranteed common-mode rating in place of the plain 6N137 (Lite-On 6N137S-TA1-L,
  10 kV/µs minimum, same footprint, 98,200 in stock at LCSC on Dec 25); and the laser lead's shield
  bonded all round at the box. With all three, a 2 kV, 5 ns step straight between the laser's chassis
  and the box puts about 4 kV/µs across a part rated for 10 kV/µs (model). With the tie alone it can
  be 15 to 25 kV/µs for a few nanoseconds.
- **Round 3's second gate channel does not help here.** Both optocouplers sit on the same barrier and
  work with the same polarity, so one transient upsets both (simulated).
- **A static discharge onto the laser lead's conductors can exceed what the barrier's 0.95 mm gap
  holds** (model, suspected): 1.9 to 6.9 kV on `GND_L` with no chassis tie, 0.25 kV with one.
- **Ground loops are small.** With R37 at 0 Ω, about 85 % of the board's 0.1 to 0.16 A return current
  flows in the PE strap instead of the 0 V wire (model). It does no harm, but it contradicts the wiring
  plan's rule of one 0 V to PE bond; decide it and write it down.
- **Hot-plugging J1 is safe for the fuse** (15 to 39 % of its melting energy, simulated), though still
  not a habit to have.

## 1. Where a transient gets in

The board has three isolated islands besides its logic ground. What each island is tied to decides
where a transient lands. Verified in `kicad/scan-controller.kicad_pcb` and
`round2/round2.kicad_pcb` by listing every part with pads on two grounds.

| Island | Tie to the chassis on the board | Tied to what by the wiring | Result |
|---|---|---|---|
| `GND` (logic, 24 V return) | R37 0 Ω at MH3, 13 mm from J1 (C51 10 nF not fitted) | Cabinet 0 V through `scan_24v`; the Pi through USB | Solid |
| `GND_H` (head) | R23 1 MΩ ∥ C32 4.7 nF 1 kV at MH2 and the DB-25 shell | The head's receivers; no ground pin in the cable (SCANLAB's pin-out has none) | Held for fast edges; see section 5 for 60 Hz |
| `GND_L` (laser) | **none** (only PS2, U20, U21 and U23 bridge it) | The laser's modulation and analog returns | Floats, or follows the laser |
| `0V_F` (status inputs) | none | Cabinet 0 V at X4:32, the same rail as J1's return | Bypassed by the wiring, harmless |

The `GND_L` tie is not a new idea: the Dec 17 SI study asked for it (`sim/si/README.md`, item 2), the
main README lists it for rev A1, and the study's README lists it under "not in the circuit yet".
What is new here is why it matters more than "an AC tie worth fitting":

1. **IPG's guide lists the modulation pair and the analog pair as isolated** (YLR-series user guide,
   Table 2-6 and page 2-26, for the YLR-200-SM-EOS with a 24-pin Harting connector). With such a
   laser, nothing sets `GND_L`'s voltage: not at DC, and not for a fast edge. **The lab's
   YLR-400-SM-EOS is reported to have a DA-15 and a BNC instead** (Dec 23 machine-fit review), and
   nobody knows yet whether the BNC's shell and the DA-15's analog common are isolated from the
   chassis. So both kinds of row in the table below apply until the laser is measured.
2. **The plain 6N137 has no common-mode rating.** Everlight's sheet (DPC-0000120 Rev. 8, page 4) shows
   dashes in both rows for the 6N137, 5 kV/µs minimum for the EL2601 and 10 kV/µs (20 kV/µs with the
   recommended drive) for the EL2611. Vishay and Avago guarantee 1 kV/µs at a 10 V step for their
   6N137. The BOM review's "5 kV/µs CMTI" came from LCSC's listing. Verified by reading the PDF.
   - **A drop-in with a rating exists and is in stock:** Lite-On 6N137S-TA1-L (LCSC C92651; 98,200 in
     stock on Dec 25). Its sheet (6N137-L series, DS70-2008-0035 Rev. D) guarantees 10 kV/µs minimum,
     15 typical, for both output states at a 1000 V step and 5 V supply, with the same pinout, the
     same 5 mA maximum threshold and the same gull-wing outline (10.16 ± 0.3 mm lead span against
     Everlight's 10.3 mm maximum; read from both package drawings). Everlight's EL2611S(TA)-V and
     EL2611S1(TA)-V showed zero stock at LCSC the same day. Whether JLCPCB's assembly library
     carries C92651 was not checked.
   - **A caveat for any of these parts:** the rating is tested with a 350 Ω pull-up, and the board
     uses 1 kΩ (R31, R32). No sheet says what that costs. Lowering them to 390 Ω would add about
     16 mA to PS2, the part that sets the board's temperature limit, so I leave them and put the
     test on the bench list.
3. **Round 3 takes away the one filter rev A had** (section 2).

### How much of a step reaches the barrier (model, `barrier_cases.py`)

A fast step between the laser's chassis and the box, 5 ns rise, per 100 V of step:

| Laser inputs | Lead's shield | No tie | With the 4.7 nF tie |
|---|---|---|---|
| Isolated (IPG guide) | Bonded at the box | 24 % of the step, 4.8 kV/µs | 1.0 %, 0.2 kV/µs |
| Isolated | Bonded at the laser only, or no shield | 89 %, 17.7 kV/µs | 3.8 %, 0.75 kV/µs |
| Commons tied to the laser's chassis | Not bonded at both ends | 17.6 kV/µs, ringing at 28 MHz | 1.25 kV/µs, ringing at 2 MHz for about 1.3 µs |
| Commons tied to the laser's chassis | Bonded at both ends | Small: the shield carries the step, and the conductors follow it (not modeled) | Small |

The 89 % agrees with the Dec 17 SI study's 91 %, which was found another way (a field solve of the
barrier). Inputs: 23.8 pF across the barrier (Dec 17 SI), 100 pF/m from the lead's conductors to its
shield and 50 pF across the laser's own isolation (both estimates), 1 µH/m and 2 Ω for the lead
(estimates).

**Checked with a circuit model (simulated, `barrier_spice.py`).** The same inputs as a lumped ngspice
circuit, with the lead's inductance in every case. Per 100 V of step:

| Case | Hand: settles at, slope | ngspice: settles at, peak, slope |
|---|---|---|
| Isolated, shield at the box, no tie | 24 V, 4.8 kV/µs | 24 V, 47 V, 2.8 kV/µs |
| Isolated, shield at the box, tie | 1.0 V, 0.2 kV/µs | 1.0 V, 2.0 V, 0.08 kV/µs |
| Isolated, shield at the laser only, no tie | 89 V, 17.7 kV/µs | 89 V, 103 V, 15.3 kV/µs |
| Isolated, shield at the laser only, tie | 3.8 V, 0.75 kV/µs | 3.8 V, 6.0 V, 0.32 kV/µs |
| Commons tied, no tie | 17.6 kV/µs at 28 MHz | 196 V peak, 17.0 kV/µs at 28 MHz |
| Commons tied, tie | 1.25 kV/µs at 2.0 MHz | 183 V peak, 1.14 kV/µs at 2.0 MHz |

The two agree on where the voltage settles and on the ringing frequencies. The hand slopes are upper
bounds, as intended. What the hand figures miss is that the voltage overshoots to about twice its
settled value and keeps ringing: section 2 shows what that does to the length of an upset.

So with no tie and a shield bonded only at the laser, **a 100 V step is already past every 6N137
grade, the 10 kV/µs parts included.** With the tie and the shield bonded at the box, a full 2 kV step
gives 4 kV/µs; with the tie but the shield open at the box, 15 to 25 kV/µs. A 2 kV step straight
between the two chassis is the test level at a port, not what couples onto a 1.35 m lead in practice.

### The lead to a DA-15 and a BNC

The rule that follows from the table, whatever the laser's connectors turn out to be:

- One overall shield over all four conductors, bonded all round at the box's EMC gland and at the
  laser's connector shell (the DA-15's metal hood). IPG's guide asks for the same at its end.
- `GND_L` stays inside that shield and is never used as the shield at the box. If the gate goes
  to the laser on coax, the coax's outer conductor is the gate's return (`GND_L`), not a shield: do
  not clamp it in the gland. Use a coax or a twisted pair inside the overall shield, or a short
  breakout at the laser.
- If the BNC's shell turns out to be the laser's chassis, `GND_L` is tied to the laser's chassis by
  the lead. That is allowed (nothing on the board needs `GND_L` to float), and it makes the tie on
  the board and the both-ends shield necessary, not optional: they are what keep the two chassis
  together for a fast edge.

## 2. What an upset does to the gate (simulated, `false_gate.py`)

The deck takes an upset as given: an optocoupler output forced low for a width W. It uses the Dec 17
gate deck's models of U27 (UCC27517), Q2 and the laser input, read from `sim/spice/models.py`.

![Time the false gate spends above 6 V against the length of the upset](img/false_gate.png)

| State | Upset of 50 ns | 100 ns | 250 ns | 1 µs |
|---|---|---|---|---|
| Rev A, armed, gate off (U20 alone holds it) | 8.1 V peak | 10.2 V | 11.2 V for 250 ns | 11.2 V for 1.0 µs |
| Rev A, disarmed, 35 pF on `ARM_L` (estimate) | 0 V | 0 V | 0.8 V | 11.2 V for 0.74 µs |
| Round 3 (R33 1 kΩ, both carry the gate), 35 pF | 5.7 V | 9.4 V | 11.2 V for 225 ns | 11.2 V for 0.98 µs |

- **The gate follows the upset.** U27 is a plain gate driver with 13 ns of delay; nothing after the
  optocouplers stretches or latches a pulse. After a 20 µs first-order input, a 1 µs upset leaves
  1.2 V and a 5 µs upset 4.7 V.
- **Rev A, disarmed, swallows upsets up to about 0.25 µs.** U21's upset has to let `ARM_L` rise
  through R33 (10 kΩ) against Q2's and U27's capacitance. The Dec 17 deck has 5 pF there, which gives
  28 ns; with 35 pF (my estimate of the real node) it is about 250 ns. Second check by hand: 10 kΩ ×
  35 pF × ln(5 / (5 − 2.2)) = 0.2 µs to U27's threshold.
- **Round 3 gives that up.** Its R33 is 1 kΩ because U21 now carries the second gate channel, so the
  same sum is 20 ns. The two channels then fail together for a transient across this barrier: same
  barrier, same parts, same polarity (LED on means "go", and an upset pulls both outputs low, which
  also means "go"). Round 3's second channel is a real gain against a stuck part and a solder fault,
  which is what it was built for. It is not a second barrier against noise.

### How long can one upset last?

An optocoupler's output is wrong while the slope across it is above its limit, plus its recovery
(75 ns at 25 °C, 100 ns over temperature, data sheets).

**First way, by hand (model).** The standard fast-transient pulse (5 ns rise, 50 ns wide,
IEC 61000-4-4) placed fully across the barrier, keeping its shape:

| Pulse | 1 kV/µs part (plain 6N137, other makers) | 10 kV/µs part (Lite-On 6N137-L, EL2611) | With the tie (0.5 % crosses) |
|---|---|---|---|
| 2 kV (industrial level, power ports) | 0.33 µs | 0.18 µs | none for a 5 kV/µs or 10 kV/µs part |
| 4 kV (severe level) | 0.37 µs | 0.22 µs | none for a 5 kV/µs or 10 kV/µs part |

**Second way, as a circuit (simulated, `barrier_spice.py`).** The same pulse from the standard
generator's 50 Ω, driven between the laser's chassis and the box, with the lead's inductance and
capacitance in the path. The table gives the last moment the slope across the barrier is still above
the part's limit, plus 0.1 µs to recover, for a 2 kV and a 4 kV pulse:

| Wiring | Tie | 1 kV/µs part | 10 kV/µs part |
|---|---|---|---|
| Isolated laser inputs, shield bonded at the box | no | 1.1 / 1.3 µs | 0.6 / 0.7 µs |
| Isolated laser inputs, shield bonded at the box | yes | 0.2 / 0.4 µs | none |
| Isolated laser inputs, shield at the laser only or none | no | 1.9 / **2.3 µs** | 0.8 / 1.1 µs |
| Isolated laser inputs, shield at the laser only or none | yes | 0.2 / 0.2 µs | none |
| Laser commons on its chassis, no shield bonded at both ends | no | 0.4 / 0.5 µs | 0.3 / 0.3 µs |
| Laser commons on its chassis, no shield bonded at both ends | yes | 0.4 / 0.6 µs | none |

- **The hand figure was too short for the board without a tie.** The lead's inductance rings against
  the barrier's 24 pF and the lead's own capacitance at about 20 MHz, and with only 2 Ω of damping
  (my estimate) the ringing keeps the slope above 1 kV/µs for 2 µs. With 10 Ω in the lead it is
  0.9 µs, and with 50 Ω 0.3 µs. A PVC-insulated lead loses enough in its insulation to sit nearer
  the 10 Ω figure (estimate); a low-loss one is the 2 Ω case.
- **With the tie, a 10 kV/µs part is never taken past its rating** by a pulse of up to 4 kV, whatever
  the wiring and whatever the damping. That is the case for fitting both.
- **What the laser needs.** If the 20 µs "typical response time" is the 10 to 90 % rise of a simple
  filter in front of a 5 V threshold (my estimate of its form; `false_gate.py` uses the same), a
  continuous 11 V gate takes 5.4 µs to register. So the board as ordered has a margin of about two
  against one standard pulse, and the board with the tie and a rated part is never upset by one.
- **A bound, not an expectation:** a 2 kV step with no source resistance at all, and 2 Ω in the lead,
  keeps the slope above 1 kV/µs for up to 7.9 µs with no tie, and above 10 kV/µs for up to 1.2 µs with
  one. No real source is that stiff; the standard generator has 50 Ω and a discharge from a person
  330 Ω. With the tie the ringing is at 2 MHz, where an optocoupler recovers within each cycle, so
  the gate would chatter at about half duty, not hold.

Weak points of all of this: it assumes the part recovers as fast as its propagation delay after
being overdriven by a kilovolt, which no data sheet states (Avago's note AN 1043 draws the output
disturbed "for the length of the transient"); Everlight gives the plain 6N137 no rating, so its real
limit may be under 1 kV/µs; the lead's damping is an estimate; and the laser's 20 µs is a "typical
response time" for a sister model, with no minimum pulse width given. All four go on the bench list.

### Pulse trains (simulated; the trains are estimates)

| Train, armed, gate off | Duty | Peak after a 20 µs input | With 22 nF across `GATE_OUT` |
|---|---|---|---|
| IEC burst, 75 pulses at 5 kHz, 375 ns each (hand figure) | 0.2 % | 0.46 V | 0.32 V |
| IEC burst, 75 pulses at 100 kHz, 375 ns each (hand figure) | 3.8 % | 0.69 V | 0.54 V |
| IEC burst at 100 kHz, 0.6 µs each (tie fitted, plain 6N137) | 6 % | 1.08 V | 0.84 V |
| IEC burst at 5 kHz, 2.3 µs each (no tie, ringing lead) | 1.2 % | 2.50 V | 1.82 V |
| IEC burst at 100 kHz, 2.3 µs each (no tie, ringing lead) | 23 % | **3.75 V** | 3.10 V |
| Arcing contact, 100 ns upsets at 1 MHz | 10 % | 1.27 V | 1.28 V |
| Arcing contact, 200 ns upsets at 2 MHz | 40 % | **4.74 V** | 4.72 V |

Second check by hand (`barrier_cases.py`): mean gate = 12 V × duty × 0.93, which gives 0.4 V at
100 kHz and 4.5 V at 40 % duty. The laser needs 5 V to read "on" (IPG guide: 5 to 24 V).

**What this means.** With the tie fitted the IEC bursts are harmless, and with a rated part as well
there is nothing to add up. On the board as ordered, a 100 kHz burst whose every pulse rings the
lead for 2.3 µs comes to 3.75 V of the 5 V the laser needs: under, with a third to spare, in a model
whose damping is my estimate. A showering arc is the other case to respect: when a
contact opens an inductive load with no suppressor, the gap breaks down again and again at up to
megahertz rates for a millisecond or more (IEC 61000-4-4 annex A; a measurement paper in
FACTS.md §17). Whether its edges reach this barrier at more than the optocoupler's limit depends on
the wiring, and I cannot show that they do or do not. A capacitor across the output does not fix a
long train: it only averages it.

### What a capacitor across `GATE_OUT` does (simulated)

| Capacitor | 250 ns upset peaks at | Real edge delayed by (on / off) |
|---|---|---|
| none | 11.2 V | 0 / 0 µs |
| 4.7 nF | 4.6 V | 0.40 / 0.34 µs |
| 10 nF | 2.6 V | 0.78 / 0.66 µs |
| 22 nF | 1.3 V | 1.65 / 1.38 µs |
| 47 nF | 0.6 V | 3.47 / 2.88 µs |

10 nF is the useful value against sub-microsecond upsets: it takes a 0.25 µs upset under any
threshold and costs 0.8 µs, about 4 % of the laser's own response. It does little against a 2 µs
upset (the tie and the rated part are what remove those); 47 nF would cover one at the price of
3 µs on every edge, which is a timing decision for whoever owns the gate path. So it belongs on the
board as an unpopulated footprint, and it can also sit at the laser end of the lead.

## 3. Static discharge, connector by connector

Levels: 4 kV contact and 8 kV air is the generic industrial requirement (IEC 61000-6-2); 8 kV contact
is the standard's top level. The generator is 150 pF through 330 Ω. None of this was tested.

| Where a charged person touches | What takes the discharge | Verdict |
|---|---|---|
| Lid, walls, hood, gland nuts, DB-25 shell | The casting, then the PE strap and the cables' shields. `GND` joins the chassis at one point (MH3, 13 mm from J1), so little of it crosses the board | Fine if the PE strap is fitted. It is not in the wire list yet |
| DB-25 pins (cable off, or the far plug in hand) | PSM712 clamps on every RS-422 line (verified in `design.py`), `GND_H` held by C32 | Fine (data sheet level, not tested) |
| USB plug or the Pi's end of the cable | The Pico 2's connector shell goes straight to `GND`; D+ and D− have 27 Ω and nothing else (Pico 2 data sheet, appendix B); RP2350 pins are rated 2 kV human-body model | Weakest port. Expect a dropped link rather than damage. The heartbeat permit then drops the gate |
| J3 pins or the laser lead's free end: `GATE_OUT`, `AOUT` | D11 SMAJ15A at the pin with R34 100 Ω back to the driver; D10 SMAJ12A at the pin with R29 49.9 Ω back to the amplifier (verified in `design.py`) | Fine |
| J3 pins or the laser lead's free end: **`GND_L`** | Nothing. 150 pF shares its charge with 24 pF (lead off) or about 160 pF (lead on): 3.5 to 6.9 kV, or 1.9 to 3.9 kV, lands across the barrier, whose smallest gap is 0.95 mm at PS2's pins, good for about 2.4 kV at this altitude (estimate) | **Suspected flashover.** With the 4.7 nF tie: 0.12 to 0.25 kV |
| J4 pins or the status cable's free end | 4.7 kΩ 1206 in series, then two LEDs with a 1N4148W across them; `0V_F` is the cabinet's 0 V | Fine. The 470 Ω on IN4 is the soft one |
| J1 pins or the 24 V cable's free end | D2 SMBJ58A after F1 and D1; C1 and the ceramics | Fine |
| RESET button SW2, test points, the Pico | Only reachable with the lid off | Wear a wrist strap with the lid off |

## 4. Ground loops through USB and the PC

Written out, with the loop each one closes.

1. **`GND` is bonded to PE twice:** at the cabinet (X2:8, the wiring plan's single bond) and at the
   box (R37, 0 Ω, to the casting and its strap). The loop is the `scan_24v` cable and the strap.
   At DC the return current divides by resistance (model): 12 % in the 0 V core, 85 to 88 % in the
   strap. That is 0.09 to 0.14 A in a PE conductor. At 60 Hz the loop (about 0.5 m² if the two take
   different routes) picks up 0.2 mV per µT, a few milliamps. Neither matters electrically.
   - Keep R37 at 0 Ω. It gives a discharge on the box, and the cables' shield currents, a path that
     does not cross the logic. The Dec 17 fields study reached the same choice.
   - Write the second bond into the wiring plan, and add the strap to the wire list.
   - The option on the board (R37 1 MΩ with C51 10 nF) is what the Dec 23 machine-fit review
     offers. I would not take it. With it, 20 % of the return current moves to the USB ground, and
     one fast-transient pulse into the 24 V port (1 to 2 kV, 20 to 40 A for 50 ns) leaves 140 to
     280 V on C51, a 100 V part, ringing at about 1 MHz with the 0 V wire. Across a solid bond the
     same pulse makes 40 to 80 V for the 5 ns of its rise (model, `barrier_cases.py`, case 7).
2. **USB ground in parallel with the 24 V return.** The Pico's USB shell and ground are `GND`. If the
   host's ground is bonded to 0 V or PE (a Pi wired to the cabinet's 0 V, or a mains-earthed laptop),
   about 3 % of the return current flows in the USB cable (model), and any fast current in that loop
   crosses the logic plane from the Pico's connector at one end of the board's right edge to MH3 at
   the other, 78 mm (verified positions).
   - Plug the cable straight into the host, route it with the 24 V cable and the strap, and keep it at
     2 m or less. A laptop on its charger is the worst host; a floating Pi is the best.
   - An isolating USB repeater breaks this loop and is the remedy if links drop when a contactor
     opens. Not needed in advance.
3. **The heartbeat adapter** shares the cabinet's 0 V at X4:32 with the status inputs, and lands on a
   24 V terminal (X4:30) while IN4 is built for 3.3 to 5 V (470 Ω). At 24 V that is about 48 mA
   through the optocoupler's LED, at its 50 mA limit, and 1.1 W in R44, a 0.25 W part (the
   machine-fit review's figures; I get the same). It is repeated here because the wiring decides it.
4. **The laser is on a different building circuit** from the cabinet. The lead's shield, bonded at
   both ends, joins the two earths. That is wanted (it is what keeps the step off the barrier), and
   the shield is sized for it; do not open it at one end to "break the loop".
5. **The laser's commons may bypass the LOGIC|LASER barrier** if the laser ties its returns to its
   chassis. That is harmless at DC (nothing on the board depends on `GND_L` floating), and it is the
   "commons tied" rows of section 1 for fast edges.
6. **The head.** The pin-out sheet names no shield pin and does not say whether the head's 0 V
   meets its housing. If it does, the ±15 V supplies are earthed through the head's mount, and a
   second bond in the cabinet would close a loop through the head cable.

## 5. Voltage between the isolated grounds

| Pair | What sets it | Expected | Rating it stands against |
|---|---|---|---|
| `GND` to `0V_F` | The same 0 V rail at the cabinet; drop in 2 m of 20 AWG at 0.16 A | About 10 mV (model) | EL357N, 3750 V |
| `GND` to `GND_H` | R23 1 MΩ to the chassis, and the head's own 0 V through its receivers | Near 0 V if the head's 0 V is earthed anywhere. **About 17 V at 60 Hz** if it is earthed nowhere and the two Class II supplies leak 1 nF each (estimate) | PS1 (RLT), 1000 VDC for one minute |
| `GND` to `GND_L` | Nothing on the board; the laser | Undefined with isolated laser inputs; the laser's chassis voltage otherwise | PS2 (EVISUN), 1500 VDC; the 0.95 mm gap |

- No expected voltage is near a rating. The risk is not breakdown at DC or 60 Hz; it is the fast edge
  of section 1 and the static charge of section 3.
- 17 V at 45 µA is a nuisance, not a hazard, but it will confuse anyone probing the head side with an
  earthed scope. **Bond the ±15 V midpoint to PE at one point** (the wiring plan leaves it open),
  after checking with a meter whether the head already does it.
- PS1 is the weaker module (1000 VDC for one minute, RLT's sheet); `design/spec.md` already says so.

## 6. The 24 V supply and hot-plugging

- **Supply standing in.** Until the SDR-240-24 is bought, the board's 24 V comes from the HRP-600-24
  or a lab supply. The HRP's ripple limit is 150 mV peak to peak against the SDR's 50 mV (data
  sheets). The board's buck takes 6 to 100 V (LM5164 data sheet), so neither matters to it. On the
  HRP the board shares a rail with the heaters' DC relays; the entry (F1, D1, D2 at 58 V, 100 V
  parts) has margin for their switching.
- **Plugging J1 in live** (simulated, `hotplug.py`): 22 to 41 A for a few microseconds through F1,
  15 to 39 % of its melting energy (0.0423 A²s, Littelfuse 466 series data sheet); 24 % with my best
  guesses. By the usual pulse-derating guide for fuses (not re-read today) that is good for thousands
  of cycles in the nominal case and at least a hundred in the worst. `+24V` peaks at 24 to 28 V, far
  under D2 and the buck's limit. An earlier figure of 52 % in this review's notes was wrong (it
  assumed a smaller fuse rating).
- **Still do not hot-plug as a habit.** The contacts of a pluggable terminal block are not made to
  break or make 30 A, and EVISUN's sheet for PS2 says hot-plugging is "not supported" (PS2 sits
  behind the buck's soft start, so J1 does not hot-plug it).
- **J3 with the laser on.** The pins mate in any order. `GATE_OUT` is off unless a job is running, and
  `AOUT` is clamped to zero by Q1 when disarmed, so a live plug-in asks nothing of the laser. The
  risk is the static charge of section 3. Rule: laser key off, then plug.
- **J2 with the head on.** The RS-422 lines are protected (PSM712). The head may move its mirrors on
  a half-mated plug. Rule: head supply off, then plug.
- **USB.** Made for it. With 24 V off and USB in, the Pico and all 3.3 V logic run from USB (D3
  blocks the board's 5 V rail; verified in `design.py`), and the head and laser sides stay dead.
  Unplugging USB with 24 V on leaves the board running from its own 5 V; the heartbeat permit drops.

## 7. Checked and found fine

- Reverse voltage on a status input: the 1N4148W spans both LEDs, so a reversed 24 V sees 4.7 kΩ and
  a diode (verified in `design.py`).
- Status optocoupler margin: 4.4 mA at 24 V into an EL357N rank A (CTR 80 % minimum) against a
  0.33 mA pull-up load, nine times over at 25 °C and still three to four times with the LED at half
  output and the part hot (model from the data sheet's curves).
- Gate optocoupler drive: 7.3 to 11.8 mA against a 5 mA maximum threshold, inside Avago's 6.3 to
  10 mA guard band for 20 % LED loss at the low end (model).
- Isolation ratings against the voltages of section 5.
- A fast transient on `AOUT`: the laser's analog input responds in 20 µs (IPG guide), and the Dec 17
  fields study found 2.5 mV against 0.1 V there.
- The J1 entry against hot-plug overshoot (section 6).

## 8. What I could not check

- No bench work. Every upset width is a model; every train is an estimate.
- The lab's laser is a YLR-400-SM-EOS. Its guide was not found; the facts above are from the 200 W
  sister model's, whose connector differs from the DA-15 and BNC reported for the lab's unit. IPG's
  own page for the specification sheet did not load from the runner.
- The optocoupler's common-mode rating with the board's 1 kΩ pull-up (the sheets test at 350 Ω).
- The optocoupler's recovery after a kilovolt of overdrive is not in any data sheet.
- Real coupling from the machine's contactors and valves to the laser lead: that is the fields
  rerun's subject ([`../fields/`](../fields/)), and it too is a model.
