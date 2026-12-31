# FT-1 measuring sheet

Print [`measuring-sheet.pdf`](measuring-sheet.pdf); write each value, the date and your initials; photograph it for Slack
#lpbf-build. **Bold rows first:** each stops a mistake that can't be undone. First read the return date on each eBay
order (lens, analyzer about Jan 22; head about Jan 23; stage Jan 23 to 29), so the bench tests come before it. Ids
are lines of [`jan4-carts.md`](../../shop/out/jan4-carts.md). Re-checked Dec 30 ([`pages-recheck.md`](../recheck/pages-recheck.md)).

| # | What to measure or read | Tool | Accuracy | What waits on it |
|---|---|---|---|---|
| | **Laser (IPG YLR-400-SM-EOS)** | | | |
| L1 | Label and test sheet: wavelength, serial number; the collimator's beam diameter (5 or 7.5 mm). First look along the fiber for kinks or dents; bends over 200 mm radius | read, photo | 1 nm | Glasses (`L212`); dump lens (`L267` or `L019`); `D_COL` in `day0/lso_numbers.py` |
| **L2** | **Gate (MODULATION) BNC, before J3 or a generator is ever connected:** ohms center to shell, laser off; open volts, laser on; current at 1 to 5 V, supply limited to 10 mA | multimeter, bench supply | 1 %, 0.1 mA | Over 500 Ω: fine. About 50 Ω or a 5 V input: the divider first (R34, C79), as the board drives 11 to 13.6 V through 100 Ω. `L263` |
| L3 | Photograph every rear connector; ring out the DA-15 and any status pins (error, ready, emission, PS Active) | camera, multimeter | n/a | The `laser_status` cable's core map (PR 506); `L263` |
| L4 | INTERLOCK and RESET receptacles: size, pins, coding; loop volts, laser on, key off. Current and response time from the manual: no meter or jumper across a loop | camera, multimeter | 0.1 V | The two M12 plugs (`L221`); the safety relay's contacts want 4 mA or more |
| L5 | RS-232 port: plug or socket. Tag this lead and the head's ±15 V lead before either is plugged in | eyes | n/a | Gender changer (`L205`). The ±15 V lead fits a DE-9 plug: +15 V on signal ground |
| L6 | Power inlet (IEC C14 expected) and the fuse or breaker beside it: rating, and are both lines fused? | eyes, photo | n/a | The cord (`L022`, `E6-CORD-L615`); the request to Facilities |
| L7 | Water ports: thread or push-in size; hold 2 bar of dry air on the circuit for 15 min. Before it joins the loop: the loop's dead-head pressure under 3.3 bar (dummy loop) | calipers, thread gauge, test set (`C3-PTEST`) | 0.1 mm; no fall | Adapters (`L154`), loop R (`L126`); a falling gauge goes to the seller. The relief's setting (audit 6 C1) |
| **L8** | **Collimator barrel: diameter 18 to 33 mm behind its face, three places (largest = Blank A); full diameter for 36 mm, no groove inside 33; its face's chamfer.** Fiber length | micrometer; rule | 0.01 mm | **Blank A on MK-22b**: the bore (+0.03); torque 1.25 if under 25.8; lip corner (photo 27.4 +2.1/−1.8) |
| | **Scan head (SCANLAB hurrySCAN 25)** | | | |
| **H1** | **Input plate: the four M4 holes' spacing both ways, thread and depth; the aperture's diameter** | calipers, an M4 screw | 0.05 mm | **Blank B on MK-22b's drawing** |
| H2 | Entrance face: three M6 (place, depth) and two Ø6 pin holes (maker: 34.93 and 119.93 mm above the beam axis, 57.15 and 38.1 mm to the sides); the bottom face's two M6; the mirror block's back holes | calipers, depth gauge, an M6 screw | 0.1 mm | The head plates MK-09a, c, d, e, f, g (`L114`, `L067`, `L115`, `L068`, `L116`, `L066`) and MK-22a, redrawn as one set |
| H3 | DIGITAL IN (25-pin) and POWER IN (9-pin): plug or socket; continuity from POWER IN pins 3, 7, 8 to the case | eyes, multimeter | n/a | XY2-100 cable (`L026`), DE-9 (`L206`); whether the ±15 V midpoint gets a bond to earth |
| **H4** | **Before the lens is first screwed in: depth from the lens seat to the second mirror's nearest edge.** Head unpowered, bore up, gauge beside the mirror, never on it. Don't turn the mirror by hand | depth gauge, flashlight | 0.5 mm | Pass: more than about 22 mm. Less: a threaded M85 x 1 spacer ring, and the cross-beams go up by its height |
| **H5** | **Input turret: what optic is in it** (one element or two, markings). Mirror coating; the type plate's wavelength. Guide beam, lens off: spot at the exit and 1 m below (beam-sized at both) | eyes, photo; card, rule | 1 mm | Whether the turret's lens cell comes out before the collimator goes on. Nothing above the guide beam until this passes |
| H6 | Water and air push-ins: 6 mm, 8 mm or 1/4 in. | calipers on a tube that fits | 0.2 mm | Tube and fittings (`L209`), loop R (`L126`), the mirror air (`O-AIR`) |
| | **F-theta lens (LINOS 4401-288-000-20)** | | | |
| **F1** | **The knurled ring that MK-10c's bore takes, over the knurl's tops, three places (largest = Blank A, Ø119.8 expected).** Thread (M85 x 1), nose (Ø70, 20.5 above the flange), markings | calipers, thread gauge | 0.02 mm | **Blank A on MK-10c**, before its setup A; H4's pass mark; the stack under the lens |
| F2 | Guide beam, lens on: the spot's travel on a ruled card at bed height for ±1,000 bits, each axis on its own (red reads about 1 to 3 % short) | ruled card | 0.1 mm in 3 mm | The field scale in the board's limits block: 2.7 or 3.3 mm per 1,000 bits |
| | **Beam dump (Kentek ABD-2CNP), when it comes (due Dec 28 to 31)** | | | |
| K1 | Body (Ø69.8 x 114.3 mm, 137.9 with fittings); the cone tip's depth in the mouth (about 16 mm); ports (1/4 in. BSPP); face holes (4-40 on Ø57.1) | calipers, depth gauge, thread gauge | 0.2 mm | Its stand and lens holder (by Jan 6); the lens (`L267`, `L019`) |
| | **Trace oxygen analyzer (Alpha Omega 3000). Both valves stay shut: no room air through a trace cell** | | | |
| **O1** | **Open it: is a battery pack fitted?** Model, range code, options (pump 3PMP, flowmeter 3FLM); the cell's date. Three ranges: off Auto, on the top range | screwdriver, photo | n/a | With a pack, no 24 V on terminals 29 and 30 (PR 506's `ao3000` cable); `analyzer_range_ppm`; the pump (`A8-G8`); a new cell inside the return window |
| O2 | By Jan 7, on O4's set-up with a water U-tube: sample flow at 1 to 2 and at 7 mbar at its inlet | rotameter on its outlet | 0.1 L/min | Pump (`A8-G8`, by Jan 7) if under 0.5 L/min (the maker's minimum; the list says 0.2) |
| O3 | Jumper across terminals 12 and 13 (remove). SW6 as found, then 1 and 6 ON, 8 OFF; stored alarm set points. Terminal 13 isolated from the supply's 0 V? Pull power: alarm 1 opens | eyes, multimeter | n/a | The oxygen permit into the scan controller (IN1); the 4-20 mA loop |
| O4 | First power on its own AC cord. On argon at 0.5 to 1.0 L/min the reading falls (about an hour to settle) | regulator, needle valve, rotameter | 0.1 L/min | The return window |
| | **24 V supply (Mean Well HRP-600-24)** | | | |
| P1 | Label; output at no load; the trimmer's range; the output screws' size | multimeter | 0.05 V | Its set point (the heaters see about 23 V with both zones on); lugs for the 10 AWG leads |
| P2 | Cabinet wired: the Pi's 5 V at 5.15 to 5.20 V; each ±15 V at 15.90 V, head unplugged; every pin of the head's plug; the −15 V capacitors' polarity; ripple there, then with the head in | multimeter, oscilloscope | 0.01 V, 5 mV | Plugging the head in (15.0 to 16.5 V at its plug, ripple 10 mV); the capacitors (`C15-CAPS`) |
| | **Process box (Wiegmann SSN4161208), when it comes, before any hole is cut** | | | |
| B1 | Wall, door and floor thickness; the lid's inside finish (photo) | micrometer | 0.05 mm | 1.9 mm expected; at 1.5 mm the pressure and burn-through figures change |
| B2 | Floor studs: spacing (7.25 x 11.25 in.), thread (try a 3/8-16 nut), collar height (25.4 mm), stud top (41.3 mm) | calipers, nut | 0.2 mm | MK-01's stud holes (`L119`) and clamp cups; the nuts (`L058`) |
| B3 | Door: outline, where the clamps, hasp and ground stud are, hinge side; does the hinge pin pull out; flatness; how far the lid swings; do the clamps need a tool; time one opening | calipers, rule, straightedge, feelers, protractor | 0.5 mm, 1° | The six box programs (PR 504); the lid switch's key bracket (`L214`, 200 mm or more from the hinge); a lid stay |
| B4 | The door's inner face above the floor with all four clamps tight (225.7 mm expected); the clear opening (235.0 x 336.6 mm) | depth rod through a port, or inside calipers | 0.2 mm | **MK-02e** (`L118`): 26.6 mm at 226.5 mm, less 1 mm for each mm lower (25.8 at 225.7); MK-10a's Blank B, its last facing cut (108.7 at 225.7) |
| **B5** | **Before the back tabs are cut** ([box-feet](../../shop/box-feet/README.md) §7): length over the end walls; how the feet are fixed (corner bead); foot and floor thickness; rocking; holes vs. drawing | tape, calipers, feelers | 0.1 mm | Stop if over 410 mm, a bead over 3 mm or a floor under 1.6 mm. Bolted (§4-5): before the head; front feet whole; shim any foot over 0.1 mm; never lean on the lid |
| B6 | Once a gas fitting is in a wall: lid clamped, pressure up in steps; note where it first leaks, or "tight at 60". Stop at 60 mbar. **Never from the argon cylinder** | pump, open U-tube (`S-LEAK`), soap | 1 mbar | Leaks under 28 mbar (1.5 times the relief): corner clamps (`L282`). Tight at 60: a second relief (`F5-RELIEF2`) |
| **W1** | **The bench (decision 3), 1 and 2:** top size, thickness; under the opening and motor; height, wheels off; movement under a 500 N lean, a 250 N push; anchoring | tape, dial indicator | 1 mm, 0.01 mm | Which one (Jan 3). Needs 72 x 36 in., 1-1/2 in. solid, 160 mm clear under the opening, 28-36 in., 0.5 mm or less ([bench.md](../../shop/box-feet/out/bench.md)) |
| | **Before the first argon (A1), and at the first power step in the closed box (S1)** | | | |
| A1 | Room monitor: relay to N.C. ("Arc"), 4-20 mA on. Pull its plug, then a low reading (test gas or argon at the sensor): K4 drops, both argon valves close (cores on the alarm relay's A and B) | multimeter, eyes | on or off | The first argon; PR 506's `o2_room` cores (audit 6 E15, audit 4 G-1, audit 5 F4) |
| S1 | Stop time, S2's first step, emission off: each door switch and the E-stop, to PS Active dropping; both loops, then one loop via a series test switch (never a jumper). Then on the dump: E-stop to no light | oscilloscope | 10 ms | Pass: within the makers' 515 ms (both loops) and 1,015 ms (one loop). `T_STOP_MEASURED_MS` in `day0/lso_numbers.py` |

**Also on arrival.** Stage (Zaber X-LSM150A): firmware 7.25 or later, slot pairs against its drawing, stall force at
the current cap (`L009`). CN708: °C or °F, 24 V model. Room monitor: clean-air span. Check valve: cracking at 6.9 mbar.
**In the room, before Jan 4:** the vacuum's nameplate (Class II, Div. 1, Group E); the faucet
(`L264`); the balance at 0.01 g with 200 g (`P4-BALANCE`).
