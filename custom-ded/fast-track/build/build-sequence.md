# Build sequence: the fast-track powder DED, from the order to the commissioning hand-off

For [issue 523](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/523) (ping 11), 2026-12-17. The
machine is the fast-track study's goal 3 pick, `IR800AC/POW2CN/CNCOAX/LINKIT/DIYBOX/RAD/LASER/HEAT400`
([`../README.md`](../README.md)): CuDED-1's design ([`../../design/architecture.md`](../../design/architecture.md))
with an 800 W air-cooled fiber laser and a torch cooler with an air radiator in place of the 1 kW water-cooled source
and the chilled-water loop. The parts are in [`order.md`](order.md) and [`order_list.csv`](order_list.csv); the
commissioning that follows the last step is [`commissioning.md`](commissioning.md).

**Status: a plan. Nothing has been ordered or built.** Hours are estimates, sized against the study's build hours for
each order line.

## How to use it

- **The steps live in [`steps.csv`](steps.csv)**, one row each: who does it, the order lines whose parts it uses, the
  steps it waits for, its hours, the tools, the check that closes it, and whether the lab's robot can help. Edit the
  CSV, then run `python custom-ded/fast-track/build/sequence.py`. It checks the table (ids unique, every dependency
  exists, no cycle, every order line with build hours used by some step), schedules it, rewrites the table at the end
  of this file, and writes [`out/sequence_schedule.csv`](out/sequence_schedule.csv),
  [`out/sequence_hours.csv`](out/sequence_hours.csv) and [`out/sequence_gantt.png`](out/sequence_gantt.png).
- **A step is done when its check passes** and is written in the build log (a copy of `out/sequence_schedule.csv`
  with a date, initials and a note or photo per step). The next step that waits for it can then start.
- **Who:** *student* is one student at 20 h/week, as the study assumes; *shop* is BYU's machine shop or a welder on
  contract (cutting, welding, drilling the heater plate); *student+robot* is a student step where the lab's UR12e on
  its MiR250 carries or places parts. The robot never builds the machine: it carries boxes and sealed powder jars and
  holds parts on pins, which is the role [`../../lab-fit/robots.md`](../../lab-fit/robots.md) gives it (logistics, not
  deposition). Steps that need a person's feel or a qualified person (welding, mains wiring, fiber, optics,
  alignment, soft seals) say why in the robot column.
- **Hold points.** Mains wiring (X5.2, L8.3) is checked and signed by a qualified electrician before anything is
  powered. The first power-on is commissioning stage C1, after BYU Facilities has energized the circuit (hold H1 in
  [`commissioning.md`](commissioning.md)).

## Rules during the build

1. **The laser stays unpowered for the whole build.** It is unboxed in step L8.1 and wired in L8.3, but its mains
   breaker stays locked off (lock-out tag-out) and its key stays with the Laser Safety Officer's key log until
   commissioning C6. The guide beam is first switched on in C6 too.
2. **The fiber is the most fragile part on the machine.** Never bend it below the data sheet's minimum radius, never
   pull it by the QBH, and keep both dust caps on until H8.6. A crushed or scratched fiber is a new source.
3. **Gas-tight means gas-tight.** The purge model needs the chamber to leak less than a 0.07 mm gap round the door
   (half-life at least 10 s from +500 Pa, [`purge_curve.py`](purge_curve.py)); continuous seams and the door gasket
   are where that is won or lost. Step E2.10 is the early check; C5 is the real one.
4. **No powder until commissioning C7.** The feeders are tested empty (F9.1, F9.6). Powder stays sealed in its jars in
   the powder cabinet (K1.3) and is opened only in the glovebox.
5. **Nothing combustible in the chamber.** No paint, tape, cardboard or wiping rags left inside (E2.11); the heater
   plate runs at 400 °C.

## How long it takes

| | This sequence | The study's model |
|---|---|---|
| Hours on the order lines | 272.5 h | 266 h |
| Drawings, wiring diagram, LinuxCNC configuration, SOP | 43 h | not counted separately |
| Student hours (student and student+robot steps) | 277.5 h, of which the robot helps on 16 h | |
| Shop hours | 38 h | |
| Build ends, with the shop in parallel | week 14.1 after the order | week 14.3 |
| Build ends, one person doing everything | week 15.8 | |
| Commissioning ([`commissioning.md`](commissioning.md)) | about 92 h: 4.6 weeks at 20 h/week, 2.3 weeks full time | 4 weeks |
| Approvals after the build (field evaluation) | 3 weeks, as the model | 3 weeks |
| **First single tracks** | **about week 21.7** at 20 h/week (14.1 + 4.6 + 3) | week 21.3 |

The model's numbers are the goal 3 pick's in [`../out/summary.json`](../out/summary.json) (`build_end_weeks`,
`commission_weeks`, `approval_weeks`, `weeks_exp`). Lead times come from [`order_list.csv`](order_list.csv): each part's
lead in weeks, an estimate from the stock or lead text read on 2026-12-17 ([`order.md`](order.md)). A step waits for
the longest part on its lines, except the long-lead parts that only one step needs (the `first_step` column), which
hold back only that step: the trace-O₂ analyzer and its pump (8 weeks) hold G6.3, the custom roof bellows (5) E2.6,
the sintered diffuser (4) E2.8, the photodiode's filter and post holder (Thorlabs, 4) S10.6, and the powder splitter
(6) F9.4. Spares hold back nothing. Held for their whole line, the same leads would end the build at week 16.5. The
new 208 V circuit (FW-NEW208, 8 weeks expected) is on the critical path only if Facilities takes longer than the
build; see [`circuit.md`](circuit.md).

![Gantt chart of the build sequence: 13 chapters across about 14 weeks, with the frame and enclosure (shop then
student) from week 2, motion from week 5, the laser and head from week 9.3, the feeders at week 11, the safety kit at
weeks 12 to 13.5, and the close-out at week 14.1, just before the model's 14.3 weeks](out/sequence_gantt.png)

*Each bar is one step, colored by who does it. The dashed lines are the weeks parts arrive (the longest lead per
line). The student's time, not the parts, sets the pace after week 2: the 14 weeks of student hours start as soon as
the first parts come in, and the 6-week feeders and head parts arrive while the student is still on the frame and
motion.*

## What a second student buys

The model's sensitivity run with two students (`weeks_exp_two_students` in [`../out/summary.json`](../out/summary.json))
cuts the goal 3 pick from 21.3 to 15.0 weeks. Scheduled on this table (`sequence.py`, each student step to whichever
of the two can start it first), a second student at 20 h/week ends the build at **week 8.3** instead of 14.1
(`start_week_two_students` and `end_week_two_students` in [`out/sequence_schedule.csv`](out/sequence_schedule.csv)).
The new 208 V circuit (8 weeks expected) is then close to the critical path, so Facilities' date matters more.

## The steps

The table is generated from [`steps.csv`](steps.csv) by `sequence.py`; edit the CSV, not the table.

<!-- steps:start -->
| Step | Who | What | Waits for | Hours | Check | Robot |
|---|---|---|---|---|---|---|
| **0 Before the parts** | | | | | | |
| P0.1 | student | Export the build drawings from the CuDED-1 CAD (frame cut list, skin, door, roof and floor DXFs, Z tower, head bracket with the 3-6 deg tilt) and send the sheet parts to be laser cut. *Tools: CadQuery model (custom-ded/cad), CAD viewer.* | - | 8 | drawing set reviewed by a second person; cut list totals match the E-DIYBOX material order | no: design work |
| P0.2 | student | Draw the wiring diagram and I/O list from architecture.md section 10, changed for the air-cooled source (no laser water) and the torch cooler's flow switch in place of relay K5. *Tools: diagram tool (KiCad or draw.io).* | - | 10 | every input and output in the I/O list has a terminal; both safety chains drawn with their channels | no: design work |
| P0.3 | student | Write the LinuxCNC 2.9 configuration in simulation: HAL for the Mesa 7I76EU and its 7I83 analog card, the software permissives, the 0-10 V laser command on analog out 0, the gate on digital out 0, feeder and gas outputs. *Tools: LinuxCNC sim on any PC.* | P0.2 | 8 | every permissive in commissioning.md C4.12 blocks the gate in sim; tracks.py's G-code runs in sim with no errors | no: software |
| P0.4 | student | Draft the SOP and the LSO package: Class 1 enclosure drawings, window rating at 1,080 nm, the interlock chain, key control, labels. *Tools: word processor.* | P0.2 | 6 | package sent to the LSO (hold H2 needs it) | no: documents |
| P0.5 | student | Mark the footprint in CB 154 (1,320 x 871 mm, or 2,460 x 871 mm with the rack), check the door widths and the floor load (about 625 kg, estimate; footprint and mass from custom-ded/cad/README.md), and the route for the exhaust duct. *Tools: tape measure, floor tape.* | - | 2 | the machine passes every door on its route; space for the cylinder manifold on a wall | no: survey |
| **1 Receiving and kitting** | | | | | | |
| K1.1 | student+robot | Receive each delivery: check part numbers and quantities against order_list.csv, photograph, log in the receiving sheet, shelve by chapter. *Tools: receiving sheet, camera, shelves.* | - | 6 | every line received or chased; damage claims filed within the carrier's window | R: the UR12e on its MiR250 carries boxes from the receiving cart to the chapter shelves (boxes under 12 kg) |
| K1.2 | student | Laser crate: check the tilt and shock indicators, keep it boxed and upright at 10-40 C until chapter 8. | K1.1 | 0.5 | indicators intact; photo filed | no: crate handling |
| K1.3 | student | Powders: log lot numbers and certificates, store sealed in the steel powder cabinet; open only in the glovebox. *Tools: powder log.* | K1.1 | 0.5 | every lot labeled with alloy, size cut, lot and date | R: carries sealed jars to the cabinet |
| K1.4 | student | Argon: two size-300 cylinders chained to the wall in the cylinder restraints, caps on. *Tools: cylinder cart.* | K1.1 | 0.5 | both restrained at two points | no: cylinder handling |
| **2 Frame and enclosure** | | | | | | |
| E2.1 | shop | Cut the 40 x 40 x 3 mm steel tube to the cut list; deburr; label each piece. *Tools: bandsaw, deburring tool.* | P0.1, K1.1 | 6 | lengths within 0.5 mm | no: shop |
| E2.2 | shop | Weld the frame on a flat table: lower bay, chamber cage, roof tower; check the diagonals. *Tools: MIG or TIG welder, clamps, square.* | E2.1 | 12 | diagonals within 1 mm; chamber cage flat within 1 mm | no: welding |
| E2.3 | shop | Receive the laser-cut skins, door, floor (10 mm) and roof (6 mm) plates; bend the skins. *Tools: press brake.* | P0.1, K1.1 | 4 | bends within 1 deg; holes line up with the frame | no: shop |
| E2.4 | shop | Close the chamber: weld the chamber skins with continuous seams (gas tight), or bolt them with gasket and sealant where they must come off. *Tools: welder, rivnut tool, sealant.* | E2.2, E2.3 | 12 | no visible gaps; seams continuous | no: welding |
| E2.5 | student | Door: hinges, compression latches, silicone sponge gasket all round, the rated window in its frame with a sacrificial cover on the inside. *Tools: drill, rivnut tool, torque driver.* | E2.4 | 6 | gasket compressed evenly (paper-strip test at 20 points); latches pull the door shut | no: fitting by feel |
| E2.6 | student | Roof plate on the tower with the bellows ring; clamp the fabric bellows. *Tools: hand tools.* | E2.4 | 4 | bellows clamp gas tight; Z stroke free | no: soft parts |
| E2.7 | student | Drill and fit the bulkheads: argon inlet to the diffuser, outlet to the HEPA housing, O2 sample port, pressure port, 4 powder hoses, 2 water lines, cable glands. *Tools: step drill, hole saw, wrenches.* | E2.4 | 6 | every bulkhead tight; positions as drawn | no: fitting |
| E2.8 | student | Gas diffuser and plenum low on the back wall; outlet high on the right wall through the HEPA housing; relief valve (10-20 mbar) and exhaust check valve. *Tools: wrenches, sealant.* | E2.7 | 4 | flow path as in the purge model: in low, out high | no: fitting |
| E2.9 | student | Lower-bay shelves for the feeders, gas panel and cooler; floor tray (stainless) in the chamber; leveling feet. *Tools: drill, level.* | E2.4 | 6 | machine level within 1 mm/m | no: fitting |
| E2.10 | student | Early leak check: +500 Pa with air, soap solution on every seam and bulkhead; fix and repeat. *Tools: manometer, soap solution, small regulator.* | E2.5, E2.6, E2.7, E2.8 | 3 | no bubbles; half-life from +500 Pa above 10 s (commissioning.md C5.1) | no: inspection by eye |
| E2.11 | student | Paint the outside; clean the inside (no paint inside the chamber, nothing combustible inside). *Tools: degreaser, spray paint.* | E2.10 | 6 | inside bare and clean | no: finishing |
| E2.12 | student | Camera viewport (small rated window) and mount; lit-sign bracket; cable trays on the frame. *Tools: drill, hand tools.* | E2.4 | 3 | camera sees the whole build plate | no: fitting |
| **3 Motion** | | | | | | |
| M3.1 | student | Bench-test each linear module with its closed-loop drive: 100 mm moves at 5 and 20 mm/s, listen for binding. *Tools: bench supply, drive, laptop.* | K1.1 | 3 | smooth, no following-error alarms | no: test |
| M3.2 | student | Y module on the chamber floor plate, parallel to the chamber front. *Tools: dial indicator, straightedge, torque wrench.* | E2.4, M3.1 | 6 | parallel within 0.1 mm over 300 mm | no: precision alignment by hand |
| M3.3 | student | X module on Y's carriage through the adapter plate, square to Y. *Tools: precision square, dial indicator.* | M3.2 | 6 | square within 0.05 mm over 200 mm | no: precision alignment by hand |
| M3.4 | student | Heater mounting plate on insulating standoffs on X's carriage. *Tools: torque wrench.* | M3.3 | 3 | flat within 0.1 mm across the plate (dial indicator on Z) | R: places the plate on its pins; a person torques the screws |
| M3.5 | student | Z module on the roof tower, square to the XY plane. *Tools: dial indicator on a sweep arm.* | E2.6 | 6 | Z within 0.1 mm over 150 mm of travel | no: precision alignment by hand |
| M3.6 | student | Head bracket and the 3-6 deg tilt mount on the Z carriage. *Tools: angle gauge.* | M3.5 | 4 | tilt set and locked at the value the back-reflection study (ping 3) gives | no: fitting |
| M3.7 | student | Connect the head arm to the bellows through the roof. *Tools: hand tools.* | M3.6, E2.6 | 3 | full Z stroke with the bellows free; clamp gas tight | no: soft parts |
| M3.8 | student | Six limit and home switches; heat-resistant cables in a drag chain through the cable glands. *Tools: crimp tools.* | M3.3, M3.5, E2.7 | 8 | each switch trips before the hard stop; cables clear of the heater | no: wiring |
| M3.9 | student | Bellows or way covers over the X and Y screws; heat shield between the heater and the modules. *Tools: hand tools.* | M3.4 | 6 | no screw exposed to powder; shield in place | no: soft parts |
| M3.10 | student | Drives in the cabinet; motor and encoder cables; set the closed-loop parameters. *Tools: drive software, laptop.* | X5.1, M3.8 | 8 | each axis moves in the right direction at the right scale | no: wiring and tuning |
| M3.11 | student | Motion dry run (commissioning C2 preview): home, limits, scale; grease the screws. *Tools: dial indicator.* | M3.10, X5.5 | 7 | C2.2 and C2.3 pass | no: test |
| **4 Heater** | | | | | | |
| T4.1 | shop | Drill the 200 x 200 x 25 mm steel plate for six 1/2 in. cartridge heaters and three thermocouples (or receive the hot plate if the bought option is taken). *Tools: mill with long drills.* | K1.1 | 4 | bores straight, heaters slide in with anti-seize | no: shop |
| T4.2 | student+robot | Cartridge heaters (with boron nitride anti-seize) and the control, edge and limit thermocouples into their bores. *Tools: gripper.* | T4.1 | 1 | each heater fully home; thermocouples at the marked depth | R: as the LPBF's M03-M04 (place and push home with the closed fingers) |
| T4.3 | student | Insulation board under and round the plate; mount the stack on the heater plate on X. *Tools: hand tools.* | T4.2, M3.4 | 2 | no insulation dust left in the chamber | no: fitting |
| T4.4 | student | Heater leads in fiberglass sleeving to a terminal box; SSR, PID and the independent limit controller in the cabinet. *Tools: crimp tools.* | T4.3, X5.1 | 3 | leads clear of the moving modules over the full XY travel | no: wiring |
| T4.5 | student | Substrate clamps that let the plate float (the wall study: a floating plate bows 0.06-0.11 mm, a clamped one up to 0.34 mm). *Tools: hand tools.* | T4.3 | 2 | 152 mm substrate held in X and Y, free to grow | no: fitting |
| **5 Controls** | | | | | | |
| X5.1 | student+robot | Cabinet layout: DIN rails, wire duct, 24 V and 48 V supplies, breakers, the laser contactor, safety relays 1 and 2, interposing relays, terminal blocks. *Tools: DIN rail cutter, crimp tools.* | K1.1 | 6 | layout as drawn; 50 mm between duct and terminals | R: snaps DIN-rail parts onto the rail from a fixture (force mode) |
| X5.2 | student | Mains: disconnect, branch breakers, laser contactor, heater SSR, on a 208 V circuit the 208->230 V buck-boost transformer (Acme T111683) ahead of the machine, so the laser stays above its 200 V floor and the cooler runs on its 240 V setting (circuit.md); checked by a qualified electrician. *Tools: crimp tools, torque screwdriver.* | X5.1 | 6 | torques to the terminal ratings; checked and signed | no: mains wiring |
| X5.3 | student | Mesa 7I76EU (5 step/dir, 32 inputs, 16 outputs) and the 7I83 on its smart-serial port: step/dir to the drives; every input and output in the I/O list. *Tools: crimp tools, ferrules.* | X5.1 | 8 | point-to-point check against the diagram | no: wiring |
| X5.4 | student | Laser interface: 0-10 V command from the 7I76EU's isolated analog output, gate, alarms, and the interlock loop from safety relay 1. *Tools: the source's interface manual.* | X5.3, L8.1 | 3 | pinout checked against the manual twice | no: wiring |
| X5.5 | student | PC with LinuxCNC 2.9; load the configuration from P0.3; Ethernet to the 7I76EU. *Tools: USB stick.* | X5.3, P0.3 | 4 | HAL loads with no errors; every input reads | no: software |
| X5.6 | student | Point-to-point continuity of every wire against the diagram; label both ends. *Tools: multimeter, label printer.* | X5.2, X5.3, X5.4 | 3 | every wire checked and labeled | no: inspection |
| **6 Gas** | | | | | | |
| G6.1 | student | Two-cylinder argon manifold and the CGA 580 regulator on the wall. *Tools: wrenches, leak solution.* | K1.4 | 1.5 | no leaks at 50 psig | no: cylinder work |
| G6.2 | student | Gas panel on the lower bay: main NC solenoid, purge line with the rotameter, two carrier MFCs, the shield MFC, check valves; 6 mm lines to the bulkheads. *Tools: tube cutter, wrenches.* | E2.9, G6.1 | 3 | every line labeled; MFCs read zero with no flow | no: tube work |
| G6.3 | student | Chamber ppm O2 analyzer: sample line from the chamber port near the plate, the sample pump, return to the exhaust; alarm relays to 7I76EU inputs. *Tools: wrenches.* | G6.2, X5.3 | 1 | analyzer reads air at 20.9 % | no: fitting |
| G6.4 | student | Soap-solution leak check of every fitting at line pressure. *Tools: leak solution.* | G6.2, G6.3 | 0.5 | no bubbles | no: inspection |
| **7 Cooling** | | | | | | |
| W7.1 | student | Torch cooler on its shelf; fill with the coolant the head maker names. | E2.9 | 0.5 | level at the mark | no: fluids |
| W7.2 | student | Hoses to the head's water ports through the roof feedthrough, with quick-disconnects; flow switch on the return. *Tools: hose clamps.* | W7.1, H8.5 | 2.5 | no leaks after 30 min at full flow; drip tray under the fittings | no: hoses |
| W7.3 | student | Flow switch into safety relay 1's chain. *Tools: crimp tools.* | W7.2, S10.3 | 1 | pump off opens the chain (C4.7) | no: wiring |
| **8 Laser and head** | | | | | | |
| L8.1 | student | Unbox the 800 W source; mount it in the lower bay (or the rack) with the air clearance its manual asks; fiber exit toward the Z tower. *Tools: two people, lifting straps.* | E2.9, K1.2 | 2 | clearances as the manual states; chassis bonded to PE | no: heavy and fragile |
| L8.2 | student | Route the armored fiber up to the head in a protective conduit; never under its minimum bend radius; strain relief at both ends. *Tools: bend-radius gauge.* | L8.1, M3.7 | 2 | radius at least the data sheet's minimum everywhere | no: fiber handling |
| L8.3 | student | Mains to the source from the laser contactor; the control cable (X5.4). *Tools: crimp tools.* | L8.1, X5.2 | 2 | checked by the electrician with X5.2 | no: mains wiring |
| H8.4 | student | Bench-assemble the head: collimator, focus module, cover-slide drawer, nozzle; record serials and focal lengths. *Tools: lint-free wipes, gloves.* | K1.1 | 6 | lens and cover slide orientation as the manual shows | no: optics |
| H8.5 | student | Head onto the tilt mount on the Z carriage. *Tools: torque wrench.* | H8.4, M3.6 | 4 | head square to its mount; tilt as set | no: optics |
| H8.6 | student | QBH into the head's receiver: gloves, dust caps off at the last moment, inspect the end cap with a lamp and loupe. *Tools: lamp, loupe, dust-free air.* | H8.5, L8.2 | 1 | end cap clean; QBH locked; its interlock loop closed | no: fiber connector |
| H8.7 | student | Head services: water from W7.2, center (shield) gas, four powder hoses from the splitter. *Tools: hose cutters.* | H8.6, W7.2, G6.2 | 5 | every hose free over the full Z stroke | no: hoses |
| H8.8 | student | Center the nozzle on the head's axis mechanically, with the maker's centering tool or a pin gauge through the nozzle; the guide-beam check comes in commissioning C6, after the LSO's hold H2. *Tools: centering tool or pin gauges, loupe.* | H8.7, X5.6 | 6 | nozzle bore concentric with the cone within 0.2 mm (pin gauge test) | no: optics adjustment |
| H8.9 | student | Set the 12 mm standoff at Z zero with a gauge block; record Z offsets. *Tools: gauge block.* | H8.8 | 2 | standoff recorded in the LinuxCNC tool table | no: setup |
| **9 Feeders** | | | | | | |
| F9.1 | student | Bench-test each disc feeder: power, disc rotation, the 0-10 V speed input, the alarm output. *Tools: bench supply, meter.* | K1.1 | 3 | speed follows the input; alarm switches | no: test |
| F9.2 | student | Feeders on the lower-bay shelf, level; bonded to PE. *Tools: level, bonding straps.* | F9.1, E2.9 | 2 | each feeder to PE under 10 ohm (estimate) | no: heavy units |
| F9.3 | student | Carrier gas from each MFC to its feeder; hopper purge port; lid seals. *Tools: tube cutter.* | F9.2, G6.2 | 3 | hopper holds a slight overpressure | no: tube work |
| F9.4 | student | Antistatic hoses from each feeder to the splitter and Y mixer at the roof, then the four hoses to the nozzle; no low spots. *Tools: hose cutters.* | F9.3, H8.7 | 4 | no sag or tight bend; every hose grounded at its fittings | no: hoses |
| F9.5 | student | Speed command and run/alarm signals to the Mesa cards. *Tools: crimp tools.* | F9.2, X5.3 | 2 | speed follows the commanded volts | no: wiring |
| F9.6 | student | Pressure test of the carrier paths with no powder: flow through each hose at the nozzle. *Tools: rotameter.* | F9.4, F9.5 | 2 | all four jets flow evenly (equal flow by eye on a tissue at the nozzle) | no: test |
| **10 Safety kit** | | | | | | |
| S10.1 | student | Door interlock switches A and B with their actuators, one per channel. *Tools: hand tools.* | E2.5 | 3 | each opens within 10 mm of door travel | no: adjustment |
| S10.2 | student | E-stops (2), key switch, reset button, stack light; the lit sign at the CB 154 door. *Tools: hand tools.* | E2.12, X5.1 | 4 | all mounted and labeled | no: fitting |
| S10.3 | student | Wire safety relay 1 (laser chain) and relay 2 (motion chain) per the diagram. *Tools: crimp tools.* | S10.1, S10.2, X5.2 | 6 | point-to-point checked; both channels separate | no: wiring |
| S10.4 | student | Thermal switches on the skin above the head and along the beam path. *Tools: hand tools.* | E2.6, S10.3 | 2 | each in the chain | no: wiring |
| S10.5 | student | Camera behind the small rated window; the ordered P5P10 window is OD 8+ across 1,030-2,200 nm (the P5P21 first listed is OD 8+ only to 1,075 nm); check the label against the order. | E2.12 | 2 | rating confirmed in writing or the window replaced | no: check |
| S10.6 | student | Back-reflection photodiode with its filter and amplifier on the head's return path; comparator and latch; trip into relay 1 or HAL as ping 3 designs. *Tools: oscilloscope.* | H8.5, S10.3 | 5 | signal reads with the guide beam on a mirror (C6.6 later) | no: optics and wiring |
| S10.7 | student | Fixture for the beam dump and the power meter head under the nozzle. *Tools: hand tools.* | M3.4 | 2 | head centered under the nozzle at the meter's working distance | no: fitting |
| S10.8 | student | Labels: Class 1 on the outside, Class 4 inside every panel that hides the beam path; key log; SOP on the machine. *Tools: label printer.* | S10.3 | 4 | as the LSO's list | no: documents |
| S10.9 | student | Room O2 monitor at breathing height near the machine; relay to the argon main solenoid. *Tools: drill.* | G6.2 | 1.5 | bump test alarms and closes the solenoid (C4.8) | no: fitting |
| S10.10 | student | Eyewear (OD 7+ at 1,070-1,080 nm) on a rack outside the enclosure, for service only. | K1.1 | 0.5 | two pairs, labeled | no: trivial |
| **11 Powder handling** | | | | | | |
| W11.1 | student | PAPR fit and training; P100 fit test through BYU RMS. *Tools: PAPR, fit-test booking.* | K1.1 | 2 | fit test passed | no: training |
| W11.2 | student | Grounding and bonding points at the machine and the glovebox; powder cabinet; spill kit. *Tools: bonding straps.* | F9.2 | 2 | under 10 ohm to PE (estimate) | no: fitting |
| W11.3 | student | Combustible-dust HEPA vacuum and the Class D extinguisher placed by the machine. | K1.1 | 1 | both within reach of the machine | no: placement |
| W11.4 | student+robot | Hopper loading procedure in the glovebox with sealed jars; the UR12e carries sealed jars between the glovebox and the machine. *Tools: sealed jars, glovebox.* | W11.2 | 3 | dry run with 316L passes; no powder outside sealed jars | R: carries sealed jars (lab-fit: the arms carry powder) |
| **12 Close-out** | | | | | | |
| Z12.1 | student | Lower-bay skins and cable covers; final fit-up. *Tools: hand tools.* | X5.6, F9.6, W7.3, S10.8 | 3 | no live part reachable | no: fitting |
| Z12.2 | student | Pre-commissioning walk-through with the checklist; as-built notes and photos; hand to commissioning stage C1. *Tools: checklist.* | Z12.1, M3.11, T4.5, G6.4, H8.9, S10.4, S10.5, S10.6, S10.7, S10.9, S10.10, W11.3, W11.4 | 3 | every step above signed off | no: inspection |
<!-- steps:end -->
