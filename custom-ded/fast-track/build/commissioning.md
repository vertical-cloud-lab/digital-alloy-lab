# Commissioning plan: the fast-track powder DED, from power-on to the first single tracks

For [issue 523](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/523) (ping 11), 2026-12-17. The
machine is the fast-track study's goal 3 pick (`IR800AC/POW2CN/CNCOAX/LINKIT/DIYBOX/RAD/LASER/HEAT400`), built per
[`build-sequence.md`](build-sequence.md) from the parts in [`order.md`](order.md). Its controls, I/O list and interlock
chain are CuDED-1's ([`../../design/architecture.md`](../../design/architecture.md), section 10), with two changes the
pick makes: the 800 W source is air-cooled (no water to the laser), and the head is cooled by a closed-loop torch
cooler with an air radiator (line C-RAD) instead of the chilled-water skid, so the cooling relay K5 becomes the
cooler's flow switch.

**Status: a plan. Nothing has been built or tested, and BYU's Laser Safety Officer (LSO), EHS and the Fire Marshal
have not reviewed it.** The pass lines are this plan's proposals from the study's models, marked as such; the LSO sets
the final ones for the laser. Every test has a row in a data sheet under [`out/`](out/), so a student can fill it in
and a script can check it.

## Order of work and hold points

Commissioning runs in nine stages. A stage starts only when the one before it has passed and its record is filed.
Four hold points need someone outside the lab:

| Hold | Before | Who | What they check |
|---|---|---|---|
| H1 | C1 (first power-on) | BYU Facilities | the new circuit is energized, labeled and lockable (or the interlocked atomizer panel; see [`circuit.md`](circuit.md)) |
| H2 | C6 (first emission) | LSO | the Class 1 design: enclosure, window rating at 1,080 nm, interlock chain, key control, labels, SOP; the C4 interlock record |
| H3 | C5 (first argon purge) | EHS | the room O₂ monitor and its argon cut-off, cylinder restraints, the ducted exhaust (CB 154's argon hazard: one size-300 cylinder released into the 37 m³ containment enclosure leaves 16.1 % O₂, [`../../design/architecture.md`](../../design/architecture.md) section 6) |
| H4 | C8 with Ni-bearing powder | EHS | the extension of the aluminum approval to CuNi and NAB powders (decision 11 in [`../../decisions.md`](../../decisions.md)): glovebox loading, PAPR, HEPA vacuum |

The Fire Marshal's field evaluation (IFC 2024 section 319, line AP-FIELDEVAL) comes after commissioning and before
routine use, as the fast-track model counts it.

| Stage | What | Laser | Argon | Powder | Time (estimate) |
|---|---|---|---|---|---|
| C1 | Electrical safety and supply | off, unpowered | no | no | 0.5 day |
| C2 | Controls and motion | off | no | no | 1.5 days |
| C3 | Heater | off | no | no | 0.5 day |
| C4 | Interlock chain | powered, emission locked out | no | no | 1 day |
| C5 | Gas: leak-down, purge curve, floor, overpressure, room O₂ | off | yes | no | 1.5 days |
| C6 | First light: guide beam, alignment, power check, back-reflection trip | on, into the beam dump | yes | no | 1.5 days |
| C7 | Powder: feeder calibration, heel, stream | off | yes | yes (316L, then Cu alloys) | 1.5 days |
| C8 | First single tracks: 316L, then CuNi 90/10 and NAB | on | yes | yes | 3 days |
| C9 | Hand-over: the record, the window chosen, the SOP updated | | | | 0.5 day |

That is about 11.5 working days (about 92 h), or 2.3 weeks full time and 4.6 weeks at one student's 20 h/week,
against the fast-track model's 4 weeks of commissioning for a laser route (estimate there,
[`../README.md`](../README.md) section 5.4). Full time over those weeks, with a second person at C4 to C8, leaves the
model's 4 weeks some margin for re-work; at 20 h/week the plan runs about half a week over it.

## C1. Electrical safety and supply (laser unpowered)

| # | Test | How | Pass (proposed) | Record |
|---|---|---|---|---|
| C1.1 | Protective bonding | With the machine isolated, measure resistance from each exposed metal part (frame, chamber skins, door, roof, lower-bay skins, cabinet, laser chassis, feeders, cooler) to the PE terminal, with a low-resistance ohmmeter | each path ≤ 0.1 Ω (this plan's limit, estimate; NFPA 79 chapter 18 asks for the continuity test) | `out/c1_electrical.csv` |
| C1.2 | Insulation | 500 V DC insulation test, mains conductors to PE, with the electronics (drives, PC, Mesa, laser) disconnected | ≥ 1 MΩ at 500 V DC (NFPA 79 chapter 18) | same |
| C1.3 | Supply voltage, no load and loaded | At the machine's disconnect: L1-L2 with nothing on, then with the heater at full power (1.5 kW) and the drives enabled | stays inside the source's input range (for the JPT-class 800 W source, see [`order.md`](order.md), H-IR800AC); on a 208 V circuit the order fits the 208->230 V buck-boost (Acme T111683, [`circuit.md`](circuit.md)), so read the boosted side too: 200-240 V loaded | same |
| C1.4 | Breakers and disconnect | Operate the lockable disconnect; check each branch breaker's rating against the power budget ([`circuit.md`](circuit.md)) | ratings as drawn; lockout works with a padlock | same |
| C1.5 | 120 V loads | Confirm the torch cooler (Coolmate 1S, 120 or 240 V) is set for the supply it gets: its 240 V connection behind the buck-boost, or 120 V from a 208/120 V control transformer or a separate receptacle (a two-pole 208 V circuit has no neutral). The other supplies are 100-240 V universal ([`circuit.md`](circuit.md)) | each 120 V load on the planned source | same |

## C2. Controls and motion (laser off)

| # | Test | How | Pass (proposed) |
|---|---|---|---|
| C2.1 | Power-up order | 24 V, then the PC and the Mesa 7I76EU (Ethernet link, HAL loads with no errors), then the 48 V drive supply through the motion chain | no faults; e-stop must be reset before drives enable |
| C2.2 | Homing and limits | Home X, Y, Z; trip each limit by hand at low speed | all six switches stop motion; soft limits set 2 mm inside the hard limits |
| C2.3 | Scale | Dial indicator or a 300 mm steel rule with a microscope: command 100 and 250 mm moves on X and Y, 100 and 180 mm on Z | error ≤ 0.05 mm per 100 mm after the steps-per-mm correction (the design's ±0.05 mm, [`../../design/architecture.md`](../../design/architecture.md) section 5) |
| C2.4 | Backlash and repeatability | 5 approaches from each side to 5 targets per axis (a reduced ISO 230-2 run) | backlash ≤ 0.02 mm (ball screws; estimate); repeatability ≤ 0.02 mm |
| C2.5 | Speed and following error | Run X and Y at 20 mm/s (above the 5-15 mm/s process range) with 500 mm/s² acceleration; read the closed-loop drives' position-error alarm | no alarm, no lost steps over 20 cycles |
| C2.6 | Z brake | With the head on the Z axis, cut the 48 V supply at mid-stroke | the brake holds; drift ≤ 0.1 mm |
| C2.7 | Analog and digital outputs | Command 0, 2.5, 5, 7.5 and 10 V on the 7I76EU's isolated analog output (laser) and the 7I83's outputs, and the feeder and MFC set points; measure with a meter | within ±0.05 V; outputs go to 0 V on e-stop and on LinuxCNC exit |
| C2.8 | Door-open mode | Open the door: try to enable emission, then jog | emission refused; only hold-to-run jogging at ≤ 10 mm/s (HAL limit, estimate) |

## C3. Heater (laser off)

| # | Test | How | Pass (proposed) |
|---|---|---|---|
| C3.1 | Over-temperature limit | Set the independent limit controller to 150 °C, run the plate up | the limit opens the heater contactor at 150 ± 5 °C; manual reset needed |
| C3.2 | Warm-up | Limit back to 450 °C; PID set point 400 °C; log the plate and the limit thermocouples at 1 Hz | 400 °C in about 25 min (the design's model, [`../../design/architecture.md`](../../design/architecture.md) section 7); overshoot ≤ 10 °C after a PID autotune |
| C3.3 | Uniformity | Five thermocouples taped (high-temperature tape) at the center and 20 mm in from each corner of a 152 mm substrate on the plate | spread ≤ 15 °C at 400 °C (estimate) |
| C3.4 | Hold power | Read the heater's duty cycle at 400 °C, chamber door shut | about 485 W (the design's model: radiation 302, convection 135, conduction 48 W); this is the number the managed power budget relies on |
| C3.5 | Surface temperatures | IR thermometer on the chamber floor, the XY modules' housings and the outer skin after 60 min at 400 °C | XY module housings ≤ 60 °C (estimate; check the module maker's rating); outer skin ≤ 50 °C |

## C4. Interlock chain (laser powered, emission locked out)

The laser's interlock input and mains contactor are the outputs of safety relay 1 (Omron G9SE-201, two channels).
For C4 the laser's own emission enable is kept off and its interlock loop is watched with a meter (or a test lamp)
and a USB oscilloscope across the safety relay's output, so no test can make light. Each test is done three times;
one failure fails the item.

| # | Device | Test | Expected response | Pass (proposed) |
|---|---|---|---|---|
| C4.1 | E-stop 1 (machine front) | Press with the chain made | safety relay 1 and 2 outputs open; laser interlock loop opens; mains contactor drops; drives disabled; Z brake on; stack light red; reset needs the reset button after the e-stop is released | each of the listed responses; output-open time within the G9SE's rated response time (read the data sheet before the test) |
| C4.2 | E-stop 2 (gas side) | as C4.1 | as C4.1 | as C4.1 |
| C4.3 | Door switch A (channel 1) | Open the door 10 mm | relay 1 output opens | as C4.1; also with the door opened slowly |
| C4.4 | Door switch B (channel 2) | Pull its tongue only (door shut, switch A held) | relay 1 output opens | proves the second channel works on its own |
| C4.5 | Cross-fault | With the machine isolated, short channel 1 to channel 2 at the door-switch terminals with a test lead, then restore power and try to reset | relay 1 refuses to reset (the G9SE wired as its data sheet's two-channel, cross-fault-detecting circuit) | refuses; remove the lead and log it |
| C4.6 | Key switch | Turn to off with the chain made; remove the key in off | relay 1 opens; the key can be removed only in off | |
| C4.7 | Cooler flow switch (line C-RAD) | Stop the torch cooler's pump | relay 1 opens within the switch's response | opens; also check the switch's set point against the head maker's minimum flow |
| C4.8 | Room O₂ relay | Bump the room monitor with its test gas (the OX-6's field test kit) | monitor alarms at 19.5 %; the argon main solenoid closes; relay 1 opens through the interposing relay | all three |
| C4.9 | Skin and beam-path thermal switches | Heat each switch with a heat gun | relay 1 opens at the switch's rated temperature | each switch |
| C4.10 | Back-reflection trip (line S-LASER, photodiode) | Inject a test voltage at the comparator input above the trip level (no light) | the trip latches and opens relay 1 (if wired in hardware) or drops emission in HAL (if software); reset needs an operator | trip time ≤ the value ping 3 sets (open question) |
| C4.11 | Laser fault input | Disconnect the laser's "ready" line | HAL refuses emission; controlled stop if mid-run | |
| C4.12 | Software permissives | One at a time, make each permissive false: chamber O₂ above set point, overpressure low, argon supply low, a carrier flow outside ±10 %, a feeder alarm, heater not at temperature, laser not ready | emission refused before start; during a dry run, a controlled stop (laser 0 V and disabled, feeders off after 2 s, gas on) | each permissive |
| C4.13 | Motion chain | Press either e-stop during a 20 mm/s move | drive supply contactor opens; axes stop; Z brake holds | |
| C4.14 | Labels and sign | Check the "laser in use" sign lights only with the key on and the chain made; labels on every panel that hides the beam path | as drawn in the SOP | LSO's list |

The C4 record (`out/c4_interlocks.csv`) goes to the LSO with the design for hold H2.

## C5. Gas: leak-down, purge curve, floor, overpressure (argon, laser off)

[`purge_curve.py`](purge_curve.py) gives the expected curve and the pass lines from the stream-gas study's models
([`../../sim/stream-gas/purge.py`](../../sim/stream-gas/purge.py)), for CuDED-1's chamber: 0.372 m³ of gas, purged at
100 L/min through a low diffuser with the outlet high, with welding-grade argon (5 ppm O₂, estimate).

![Expected purge curves of the chamber and the pass line](out/purge_curve.png)

| Model (100 L/min) | 500 ppm | 100 ppm | 50 ppm | Argon to 100 ppm |
|---|---|---|---|---|
| bottom fill, ε = 1.5 | 12.7 min | 16.2 min | 17.8 min | 1.6 std m³ |
| well mixed, ε = 1.0 | 19.1 min | 24.3 min | 26.7 min | 2.4 std m³ |
| **pass line P1, ε = 0.7** | **27.3 min** | **34.8 min** | 38.1 min | 3.5 std m³ |
| 15 % dead pocket exchanging at 5 % of the flow | 36.3 min | 53.0 min | | 5.3 std m³ |

(All from `out/purge_curve.json`; times scale inversely with flow, argon does not.)

| # | Test | How | Pass (proposed) |
|---|---|---|---|
| C5.0 | Analyzer check | Zero the chamber O₂ analyzer on UHP argon or nitrogen, span on air (20.9 %) or the maker's span gas; check both alarm relays (500 and 100 ppm) by stepping its simulated output | within the maker's accuracy; both relays switch |
| C5.1 | Leak-down (P4) | Close the outlet and the purge inlet; bring the chamber to +500 Pa (below the 10-20 mbar relief valve) with argon through a needle valve; log the differential pressure for 60 s; repeat after closing any leak found with soapy water | half-life ≥ 10 s, which bounds the equivalent door-seal gap at about 0.07 mm (model in `purge_curve.py`: 0.05 mm gives 31 s, 0.1 mm gives 3.9 s) |
| C5.2 | Purge curve (P1) | From air, door shut, 100 L/min through the diffuser (rotameter and MFC reading logged); log O₂ at 1 Hz until 50 ppm; record the argon used from the cylinder pressure | fit `python purge_curve.py --fit out/c5_purge_log.csv`: ε ≥ 0.7, so 500 ppm by 27 min and 100 ppm by 35 min |
| C5.3 | Floor and hold (P2) | Switch to the process flow, 25 L/min (two carriers at 4, center gas 10, sweep 7: the design's estimates), heater at 400 °C, no laser; log 30 min | stays below 50 ppm for 30 min |
| C5.4 | Overpressure (P3) | Differential pressure at the top of the chamber at 25 L/min | ≥ +3 Pa (the stream-gas study: +3 Pa holds 100 ppm with any door gap up to 0.5 mm) |
| C5.5 | Carrier path | Fill a hopper with 316L powder, purge it as the SOP says, then sample at the nozzle exit (analyzer's sample line, laser off) at 4 L/min carrier | below 50 ppm before the first track (the stream-gas study's carrier stream at 400-600 ppm from air in the hopper is what keeps a chamber at 150 ppm) |
| C5.6 | Room | With the exhaust running, release the chamber's argon at 100 L/min for 30 min; watch the room O₂ monitor | stays above 20.5 %; the exhaust duct shows flow (smoke pencil at the HEPA housing) |

**How to read the purge.** The slope of ln(c - c_in) against time gives εQ/V. A curve that bends flat above 100 ppm
is the dead-pocket case: move the diffuser, add a second inlet in the dead corner, or purge longer. A floor above
50 ppm at the process flow with good overpressure points at the carrier path (C5.5) or a leak in a feedthrough.

## C6. First light: guide beam, alignment, power check, back-reflection trip (hold H2 passed)

From here the laser can emit. The door is shut, the key holder is the trained operator, and the chamber is purged
below 500 ppm so the first heat goes into argon, not air. Nobody looks at the window during C6.3-C6.5 except through
the camera.

| # | Test | How | Pass (proposed) |
|---|---|---|---|
| C6.1 | QBH and fiber | Inspect the QBH end cap with a lamp and loupe before inserting it; route the fiber with no bend under the maker's minimum radius | clean end cap; bend radius per the data sheet |
| C6.2 | Guide beam | Guide beam on, door shut: camera view of the spot on a matte 316 plate at the working distance | spot centered in the nozzle bore within 0.2 mm (estimate), round |
| C6.3 | Spot size and focus | At 5 % power for 50 ms pulses on anodized aluminum or thermal paper at -4, -2, 0, +2, +4 mm from the nominal standoff; measure the marks | 1.5 ± 0.3 mm at the working plane (the design runs 1-2 mm out of focus, [`../../design/architecture.md`](../../design/architecture.md) section 3) |
| C6.4 | **Power check** | Beam into the power meter head (line S-LASER, power check), defocused to the head's rated power density, through the cover slide and nozzle as in use. Command 10, 25, 50, 75 and 100 % (80-800 W), 60 s each, then 100 % for 5 min | delivered power within ±5 % of the command at each step after one correction of the 0-10 V curve; ±2 % stable over 5 min; record the analog curve the G-code uses (`V_PER_W` in [`tracks.py`](tracks.py)) |
| C6.5 | Cover slide and nozzle heating | IR thermometer on the head body, and the cooler's return temperature, after the 5-min run | head body ≤ 50 °C; cooler return within its rating (estimate; set by the head maker's limit) |
| C6.6 | Back-reflection photodiode, live | Fire 100 W for 1 s on a polished copper coupon, flat, under the head at 0° tilt, then at the mount's 3-6° tilt; read the photodiode signal | the signal at 0° tilt is clearly above the 3-6° tilt reading (shows the detector sees return light); the trip level set from ping 3's design, below the source's back-reflection rating |
| C6.7 | Enclosure survey | LSO's survey: at full power on a scattering target, IR viewer and detector cards along seams, the window, the door gasket and the roof bellows | no detectable leak; the LSO signs Class 1 in operation |

## C7. Powder: feeder calibration, heel, stream (laser off)

| # | Test | How | Pass (proposed) |
|---|---|---|---|
| C7.1 | Feed curve | For each feeder and powder (316L, CuNi 90/10, NAB): 5 speed settings, 2 min each into a tared cup at the nozzle (carrier on, chamber purged), on a 0.01 g balance | linear fit with R² ≥ 0.98; repeatability ±5 % over 3 runs; record the curve (`FEED_V_PER_GMIN` in [`tracks.py`](tracks.py)) |
| C7.2 | Start-up time | Log the cup's weight at 2 Hz after a step from 0 to the mid setting | steady within ±5 % in ≤ 4 s (the G-code waits 4 s; lengthen it if not) |
| C7.3 | **Heel** | Fill 500 g, run at mid setting until flow stops, weigh what stays in the hopper and the disc | the heel, in grams; the study's top open question for the atomizer's 0.5 kg lots (decision 5) |
| C7.4 | Stream and powder focus | Side camera with a light sheet or LED backlight: carrier 2, 4 and 6 L/min | powder waist about 2.6 mm wide at the focus (the stream-gas study's model) and the focus 1-3 mm below the working plane |
| C7.5 | Catch efficiency | During C8, weigh the substrate before and after a 60 s track and compare with the powder fed (C7.1's curve) | the number goes into the powder budget; the plan assumes 30 % ([`tracks.py`](tracks.py)) |
| C7.6 | Grounding | Resistance from each feeder, hose fitting and the hopper lid to PE | ≤ 10 Ω (estimate; the LPBF's powder-handling practice) |

## C8. First single tracks

[`tracks.py`](tracks.py) writes the matrix ([`out/single_tracks.csv`](out/single_tracks.csv), 126 tracks on 7
plates) and its G-code ([`out/single_tracks.ngc`](out/single_tracks.ngc)). Each track is 30 mm long on a 316
substrate (line X-CONS-POWDER: 1/4 in. 316 plate cut to 6 x 6 in.), with a 5 mm run-in at speed and a 4 s
feeder settle.

| Block | Plate | Alloy | Plate temperature | Powers | Speeds | Tracks |
|---|---|---|---|---|---|---|
| S0 | P1 | 316L (shakedown) | 25 °C | 400, 600, 800 W | 5, 10 mm/s | 6 |
| S1 | P2-P4 | CuNi 90/10 | 400, 200, 25 °C | 400-800 W in 100 W steps | 5, 7.5, 10, 15 mm/s | 60 |
| S2 | P5-P7 | NAB | 400, 200, 25 °C | 400-800 W in 100 W steps | 5, 7.5, 10, 15 mm/s | 60 |

![Single-track matrix, colored by what the melt-pool model expects](out/single_tracks_matrix.png)

- **What the model expects** (thin-wall heat flow, base absorptance): of the 120 copper-alloy tracks, 34 fall in the
  window (at least 1.3 × the fusion power, below over-melt), 35 are marginal, 47 are under the model's fusion power
  and 4 over-melt. The melt-pool study found published IR walls at 44-76 % of its liquid-pool power, so many "under"
  cells may fuse; the matrix keeps them to find the true edge.
- **Run order** is randomized within each plate (seeded), so drift in the cover slide or the powder doesn't read as a
  trend in power or speed.
- **Order of plates:** S0 first (316L proves the machine on the easiest powder), then CuNi 90/10 at 400 °C (the lowest
  power need and the 500 ppm O₂ limit), then NAB at 400 °C (100 ppm), then the 200 °C and 25 °C plates.
- **Feed:** the mass flow for a 0.5 mm layer of a 1.5 mm bead at 30 % catch: 6-17 g/min (estimates). C7.1's curve
  turns that into volts.
- **Powder,** counting the whole time the feeder runs (4 s settle, run-in, track, run-out): about 104 g of CuNi
  90/10, 89 g of NAB and 8 g of 316L over the matrix. With the C7 heel on top, a 0.5 kg atomizer lot covers the NAB
  block and two thin NAB walls at the most (see [`first-wall.md`](first-wall.md)).

**Measure on every track** (columns in `out/single_tracks.csv`): continuity, width, height, cracks (10x loupe), the
photodiode's peak signal, and the chamber O₂ at the start. **Section** the 4-6 most promising tracks per block
(polish, etch): dilution 10-30 % into the 316 and a wetting angle under 90° (estimates from the DED literature's
usual targets) choose the 2-3 settings for the first wall.

## C9. Hand-over

The machine is commissioned when every row of the C1-C8 data sheets is filled in and passed, the LSO has signed C6.7,
EHS has passed H3 and H4, and at least one copper alloy has a continuous, crack-free track window on 316 with dilution
in 10-30 %. File the sheets, the purge fit, the power curve, the feeder curves and the chosen settings next to the
SOP; then start the first wall ([`first-wall.md`](first-wall.md)).

## Instruments for commissioning

Most are common lab items; check the lab's stock before buying. The ones the order list doesn't carry are priced in
[`order.md`](order.md), section "Commissioning instruments" (estimates unless a read is given there).

| Instrument | Used in |
|---|---|
| Low-resistance ohmmeter and 500 V insulation tester | C1.1, C1.2 |
| True-RMS clamp meter | C1.3, C3.4 |
| USB oscilloscope (2 channels) | C4 response times |
| Digital manometer, 0-2,000 Pa, logging | C5.1, C5.4 |
| Dial indicator with magnetic base, 300 mm steel rule, feeler gauges | C2.3, C2.4 |
| Type K reader with 5 thermocouples, IR thermometer | C3, C6.5 |
| 0.01 g balance (600 g) | C7 |
| Thermal paper or anodized aluminum coupons, polished copper coupon | C6.3, C6.6 |
| Sectioning saw, mounting, polishing, optical microscope | C8 (the lab's metallography, shared with the LPBF) |
