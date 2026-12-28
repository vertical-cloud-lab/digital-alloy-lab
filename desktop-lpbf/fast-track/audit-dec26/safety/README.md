# FT-1 audit, Dec 26 (5 of 8): safety, for people first

Report only. Nothing in the design, the orders or another PR was edited. Requested in issue 664.

**Status: second pass, still before the earlier reviews.** The cold findings were pushed first (commit 01a8de0a) and
are kept at the end of this page as they were. This version adds my own calculations, the makers' data sheets, the
state after every single fault and the check of the documents written for the Laser Safety Officer (LSO) and EHS. I
have still not opened `shop/rubber-duck-dec18.md`, `assumptions-audit/`, `ablation/` or
`study-rev-a1/review/system/`; the comparison with them is the next commit.

**One correction to my own cold pass.** Cold finding C1 took the safety gate's reach numbers at face value: a stalled
beam landing on the box floor and the argon feed tube. My own full-field check ([`checks/fullfield.py`](checks/fullfield.py))
shows the gate left the cover-slide holder out of its ray. With the holder fitted the direct beam can't leave the
10 mm aluminum deck. What reaches the thin stainless is the mirror reflection off that deck, on the lid. F2 below is
the corrected finding.

## What was read, and at which commits

Every branch head matched the commit named in the request. PR 653's head, which the request did not list, is 43c39a4.

| What | Branch (PR) | Commit |
|---|---|---|
| Fast-track design, safety gate, LSO numbers sheet, kit and questions | `claude/desktop-lpbf-fast-track` (294) | 499a3a4 |
| Power, safety performance level, UPS | PR 500 | 7fdcf98 |
| Wiring, gas line, room facts | PR 506 | 2837a3a |
| Procedures, lockout, questions for EHS and the LSO | PR 505 | 59cf1d8 |
| Gas monitoring and powder | PR 517 | 4395741 |
| Firmware and supervisor | PR 556, PR 510 | 6b4855a, bda5bdc |
| Shop programs, build modules, fasteners, marks, hopper, bring-up | PRs 504, 562, 498, 508, 511, 649 | cf54bf0, 85ab455, fe653cc, c7437d4, cc3a034, 24ce205 |
| Scan controller, round 6 | `study/scan-controller-rev-a1` (653) | 43c39a4 |

Ratings: **must-fix** could hurt someone, damage the laser or head, or stop the machine working. **Should-fix** would
cost a week or about $500. Everything else is **later**.

How each thing is known: *measured* (on the repo's files), *calculated* or *simulated* (my own scripts in
[`checks/`](checks/), not the repo's), *data sheet* (the maker's document, quoted in
[`datasheets.md`](datasheets.md)), *published* (tests in the literature, [`literature.md`](literature.md)) or
*suspected*.

## Findings

| # | Rating | Finding | Who, by when |
|---|---|---|---|
| F1 | **must-fix** | The stop time given to the LSO is 20 ms. The path being certified takes up to 515 ms, or 1,015 ms after one fault, and the guard that opens fastest (the beam tube's half-shells, on two toggle clamps, taken off before every lid opening) has no lock and no measured opening time | Sterling measures the real stop time at the bench now that the laser has arrived; the LSO sheet is corrected before it is sent; a guard lock, if needed, is chosen before the Jan 4 order |
| F2 | **must-fix** | A stalled or misdirected beam: the guard the LSO is told "stays" (the beam-catch strip) is not in the build, the check that was to decide it was never run, and nothing watches the lid. My check: the direct beam stays on the aluminum deck, and its mirror reflection puts up to 360 W on the stainless lid, which a sooted 14 gauge sheet holds for about 6 to 19 s | The design run adds a matte finish to the deck's top face before the Jan 4-6 machining; the LSO documents are corrected before they go |
| F3 | **must-fix for the documents** | The documents for the LSO describe a machine that differs from the one being built in 20 places (windows and ports, performance level, hazard distances, laser power, switch count, the hardware list stop, a burn test that can't run) | Whoever owns the LSO packet, before anything is sent |
| F4 | should-fix | Room oxygen: the flow-limiting orifice is drawn after the hose, no exhaust duct is drawn, the percentages ignore Provo's altitude, and the maker's manual doesn't say what the room monitor's relay does when the monitor loses power | The gas run, before the gas panel is plumbed; Sterling at the bench for the relay |
| F5 | should-fix | Pressure relief: sized around the Saginaw door, which lifts at 22 mbar. The Wiegmann door is clamped, so the shop-made pallet is the only relief; it is also an unfiltered path from the box to the room that no dust document lists | Sterling at the bench after the box arrives (about Dec 30), then the gas run |
| F6 | should-fix | The fast stop is firmware only on the Pico board, and a mirror that stops following its command is seen by nothing: the position-acknowledge bits are left out of the status mask, and the layer camera is deferred | The firmware and wiring runs, before first light at power |
| F7 | later (a check at ordering) | Eyewear is not bought yet. Read the laser's wavelength off its test sheet before ordering: the pair named (Thorlabs LG1) is rated to 1080 nm, 10 nm above the laser's nominal line, and its direct-beam figures in the documents are for 300 W | Sterling, at the Jan 4 order |
| F8 | later | The E-stop opens the laser chain and the heaters only. It does not stop the motors or the argon. Say so on the label and in the documents | The procedures run |
| F9 | known, still open | The chain is below its required performance level, and the bought key switch has too few contacts (PR 500 says so) | PR 500's owner, before first light |
| F10 | known, still open | The $35,000 build drops parts the software and the board need (PR 505's README says so) | PR 505's and the budget's owners |

"I found nothing new" is the answer for three topics: powder fire, the HEPA change and lockout. What I checked
there is under [Checked, nothing new](#checked-nothing-new).

### F1. Stop time: 20 ms on the sheet, up to 515 ms on the machine

**Place.** `fast-track/day0/lso-numbers.md` lines 23-25 and `day0/lso_numbers.py` (499a3a4); `day0/README.md` line 74
(499a3a4); PR 500 `install/safety-pl.md` §7 (7fdcf98); `fast-track/fab/README.md` line 1220 (499a3a4).

**What goes wrong.** The sheet gives three rows for "energy on a stationary spot before the beam stops": 1 ms
(0.4 J), 20 ms (8.0 J, "safety relay into the laser's interlock loop") and 100 ms (40 J, "a slow path"). The 20 ms is
the relay alone. The relay opens the laser's interlock loops, and the laser's own shutdown is the rest of the path.

| | Time | Energy at 400 W | A hand moves (ISO 13855, 1.6-2.0 m/s) | Diffuse reflection seen at 0.3 m, times the eye limit (reflectance 0.5) | Skin in the Ø3 mm beam, times the skin limit |
|---|---:|---:|---:|---:|---:|
| The sheet's row | 20 ms | 8 J | 32-40 mm | 3.0 | 55 |
| Relay plus laser, makers' figures | 515 ms | 206 J | 0.8-1.0 m | 6.7 | 625 |
| Same, one interlock loop failed | 1,015 ms | 406 J | 1.6-2.0 m | 7.9 | 1,040 |

- *Data sheet:* Omron G9SE-201, "Response time (ON to OFF state): 15 ms Max."; IPG's YLR-series guide, "500 ms
  under normal conditions" and "≤1000 ms" with one discharge channel failed. That guide is the generic 2012 one; the
  EOS variant bought has different connectors, so its real figure is not known from paper.
- *Calculated:* [`checks/stoptime.py`](checks/stoptime.py), table in [`checks/out/stoptime.md`](checks/out/stoptime.md).
- *Measured on the files:* the guard that opens first and fastest is not the lid. The beam tube's center section is
  "two half-shells with 2 toggle clamps" (`fab/README.md`), they "slide out sideways" (`README.md` line 388), and PR
  500 notes they come off before the lid can open, on every build. A tongue switch opens after 6 ± 3 mm of travel
  (*data sheet*, Omron D4NS), and then the shell is free. PR 500 §7 asks for the lid's opening time only. With the
  Wiegmann's screw clamps the lid is the slow guard; the half-shells are the fast one.
- The other two rows are not safety paths. The 1 ms row is the gate line, which is driven by firmware (F6). The day-0
  README still tells the LSO "A relay on its auxiliary output pulls the scan card's /STOP input, so the list stops in
  hardware"; that relay is a "later" fallback for the RTC4 (PR 506 `wiring/README.md`).

**Second confirmation.** A helper that was given the documents and the design, but not this finding, reached it on
its own ([`claims-lso.md`](claims-lso.md), item 1). The makers' figures were read from the makers' documents, not from
the repo's summary.

**Smallest fix.**
1. Measure it. With the laser on the bench, open one interlock loop while emitting into the dump at low power and
   time the light's fall on a photodiode (or the laser's own emission monitor). IPG's 500 ms is a guaranteed bound;
   the real figure may be much shorter, and the LSO needs the measured one.
2. Rewrite the three rows as: "certified path, makers' bound: up to 515 ms (206 J); with one loop failed: up to
   1,015 ms (406 J); measured on this laser: ___ ms". Drop the 1 ms and 100 ms rows or mark them "not safety-rated".
3. If the measured time is longer than about 100 ms, the half-shells need a guard-locking switch or fasteners that
   take a tool, and the lid's opening time should be measured as PR 500 asks.

### F2. A stalled or misdirected beam, the stainless lid, and the beam-catch strip that isn't there

**Place.** `pareto/safety/README.md` §B, §B2 and rule LAS-13; `pareto/safety/options.csv` row SAF-BEAMCATCH;
`fast-track/day0/safety-equipment.md` lines 29-34, 85, 115 and 301; `fast-track/cad/ft_checks.py`;
`process/out/ft1t3-optics.json` (all 499a3a4); PR 556 `control/xy2-100/README.md` lines 368 and 534 (6b4855a).

**What the documents say.** The safety gate found that a stalled beam "can reach past the deck's front edge, onto the
feed tube and the 1.9 mm floor", and made its fix, a 1/4 in. aluminum beam-catch strip with a thermostat, depend on
"the CAD's full-field beam-hit check". The kit document for the LSO lists the strip under "What stays as it was.
Nothing that makes the machine Class 1 changes".

**What is true on the files** (*measured*, and found independently by the helper, [`claims-lso.md`](claims-lso.md) item 5):

- The strip is in no parts list, BOM, CAD, fab piece, shop program (PR 504), build module (PR 562) or procedure
  (PR 505), and the I/O list has no thermostat for it.
- No full-field check exists. `cad/ft_checks.py` tests the working beam only.
- The gate already lists the Wiegmann box (its row CH-04): "its walls don't hold a stalled beam by themselves".

**My full-field check** ([`checks/fullfield.py`](checks/fullfield.py), [`checks/out/fullfield.md`](checks/out/fullfield.md);
*calculated* from the design's own openings, lens data and deck drawing):

| | Cover-slide holder and window fitted (every build) | Holder off, or the S2 power steps "with the window and the cover slide out" |
|---|---|---|
| Direct beam on bare floor or the feed tube | never: the beam's center stays 9 to 19 mm inside the deck's front edge | a sliver of floor 2 to 4 mm past the deck's edge, only at the k = 0.86 end of the lens's range; the feed tube is not reached |
| Direct beam on the bare aluminum deck | yes, anywhere outside the bed block: 1,000-2,900 mm² of field with the T3 bed, 6,400-10,000 mm² with the Ø40 bed | yes, more |
| Where the deck's mirror reflection goes | **onto the stainless lid's underside, for every one of those points with the T3 bed** and 93-98 % of them with the Ø40 bed, up to 133-197 mm from the window's center. None go to a wall | the same |

The gate's reach (89 mm at the powder plane) is the ray through the Ø90 window's edge. The Ø92 holder, 27 mm lower and
centered differently, cuts it to 26-33 mm from the lens axis toward the front. My geometry reproduces the design's
own "round field up to Ø106 on the Ø40 bed (the cover-slide holder limits it)": mine gives Ø106.3 with the beam
counted to twice its radius, which is the second check on it.

**What the reflection does to the lid** (*simulated*, [`checks/burnthrough.py`](checks/burnthrough.py) and the two
`_long` runs; second and third checks below). On the deck the beam is Ø1.04 mm at 94 kW/cm² peak; 10 mm of aluminum
takes that without melting (the gate's own screening, and mine: a 370 K rise at absorptance 0.2), so the deck stays a
mirror: about 90 % reflected at clean aluminum's absorptance. On the lid, 253 mm of path later, that is up to 360 W
in a Ø5 mm spot.

| Lid sheet | Bright steel (absorptance 0.35) | 0.45 | Hot or lightly oxidized (0.60) | Sooted (0.80) |
|---|---:|---:|---:|---:|
| 16 ga, 1.52 mm, 360 W | holds for 300 s (within 80 K of melting through) | 24 s | 6.3 s | 2.7 s |
| 14 ga, 1.90 mm, 360 W | holds | back starts to melt at 190 s | 19 s | 6.0 s |
| 16 ga at the recipe's 250 W (225 W reflected) | holds | holds | back starts to melt at 80 s | 13 s |
| 14 ga at 250 W | holds | holds | holds | 73 s |

So the answer to "burn-through time at the unconfirmed wall thickness" is: **a clean lid holds at either gauge; a lid
with a build's condensate on it does not, and 14 gauge buys about three times longer than 16 gauge (6-19 s against
3-6 s at full power).** The dust analysis lists the box's walls, the window ring and the cover slide as places where condensate collects (P-08b §3 row 7); the lid's underside lies between them.

For the direct beam on bare stainless (the case the gate described; it applies to the sliver of floor with the holder
out, and to any thin steel part put inside the box later):

| Sheet | Melt blown clear (lower bound) | Melt stays, absorptance 0.60 | 0.45 | 0.35 | 0.30 |
|---|---:|---:|---:|---:|---:|
| 16 ga, 1.52 mm | 0.05-0.09 s | 0.9 s | | 10 s | |
| 14 ga, 1.90 mm | 0.07-0.12 s | 2.6 s | 10 s | 62 s to start, 154 s through | holds for 300 s |
| 3.0 mm | 0.11-0.19 s | 55 s | holds | holds | |

**The wall itself.** *Data sheet:* Hubbell's current catalog, spec sheet and product page for the SSN4161208 give no
gauge ("Bodies and doors fabricated from 304 or 316L stainless steel"). An older Wiegmann catalog page says 14 gauge
for the whole SSN4 series. *Calculated* ([`checks/box_weight.py`](checks/box_weight.py)): the catalog weight, 24 lb,
fits 14 gauge (23-25 lb with hardware) and not 16 gauge (19-20 lb). So it is probably 14 gauge, about 1.9-2.0 mm,
the same as the Saginaw. A micrometer on the door's edge when it arrives settles it.

**What stops a parked beam today.** *Measured on the files:*

- Two software field limits (the supervisor's FIELD_LIMIT and the firmware's FW-7 box) keep a commanded beam on the
  bed. Neither has run on hardware.
- The board's dwell permit ends a gate held high for more than about 100 ms (430 ms with JP2). The spec says it "is
  not a safety function for people", and it does not see a beam that is parked while the gate pulses.
- The firmware stops on the head's PowerOK and TempOK bits. The position-acknowledge bits are left out of the mask
  ("with PosAck in the mask a build would end at its first long jump"), so a mirror that stops following its command
  is not seen.
- Nothing in the safety chain watches the lid, the walls or the floor. The four thermostats are on the beam tube and
  the window ring; the extra thermocouples and the layer camera are deferred.

**Second and third confirmations of the burn-through numbers.**
- *Analytic* ([`checks/plate_steady.py`](checks/plate_steady.py)): the steady state of a thin plate under a point
  source puts the absorptance at which a 0.5 mm hole opens under the direct beam at 0.23 (16 ga), 0.27 (14 ga) and
  0.41 (3 mm), with a range of about ±0.07 from the inputs. The time-stepping model's thresholds are about 0.3 for
  14 ga and 0.5 for 3 mm. The two agree that 14 gauge sits on the threshold for bright steel and well past it for
  oxidized or sooted steel.
- *Published* ([`checks/validate_burnthrough.py`](checks/validate_burnthrough.py),
  [`checks/out/validate_burnthrough.md`](checks/out/validate_burnthrough.md)): Braunreuther's burn-through tests on
  1-3 mm steel sheet at 1070 nm (TU Munich, 2014; 1-8 kW on 17-35 mm beams). With low-carbon steel's properties the
  same model matches the twelve published times for absorptances of about 0.3 (thin sheet, short exposure) to 0.67
  (3 mm sheet, longer exposure, in air). That supports the model's heat flow and the absorptance range used here. It
  does not test the model at FT-1's irradiance: no published test at 100-400 W on a 1-10 mm beam, and none on
  stainless, was found.
- The first version of my model was wrong (it had no material removal and never burned through); the script's
  docstring records it.

**Smallest fix.**
1. **Give the deck's top face a matte finish** (bead-blast, at the shop's blaster) and say so on MK-01's drawing
   before it is machined on Jan 4-6. A diffuse return spreads the 360 W over the whole lid (about 0.3 W/cm² at
   200 mm), which steel ignores. The same goes for any other flat aluminum face the beam can reach (the hopper's
   top, the holder's underside).
2. **Fix the LSO documents:** take the beam-catch strip out of "what stays", or build it; correct the gate's reach
   table (it leaves out the cover-slide holder); say what holds a stalled beam (the deck, 10 mm aluminum) and what
   doesn't (the lid, if the deck is a mirror).
3. **Keep the holder, or an equal aperture, in for every emission step,** the S2 power steps included, and make
   "holder fitted" a line of the pre-emission check.
4. Wipe the lid's underside with the rest of the box after each build (P-07e already wipes the box; name the lid).
5. Measure the wall and the door with a micrometer when the box arrives.

A thermostat on the lid would not help: 100 mm from the spot it responds in minutes, and the hole takes seconds.

### F3. The documents for the LSO describe a different machine

**Place.** `fast-track/day0/lso-numbers.md`, `day0/safety-equipment.md`, `day0/README.md`,
`pareto/safety/day0/requests.md` (499a3a4). The full check, 116 claims with the evidence for each, is in
[`claims-lso.md`](claims-lso.md): 68 supported, 23 contradicted, 13 inconsistent between documents, 6 not in the
design, 6 that files can't settle. A helper did it without seeing my findings; I re-read the evidence for the items
below.

| # | What the LSO is told | What the design says | Checked by me |
|---|---|---|---|
| 1 | Stop within 20 ms, 8 J | up to 515 ms, 206 J (F1) | yes |
| 2 | "The only windows are the laser's entry window and the camera port's window, behind its baffle (SAF-WIN-CAM)", an OD 7+ panel | Three more ports are drawn: a camera port on the door and two light ports on the left and front walls, each a Ø25.4 uncoated fused-silica window with a Thorlabs FESH1000 short-pass filter. No baffle is drawn and no OD 7+ panel is in any parts list. In the $35,000 build the port blocks and windows are deferred, and nothing yet closes their bores (PR 505's README, item 14) | yes |
| 3 | "We estimate the guard function at PL d" | PL c for the lid, tube and E-stop, PL b for the key; the required level may be e (PR 500) | yes |
| 4 | Hazard distances: 162 m direct, 10.6 km collimated | √2 short, as the safety gate's own README says: 229 m and 15.0 km at 400 W | arithmetic checked |
| 5 | The beam-catch strip "stays" | not in the build (F2) | yes |
| 6 | One tongue switch on the lid and one on the beam tube | PR 506 wires three, one on each half-shell | yes |
| 7 | The key switch and station make the chain | the key bought has 1 NO + 1 NC where the I/O list uses three contacts; the station has no LASER START | yes (PR 500, PR 505) |
| 8 | "the list stops in hardware" through a /STOP relay | firmware only on the board being ordered (F6) | yes |
| 9 | `requests.md`: a 300 W YLR-300-AC, 120 V | the laser bought is the 400 W YLR-400-SM-EOS on 200-240 V; every number in that document is for the wrong unit | yes |
| 10 | A burn test with the beam "parked on the strip for the test time ... watched on the camera" | the board ends any gate after 100 ms (430 ms with JP2), the supervisor refuses marks slower than 100 mm/s, P-06d says "Never park the beam", and the camera is deferred | not re-read |
| 11 | "S2's scan field is the dump's mouth (Ø62.1 mm)" | that was the EKSMA dump; the Kentek bought has a 50.8 mm target, and `ftctl/config.py` still says 62.1 on PR 510 and PR 562 | not re-read; passed to the controls audit |

Also inconsistent between the documents: the respirator type, the argon supply (one cylinder, two on a manifold, or
a dewar), the horn and strobe for the room alarm (asked for in `requests.md`, in no parts list), and the 12 µs gate
time (20 µs everywhere else).

**Underneath every number on the sheet:** the collimated beam's diameter is assumed to be 5 mm. The design's README
says it is to be read off the collimator when the laser arrives, and IPG's other standard size is 7.5 mm.

**Smallest fix.** Rebuild the LSO sheet from the machine as it will be built: 400 W, the measured stop time, the
ports as drawn (or their metal blanks), the real switch count and the performance level PR 500 computed. Retire
`requests.md` or mark it superseded. **Who:** the next run on the LSO packet. **When:** before anything is sent.

### F4. Room oxygen

**Place.** PR 506 `wiring/GAS.md` lines 17 and 26-29, `wiring/out/tables.md` line 317, `day0/cb154-facility.md`
line 25 (2837a3a); PR 505 `procedures/questions-ehs-lso.md` (59cf1d8); `control/io-list.csv` rows G-07 and G-08.

1. **The orifice is drawn after the hose.** *Measured:* GAS.md's text says the flow cap goes "right after the
   regulator"; its line order is regulator, line relief, hose, inlet adapter, orifice. A hose that comes off is then
   upstream of the orifice and of the valves the room monitor closes. *Calculated*
   ([`checks/room_o2.py`](checks/room_o2.py)): at about 300 std L/min through an open 1/4 in. line (my estimate),
   the 37 m³ enclosure reaches 19.5 % in 7 minutes with no fresh air, and one cylinder leaves it near 15 %.
2. **No exhaust duct is drawn,** so the build's argon ends up in the enclosure: 19.5 % in about half an hour on the
   T3 bed (86 L/min) with no fresh air. *Measured* (P-08a §2 and P-08b say the same) and *calculated*.
3. **Altitude.** *Calculated:* at Provo a standard liter fills 1.16 L, so every release is 16 % bigger than the
   documents' figures (one cylinder into the enclosure: about 15 %, where EHS is told "about 17 %"). And 19.5 % at
   Provo is the oxygen pressure of 16.7 % at sea level: the alarm point is the legal one, but the margin to symptoms
   is thinner than at sea level. *Published:* the well-mixed and full-release formulas I used are the ones Jefferson
   Lab and SLAC publish; their trigger for a written risk assessment is a full-release result under 18 %.
4. **Is the enclosure's 337-391 CFM fresh air?** *Measured:* the room sheet says a dehumidifier "supplies 337-391 CFM
   through a MERV 13 filter". If that is outside or building air, every case above is covered (185 CFM holds 19.5 %
   against the hose-off case). If it recirculates, none is. No document for EHS says which.
5. **The room monitor's relay.** PR 506's wiring table says "set the OX-6's relay fail-safe (energized while OK) so a
   dead monitor also drops K4 (check the OX-6 manual's relay setting)". *Data sheet:* the manual (rev. 2015) offers
   "N.O. (default) or N.C." and says the relay "will activate" below the set point and on any internal fault. It does
   not say what the contact does when the monitor loses power. So "a dead monitor closes the argon" can't be claimed
   from paper: set N.C., pull the monitor's power on the bench, and see whether K4 drops.
6. Known (EHS-O8): the monitor runs on the cabinet's 24 V, so it is dark whenever the cabinet is locked out.

**Second confirmation.** The published formulas (item 3) reproduce my numbers to within the difference between
displacement and well-mixed dilution (14.8 % against 15.2 %). The relay behavior comes from the maker's manual.

**Smallest fix.** Move the orifice to the regulator's outlet, as the text already says (no cost). Ask Facilities
whether the 337-391 CFM is fresh air. Duct the exhaust out of the enclosure, or write the build-time limit without
it. Redo the percentages for EHS at Provo's pressure. Bench-test the relay. Power the monitor from the wall.

### F5. Pressure relief and the new box

**Place.** PR 506 `wiring/GAS.md`, pallet-relief section (2837a3a); `fast-track/README.md` §3.1 (499a3a4); P-08b §3
and §11 (59cf1d8).

- *Calculated* ([`checks/relief.py`](checks/relief.py)): the pallet's arithmetic is right. 161.3 g on a Ø33 mm land
  is 18.5 mbar; at 0.62 mm of lift it passes 118 L/min (the document says 114.6); at its 3 mm stop, 570 L/min. A
  blocked box rises at 49-74 mbar/s at 86 L/min, so the relief has to be passive, as the document says.
- *Data sheet:* the Wiegmann's door closes with screw clamps and a hasp; the Saginaw's with one quarter-turn latch.
  The relief's 18.5-20 mbar window exists because the Saginaw's door corners lift at 22 mbar. That backstop is gone.
  At 200 mbar the lid carries 2.5 kN and a 14 gauge lid would bow about 9 mm (flat-plate estimate), so the gasket
  will let go somewhere above the relief's set point, at a pressure nobody knows yet.
- *Measured on the files:* the leak-decay test plugs the exhaust on purpose, so that test rests on the pallet alone.
- *Measured on the files:* GAS.md says the pallet's seat "may weep a little" at +16 mbar, 0.5 mbar under the box's
  pressure with a loaded HEPA (16.5 mbar). What weeps is unfiltered box gas with condensate in it, at the lid, by the
  operator. The dust analysis lists the exhaust past the HEPA (its §11 row 6) but not the relief.

**Second confirmation.** My arithmetic against GAS.md's, and the door closures from both makers' documents.

**Smallest fix.** When the box arrives, find the pressure at which the clamped lid starts to leak (a hand pump and
the low-pressure gauge), and re-set the relief window from that and from what the window's seal stands; a higher set
point also stops the weep. Lift the pallet by hand before every decay test. Add the relief to P-08b's list of places
where condensate can leave the box.

### F6. The fast stop is firmware, and a stuck mirror is seen by nothing

**Place.** PR 556 `control/xy2-100/README.md` lines 368-369 and 534-535 (6b4855a); PR 506 `wiring/README.md` line 290
(2837a3a); `control/scan-controller/design/spec.md` §3a and its IN3 row (499a3a4; unchanged on PR 653, 43c39a4).

- With the RTC card, relay K3 pulled /STOP in hardware. With the Pico board, SAFETY_OK is opto input IN3, "firmware
  only"; the spec says "nothing from the G9SE chain or the interlocks passes through" the board's permits. Between a
  guard opening and the laser's own shutdown (F1), only code shortens the exposure.
- The firmware reads the head's status every frame but masks only PowerOK and TempOK. With the position-acknowledge
  bits left out, a mirror that sticks or lags while its driver stays powered lets the list run on with the beam
  standing still. The dwell permit doesn't see it either, because the gate keeps pulsing.
- In the $35,000 build the layer camera and the extra thermocouples are deferred, and the box has no viewing window,
  so a person can't see it happen.

Where the beam stops decides the harm: on the part or plate it is a ruined build; on the bare deck it is F2.

**Smallest fix.** Outside the board: put K3's spare contact in series with the gate line to the laser (K3 is already
bought), so a dropped chain removes the gate in hardware. Inside the firmware: bring PosAck back with a time filter
(the firmware's notes already plan this). Until then, keep full power off the first builds. **Not an order item.**

### F7. Eyewear, before it is ordered

*Measured on the files:* `parts.csv` row S2 and `day0/safety-equipment.md` give Thorlabs LG1 as OD 7+ and EN 207
D LB6 + IRM LB7 over ">950-1080 nm", read from Thorlabs' page on Dec 12 and 13. My helper could not open Thorlabs'
pages; a search extract gave the same marking, and one selection guide that ends the OD 7+ band at 1070 nm.
*Published:* D LB6 means 10 MW/m² (1 kW/cm²) for 5 s. The documents say this "holds the collimated beam only up to
98 W, and the full 300 W only from 0.44 m past the" focus. Both figures are for 300 W; at 400 W the distance is about
0.5 m. That is normal for eyewear, and it is why the machine must not rely on it.

The check before buying: the laser's own test sheet gives its wavelength. Lasers of this family are nominally
1070 nm with a tolerance of several nm, and the LG1's band ends at 1080 nm. If the sheet shows a line above about
1075 nm, pick a pair whose marking runs further. **Later,** but before the Jan 4 order.

### F8. What the E-stop does not do

*Measured:* `control/README.md` §2 and §3, `control/io-list.csv` (499a3a4). The E-stop's two channels open the laser
chain and its third contact drops the heater contactor. The motors and the argon keep running, and "The E-stop does
not cut mains". Argon staying on is defensible (hot powder stays inert), and P-08c's first step for a fire in the box
is "E-stop; lid shut", which works because of it. But a person told to "hit the E-stop" in a room oxygen alarm will
find the gas still on. Say on the button's label what it stops, and name the argon shutoff beside it.

### F9, F10. Known and still open

- **F9.** PR 500's `install/safety-pl.md`: the chain as drawn is PL c (key PL b) against a required d or e; the lid
  and the two tube switches in series mask each other; the fix is $143-340 and is not in the "now" list. *Data sheet,*
  adding to it: Omron's conditions for the relay's own PL e include switches "with Direct Opening Mechanism" and
  wiring in which "a short circuit between the wires of Safety input can be prevented". The thermostats are not
  direct-opening devices, and the relay has no setting that detects a short between its two channels, so the two
  channels to each switch should run in separate cables or shielded pairs.
- **F10.** PR 505's README: the "now" build defers the exhaust oxygen transmitter that the supervisor needs to finish
  a purge, the extra thermocouples (the supervisor then faults on an open thermocouple), the port windows (open
  bores unless blanked with metal), and the reset and start buttons the board and the laser need.

## The machine after every single fault

One fault at a time, from the wiring, the I/O list, the firmware's notes and the makers' data. "Chain" is the G9SE
and the laser's two loops. *Measured on the files* unless marked.

| # | Single fault | What sees it | Laser | Argon | Heaters | Motion | Is a person at risk |
|---|---|---|---|---|---|---|---|
| 1 | Lid opened while emitting | tongue switch, both channels | off within 515 ms (makers' bound) | stays on | stay on | continues | not through the lid: four screw clamps take longer than the stop |
| 2 | A beam-tube half-shell slid off while emitting | its tongue switch, after 6 ± 3 mm | off within 515 ms | on | on | continues | **yes, for up to half a second: the tube's inside is open to view and to a hand (F1)** |
| 3 | One switch contact welded or shorted | nothing, until that guard is opened alone at the proof test | emits normally | | | | no, but the next fault is not caught; masking is PR 500's finding (F9) |
| 4 | Short between the two channels in one cable | *data sheet:* not specified as detected | emits normally | | | | no by itself; a later open on one switch may not stop the laser (F9) |
| 5 | One laser interlock loop fails closed | the laser, at the next opening | off within 1,015 ms, then won't restart | | | | exposure time doubles for that one event |
| 6 | Safety relay loses 24 V | relay drops | off | closed (valves are normally closed) | off | stops | room monitor is dark too (fault 16) |
| 7 | E-stop pressed | both channels, plus contact 3 | off within 515 ms | **stays on** | off | **continues** | no; see F8 |
| 8 | Scan head loses ±15 V | status word reads all ones; firmware | gate off within a frame (code) | on | on | | no, if the code runs; the mirrors go limp and the beam, if still on, lands wherever they fall |
| 9 | A mirror sticks, driver still powered | **nothing** (PosAck masked out; no camera) | keeps emitting on a standing spot | on | on | | not directly: on the plate, a ruined build; on the bare deck, the reflection in F2 |
| 10 | Firmware hangs | board's frame and heartbeat one-shots (hardware) | gate off in under 5 ms | | | | no |
| 11 | Host program hangs | board's 250 ms heartbeat permit (hardware) | gate off | on | Pi watchdog drops heat after 5 s | | no |
| 12 | Gate line stuck high after the board (cable short) | nothing on the board; the laser emits at its set power | **on, standing still, until the E-stop** | | | | not directly; the beam is on the last commanded point |
| 13 | Supervisor commands a point off the bed | FIELD_LIMIT (host), FW-7 (firmware) | list refused | | | | no, unless both fail: then F2 |
| 14 | Exhaust blocked or HEPA loaded | pallet relief lifts at 18.5 mbar | on | on, **venting unfiltered at the lid** | | | condensate and argon into the room (F5) |
| 15 | Argon hose off before the orifice | room monitor, minutes later | on | **free flow until the cylinder valve is shut; the monitor's valves are downstream** | | | **yes: 19.5 % in about 7 min in a closed enclosure (F4)** |
| 16 | Room monitor loses its own power | *data sheet:* not stated | on | **unknown: stays on unless the relay opens on power loss** | | | argon with no monitor (F4 item 5) |
| 17 | Room monitor's sensor fails or expires | the monitor: "any internal detector problem will cause the ... alarm relay to activate" | on | closed | | | no |
| 18 | Room oxygen under 19.5 % | monitor's relay drops K4 | **stays on**; the supervisor stops the build in software | closed | | | leave the room; the build ends in a box that is losing its argon |
| 19 | Trace oxygen analyzer reads low when the box isn't | nothing: one analyzer, and the percent transmitter is deferred | fires into air | on | on | | fire or deflagration in the box (P-08b scenario 2) |
| 20 | Heater relay stuck on | the limit controller opens K2 at 240 °C, latching | on | on | off | | no |
| 21 | Thermocouple opens | the PID's sensor-break action; the supervisor | stops in software | on | off | | no |
| 22 | Cover slide fouled, window ring heats | supervisor at 65 °C (if the deferred thermocouple is fitted); thermostats at 75 °C in the chain | off | on | on | | no |
| 23 | Mains fails | everything drops | off | closed | off | stops | box cools in still argon; room monitor dark |
| 24 | Regulator creeps or fails open | line relief at 40 psig (make not chosen) vents by the cylinder | on | relief vents to the room; the orifice still caps the box | | | argon into the room, upstream of the monitor's valves |
| 25 | Cooling water lost | the laser's own protection; the head's flow switch is read in software | off, if the laser trips | | | | no |

Three rows end with a person at risk after one fault and no automatic stop that reaches the cause: 2, 15 and 16.
Row 9 ends with no detection at all.

## What the Laser Safety Officer and EHS are told

- **LSO documents:** F3 and [`claims-lso.md`](claims-lso.md).
- **EHS documents** (PR 505): the check of `questions-ehs-lso.md`, the SOP's emergency steps, the incident plan and
  the lockout table is in progress and is added in the next commit.

## Checked, nothing new

- **Powder fire and the dust analysis** (P-08b, P-08c, P-07b on PR 505, 59cf1d8). The lab's input for EHS already
  lists what I would have raised: no limiting oxygen concentration in argon, the HEPA as a dry media collector with
  a KSt of 964 for filter dust, no duct, an untested powder, the glove bag's film, the room monitor dark under
  lockout. *Published,* in support: no limiting oxygen concentration for aluminum in argon was found in the
  literature either (8.5-9.5 % in nitrogen for about 20 µm powder); the machine's 1,000 ppm start limit is far under
  any plausible value. The incident plan's first step for a fire in the box ("E-stop; lid shut") is consistent with
  what the E-stop does. The one addition is the relief as a path out of the box (F5).
- **The HEPA change** (P-08a). It holds itself until EHS answers four questions. Nothing to add.
- **Lockout** (P-06f). The energy table covers mains (two cords once the UPS comes), the laser's supply, argon
  pressure, the heated plate, stored powder and the chiller. Its own gaps (plug lockouts, the monitor dark under the
  E2 lock) are stated. Nothing to add.
- **Interlock defeat.** The procedures forbid it in three places and `ftctl` has no service mode. The one plug that
  bypasses anything (the P1 oxygen permit, for marks in air) is logged and checked out before a build.
- **The beam dump.** The repo already found the Kentek's 150 W/cm² limit and added a diverging lens (26 mm spot at
  140 mm, 150 W/cm² peak at 400 W). *Data sheet* agrees: "Maximum damage threshold: 150 watts/cm²", and 3/4 gallon a
  minute of water at 201-500 W, so the full-power step waits for the chiller.

## What I could not check

- The laser's real stop time, the collimator's beam diameter, the box's wall thickness and the lid's leak pressure:
  all need the hardware.
- Whether the enclosure's 337-391 CFM is fresh air.
- IEC 60825-4's own burn-through curves (Annex F is paywalled) and IPG's manual for the EOS variant (not found).
- The hurrySCAN's behavior on loss of supply or signal (no manual found).
- Thorlabs' LG1 sheet at first hand.

## For the other audits

- **Mechanical / CAD:** the deck "sits on the box's four panel studs", and the door, clamps, hinge side and relief
  position are drawn for the Saginaw. The Wiegmann has collar studs for a 13 × 9 in. panel, screw clamps, a hasp and
  (from a catalog photo of the 6 in. deep size) a continuous hinge. The tongue switch needs a key insertion radius of
  200 mm or more (*data sheet*), which matters on a 12 in. door.
- **Controls / firmware:** `ftctl/config.py` still sets S2's scan field to Ø62.1 mm, the EKSMA dump's mouth; the
  Kentek bought has a 50.8 mm target. PosAck is out of the status mask (F6). The "now" build can't make permit P1
  without the trace analyzer's relay wired, and has no PERMIT RESET or LASER START button.
- **Laser bring-up:** the G9SE's output contacts need at least 4 mA at 24 V (*data sheet*); the current in IPG's
  interlock loops is not in the repo. If it is lower, the contacts may fail to make (safe, but the laser won't arm).
- **Optics:** every number on the LSO sheet assumes a 5 mm collimated beam. If the collimator reads 7.5 mm, the spot
  is 51 µm and the beam on the deck and lid is 1.5 times wider.

## Checks

| Script | What it does | Output |
|---|---|---|
| [`checks/beam.py`](checks/beam.py) | beam size and irradiance at the deck, floor, window, lid and beyond | `out/beam.json` |
| [`checks/fullfield.py`](checks/fullfield.py) | everywhere the head can point, through the stack's openings, onto deck, floor and lid | `out/fullfield.md` |
| [`checks/burnthrough.py`](checks/burnthrough.py) | transient melt-through of 18, 16 and 14 gauge and 3 mm 304 (72 cases, 30 s) | `out/burnthrough.md` |
| [`checks/burnthrough_long.py`](checks/burnthrough_long.py), [`burnthrough_lid_long.py`](checks/burnthrough_lid_long.py) | the marginal cases and the lid, 300 s | `out/burnthrough-long.md`, `out/burnthrough-lid-long.md` |
| [`checks/plate_steady.py`](checks/plate_steady.py) | analytic thin-plate threshold | `out/plate_steady.md` |
| [`checks/validate_burnthrough.py`](checks/validate_burnthrough.py) | the model against twelve published steel tests | `out/validate_burnthrough.md` |
| [`checks/stoptime.py`](checks/stoptime.py) | energy, hand travel and exposure against the limits at 20, 515 and 1,015 ms | `out/stoptime.md` |
| [`checks/room_o2.py`](checks/room_o2.py) | room oxygen at Provo's pressure, with and without fresh air | `out/room_o2.md` |
| [`checks/relief.py`](checks/relief.py) | pallet set point and flow, box rise rate, lid force and sag, window stress | `out/relief.json` |
| [`checks/box_weight.py`](checks/box_weight.py) | which gauge fits the catalog weight | `out/box_weight.txt` |

Helpers. Two helper agents read makers' data sheets and the literature ([`datasheets.md`](datasheets.md),
[`literature.md`](literature.md)); a third checked the LSO documents claim by claim ([`claims-lso.md`](claims-lso.md)).
Each file says what was read at first hand and what was not. The literature helper started two helpers of its own
without being asked, so for about 15 minutes four were running, against the request's limit of two.

## The cold pass, as first pushed (commit 01a8de0a)

| # | Cold rating | Cold finding | Now |
|---|---|---|---|
| C1 | must-fix | A parked beam reaches the thin stainless box; the beam-catch strip is in no parts list | F2. The strip and the missing check stand. The reach was wrong: I had taken the gate's numbers; the direct beam stays on the deck, and the lid is reached by reflection |
| C2 | must-fix | 20 ms on the LSO sheet against 515 ms | F1, with the beam tube's half-shells added |
| C3 | should-fix | The fast stop is firmware only | F6, with the stuck mirror added |
| C4 | should-fix | Room oxygen | F4, with the monitor's relay added |
| C5 | should-fix | Pressure relief sized for the Saginaw door | F5, with the weep path added |
| C6 | later | What the E-stop does not do | F8 |
| C7, C8 | known, open | Performance level; the "now" build's gaps | F9, F10 |
