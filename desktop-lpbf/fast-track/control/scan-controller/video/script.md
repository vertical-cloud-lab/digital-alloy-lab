# Script: FT-1's scan controller board (issue 551)

29 scenes, 1433 words, 27 numbers still marked TODO. Written by [`scenes.py`](scenes.py). Nothing has been built or measured: every number is simulated, from a model, an estimate, or a data-sheet value, and the slides say which.

## What the board does

**1. FT-1's scan controller board** (`intro`, visual `hero`)

This is FT-1's scan controller board, for the team building the printer. It replaces SCANLAB's RTC4 card and the Windows PC that card needs. A Raspberry Pi Pico 2 streams positions to the hurrySCAN 25 scan head, switches the laser on and off, and sets its power. Nothing here has been built or measured yet. Every number is simulated, from a model, or an estimate, and each slide says which.

Assets: `kicad/renders/*hero*.png`; `kicad/renders/*iso*top*.png`; `kicad/renders/*top*.png`

Sources: `design/spec.md`; `issue 549`

**2. Where it sits in FT-1** (`role`, visual `role`)

The Pi 5 sends each layer's vectors over USB. The board turns them into XY2-100, the head's 2 megahertz serial link: 100,000 positions a second for each mirror, 16 bits each. It switches the laser's gate in step with the mirrors, sets its 0 to 10 volt power input, and reads four status lines from the cabinet. It is never part of the safety chain. The interlocks and the safety relay stay hardware, and they cut the laser without it.

Assets: drawn in slides.py

Sources: `design/spec.md §2, §5`; `control/README.md §2, §5`

## Four isolated islands

**3. Four islands that share no copper** (`domains`, visual `domains`)

The board is split into four islands. Logic holds the Pico 2, the watchdog and the 24 volt input. Head drives the cable to the scan head. Laser holds the analog output and the gate driver. Field reads the cabinet's status lines. Only isolators, optocouplers and two small isolated power modules cross between them. The laser, the head and the cabinet each have their own ground; join them through one board, and noise from the heater supply, the motors and the laser has a loop to flow around.

Assets: drawn in slides.py

Sources: `design/spec.md (domains)`

**4. A lit LED is the permission** (`failsafe`, visual `failsafe`)

One rule runs through the design: the laser may fire only while an optocoupler's LED is lit. If the logic side loses power, resets, hangs or stops streaming, those LEDs go dark. The gate output drops, and the analog output is clamped to 0 volts. Firmware can't override it: it's in the wiring.

Assets: drawn in slides.py

Sources: `design/spec.md §3, §4`

## The layout, part by part

**5. Every cable comes in on one edge** (`edge`, visual `board:edge`)

Here's the layout: 4 layers, 170 by 100 millimeters. Every connector sits on one edge. From the left: the DB-25 to the scan head, the laser's terminal block, the status inputs, 24 volts in, and the Pico's USB. With every cable on one side, noise picked up on a cable meets the enclosure wall where it enters, instead of crossing the board on its way to ground.

Assets: `kicad/renders/*top*.png`

Sources: `design/spec.md §8`; `kicad/`

**6. Gaps on every layer** (`barrier`, visual `board:domains`)

Each island has its own ground plane on layer 2, and a gap of at least 3.5 millimeters on all four layers separates them. The isolators and the power modules straddle the gaps. Nothing else crosses.

Assets: `kicad/renders/*domain*.png`; `kicad/renders/*gnd*.png`; `kicad/renders/*In1*.png`

Sources: `design/spec.md §8`

**7. Head: isolated RS-422 to the DB-25** (`head`, visual `board:HEAD`)

Behind the DB-25 is the head block. Two isolators carry the clock, sync and position lines across the gap, and bring the head's status line back. Six SP3485 transceivers drive the differential pairs: five as drivers, one as the status receiver. Each pair gets a surge diode at the connector and runs as a matched pair to SCANLAB's pins: clock on 1 and 14, sync on 2 and 15. A small isolated module and a 3.3 volt regulator power the block, so the drivers' supply stays fixed.

Assets: `kicad/renders/*head*.png`; `kicad/renders/*top*.png`

Sources: `design/spec.md §5`

**8. Laser: 0-10 V, and a gate that needs two yeses** (`laser`, visual `board:LASER`)

The laser block. A 16-bit DAC with a 2.5 volt reference feeds an op-amp with a gain of 4, for the laser's 0 to 10 volt power input. A small MOSFET holds the op-amp's input at 0 unless the board is armed. Two optocouplers bring the gate request and the arm signal across, and a gate driver puts out 12 volts only when both are on. The DAC starts at 0 on power-up, and a pull-down holds the output at 0 when the block has no power.

Assets: `kicad/renders/*laser*.png`; `kicad/renders/*top*.png`

Sources: `design/spec.md §4`

**9. Field: four status inputs, read only** (`field`, visual `board:FIELD`)

The field block reads four 24 volt status lines from the cabinet, such as the safety relay's output and the lid switch, through four optocouplers, each with its own LED. The board only reads them. The hardware chain acts on its own.

Assets: `kicad/renders/*field*.png`; `kicad/renders/*top*.png`

Sources: `design/spec.md §6`

**10. Logic: the Pico 2 and the watchdog** (`logic`, visual `board:LOGIC`)

The logic block holds the Pico 2, soldered flat by its edge pads, with its USB at the board's edge. Beside it is the watchdog: a one-shot timer that the firmware's stream has to restart every 100 microseconds. If the restarts stop for half a millisecond, its output drops, and an AND gate takes the gate request away.

Assets: `kicad/renders/*logic*.png`; `kicad/renders/*pico*.png`; `kicad/renders/*top*.png`

Sources: `design/spec.md §2, §3`

**11. 24 V in: fuse, diode, clamp, 100 V buck** (`power`, visual `board:POWER`)

24 volts comes in through a 1 amp fuse and a Schottky diode that blocks reverse polarity. A surge diode that starts to conduct at 64 volts clamps fast spikes, and a buck converter rated to 100 volts makes the 5 volt rail. So a 58 volt load-dump-style surge passes without touching the clamp.

Assets: `kicad/renders/*power*.png`; `kicad/renders/*top*.png`

Sources: `design/spec.md §1`

**12. Test points and LEDs on everything** (`tps`, visual `board:TP`)

Test points sit on every rail and every key signal, each one labeled, with a ground point in each island. LEDs show each island's power, armed, the gate, and each status input, so you can read the board's state without a scope.

Assets: `kicad/renders/*top*.png`

Sources: `design/spec.md §7`

## What the simulations show

**13. RS-422 over 5 m: the eye stays open** (`eye`, visual `plot`)

First, the link to the head, simulated in ngspice: the SP3485 drivers, 5 meters of twisted pair and the head's termination, at the 2 megahertz clock. At the far end the eye stays open: TODO volts high against the receiver's 0.2 volt threshold, and TODO nanoseconds wide out of 500.

Assets: `sim/spice/img/video/*eye*.png`

Sources: `sim/spice/`

**14. 0-10 V settles well inside the laser's 100 µs** (`aout`, visual `plot`)

The 0 to 10 volt output settles to within one 16-bit step in TODO microseconds, simulated. The laser itself takes about 100 microseconds to follow, by IPG's guide.

Assets: `sim/spice/img/video/*aout*step*.png`; `sim/spice/img/video/*settl*.png`

Sources: `sim/spice/`; `control/README.md §5`

**15. On a reset or power loss, the output goes to 0** (`reset`, visual `plot`)

What matters more is what happens when something goes wrong. When the Pico resets, the DAC on the isolated side would hold its last value. The clamp pulls the output to 0 in TODO microseconds. On power-up and power loss, it never rises above TODO millivolts.

Assets: `sim/spice/img/video/*reset*.png`; `sim/spice/img/video/*power*.png`

Sources: `sim/spice/`

**16. Lost stream to gate off: TODO ms, worst case** (`watchdog`, visual `plot`)

The watchdog's worst case, with every part at its tolerance limit: from the last heartbeat to the gate output going low takes TODO milliseconds, simulated. The laser's own gate input adds about 20 microseconds.

Assets: `sim/spice/img/video/*watchdog*.png`; `sim/spice/img/video/*gate*.png`

Sources: `sim/spice/`

**17. The 24 V input rides through a 58 V surge** (`surge`, visual `plot`)

The 24 volt input. In a 58 volt load-dump-style surge, the buck's input peaks at TODO volts, under its 100 volt rating. Reverse polarity is blocked. Plugging in a live cable rings to TODO volts, simulated.

Assets: `sim/spice/img/video/*surge*.png`; `sim/spice/img/video/*dump*.png`; `sim/spice/img/video/*24v*.png`

Sources: `sim/spice/`

**18. The isolated supplies hold, empty or loaded** (`iso`, visual `plot`)

The two isolated supplies, from no load to full load: the head's 3.3 volts stays regulated, and the laser side's 12 volts stays between TODO and TODO volts, inside every part's rating.

Assets: `sim/spice/img/video/*iso*.png`; `sim/spice/img/video/*suppl*.png`

Sources: `sim/spice/`

**19. On the board: short traces, small crosstalk** (`si`, visual `plot`)

On the board, a 2D field solver puts the RS-422 pairs at TODO ohms. At 2 megahertz, traces this short barely act as transmission lines, so that matters little. Crosstalk from the clock onto the analog line is TODO millivolts, simulated.

Assets: `sim/si/img/video/*.png`

Sources: `sim/si/`

**20. In 44 °C cabinet air, every part stays in rating** (`thermal`, visual `plot`)

And heat. The board dissipates about 1.5 watts, an estimate. In its enclosure, in cabinet air at 44 degrees, an upper bound from the back-reflection study, the hottest part reaches TODO degrees, inside its rating.

Assets: `sim/thermal/img/video/*.png`

Sources: `sim/thermal/`; `design/spec.md §9`

## The enclosure

**21. Three enclosures, compared** (`enc_options`, visual `image`)

Three enclosures were compared: a die-cast aluminum box, a plastic DIN-rail housing with a steel shield can over the board, and a box 3D printed from conductive filament. Their shielding was calculated from mains at 60 hertz, through the supplies' switching near 100 kilohertz, to our own 2 megahertz clock.

Assets: `enclosure/img/video/*option*.png`; `enclosure/img/*option*.png`

Sources: `enclosure/`; `sim/fields/`

**22. Conductive filament barely shields** (`enc_se`, visual `plot`)

The aluminum box gives TODO decibels at 2 megahertz. Conductive filament is about TODO ohm-centimeters, millions of times more resistive than aluminum, and gives TODO decibels. At 60 hertz, no thin box shields a magnetic field well, so distance does that job.

Assets: `sim/fields/img/video/*shield*.png`; `sim/fields/img/video/*SE*.png`

Sources: `sim/fields/`

**23. TODO: the chosen box, assembled** (`enc_build`, visual `clip:enc_build`)

The choice: TODO. The board sits on four standoffs. The DB-25's flange screws to the wall, which bonds the cable's shield to the box all the way around. A cable gland takes the laser and status wiring, and a ground stud bonds the box to the cabinet.

Assets: `enclosure/img/video/assembly/*.png`; `enclosure/img/video/*assembl*.png`; `enclosure/img/*assembl*.png`

Sources: `enclosure/`

**24. In FT-1's cabinet** (`enc_cab`, visual `clip:enc_cab`)

Here it is in FT-1's cabinet model, TODO. The model shows no clashes with anything around it.

Assets: `enclosure/img/video/cabinet/*.png`; `enclosure/img/video/*cabinet*.png`; `enclosure/img/*cabinet*.png`

Sources: `enclosure/`; `cad/ft_electrical.py`

## Interference in the cabinet

**25. Which neighbors couple in** (`emi_map`, visual `plot`)

Which neighbors matter? A field model of the cabinet, built from FT-1's CAD, puts the heater supply, the heater cables, the solid-state relays, the motor leads and the mains wiring where they actually are. The biggest coupling onto the board comes from TODO.

Assets: `sim/fields/img/video/*field*map*.png`; `sim/fields/img/video/*bfield*.png`; `sim/fields/img/video/*map*.png`

Sources: `sim/fields/`; `cad/ft_electrical.py`

**26. Noise on the scan head cable** (`emi_cable`, visual `plot`)

On the DB-25 cable, the induced noise is TODO with an unshielded cable, and TODO with a shielded one bonded to the box, simulated. The RS-422 receivers tolerate TODO, so the margin is TODO.

Assets: `sim/fields/img/video/*induced*.png`; `sim/fields/img/video/*cable*.png`

Sources: `sim/fields/`

**27. Where to put it, and how to wire it** (`emi_reco`, visual `bullets`)

So: TODO. Keep the scan head cable away from the heater and motor cables, and cross them at right angles where they must meet. Bond the box to the cabinet at one stud, and the cable shield to the box at the connector.

Assets: drawn in slides.py

Sources: `sim/fields/`

## Cost and next steps

**28. 5 assembled boards: TODO from JLC** (`cost`, visual `cost`)

From JLC's site, read live: 5 assembled boards cost TODO dollars, and 5 bare boards TODO. With JLC's build time, shipping and BYU's ordering, they arrive in about TODO.

Assets: drawn in slides.py

Sources: `README.md (JLC quote)`

**29. Next: firmware, then the bench** (`next`, visual `bullets`)

Next is the firmware from issue 549: the Pico's PIO for the frames, DMA to feed it, and the second core for streaming. Then a bench test with the guide beam only and a scope on every test point, before the laser fires. The KiCad files, the simulations and the code behind this video are in issue 551. Questions go there too.

Assets: drawn in slides.py

Sources: `issue 549`; `issue 551`
