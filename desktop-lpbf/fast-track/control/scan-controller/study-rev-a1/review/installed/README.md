# The scan board as it will be used: box, place, heat, noise, wiring, environment

A review asked for on [PR 653](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/653),
done 2026-12-25. It covers rev A (the ordered board) and the rev A1 study's rounds 2 and 3, installed
the way the current FT-1 documents describe. Nothing was built or measured; nothing outside this
folder was changed.

Every statement carries one of these labels. **Verified**: read in a board file, a repo document or a
maker's document, named where it is used. **Simulated**: ngspice or the Dec 17 thermal model.
**Model**: a hand formula, scripted. **Estimate**: a number I chose. **Suspected**: reasoned, not shown.

## Answer

- **Nothing found here should stop the board from being ordered.**
- **Three changes belong on the board before a reorder.** They are small, and
  [`fixes/installed_a1.py`](fixes/installed_a1.py) applies them on top of round 3's part list.
  1. A 4.7 nF 1 kV capacitor and a 1 MΩ resistor from `GND_L` to the chassis at J3. Rev A, round 2
     and round 3 all have nothing there (verified in both board files and in round 3's script).
  2. Gate optocouplers with a guaranteed common-mode rating. The plain 6N137 has none (verified in
     Everlight's sheet). Lite-On's 6N137S-TA1-L drops in and was in stock on Dec 25.
  3. An unpopulated 10 nF footprint across `GATE_OUT` at J3.
- **The installation is not ready, and none of what it lacks needs the board.** The closed box has no
  RESET button, so the gate can never be enabled with the lid on. The cutouts for all three
  terminal plugs are the wrong height. The status cable doesn't fit its gland. The wiring plan and
  the box disagree about shields, and three of the box's six cables are in no wire list.
- **Keep the air around the box at or below 35 °C** (30 °C with the W5500 fitted or the lid covered).
- **One standard fast-transient pulse cannot make a gate the laser responds to, but on the board as
  ordered the margin is about two.** The gate can be wrong for up to 2.3 µs when `GND_L` has no tie,
  against about 5.4 µs for the laser to respond (simulated, with estimates for the lead's damping
  and the laser's input). With the tie and a rated optocoupler, a pulse of up to 4 kV causes no upset
  at all (simulated). My first summary said 0.4 µs and "50 times shorter"; a second check with the
  lead's inductance in the circuit corrected that.
- **One case is not excluded:** megahertz ringing lasting many microseconds across the laser barrier,
  as an arcing contact on an unsuppressed coil can make. The three board changes, a shield bonded at
  both ends and a suppressor on every coil are what keep it off the barrier.

## 1. Is the setup still true?

No. Position P3 and the box are unchanged in the CAD, but most of what surrounds them has moved since
Dec 17. The survey with file and line for every row is
[`setup/current_setup.md`](setup/current_setup.md).

| Dec 17 assumption | What the documents say now | What it changes | Rerun here |
|---|---|---|---|
| The box model is the real casting | Hammond's solid model has 2.25 mm walls leaning 2° on both faces, a 52.0 mm body and a lid lip 1.9 mm lower. The box model has 3.4 mm walls with a straight outside | Fit: the board still fits (0.90 mm at the tightest), but the cut list is wrong | [`fit/`](fit/FIT.md) |
| The air at the box is 25 °C room air; 44 °C in the cabinet rests on a "23.6 °C room" | No room temperature is on file; a chiller now adds 1.9 to 2.5 kW to the room; the box is 325 mm under a sealed cabinet shedding 79 to 139 W | Heat: a limit for the air, in place of a temperature at 25 °C | [`thermal/`](thermal/THERMAL.md) |
| The thermal script reproduces its Dec 17 numbers | As checked in it falls back to an estimate 3 K hotter, because the stored copper map no longer matches the board | Heat | Reproduced by loading the stored map; round 2's map is not in the repo |
| The laser lead is one shielded two-pair cable to one connector shell | A split lead to a DA-15 and a BNC, not ordered; the laser's commons are unknown | Noise: whether `GND_L` floats or follows the laser's chassis | [`noise/`](noise/NOISE.md), both cases |
| The laser's inputs are isolated and respond in 20 µs (IPG guide for the 200 W model) | The lab's unit is a YLR-400-SM-EOS with other connectors; its guide was not found | Noise: the 20 µs is a sister model's "typical" | Bench list, items 8 to 10 |
| `GND_L` floats and a tie to chassis is "worth fitting" (Dec 17 SI study) | Still not in rev A, round 2 or round 3 | Noise and static | [`noise/`](noise/NOISE.md) |
| The gate optocoupler is rated 5 kV/µs (Dec 23 BOM review) | Everlight gives the plain 6N137 no rating; the 5 kV/µs was the distributor's listing | Noise | [`noise/`](noise/NOISE.md) |
| Status and laser shields end all round at the hood | The wiring plan cuts every shield back at the far end; the status cable is 11.4 mm against a 9 mm gland | Cables, fit, fields | [`CABLES.md`](CABLES.md) |
| The 24 V pair, USB, PE strap and status cable enter the cabinet together | Status and 24 V have two separate glands; USB and the strap have no route | Fields, ground loops | [`CABLES.md`](CABLES.md); fields rerun |
| `GND` meets the chassis once, and 0 V meets PE once | R37 is a second 0 V to PE bond | Ground loops | [`noise/`](noise/NOISE.md), section 4 |
| 24 V comes from the cabinet's own DIN-rail supply | The heater supply (HRP-600-24) stands in until the SDR-240-24 is bought | Ripple, hot-plug | [`noise/`](noise/NOISE.md), section 6 |
| The chiller is a CW-6000DN at 17.4 A in a known place | Not bought; the pick is smaller, with a relay-switched pump motor; its place is open | Fields; room heat | fields rerun |
| "The drives are inside the stages" | The piston is now a stepper with an outside driver and motor cable | Fields | fields rerun |
| The neighbors are the 19 cables in the CAD | 13 more cables pass P3 on the wiring plan's routes: valve cords, the vibration motor's, and others | Fields | fields rerun |
| The XY2-100 cable is 2.4 m, 6 pairs | 5 pairs, 3 m; a molded untwisted cable as a bench stand-in | Inside the 2 to 5 m the link was simulated for | no |
| USB is 1.1 m to the Pi | 2 m; the host may be a laptop | Ground loops, static | [`noise/`](noise/NOISE.md), section 4 |
| The box is far from powder | 317 mm from the process box, 132 mm from the exhaust HEPA, with open cutouts | Environment | [`ENVIRONMENT.md`](ENVIRONMENT.md) |
| Someone can reach RESET | The box has no button and no hole for one | Use | [`fit/`](fit/FIT.md), section D |

Still true (verified): P3 is free while no PC is bought; the contactors, SSRs and switching supplies
are 0.4 m or more from the box; the laser has no fans; the bench top is wood; air pressure is 85.5 kPa.

The fields rerun for the new neighbors was still running when this page was first committed. Its
result goes in [`fields/`](fields/) and in this section when it lands.

## 2. Heat

Full report: [`thermal/THERMAL.md`](thermal/THERMAL.md). All simulated; second checks by hand.

- **Limit: 35 °C air around the box**, at worst-case load with 7 K to spare. 30 °C with the W5500
  fitted or the lid covered.
- **Hottest parts** at 25 °C and typical load: U22 (78L05) 61 °C, PS2 56 °C, U20 56 °C, C1 48 °C.
  PS2 and U20 reach their 85 °C ratings first.
- **Sun** on a bare lid costs up to 13 K of limit; white paint wins it back. **A covered lid** costs
  4 to 7 K. Lid covered and both long sides blocked: over the rating at 25 °C with worst-case load.
- **In the cabinet** at its estimated 44 °C: worst-case load is 1 to 4 K over. Don't move the box
  there without a rerun.
- **Life:** C1 sets it, about 54,000 h at 35 °C and typical load. The optocouplers don't limit it
  (gate LED at 7 to 12 mA against a 5 mA threshold; status inputs 9 times over).
- **The room is the risk, not the box:** 1.9 to 2.5 kW from the chiller into about 37 m³.

## 3. Noise

Full report: [`noise/NOISE.md`](noise/NOISE.md).

- **False gate:** the answer above. The laser-side stage has no memory, so a false gate lasts as long
  as the upset (simulated). How long that is depends on what crosses the barrier: up to 2.3 µs for
  one standard pulse with no tie, 0.6 µs with the tie and the plain 6N137, nothing with the tie and
  a 10 kV/µs part (simulated). Round 3's second gate channel does not help against a transient
  across this barrier: both optocouplers sit on it with the same polarity (simulated).
- **Static:** a discharge onto the laser lead's return can put 1.9 to 6.9 kV across a 0.95 mm gap
  with no tie, 0.25 kV with one (model). USB is the weakest port: expect a dropped link, not damage.
- **Ground loops:** small. With R37 at 0 Ω, 85 % of the board's 0.1 to 0.16 A returns in the PE strap
  (model). The Dec 23 machine-fit review offers 1 MΩ with 10 nF in its place. I would keep 0 Ω: with
  the capacitor, one fast-transient pulse into the 24 V port can lift `GND` 140 to 280 V off the box
  for a microsecond (model: 1.4 to 2.8 µC into 10 nF, a 100 V part), against 40 to 80 V for 5 ns
  across a solid bond, and 20 % of the return current moves into the USB cable. Write the second
  bond into the wiring plan.
- **Between the isolated grounds:** no steady voltage comes near a rating. `GND_H` may sit at about
  17 V AC if the head's 0 V is earthed nowhere (estimate).
- **Hot-plugging J1:** 15 to 39 % of the fuse's melting energy (simulated). Safe, not a habit.

## 4. Cables and grounding

Full page: [`CABLES.md`](CABLES.md). Pin-outs verified at every end that exists on paper; shields,
glands, strain relief and wrong-plug cases are there, each with its fix.

## 5. Environment

Full page: [`ENVIRONMENT.md`](ENVIRONMENT.md). Powder needs the box's openings closed. Argon,
humidity and vibration are fine; the board's first bending mode is about 90 Hz (estimate).

## 6. Fit

Full report: [`fit/FIT.md`](fit/FIT.md), measured on Hammond's own solid model and drawing, the
routed board's STEP and the makers' connector drawings.

- **Probe and reset with the lid on: no.** Nothing of 52 items can be reached or read. The spec makes
  a person press RESET after every power-up and every permit drop (verified, `design/spec.md` §3a),
  and the box has no button.
- **The board fits the real casting:** 0.90 mm at the notch and at the two front corners.
- **The cut list does not:** the J3, J4 and J1 cutouts are the wrong height for the plugs, the DB-25
  spot face would leave 0.2 mm of wall, and the DB-25 plug stops 3.4 mm short of full mate.

## 7. Fixes, by where they are made

"How sure" says what the finding rests on. Fixes already on the Dec 23 machine-fit list are not
repeated: IN4 taking 24 V, pin names on the silkscreen, and nets on MH1 and MH4.

### On the board: these go in before a reorder

| Where | What goes wrong | How sure | Smallest fix |
|---|---|---|---|
| `GND_L`, at J3 | Nothing ties the laser island to the chassis. A fast step between the laser and the box lands across the gate optocouplers (24 to 89 % of it) and rings there, so one standard pulse can hold the gate wrong for up to 2.3 µs. A static discharge onto the lead's return can flash over the 0.95 mm gap at PS2 | Missing tie: verified. Step fraction: model and ngspice agree, and the 89 % matches the Dec 17 field solve's 91 %. Upset length: simulated, with the lead's damping an estimate. Flashover: suspected | C78 4.7 nF 1 kV and R85 1 MΩ, `GND_L` to `CHASSIS`, within 10 mm of J3 pin 2 |
| U20, U21 | The plain 6N137 has no common-mode rating, so nothing bounds how small a step upsets the gate | Verified in Everlight's sheet. The replacement's 10 kV/µs is from Lite-On's sheet, tested with a 350 Ω pull-up; the board uses 1 kΩ | BOM line: 6N137S-TA1-L, LCSC C92651. Check JLCPCB's assembly library first |
| `GATE_OUT`, at J3 | A single upset passes to the laser at full height (11 V for as long as it lasts). Round 3's R33 removes the 0.25 µs filter rev A had when disarmed | Simulated | C79, a 10 nF footprint across J3 pins 1 and 2, not fitted. It takes a 0.25 µs upset to 2.6 V and costs 0.8 µs of edge delay |

### On the board: decide before a reorder

| Question | If yes | If no |
|---|---|---|
| Should RESET be pressed at the operator's station and not on the box? The box sits about half a meter back from the bench's front edge, under the cabinet (estimate from the CAD's coordinates) | It needs an isolated input, for example a fifth channel on J4. J9 on a 2 m lead would put an unprotected logic node outside the box | A button on the box wall wired to J9: no board change |
| Should J2's flange meet the box wall, as the box model assumed? It stands 2.4 mm behind it | Move J2 2.4 mm toward the edge. The board then goes in tilted, not flat | A 2.4 mm conductive spacer frame: no board change (my pick) |

### In the box

| Where | What goes wrong | How sure | Smallest fix |
|---|---|---|---|
| RESET | Nobody can press it with the lid on, so the gate can never be enabled | Verified: spec §3a, the box's openings and its BOM | A sealed momentary button in the rear wall, 100 mm of twisted pair to J9 |
| J3, J4, J1 cutouts | The plugs don't pass: J3 and J4 hang 2.0 mm below the lower edge, J1 stands 5.1 mm above the upper edge | High: KEFA's drawings, to 0.2 mm | Lower J3's and J4's edge by 2.6 mm; raise J1's by 5.6 mm. Cut them to the plugs in hand |
| DB-25 | The spot face leaves 0.2 mm of wall, and the plug stops 3.4 mm short | High for the wall (my own measurement of Hammond's model: 2.25 mm at every height); medium for the mate (jack-post size from memory) | No spot face. Open the two screw holes to 6.5 mm for J2's own jack screws; add the spacer frame |
| The box model | Its walls, heights and bosses are not the real casting's, so every cut depth is off | High: two readings agree to 0.13 mm | Rebuild it on Hammond's solid; measure the box that arrives before drilling |
| Hood | It can't slide back on glanded cables; the terminal screws can't be reached; its screws hold in 4.4 threads; two glands 22 mm apart can't both be turned | High for geometry; medium for gland sizes | Two-piece hood, through screws with nuts, J1's gland moved 5 mm |
| Openings | Powder can enter at the USB cutout, around the DB-25 and under the hood | Openings measured; powder level unknown | Collar on the USB cable, the spacer frame, the hood's tab bent to 92° |
| Rev A boards already ordered | No `GND_L` tie | As above | The same two parts, leaded, from J3 pin 2 to the hood's ground stud |
| The Pico's corner | It overhangs the nearest standoffs by 54 mm; a press on BOOTSEL bends it 0.4 mm | Model | Optional: a stick-on support post under that end |
| Lid | Sun or anything laid on it takes 4 to 13 K of the limit | Simulated | Keep it clear; paint it white if sun can reach it, masking the joint |

### In the wiring

| Where | What goes wrong | How sure | Smallest fix |
|---|---|---|---|
| Laser lead | Not specified. A shield at one end only, or a coax shell clamped in the gland, puts the step across the barrier | Model | Overall shield bonded at the gland and at the DA-15's hood; `GND_L` inside it |
| Status cable | 11.4 mm in a 9 mm gland; shield open at the box | Verified in both documents | A 5- or 7-core shielded cable of 9 mm or less, shield bonded at both ends |
| PE strap, USB cable, laser lead | In no wire list, with no gland or route in the cabinet | Verified | Add them; run the strap, USB, 24 V and status cables as one bundle |
| X4:30 and X4:31 | Heartbeat (5 V only) next to +24 V: one slip puts 1.1 W into a 0.25 W resistor | Model; the same figures as the machine-fit review | A spare terminal between them; label X4:30 |
| Contactor and valve coils | No suppressor is specified for K1 and K2; the valves' is "an estimate". An arcing contact is the one false-gate case not excluded, and IN2 reads the G-04 coil directly | Suspected | A diode or suppressor on every DC coil, required, not optional |
| The head's earth | The ±15 V midpoint has no decided bond; no document bonds the gantry or head housing to PE | Verified as undecided | Bond the gantry to PE; decide the midpoint after bench item 12 |
| 0 V to PE | The plan says one bond; R37 makes two | Verified | Keep R37 at 0 Ω and write the exception into the plan |
| O₂ analyzer relay | Its factory setting is not fail-safe, and a switch can make it ignore the DIP setting | Verified in its manual | Set it fail-safe and test it by pulling the analyzer's power |

### In firmware and on the host

| Where | What goes wrong | How sure | Smallest fix |
|---|---|---|---|
| Status LEDs | None can be seen with the lid on | Verified (geometry) | Show PERMIT, HOST_OK, ARM, IN1 to IN4 and LASER_PG on the host; they are already read |
| BOOTSEL | It can't be held with the lid on | Verified (geometry) | Keep reboot-to-bootloader over USB in the firmware |
| USB link | A burst or a discharge may drop it | Suspected | Reconnect without a power cycle; log each permit drop with a time, so it can be matched to what switched |
| Second gate channel | It is not a second barrier against noise | Simulated | None; don't count it as one in any argument about transients |

### In the room

- Log the air temperature beside the box through a full build with the chiller running.
- Ask Facilities for the room's design temperature (already an open question in the lab's list).

## 8. Bench list

[`BENCH.md`](BENCH.md): eighteen measurements with the tool and the pass limit for each.

## Checked and found fine

- J2's pin-out against SCANLAB's sheet, pin for pin; J1 and J4 against the cabinet's terminals.
- No wrong plug does damage; reverse polarity on J1 and on the status inputs is harmless.
- The entry (F1, D1, D2, C1) against hot-plug inrush and the heater supply's ripple.
- Static discharge on the box, the DB-25 pins, `GATE_OUT`, `AOUT`, J4 and J1.
- Isolation ratings against every steady voltage between the grounds.
- Gate and status optocoupler drive margins over life.
- The board in the real casting, all 187 part solids, the lid and the floor.
- The board's first bending mode against the machine's motors and fans.
- Every steady voltage against argon's breakdown minimum; no condensation while powered.
- The Dec 17 thermal numbers, reproduced to 0.01 K.

Each report has its own longer list.

## Checked a second way

| Finding | First way | Second way | Agree? |
|---|---|---|---|
| No `GND_L` tie | Parsed both board files for parts on two grounds | Round 3's script and the study's README | yes |
| Step fraction across the barrier | Capacitive divider by hand | Dec 17 field solve: 91 % against my 89 % | yes |
| Pulse-train gate level | ngspice: 0.69 V and 4.74 V | Duty times 12 V: 0.4 V and 4.5 V | yes |
| Rev A's 0.25 µs filter | ngspice | R × C × ln by hand: 0.2 µs | yes |
| Thermal model | Reproduces Dec 17 to 0.01 K | Wall rise, sun load and capacitor life by hand: 7.5 K, 20.5 K, 53,000 h against 7.5, 20.6, 54,000 | yes |
| 6N137 rating | Everlight's PDF, read twice | The distributor's record shows where "5 kV/µs" came from | yes |
| Casting walls | Fit agent: sections of Hammond's solid, and the drawing's vectors | My own ray casts on the solid: 2.250 mm at six heights | yes |
| RESET with the lid on | Fit agent: geometry | My read of the spec, the box's BOM and the wiring plan: no button anywhere | yes |
| Longest upset from one standard pulse | Hand: the barrier voltage follows the pulse's shape, 0.33 to 0.37 µs | ngspice with the lead's inductance: up to 2.3 µs with no tie; none with the tie and a rated part | **no: corrected** |
| Hot-plug energy | ngspice | An earlier hand figure of 52 % was wrong (wrong fuse rating); the data sheet gives 15 to 39 % | corrected |
| A molded DB-25 cable driving "do not connect" pins | Suspected at first | `design.py`: the Z driver is not fitted, so the pins are open | retracted |

## What this review did not do

- No bench work. Every upset width and every temperature is a model.
- The laser: its connectors, commons, input resistance and shortest gate are unknown until it
  arrives. A confidential-marked IPG sheet turned up in a search; its numbers are not used here.
- Makers' models for the plugs, glands, jack posts and backshell (their sites refused the runner):
  those sizes are from KEFA's drawings or from memory, as marked in the fit report.
- Round 2's copper in the thermal model (its map is not in the repo).
- JLCPCB's assembly library for the Lite-On part.
- The area's classification for combustible dust.

## Files

| Path | What |
|---|---|
| [`setup/current_setup.md`](setup/current_setup.md) | What the current documents say about the installation, with file and line |
| [`sources/FACTS.md`](sources/FACTS.md) | Data-sheet and manual facts, each with its link and where it was read |
| [`thermal/`](thermal/THERMAL.md) | Heat report, script, results, figure |
| [`noise/`](noise/NOISE.md) | Noise report, three scripts, ngspice deck, results, figure |
| [`CABLES.md`](CABLES.md) | Cables, shields, grounding, pin-outs, wrong-plug cases |
| [`ENVIRONMENT.md`](ENVIRONMENT.md), [`environment/`](environment/board_modes.py) | Powder, argon, humidity, vibration, cleaning; the plate model |
| [`fit/`](fit/FIT.md) | Fit report, five scripts, results, figures |
| [`fixes/installed_a1.py`](fixes/installed_a1.py) | The three board changes as edits to the part list |
| [`BENCH.md`](BENCH.md) | The bench list |
