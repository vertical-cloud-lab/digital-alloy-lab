# Script: FT-1's scan controller board (issue 551)

31 scenes, 1468 words, 0 numbers still marked TODO. Written by [`scenes.py`](scenes.py) from the results (`results.py`). Nothing has been built or measured: every number is simulated, a model, an estimate, a data-sheet value or a quote, and the slides say which.

## What the board does

**1. FT-1's scan controller board** (`intro`, visual `hero`)

This is FT-1's scan controller board. It replaces SCANLAB's RTC4 card and its Windows PC: a Pico 2 streams positions to the hurrySCAN 25 scan head, switches the laser and sets its power. Nothing here has been built yet; every number is simulated, a model, an estimate, a data-sheet value or a quote.

Assets: `kicad/renders/hero-iso.png`; `kicad/renders/top.png`

Sources: `design/spec.md`; `issue 549`

**2. Where it sits in FT-1** (`role`, visual `role`)

The Pi 5 sends each layer's vectors over USB. The board turns them into XY2-100, the head's 2 megahertz serial link, gates the laser in step with the mirrors, and sets its power. It's never part of the safety chain: the interlocks cut the laser without it.

Assets: drawn in slides.py

Sources: `design/spec.md §2, §5`; `control/README.md §2, §5`

## Four isolated islands

**3. Four islands that share no copper** (`domains`, visual `domains`)

The board is four islands: Logic, with the Pico 2, the watchdogs, the gate permit and the 24 volt input; Head; Laser; and Field, which reads the status lines. Only isolators, optocouplers and two isolated power modules cross between them, so noise has no loop through the board.

Assets: drawn in slides.py

Sources: `design/spec.md (domains)`

**4. A lit LED is the permission** (`failsafe`, visual `failsafe`)

One rule runs through the design: the laser may fire only while an optocoupler's LED is lit. If the logic side loses power, resets, hangs or stops streaming, the LEDs go dark, the gate drops, and the analog output is clamped to 0 volts. It's in the wiring, not the firmware.

Assets: drawn in slides.py

Sources: `design/spec.md §3, §4`

## The layout, part by part

**5. Every field cable comes in on one edge** (`edge`, visual `board:edge`)

Here's the layout: 4 layers, 166 by 100 millimeters. Along the bottom edge, from the left: the DB-25 to the scan head, the laser's terminal block, the status inputs, and 24 volts in; the USB leaves on the right.

Assets: `kicad/renders/top.png`

Sources: `design/spec.md §8`; `kicad/scan-controller.kicad_pcb`

**6. A gap between the islands on every layer** (`barrier`, visual `board:domains`)

Each island's ground is poured on all four layers, and a gap of 3.5 millimeters separates the islands on every layer. Only the two power modules' own pins sit closer, 0.95 millimeters apart, which is still enough at 24 volts.

Assets: `kicad/renders/top.png`

Sources: `design/spec.md §8`; `sim/si/out/summary.json (barrier)`

**7. Head: isolated RS-422 to the DB-25** (`head`, visual `board:HEAD`)

Above the DB-25 is the head block. Two isolators carry the clock, sync and position lines across the gap. Five SP3485 transceivers drive and receive the pairs, each with a surge diode at the connector; a sixth spot, for a Z axis, stays empty. An isolated module and a 3.3 volt regulator power the block.

Assets: `kicad/renders/top.png`

Sources: `design/spec.md §5`

**8. Laser: 0-10 V, and a gate behind an opto** (`laser`, visual `board:LASER`)

The laser block. Two optocouplers bring the arm signal and the gate across, and an isolator carries the DAC's data. The gate driver puts out 12 volts only while the gate opto is lit. A DAC and an op-amp make the 0 to 10 volts, and a small MOSFET clamps it to 0 unless the board is armed.

Assets: `kicad/renders/top.png`

Sources: `design/spec.md §4`

**9. Field: four status inputs, read only** (`field`, visual `board:FIELD`)

The field block reads four lines through optocouplers: the oxygen analyzer's relay, the sample valve, the safety relay's OK, and the host program's heartbeat. Three of them also feed the gate permit; the safety chain itself acts on its own.

Assets: `kicad/renders/top.png`

Sources: `design/spec.md §6`

**10. Logic: the Pico 2 and two watchdogs** (`logic`, visual `board:LOGIC`)

The logic block holds the Pico 2. To its left are two watchdogs: one drops 30 microseconds after the XY2-100 frames stop, the other 5 milliseconds after the firmware's heartbeat stops. Both must hold to arm the laser, and AND gates take the gate away when either drops.

Assets: `kicad/renders/top.png`

Sources: `design/spec.md §2, §3`

**11. The gate permit: logic only, no code** (`permit`, visual `board:PERMIT`)

Below the watchdogs is the gate-permit section: logic only, no code. P1 needs the oxygen analyzer's relay and an open sample valve; P2, the host program's heartbeat; P3, a dwell timer, drops the gate if it stays on past 100 milliseconds. A latch clears the moment any permit drops and sets only on RESET. The Pico can read the permit, never drive it. It protects the laser, the optics and the build; it isn't a safety function for people, and the safety relay and interlocks are separate. And the gate's polarity is fixed in hardware: no setting can invert it.

Assets: `kicad/renders/top.png`

Sources: `design/spec.md §3a`; `issue 550`

**12. 24 V in: fuse, diode, clamp, 100 V buck** (`power`, visual `board:POWER`)

24 volts comes in at the bottom right, through a 1 amp fuse and a Schottky diode against reverse polarity. A surge diode clamps fast spikes from 64 volts, and a buck rated to 100 volts, just below the Pico, makes 5 volts.

Assets: `kicad/renders/top.png`

Sources: `design/spec.md §1`

**13. Test points and LEDs everywhere** (`tps`, visual `board:TP`)

Test points sit on every rail and key signal, with a ground in each island, and LEDs show power, armed, the gate, the permits and the inputs, so you can read the board without a scope.

Assets: `kicad/renders/top.png`

Sources: `design/spec.md §7`

## What the simulations show

**14. RS-422 over 5 m: the eye stays open** (`eye`, visual `plot`)

First, the link to the head over 5 meters of twisted pair, simulated in ngspice. At the far end the eye stays open: 2.2 volts against a 0.2 volt threshold, 499 nanoseconds wide out of 500. At the worst case the data still settles 156 nanoseconds before it's sampled.

Assets: `sim/spice/img/video/rs422_eyes.png`

Sources: `sim/spice/out/rs422.json`

**15. 0-10 V settles long before the laser follows** (`aout`, visual `plot`)

The 0 to 10 volt output settles to within one 16-bit step in 13.9 microseconds, simulated. The laser itself takes about 100 microseconds to follow, by IPG's data.

Assets: `sim/spice/img/video/analog_steps.png`

Sources: `sim/spice/out/analog.json`; `control/README.md §5`

**16. Disarmed: below 1 V in 1.9 µs** (`reset`, visual `plot`)

When the board disarms, the clamp pulls the output below 1 volt in 1.9 microseconds and holds it near 26 millivolts, simulated. At the hot worst case it holds 104 millivolts, just over 1 percent; a 10 kilohm resistor in place of 1 kilohm would bring that to 10.

Assets: `sim/spice/img/video/analog_arm_drop.png`

Sources: `sim/spice/out/analog.json`

**17. Frames stop: gate low within 38 µs** (`watchdog`, visual `plot`)

The watchdogs, with every part at its tolerance limit: when the frames stop, the gate goes low within 38 microseconds; when the firmware hangs, within 6.1 milliseconds, simulated. In a Monte Carlo run neither trips in normal running, with margins of 2.7 and 1.7 times.

Assets: `sim/spice/img/video/gate_watchdog_summary.png`; `sim/spice/img/video/gate_frames_stop.png`

Sources: `sim/spice/out/gate.json`

**18. Gate permit: one bug found, and fixed** (`permit_sim`, visual `plot`)

The simulation found one bug: at power-up the heartbeat permit read true for a quarter second with no host. The board now triggers it on the heartbeat's falling edge, and the gate stays off.

Assets: `sim/spice/img/video/permit_power_up_no_host.png`

Sources: `sim/spice/out/summary.json (gate_permit)`; `design/spec.md §3a`

**19. 24 V input: surges, and one weak spot** (`surge`, visual `plot`)

The 24 volt input. A 58 volt load dump passes without the surge diode conducting. A half-kilovolt surge blows the fuse, but first takes the buck's input as high as 99 volts, just under its rating. A negative surge is the weak spot: 473 volts across the 100 volt reverse diode, so the simulation suggests a two-way surge diode and a 200 volt part.

Assets: `sim/spice/img/video/input24_surge.png`

Sources: `sim/spice/out/input24.json`

**20. The isolated supplies hold, light or loaded** (`iso`, visual `plot`)

The isolated supplies hold from light to full load: the head's 3.3 volts within 2 millivolts, and the laser side's 12 volts between 12.0 and 12.9, simulated.

Assets: `sim/spice/img/video/isosupply.png`

Sources: `sim/spice/out/isosupply.json`

**21. On the board: short traces, small crosstalk** (`si`, visual `plot`)

On the board, the RS-422 pairs come out at 94 to 117 ohms, but their legs are only 18 to 31 millimeters long, too short to matter. The worst crosstalk, a reset line onto the host heartbeat input, is 374 millivolts against an 800 millivolt limit.

Assets: `sim/si/img/video/crosstalk_groups.png`; `sim/si/img/video/crosstalk_worst_pair.png`

Sources: `sim/si/out/summary.json`

**22. Heat: fine in room air, over at 44 °C full load** (`thermal`, visual `plot`)

And heat: about 2.2 watts, 4.0 at most, estimates. In the closed box in 44 degree air, a bounding case, the hottest part is the laser side's isolated supply: 74 degrees at typical load against an 85 degree rating, simulated. With the Ethernet option at full load it reaches 89, about 4 over; so is the gate's optocoupler. In 25 degree room air, even at full load, every part keeps 13 degrees of margin.

Assets: `sim/thermal/img/video/parts_vs_ratings_44C.png`; `sim/thermal/img/video/board_temperature_44C.png`

Sources: `sim/thermal/out/summary.json`; `design/spec.md §9`

## The enclosure

**23. Three enclosures, compared** (`enc_options`, visual `image`)

Three enclosures were compared: die-cast aluminum, a plastic DIN-rail housing with a steel can, and a box printed from conductive filament, with their shielding calculated from 60 hertz to 2 megahertz.

Assets: `enclosure/img/video/options.png`

Sources: `enclosure/README.md`; `sim/fields/out/summary.json`

**24. Conductive filament barely shields** (`enc_se`, visual `plot`)

The aluminum box, lid on its 6 screws, gives about 52 decibels at 2 megahertz, 58 with a gasket, a model. Conductive PLA is about 4 million times more resistive than aluminum, and gives about 9. At 60 hertz no thin box shields a magnetic field, so distance does that job.

Assets: `sim/fields/img/video/shielding_se_vs_frequency.png`

Sources: `sim/fields/out/summary.json`

**25. The choice: a die-cast aluminum box** (`enc_build`, visual `clip:enc_build`)

The choice: a Hammond 1590D, die-cast aluminum. The board sits on four brass standoffs with 27 millimeters to spare. The DB-25's flange is clamped to the wall, bonding the cable's shield all the way around, and a stud bonds the box to the cabinet's earth.

Assets: `enclosure/img/video/assembly/*.png`

Sources: `enclosure/README.md`; `enclosure/out/enclosure.json`

**26. At P3: on the bench, where the PC stood** (`enc_cab`, visual `clip:enc_cab`)

It goes at P3, flat on the bench where the PC tower stood, connector side to the back. With the PC gone, the model shows no clashes with anything around it.

Assets: `enclosure/img/video/cabinet/*.png`

Sources: `enclosure/README.md`; `cad/ft_electrical.py`

## Interference in the cabinet

**27. Why P3: 32 to 130 times less mains field** (`emi_map`, visual `plot`)

Why P3? A field model built from FT-1's CAD places the heaters, relays, motors and mains wiring. At P3 the mains field is 0.24 microtesla, simulated; in the cabinet, 7.7 to 31. In the closed box every net keeps at least 31 decibels of margin.

Assets: `sim/fields/img/video/field_map_x490.png`

Sources: `sim/fields/out/summary.json`

**28. The scan head cable needs its braid** (`emi_cable`, visual `plot`)

The scan head cable is the long antenna. A fast burst on the mains cord puts 24 millivolts of common mode on it with the braid clamped all around at both ends, and 0.5 volts with a 50 millimeter pigtail, a model. With no braid, up to 137 volts: far past the receivers' 7 volt limit.

Assets: `sim/fields/img/video/transient_common_mode.png`

Sources: `sim/fields/out/summary.json`

**29. Where to put it, and how to wire it** (`emi_reco`, visual `bullets`)

So: the box at P3, its stud bonded to the cabinet's earth; a braided cable, clamped all around at both ends; 100 millimeters from mains and heater wiring, crossing other cables at right angles.

Assets: drawn in slides.py

Sources: `sim/fields/README.md`; `sim/fields/out/summary.json`

## Cost and next steps

**30. 5 assembled boards, delivered: about $553** (`cost`, visual `cost`)

From JLC's site, read live: 5 bare boards cost $40.70. Five assembled boards with parts come to about $388, or $553 delivered with shipping and the 35 percent tariff, estimates from live reads. They arrive 7 to 10 working days after a paid order, also an estimate.

Assets: drawn in slides.py

Sources: `kicad/out/jlc_assembled.json`; `kicad/out/jlc_live.json`

**31. Next: firmware, then the bench** (`next`, visual `bullets`)

A second check of every chip's pins against its data sheet found five wiring faults, all fixed before ordering. Next is the firmware from issue 549, then a bench test with the guide beam only and a scope on every test point. The files and the code behind this video are in issue 551.

Assets: drawn in slides.py

Sources: `issue 549`; `issue 551`; `README.md (found by the pinout review)`
