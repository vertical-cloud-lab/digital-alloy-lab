# FT-1 measuring sheet

Print [`measuring-sheet.pdf`](measuring-sheet.pdf) (one page). Write each value, the date and your initials on it,
photograph it and post it in Slack #lpbf-build. **Bold rows come first:** each stops a mistake that can't be undone.
Before anything else, read the return date on each eBay order (head, analyzer, stage, lens: about Jan 22 expected), so
the bench tests come before it. Ids such as `L212` are lines of [`jan4-carts.md`](../../shop/out/jan4-carts.md).

| # | What to measure or read | Tool | Accuracy | What waits on it |
|---|---|---|---|---|
| | **Laser (IPG YLR-400-SM-EOS)** | | | |
| L1 | Label and test sheet: wavelength, serial number; the collimator's beam diameter (5 or 7.5 mm) | read, photo | 1 nm | Glasses (`L212`); dump lens (`L267` or `L019`); `D_COL` in `day0/lso_numbers.py` |
| **L2** | **Gate (MODULATION) BNC, before the board's J3 or a generator is ever connected:** ohms, center to shell, laser off; open-circuit volts, laser on; current at 1 to 5 V from a supply limited to 10 mA | multimeter, bench supply | 1 %, 0.1 mA | The board drives 11 to 13.6 V through 100 Ω: a 50 Ω or 5 V input needs the divider fitted first (R34, C79). J3 lead (`L263`) |
| L3 | Photograph every rear connector; ring out the DA-15 and any status pins (error, ready, emission) | camera, multimeter | n/a | The `laser_status` cable's core map (PR 506); `L263` |
| L4 | INTERLOCK and RESET receptacles: size, pins, coding; loop voltage and current, laser on | camera, multimeter | 1 mA | The two M12 plugs (`L221`); the safety relay's contacts want 4 mA or more |
| L5 | RS-232 port: plug or socket. Tag this lead and the head's ±15 V lead before either is plugged in | eyes | n/a | Gender changer (`L205`). The ±15 V lead fits this port and would put 15 V on its signal pins |
| L6 | Power inlet (IEC C14 expected) and the fuse or breaker beside it | eyes, photo | n/a | The cord (`L022`, `E6-CORD-L615`); the request to Facilities |
| L7 | Water ports: thread or push-in size. Then hold 2 bar of dry air on the water circuit for 15 min | calipers, thread gauge, test set (`C3-PTEST`) | 0.1 mm; no fall | Adapters (`L154`), loop R (`L126`). A falling gauge goes to the seller inside the return window |
| **L8** | **Collimator barrel: diameter where MK-22b clamps it, at three places; its length and front face.** The fiber's length | micrometer; tape | 0.01 mm | **Blank A on MK-22b's drawing**: the bore (+0.03) and the collar torque (photo: 27.4 +2.1/−1.8) |
| | **Scan head (SCANLAB hurrySCAN 25)** | | | |
| **H1** | **Input plate: the four M4 holes' spacing both ways, thread and depth; the aperture's diameter** | calipers, an M4 screw | 0.05 mm | **Blank B on MK-22b's drawing** |
| H2 | Entrance face: three M6 (place, depth) and two Ø6 pin holes (maker: 34.93 and 119.93 mm above the beam axis, 57.15 and 38.1 mm to the sides); the two M6 in the bottom face; the holes in the mirror block's back | calipers, depth gauge, an M6 screw | 0.1 mm | The head plates MK-09a, c, d, e, f, g (`L114`, `L067`, `L115`, `L068`, `L116`, `L066`) and MK-22a, redrawn as one set |
| H3 | DIGITAL IN (25-pin) and POWER IN (9-pin): plug or socket; continuity from POWER IN pins 3, 7, 8 to the case | eyes, multimeter | n/a | XY2-100 cable (`L026`), DE-9 (`L206`); whether the ±15 V midpoint gets a bond to earth |
| **H4** | **Before the lens is first screwed in: depth from the lens seat to the second mirror's nearest edge.** Head unpowered, bore up, gauge beside the mirror, never on it. Don't turn the mirror by hand | depth gauge, flashlight | 0.5 mm | Pass: more than about 22 mm. Less: a threaded M85 x 1 spacer ring, and the cross-beams go up by its height |
| **H5** | **Input turret: what optic is in it** (one element or two, markings). The mirrors' coating; the wavelength on the type plate. Then guide beam, lens off: the spot on a card at the exit and 1 m below (about 5 mm at both) | eyes, photo; card, rule | 1 mm | Whether the turret's lens cell comes out before the collimator goes on. Nothing above the guide beam until this passes |
| H6 | Water and air push-ins: 6 mm, 8 mm or 1/4 in. | calipers on a tube that fits | 0.2 mm | Tube and fittings (`L209`), loop R (`L126`) |
| | **F-theta lens (LINOS 4401-288-000-20)** | | | |
| F1 | Thread (M85 x 1 expected), nose (Ø70, 20.5 mm above the flange), markings | calipers, thread gauge | 0.1 mm | H4's pass mark; the stack heights under the lens |
| F2 | Guide beam, lens on: the spot's travel on a ruled card at bed height for ±1,000 bits (red reads 1 to 3 % short) | ruled card | 0.1 mm in 3 mm | The field scale in the board's limits block: 2.7 or 3.3 mm per 1,000 bits |
| | **Trace oxygen analyzer (Alpha Omega 3000). Both valves stay shut: no room air through a trace cell** | | | |
| **O1** | **Open it: is a battery pack fitted?** Model and range code on the label; the cell's date | screwdriver, photo | n/a | With a pack, no 24 V on terminals 29 and 30 (PR 506's `ao3000` cable); `analyzer_range_ppm`; a new cell inside the return window |
| O2 | Later, on the box: sample flow with 1 to 2 mbar and with 7 mbar at its inlet | rotameter on its outlet | 0.1 L/min | The sample pump (`A8-G8`) if under 0.5 L/min |
| O3 | Jumper across terminals 12 and 13 (remove). SW6 as found, then 1 and 6 ON, 8 OFF; the stored alarm set points. Is terminal 13 isolated from the supply's 0 V? Pull its power: alarm 1's contact opens | eyes, multimeter | n/a | The oxygen permit into the scan controller (IN1); the 4-20 mA loop |
| O4 | First power on its own AC cord. On argon at 0.5 to 1.0 L/min the reading falls (about an hour to settle) | borrowed regulator, needle valve, 0 to 1 L/min rotameter | 0.1 L/min | The return window |
| | **24 V supply (Mean Well HRP-600-24)** | | | |
| P1 | Label; output at no load; the trimmer's range; the output screws' size | multimeter | 0.05 V | Its set point (the heaters see about 23 V with both zones on); lugs for the 10 AWG leads |
| P2 | When the cabinet is wired: the Pi's 5 V supply at 5.15 to 5.20 V; each ±15 V supply at 15.90 V with the head unplugged; every pin of the head's plug; ripple there | multimeter, oscilloscope | 0.01 V, 5 mV | Plugging the head in (15.0 to 16.5 V at its plug, ripple 10 mV); the capacitors (`C15-CAPS`) |
| | **Process box (Wiegmann SSN4161208), when it comes, before any hole is cut** | | | |
| B1 | Wall, door and floor thickness | micrometer | 0.05 mm | 1.9 mm expected; at 1.5 mm the pressure and burn-through figures change |
| B2 | Floor studs: spacing (7.25 x 11.25 in.), thread (try a 3/8-16 nut), collar height (25.4 mm), stud top (41.3 mm) | calipers, nut | 0.2 mm | MK-01's stud holes (`L119`) and clamp cups; the nuts (`L058`) |
| B3 | Door: outline, the clamps' and hasp's places, hinge side; does the hinge pin pull out; flatness; how far the lid swings | calipers, rule, straightedge and feelers, protractor | 0.5 mm, 1° | The six box programs (PR 504); the lid switch's key bracket (`L214`); a lid stop |
| B4 | The door's inner face above the floor with all four clamps tight (225.7 mm expected); the clear opening (235.0 x 336.6 mm) | depth rod through a port, or inside calipers | 0.2 mm | **MK-02e** (`L118`): 26.6 mm, less 1 mm for each mm the door sits lower; MK-10a's length |
| B5 | Feet: welded or screwed on; thickness (3.2 mm); hole pattern (9.50 x 17.25 in.) | eyes, calipers | 0.1 mm | The feet decision (Jan 3); the 80/20 cut list (`L079`, `L082`) |
| B6 | Lid clamped, pressure raised in steps. Pass: tight at 28 mbar (1.5 times the relief). Stop at 60 mbar. **Never from the argon cylinder** | aquarium pump and open water U-tube (`S-LEAK`), soap | 1 mbar | Corner clamps (`L282`); the relief's set point |
| | **Before the first argon (A1), and at the first power step in the closed box (S1)** | | | |
| A1 | Argon shut-off: pull the room monitor's plug, then trip its alarm; K4 drops and both argon valves close (alarm cores on its alarm relay's A and B, not the fan relay's COM and NC) | multimeter, eyes | on or off | The first argon pull; PR 506's `o2_room` cores (audit 6 E15, audit 4 G-1) |
| S1 | Stop time: each door switch and the E-stop opening, to the laser's supply dropping and no light on the dump | oscilloscope | 10 ms | `T_STOP_MEASURED_MS` in `day0/lso_numbers.py` (the sheet says up to 515 ms until then); how the half-shell covers lock |

**Also on arrival.** Recoater stage (Zaber X-LSM150A): firmware 7.25 or later (Zaber Launcher), its slot pairs
against Zaber's drawing, stall force at the current cap (`L009`). Limit controller (CN708): °C or °F, and the 24 V
model, on its label. Room oxygen monitor: clean-air span the day it comes. Exhaust check valve: cracking pressure on a
water manometer (6.9 mbar expected).
